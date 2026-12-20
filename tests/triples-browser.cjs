const A = require("node:assert/strict"),
  fs = require("node:fs"),
  path = require("node:path");
const { pathToFileURL } = require("node:url");
const { chromium } = require("../product/node_modules/playwright");
const root = path.resolve(__dirname, "..");
const read = (name) =>
  JSON.parse(fs.readFileSync(path.join(root, "results", name), "utf8"));
const entry =
  process.argv[2] ||
  pathToFileURL(path.join(root, "docs", "triples.html")).href;
(async () => {
  const browser = await chromium.launch({
    channel: process.env.BROWSER_CHANNEL || "chrome",
  });
  try {
    for (const width of [320, 390, 768, 1280]) {
      const page = await browser.newPage({
        viewport: { width, height: 900 },
        offline: entry.startsWith("file:"),
      });
      const errors = [];
      page.on("pageerror", (error) => errors.push(error.message));
      page.on("console", (m) => {
        if (m.type() === "error" && !m.text().includes("favicon"))
          errors.push(m.text());
      });
      await page.goto(entry, { waitUntil: "networkidle" });
      const icon = await page.locator('link[rel="icon"]').getAttribute("href");
      A.match(icon, /^data:image\/svg\+xml,/);
      const iconLoaded = await page.evaluate(async (uri) => {
        const image = new Image();
        image.src = uri;
        await image.decode();
        return image.naturalWidth > 0;
      }, icon);
      A.equal(iconLoaded, true);
      const verdict = await compare(page);
      A.deepEqual(errors, []);
      console.log(JSON.stringify({ width, ...verdict, errors }));
      await page.close();
    }
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
async function compare(page) {
  const results = read("triples.json");
  const summary = await page.evaluate((records) => {
    const byId = (id) => document.getElementById(id);
    const check = (x, msg) => {
      if (!x) throw Error(msg);
    };
    const change = (id, v) => {
      byId(id).value = v;
      byId(id).dispatchEvent(new Event("change", { bubbles: true }));
    };
    let splits = 0,
      sites = 0;
    for (const r of records) {
      change("population", r.population);
      change("scale", r.scale);
      const options = records.filter(
        (t) => r.population === t.population && r.scale === t.scale,
      );
      byId("designs").children[options.indexOf(r)].click();
      const num = Array.from(byId("summary").querySelectorAll("b"), (x) =>
        parseFloat(x.textContent),
      );
      check(
        Math.abs(num[0] - (100 * r.site_hits) / (3 * r.assignments)) <
          0.05001 &&
          Math.abs(num[1] - (100 * r.joint_hits) / r.assignments) < 0.05001,
        "coverage",
      );
      check(Math.abs(num[2] - r.width) < 0.000501, "width");
      for (const ordering of ["low", "id"]) {
        change("order", ordering);
        const sorted = [...r.sites];
        if (ordering === "low")
          sorted.sort(
            (a, b) => a.hits / a.tests - b.hits / b.tests || a.site - b.site,
          );
        const buttons = byId("bars").querySelectorAll("button");
        check(buttons.length === 15, "site count");
        sorted.forEach((s, j) => {
          const b = buttons[j];
          check(Number(b.dataset.campus) === s.site, "site id");
          check(
            Math.abs(
              parseFloat(b.querySelector("strong").textContent) -
                (100 * s.hits) / s.tests,
            ) < 0.05001,
            "site coverage",
          );
          b.click();
          check(
            byId("detail").textContent.includes(
              s.hits.toLocaleString("en-US") +
                " of " +
                s.tests.toLocaleString("en-US"),
            ),
            "exact trials",
          );
          check(b.getAttribute("aria-pressed") === "true", "selection");
          sites++;
        });
        check(document.documentElement.scrollWidth <= innerWidth, "overflow");
        splits++;
      }
    }
    return { splits, sites };
  }, results);
  A.deepEqual(summary, { splits: 80, sites: 1200 });
  await page.locator('[data-campus="1"]').focus();
  await page.keyboard.press("ArrowDown");
  A.equal(
    await page.locator('[data-campus="2"]').getAttribute("aria-pressed"),
    "true",
  );
  await page.locator("summary").click();
  A.equal(await page.locator("details").evaluate((e) => e.open), true);
  return { ...summary, keyboard: true, math: true };
}

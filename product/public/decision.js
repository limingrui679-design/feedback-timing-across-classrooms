import { measurements } from "./decision-data.js";

const number = (n) => n.toLocaleString("en-US");
const percent = (n) => (100 * n).toFixed(1) + "%";
function make(tag, attrs = {}, content = "") {
  const item = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) item.setAttribute(k, v);
  item.textContent = content;
  return item;
}
function populate(box, spec, key) {
  const entry = new URLSearchParams(location.search);
  const linked = entry.get("view") === key;
  if (linked) box.parentElement.open = true;
  const controls = make("form", { "aria-label": spec.title });
  controls.addEventListener("submit", (e) => e.preventDefault());
  const plot = make("div", { class: "decision-plot" });
  const result = make("div", { class: "decision-result" });
  const text = make("div", { role: "status", "aria-atomic": "true" });
  const headline = make("strong");
  const interpretation = make("p");
  const toStudy = make("a", { target: "_blank", rel: "noopener" });
  const source = make("a", { href: spec.source, target: "_blank", rel: "noopener" }, "Study files");
  const links = make("div", { class: "decision-links" });
  links.append(toStudy, source);
  text.append(headline, interpretation);
  result.append(text, links);
  const fields = {};
  for (const [key, label, choices, initial] of spec.fields) {
    const wrap = make("label", {}, label);
    const select = make("select", { name: key });
    for (const [value, name] of choices) select.append(new Option(name, String(value)));
    select.value = String(initial);
    const saved = entry.get(key);
    if (linked && [...select.options].some((o) => o.value === saved)) select.value = saved;
    fields[key] = select;
    wrap.append(select);
    controls.append(wrap);
  }
  function draw() {
    const v = Object.fromEntries(
      Object.entries(fields).map(([key, select]) => [key, Number(select.value)]),
    );
    const view = spec.inspect(v, fields);
    const body = make("div", { class: "decision-bars" });
    for (const [name, value, extent, colour = ""] of view.bars) {
      const row = make("div", { class: "decision-row" });
      const track = make("span", { class: "decision-track", "aria-hidden": "true" });
      const bar = make("i", { class: colour });
      bar.style.width = extent * 100 + "%";
      track.append(bar);
      row.append(make("span", {}, name), track, make("b", {}, value));
      body.append(row);
    }
    plot.replaceChildren(make("strong", {}, view.legend), body, make("small", {}, view.caption));
    headline.textContent = view.headline;
    interpretation.textContent = view.note;
    toStudy.textContent = view.action + " ↗";
    toStudy.setAttribute("aria-label", view.action + " (new tab)");
    const link = new URL(view.href, location.href);
    link.searchParams.set(
      "from",
      new URLSearchParams({ view: key, ...Object.fromEntries(new FormData(controls)) }).toString(),
    );
    toStudy.href = link.href;
  }
  controls.addEventListener("change", draw);
  box.append(controls, plot, result);
  draw();
}
const stories = {
  campus: {
    title: "What if three campuses need coverage at once?",
    cta: "Compare groups",
    icon: '<path d="M2 18h11M17 18h11M32 18h11M4 14V8h7v6M19 14V4h7v10M34 14V7h7v7"/>',
    source:
      "https://github.com/limingrui679-design/feedback-timing-across-classrooms/tree/a403f449d736241b180687a69f51c4d9555a155c/results",
    fields: [
      [
        "design",
        "Calibration rank",
        [
          [0, "6th of 7"],
          [1, "7th of 7"],
          [2, "8th of 8"],
          [3, "9th of 9"],
        ],
        0,
      ],
      [
        "site",
        "Test groups",
        [
          [0, "All trios"],
          ...Array.from({ length: 15 }, (_, i) => [
            i + 1,
            "Include campus " + String(i + 1).padStart(2, "0"),
          ]),
        ],
        0,
      ],
      [
        "subset",
        "Course sample",
        [
          [0, "All enrolments"],
          [1, "Single-course students"],
        ],
        0,
      ],
    ],
    inspect(v) {
      const r = measurements.campus[v.subset * 4 + v.design];
      const hist = v.site ? r.by_member[v.site - 1] : r.histogram;
      const total = hist.reduce((x, y) => x + y, 0);
      const rates = [
        (hist[1] + 2 * hist[2] + 3 * hist[3]) / (3 * total),
        (hist[2] + 3 * hist[3]) / (3 * total),
        hist[3] / total,
      ];
      return {
        legend: "Chance every course is covered",
        bars: rates.map((x, i) => [
          ["One campus", "Two", "All three"][i],
          percent(x),
          x,
          i === 2 ? "alt" : "",
        ]),
        caption:
          "The bars average over each possible choice of one, two or three campuses in a test trio." +
          (v.site
            ? " The trio must include campus " + v.site + ". A smaller subset can omit it."
            : ""),
        headline: number(hist[3]) + " of " + number(total) + " splits covered all three.",
        note:
          "Exactly two campuses were covered in " +
          number(hist[2]) +
          " splits. These are repeated assignments of the same 15 campuses. Each split uses " +
          r.fit +
          " for fitting and " +
          r.m +
          " for calibration. Widths use reported class sizes and course counts.",
        action: "Inspect individual campuses",
        href: "triples.html?design=" + v.design + "&population=" + r.population + "&campus=" + v.site,
      };
    },
  },
};
const routes = { campus: "campus" };
export function showDecision(tab) {
  const host = document.getElementById("decision");
  const related = document.getElementById("follow-up");
  if (!host || !related) return;
  const key = routes[tab] || "";
  if (host.dataset.key === key) return;
  host.dataset.key = key;
  host.replaceChildren();
  const spec = stories[key];
  const position = spec || true ? document.getElementById("work") : host;
  if (related.previousElementSibling !== position) position.after(related);
  if (!spec) {
    if (true) {
      const cue = make("div", { class: "decision-cue" });
      const go = make("a", { href: "#campus" }, "Explore the feedback study");
      cue.append(make("span", {}, "How often do predictions hold across three campuses?"), go);
      host.append(cue);
    }
    return;
  }
  const card = make("details", { class: "decision-card" });
  const summary = make("summary");
  const mark = make("span", { class: "decision-glyph", "aria-hidden": "true" });
  // A small schematic identifies the experiment. Bars inside show the measurements.
  mark.innerHTML =
    '<svg viewBox="0 0 46 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round">' +
    spec.icon +
    "</svg>";
  summary.append(
    mark,
    make("span", { class: "decision-question" }, spec.title),
    make("span", { class: "decision-open" }, spec.cta),
    make("span", { class: "decision-close" }, "Close"),
  );
  const box = make("div", { class: "decision-body" });
  card.append(summary, box);
  host.append(card);
  populate(box, spec, key);
}

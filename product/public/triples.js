"use strict";
const get = (id) => document.getElementById(id);
const pct = (n) => (100 * n).toFixed(1) + "%";
const num = (n) => n.toLocaleString("en-US");
const ids = (n) => String(n).padStart(2, "0");
const ratio = (site) => site.hits / site.tests;
const records = () =>
  window.triples.filter(
    (r) => r.scale === get("scale").value && r.population === get("population").value,
  );
let step = 3;
const labels = ["Original", "Widest of seven", "Widest of eight", "Widest of nine"];
const rowRate = (r) => r.joint_hits / r.assignments;

function showSite(s) {
  const r = records()[step];
  const site = r.sites.find((c) => c.site === s);
  get("detail").textContent =
    "Campus " +
    ids(s) +
    " · " +
    site.courses +
    " course" +
    (site.courses > 1 ? "s" : "") +
    " · All covered in " +
    num(site.hits) +
    " of " +
    num(site.tests) +
    " tests. Mean band width " +
    site.width.toFixed(3) +
    ".";
  get("bars")
    .querySelectorAll("button")
    .forEach((b) => b.setAttribute("aria-pressed", Number(b.dataset.campus) === s));
}
function plot() {
  const rows = records(),
    r = rows[step];
  const data = r.sites.slice();
  if (get("order").value === "low") data.sort((a, b) => ratio(a) - ratio(b) || a.site - b.site);
  const least = data.reduce((a, b) => (ratio(a) < ratio(b) ? a : b));
  get("site-note").textContent =
    "Select a campus for its test count and width. The lowest coverage is " +
    pct(ratio(least)) +
    " at campus " +
    ids(least.site) +
    ". Each rate counts only the splits that held this campus out for testing.";
  get("bars").innerHTML = data
    .map((s) => {
      const original = ratio(rows[0].sites.find((t) => t.site === s.site));
      const live = ratio(s);
      return (
        '<button type="button" class="grid site" data-campus="' +
        s.site +
        '" aria-description="Campus ' +
        s.site +
        ", covered " +
        pct(live) +
        ", original " +
        pct(original) +
        '"><span>' +
        ids(s.site) +
        '</span><span class="track" aria-hidden="true"><span style="width:' +
        pct(live) +
        '"></span><i style="left:' +
        pct(original) +
        '"></i></span><strong>' +
        pct(live) +
        "</strong></button>"
      );
    })
    .join("");
  showSite(least.site);
}
function render(focus = false) {
  const rows = records(),
    r = rows[step];
  get("designs").innerHTML = rows
    .map(
      (item, i) =>
        '<button type="button" aria-pressed="' +
        (step === i) +
        '" data-idx="' +
        i +
        '"><b>' +
        labels[i] +
        "</b><span>" +
        item.fit +
        " fit · " +
        item.cal +
        " calibrate</span><strong>" +
        pct(rowRate(item)) +
        "</strong><span>All three covered</span></button>",
    )
    .join("");
  if (focus) get("designs").children[step].focus({ preventScroll: true });
  get("summary").innerHTML =
    "<div><span>Single campus</span><b>" +
    pct(r.site_hits / (3 * r.assignments)) +
    "</b></div><div><span>All three</span><b>" +
    pct(rowRate(r)) +
    "</b></div><div><span>Mean width</span><b>" +
    r.width.toFixed(3) +
    "</b></div>";
  const base = rows[0],
    same = window.triples.find(
      (t) =>
        t.population === r.population &&
        t.fit === r.fit &&
        t.rank === r.rank &&
        t.scale === "constant",
    );
  const compare =
    step === 0
      ? "This is the original split."
      : "Compared with the original split, joint coverage rises by " +
        ((rowRate(r) - rowRate(base)) * 100).toFixed(1) +
        " percentage points. Mean width changes from " +
        base.width.toFixed(3) +
        " to " +
        r.width.toFixed(3) +
        ".";
  get("explain").textContent =
    compare +
    " At this split, constant bands average " +
    same.width.toFixed(3) +
    " standardised units across courses, weighting campuses equally.";
  get("math").textContent =
    "The cutoff is rank " +
    r.rank +
    " of " +
    r.cal +
    ". All three test scores fit below it in " +
    num(r.joint_hits) +
    " of " +
    num(r.assignments) +
    " assignments. With distinct scores this fraction is the number of ways to place three tests in the first " +
    (r.rank + 2) +
    " positions divided by the number of ways to place them anywhere in " +
    (r.cal + 3) +
    " positions.";
  const [wins, ties, losses] = r.compared_to_original;
  get("matched").textContent =
    step === 0
      ? "The original split serves as the reference. Select another design to compare coverage within each of the 455 possible test groups."
      : "Compared with the original split under this width rule, " +
        wins +
        " of 455 groups had better joint coverage, " +
        ties +
        " stayed the same and " +
        losses +
        " did worse. Each group averages over all assignments of its twelve remaining campuses.";
  plot();
}
get("designs").onclick = (e) => {
  const btn = e.target.closest("button");
  if (btn) {
    step = Number(btn.dataset.idx);
    render(true);
  }
};
get("bars").onclick = (e) => {
  const btn = e.target.closest("button");
  if (btn) showSite(Number(btn.dataset.campus));
};
get("scale").onchange = get("population").onchange = () => render();
get("order").onchange = plot;
const initial = new URLSearchParams(location.search);
if (/^[0-3]$/.test(initial.get("design"))) step = Number(initial.get("design"));
if (initial.get("population") === "single") get("population").value = "single";
render();
const selectedSite = Number(initial.get("campus"));
if (Number.isInteger(selectedSite) && selectedSite >= 1 && selectedSite <= 15) showSite(selectedSite);
get("bars").addEventListener("keydown", (e) => {
  const b = e.target.closest("button");
  if (!b || e.altKey || e.metaKey || e.ctrlKey) return;
  const target =
    e.key === "ArrowUp"
      ? b.previousElementSibling
      : e.key === "ArrowDown"
        ? b.nextElementSibling
        : null;
  if (target) {
    e.preventDefault();
    target.focus();
    showSite(Number(target.dataset.campus));
  }
});

// Only carry numeric selections back to the study that opened this trace.
const home = document.querySelector('a[href="./#campus"]');
const selection = new URLSearchParams(new URLSearchParams(location.search).get("from") || "");
if (home && selection.get("view") === "campus") {
  const back = new URL("./#campus", location.href);
  back.searchParams.set("view", "campus");
  for (const field of "design site subset".split(" ")) {
    const value = selection.get(field);
    if (/^\d{1,3}$/.test(value)) back.searchParams.set(field, value);
  }
  home.href = back.href;
}

"use strict";

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

const position = value => (value + 0.8) * 100 / 1.6;
const labelValue = value => (value > 0 ? "+" : "") + value.toFixed(3);

function draw(data) {
  const method = document.getElementById("method").value;
  const target = parseInt(document.getElementById("target").value, 10);
  const points = data.points.filter(p => p.target === target && p.method === method);
  const totals = data.scores.find(s => s.target === target && s.method === method);
  const sites = [...new Set(points.map(p => p.site))].sort((a, b) => a - b);
  const chart = document.getElementById("plot");
  const mini = document.getElementById("mini");
  chart.replaceChildren();
  mini.replaceChildren();
  for (const site of sites) {
    const courses = points.filter(p => p.site === site);
    const inside = courses.filter(p => p.covered).length;
    const row = el("div", "plot-grid row");
    row.setAttribute("role", "listitem");
    row.setAttribute("aria-label", "Campus " + site + ", " + inside + " of " + courses.length + " courses inside");
    const track = el("div", "track");
    const band = el("span", "band");
    band.style.left = position(courses[0].lower) + "%";
    band.style.width = position(courses[0].upper) - position(courses[0].lower) + "%";
    track.append(band);
    for (const p of courses) {
      const dot = el("span", "dot" + (p.covered ? "" : " out"));
      dot.style.left = position(p.observed) + "%";
      dot.title = "Course " + p.course + " · " + labelValue(p.observed);
      track.append(dot);
    }
    row.append(el("span", "site", String(site).padStart(2, "0")), track,
               el("span", "count", inside + "/" + courses.length));
    chart.append(row);
    mini.append(el("span", inside === courses.length ? "filled" : ""));
  }

  document.getElementById("hero-count").textContent = String(totals.covered_campuses);
  document.getElementById("hero-detail").textContent =
    (method === "campus" ? "Campus" : "Course") + "-calibrated bands at a " + target + "% nominal target.";
  const metrics = document.getElementById("metrics");
  metrics.replaceChildren();
  for (const [value, label] of [
    [totals.covered_campuses + " / " + totals.campuses, "Whole campuses covered"],
    [totals.covered_courses + " / " + totals.courses, "Courses covered"],
    [totals.mean_width.toFixed(3), "Mean band width"],
  ]) {
    const cell = el("div");
    cell.append(el("b", "", value), el("small", "", label));
    metrics.append(cell);
  }
  const table = el("table");
  const head = table.createTHead().insertRow();
  for (const label of ["Campus", "Course", "Observed", "Lower", "Upper", "Covered"]) {
    head.append(el("th", "", label));
  }
  const body = table.createTBody();
  for (const p of points.slice().sort((a,b) => a.site-b.site || a.course-b.course)) {
    const tr = body.insertRow();
    for (const cell of [p.site, p.course, labelValue(p.observed), labelValue(p.lower),
                        labelValue(p.upper), p.covered ? "Yes" : "No"]) {
      tr.insertCell().textContent = cell;
    }
  }
  document.getElementById("records").replaceChildren(table);
}

async function start() {
  const response = await fetch("./bands.json");
  if (!response.ok) throw new Error("Forecast data unavailable");
  const data = await response.json();
  draw(data);
  for (const id of ["method", "target"]) {
    document.getElementById(id).addEventListener("change", () => draw(data));
  }
}
start().catch(() => {
  document.getElementById("plot").textContent = "Could not load forecasts. Open the downloadable forecasts below.";
});

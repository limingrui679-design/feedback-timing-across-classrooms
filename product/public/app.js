import {
  start,
  $,
  all,
  e,
  f,
  pct,
  delta,
  sum,
  clamp,
  valid,
  num,
  b,
  sel,
  inp,
  seg,
  stats,
  table,
  bar,
  svg,
  chart,
  intro,
  get,
  toast,
  download,
} from "./studio.js";

import { rates, standard, key, evaluate } from "./engine.js";
const [cases, study] = await Promise.all([get("cases.json"), get("classrooms.json")]);
const { training: train, transfer: air } = cases,
  items = [train, ...air],
  names = ["Berkeley admissions", "Charlotte & Orlando", "San Francisco & Chicago"],
  details = rates(train),
  adj = details.byGroup.map((x) => standard(x.within, details.common));
const plain = (x) => '<p class="written">' + e(x) + "</p>",
  pp = (v) => delta(100 * v, 2) + " pp",
  times = ["First thought", "Case comparison", "Look again", "Revise", "Reflection"];
const groups = (d, which, id, v) =>
  `<label>${e(which)}<select required name="${id}"><option value="">Choose a group</option>${[...d.groups, "tie"].map((x) => `<option ${v === x ? "selected" : ""} value="${e(x)}">${x === "tie" ? "Equal" : e(x)}</option>`).join("")}</select></label>`;
const confidence = () =>
  `<label>How confident are you?<select name="confidence" required><option value="">Choose confidence</option>${[20, 40, 60, 80, 100].map((x) => '<option value="' + x + '">' + x + "%</option>").join("")}</select></label>`;
const explain = (id = "why") =>
  `<label>What led you to that answer?<textarea name="${id}" rows="3" maxlength="600" placeholder="A sentence in your own words" required></textarea></label>`;
const counts = (d, lab) =>
  table(
    [lab, ...d.groups],
    d.strata.map((t, j) => [
      t,
      ...d.cells.map((r) => {
        let [y, n] = r[j];
        return `<b>${pct(y / n, 2)}</b><br><small>${f(y)} / ${f(n)}</small>`;
      }),
    ]),
  );
const form = (id, html, label) =>
  `<form class="stack sheet" id="${id}">${html}<button class="primary" type="submit">${label}</button></form>`;
function first() {
  const ys = train.cells.map((a) => sum(a.map((x) => x[0])));
  return `<div class="lesson"><div class="paper stack"><span class="eyebrow">University of California, Berkeley · 1973</span><h2>4,526 applications. Six departments.</h2>
 ${details.byGroup.map((x, i) => bar(train.groups[i], x.crude, 0.6, pct(x.crude, 2), i ? "#ad4929" : "#176b68")).join("")}
 ${table(
   ["Recorded group", "Admitted", "Applications"],
   details.byGroup.map((x, i) => [train.groups[i], f(ys[i]), f(x.n)]),
 )}<p>The table shows the two categories recorded in the historical dataset. Each department admitted a different fraction of its applicants.</p><small>Your notes stay on this device. Save a run to keep a checkpoint, or export your report to keep a copy.</small></div>
 ${form(
   "diagnose",
   `<h2>What can these totals tell you?</h2><p>Someone argues that departments treated applicants differently because the overall rates differ.</p>
 <label>Your judgment<select name="verdict" required><option value="">Choose a position</option><option value="yes">The totals support that conclusion</option><option value="no">The totals rule it out</option><option value="more">I need more information</option></select></label>${confidence() + explain()}`,
   "Check the breakdown",
 )}</div>`;
}
function feedback(s) {
  let a = s.first;
  return `<section class="lesson"><div class="paper stack"><h2>Inside the six departments</h2>${counts(train, "Department")}<small>Admitted / applications. Compare the sizes of the groups in A and F.</small></div>
 <div class="sheet stack"><span class="eyebrow">You chose · ${e(verdict(a.verdict))} · ${a.confidence}%</span>${plain(a.why)}
 <h2>What changes with a common mix?</h2><p>Use each department’s share of all applications as its weight for both groups. Applying those weights changes the gap between men and women from <b>${pp(details.byGroup[0].crude - details.byGroup[1].crude)}</b> to <b>${pp(adj[0] - adj[1])}</b>.</p>
 ${train.groups.map((g, i) => bar(g, adj[i], 0.6, pct(adj[i], 2), i ? "#ad4929" : "#176b68")).join("")}
 <p>${a.verdict === "more" ? "Looking inside the totals was a good instinct." : "The totals alone cannot settle that claim."} The two groups applied to different departments in different proportions. The adjusted comparison still leaves other applicant characteristics unmeasured.</p>
 ${b("Try the airline cases", "next", "", "primary")}</div></section>`;
}
const verdict = (x) =>
  ({ yes: "Supports the claim", no: "Rules it out", more: "Need more information" })[x];
function attempt(s, i, revision = false) {
  const d = air[i],
    r = rates(d),
    previous = s.answers[i],
    missed = sum(d.excluded.flat().map((x) => sum(Object.values(x))));
  return `<div class="lesson"><section class="paper stack"><span class="eyebrow">October 2024 · US arrivals</span><h2>${names[i + 1]}</h2>
 ${counts(d, "Departure airport")}${table(
   ["Carrier", "On time", "Eligible"],
   r.byGroup.map((g, i) => [d.groups[i], f(sum(d.cells[i].map((z) => z[0]))), f(g.n)]),
 )}
 <small>On time means an arrival less than 15 minutes late. ${f(missed)} cancelled, diverted or unclassified flights are excluded.</small>${revision ? "<h3>Your original explanation</h3>" + plain(previous.why) : ""}</section>
 ${form(
   revision ? "revise" : "answer",
   `<h2>${revision ? "Would you change your recommendation?" : "Which carrier would you choose?"}</h2>
 ${groups(d, "Higher rate in the observed flight mix", "raw", revision ? previous.raw : "")}
 ${groups(d, "Higher rate with half the flights at each airport", "adjusted", revision ? previous.adjusted : "")}
 <div class="two">${d.groups.map((g, j) => `<label>${g} · 50/50 rate (%)<input type="number" name="v${j}" min="0" max="100" step="any" placeholder="0–100" value="${revision ? previous.percentages[j] : ""}" required></label>`).join("")}</div><small>Report each percentage to one or more decimal places. Both first attempts are recorded before the worked comparisons appear.</small>${confidence() + explain()}`,
   revision ? "Save revision" : i === 0 ? "Record and continue" : "Check both cases",
 )}</div>`;
}
function mixLab(s) {
  const i = s.case,
    d = air[i],
    r = rates(d),
    sol = key(d),
    v = s.mix / 100,
    adjusted = r.byGroup.map((g) => standard(g.within, [v, 1 - v])),
    x = adjusted[0] - adjusted[1],
    a = s.answers[i];
  return `<div class="lesson"><section class="paper stack">${seg("Compare cases", "case", i, [
    [0, "East"],
    [1, "West"],
  ])}<h2>${names[i + 1]}</h2>${counts(d, "Airport")}
 ${inp(d.strata[0] + " share · " + s.mix + "%", "mix", s.mix, 'type="range" min="0" max="100"')}${adjusted.map((x, i) => bar(d.groups[i], x, 1, pct(x, 2), i ? "#ad4929" : "#176b68")).join("")}<p>At this mix the first carrier’s lead is <b>${pp(x)}</b>.</p></section>
 <div class="sheet stack"><h2>Work through the gap</h2>
 <p>You picked <b>${e(a.raw)}</b> in the original mix and <b>${e(a.adjusted)}</b> in the equal mix.</p>
 ${table(
   ["Carrier", "Observed", "50/50"],
   r.byGroup.map((row, j) => [d.groups[j], pct(row.crude, 2), f(sol.percentages[j], 2) + "%"]),
 )}
 <p>Start with the total on-time count divided by all eligible flights. Then give each airport equal weight by averaging the two airport rates. ${sol.raw === sol.adjusted ? "The same carrier leads under both comparisons." : "Changing the mix reverses the ranking."}</p><p>${i === 0 ? "Try the western pair to see why the same correction can leave a ranking intact." : "A similar gap in the totals can hide a different pattern within airports."}</p>${b("Revise both decisions", "begin", "", "primary")}</div></div>`;
}
function report(s) {
  let ready = s.revisions.length === 2;
  return `<div class="stack"><section class="paper stack"><h2>${ready ? "Your reasoning journal" : "Your first attempts"}</h2>
 ${table(
   ["Case", "First check", "Revised check", "Confidence", "50/50 leader"],
   air.map((d, i) => [
     names[i + 1],
     evaluate(d, s.answers[i]).earned + " / 4",
     ready ? evaluate(d, s.revisions[i]).earned + " / 4" : "Pending",
     s.answers[i].confidence + "%" + (ready ? " to " + s.revisions[i].confidence + "%" : ""),
     key(d).adjusted,
   ]),
 )}
 <small>Four checks cover the observed leader, the equal-mix leader and both adjusted rates within 0.05 percentage points. Written reasoning is for self-review.</small>
 ${ready ? air.map((d, i) => "<h3>" + names[i + 1] + '</h3><div class="two"><div><b>Before</b>' + plain(s.answers[i].why) + "</div><div><b>After</b>" + plain(s.revisions[i].why) + "</div></div>").join("") : ""}
 ${ready ? '<p>Where else would you need to ask who entered each group before using a headline rate?</p><div class="row">' + "<span>Use Export report to keep this reflection.</span>" + b("Explore feedback timing", "_tab", "campus") + "</div>" : ""}</section></div>`;
}
function learner(s) {
  let p = s.stage,
    part =
      p === 0
        ? first()
        : p === 1
          ? feedback(s)
          : p === 2 || p === 3
            ? attempt(s, p - 2)
            : p === 4
              ? mixLab(s) + report(s)
              : p === 5 || p === 6
                ? attempt(s, p - 5, true)
                : report(s);
  let scores = [s.answers, s.revisions].map((set) => set.map((x, i) => evaluate(air[i], x)));
  return {
    html:
      intro(
        [
          "Opening judgment",
          "Worked example",
          "Transfer · 1 of 2",
          "Transfer · 2 of 2",
          "Feedback",
          "Revision · 1 of 2",
          "Revision · 2 of 2",
          "Your report",
        ][p],
        [
          "Can you trust the headline rate?",
          "Look inside the totals",
          "A choice between two carriers",
          "Try a second route",
          "Does a change of mix change the answer?",
          "Revisit the first case",
          "Revisit the second case",
          "What changed your mind?",
        ][p],
      ) + part,
    label: "Lesson · " + p,
    metrics: {
      Stage: p + 1,
      "Initial cases": s.answers.length,
      "Checks met": p >= 4 ? sum(scores[0].map((a) => a.earned)) + " / 8" : "Hidden",
      "Revised cases": s.revisions.length,
      "Revision checks": p === 7 ? sum(scores[1].map((a) => a.earned)) + " / 8" : "Pending",
    },
    report: {
      diagnosis: s.first,
      answers: s.answers,
      revisions: s.revisions,
      checks: p >= 4 ? scores : [],
      questions: cases,
    },
  };
}

const sites = Array.from({ length: 15 }, (_, i) => i + 1),
  mods = {
    zero: "No difference",
    pooled_class: "Course mean",
    pooled_enrollment: "Enrollment mean",
    format_only: "Format mean",
    format_shrinkage: "Pooled format",
  };
function rowsFor(s) {
  return study.points.filter(
    (x) => x.rule === s.scale && x.unit === s.unit && x.target === s.target,
  );
}
function bands(s) {
  const points = rowsFor(s),
    selrows = points.filter((x) => x.site === s.site),
    all = study.splits.filter((x) => x.target === s.target && x.seed === 0),
    v = all.find((x) => x.rule === s.scale && x.unit === s.unit),
    comp = study.splits.filter(
      (x) => x.target === 75 && x.unit === s.unit && x.rule === s.scale && x.seed !== 0,
    );
  const a = selrows.filter((x) => x.covered).length,
    interval =
      Math.max(
        0.45,
        ...points.flatMap((x) => [Math.abs(x.lower), Math.abs(x.observed), Math.abs(x.upper)]),
      ) * 1.07,
    X = (n) => 306 + (n * 241) / interval,
    Y = (i) => 54 + i * 40;
  const visual = svg(
    587,
    82 + selrows.length * 40,
    `<path d="M306 30V${Y(selrows.length)}" stroke="#9d9a90" stroke-dasharray="4 4"/><text x="57" y="18">Delayed higher</text><text x="306" y="18" text-anchor="middle">0</text><text x="550" y="18" text-anchor="end">Immediate higher</text>` +
      selrows
        .map(
          (x, i) =>
            `<text x="3" y="${Y(i) + 4}">#${x.course}</text><line x1="${X(x.lower)}" x2="${X(x.upper)}" y1="${Y(i)}" y2="${Y(i)}" stroke="#aecbc5" stroke-width="14" stroke-linecap="round"/><circle cx="${X((x.lower + x.upper) / 2)}" cy="${Y(i)}" r="3" fill="white"/><circle cx="${X(x.observed)}" cy="${Y(i)}" r="7" stroke="${x.covered ? "none" : "#54231e"}" stroke-width="3" fill="${x.covered ? "#0d615c" : "#b9482d"}"><title>Course ${x.course} · ${f(x.observed, 3)}</title></circle>`,
        )
        .join(""),
    "Course prediction bands with observed means. An outlined orange dot is outside the interval.",
  );
  return {
    html:
      intro(
        "Instructor lab · ManyClasses 1",
        "Should quiz feedback come sooner?",
        "Explore how well results from other campuses predict the difference between immediate and delayed feedback in a new course. Positive values favor immediate feedback.",
      ) +
      `<div class="stack"><div class="options">${
        seg("Coverage target (%)", "target", s.target, [50, 75, 80]) +
        seg("Calibrate by", "unit", s.unit, ["Course", "Campus"]) +
        seg("Band width", "scale", s.scale, [
          ["Constant width", "Constant"],
          ["Enrollment-scaled", "Class size"],
        ])
      }</div>
 <div class="panel stack">${stats([
   ["Courses covered", v.covered + " / 38"],
   ["Entire campuses", v.fully_covered + " / 15"],
   ["Mean width", f(v.width, 3)],
   ["Interval score", f(v.score, 3), "Lower is better"],
 ])}
 <p>Choose a campus. Each tile reports how many courses fell inside their forecast bands. An entire campus counts only when every course is covered.</p>
 <div class="sites">${sites
   .map((id) => {
     let t = points.filter((x) => x.site === id),
       m = sum(t.map((x) => x.covered));
     return b(
       "C" + id + "<span>" + m + "/" + t.length + "</span>",
       "site",
       id,
       id === s.site ? "chosen " : m < t.length ? "miss" : "",
     );
   })
   .join("")}</div></div>
 <div class="lesson"><div class="paper stack"><h2>Campus ${s.site} · ${a} of ${selrows.length} inside</h2>${visual}<small>Dots show observed mean differences in standardized posttest units. Rust dots lie outside the shaded bands.</small>
 ${table(
   ["Course", "N", "Format", "Band", "Observed"],
   selrows.map((x) => [
     "#" + x.course,
     x.n,
     e(x.format),
     f(x.lower, 3) + " to " + f(x.upper, 3),
     f(x.observed, 3),
   ]),
 )}</div>
 <div class="sheet stack"><h2>What did wider bands buy?</h2>${table(
   ["Unit", "Width rule", "All inside", "Width"],
   all.map((x) => [x.unit, x.rule, x.fully_covered + " / 15", f(x.width, 3)]),
 )}
 <p>${s.target === 75 ? "Across 30 other partitions of the same data, this setting covered every course at " + Math.min(...comp.map((x) => x.fully_covered)) + " to " + Math.max(...comp.map((x) => x.fully_covered)) + " campuses." : "Switch to 75% to check the result on 30 alternative partitions."}</p>
 <p>Five campuses estimate the center, seven calibrate uncertainty and three test it in each rotation. Campus calibration uses the largest course error per campus. Size scaling fits an error scale from training enrollments.</p></div></div>
 <section class="panel stack"><h2>Does modeling improve the point forecast?</h2><p>On a separate leave-one-campus-out test, predicting no difference has the smallest average absolute error. The enrollment-weighted mean has the lowest root mean squared error.</p>${table(
   ["Forecast", "Mean absolute error", "Root mean squared error"],
   study.bench.map((x) => [mods[x.method], f(x.mae, 4), f(x.rmse, 4)]),
 )}<small>2,081 enrollments · 38 courses · 15 campuses. These data describe the original quiz experiment. Practice responses on this site are separate.</small></section></div>`,
    label: s.unit + " · " + s.scale,
    metrics: {
      Unit: s.unit,
      Target: s.target + "%",
      Scaling: s.scale,
      Courses: v.covered,
      Campuses: v.fully_covered,
      Width: f(v.width, 4),
      Score: f(v.score, 4),
    },
    report: { summary: v, points, comparisons: all, pointScores: study.bench, other75Splits: comp },
  };
}
function guide(s) {
  const d = air[s.case],
    xs = rates(d).byGroup,
    h = s.tolerance / 100,
    range = xs.map((x) => {
      let m = standard(x.within, [0.5, 0.5]),
        b = Math.abs(x.within[0] - x.within[1]) * h;
      return [m - b, m + b];
    }),
    lo = range[0][0] - range[1][1],
    hi = range[0][1] - range[1][0];
  return {
    html:
      intro(
        "Facilitator guide",
        "Lead a discussion about comparisons",
        "Invite learners to compare independently, record their reasoning, then revisit it with a common mix. The two carrier examples were selected to illustrate different outcomes.",
      ) +
      `<div class="lesson"><div class="sheet stack"><h2>A short seminar</h2><h3>Ask for a claim</h3><p>Give learners the Berkeley totals. Ask for one alternative explanation before revealing departmental rates.</p><h3>Change the setting</h3><p>Have each learner complete both airline cases before comparing decisions with a partner. Which population should the recommendation serve?</p><h3>Return to the first answer</h3><p>Ask learners to name the exact assumption they would change. A higher score after seeing the solution is a reflection prompt. Measuring lasting transfer would require a fresh task.</p>
 ${b("Copy clean lesson link", "copy", "", "primary")}<small>The link starts a new lesson and carries no responses.</small></div>
 <section class="panel stack">${seg("Case", "case", s.case, [
   [0, "East"],
   [1, "West"],
 ])}<h2>How much can the mix change?</h2>
 <p>Allow each carrier to move independently away from a 50/50 departure mix. Compute its best and worst rate by moving traffic toward its stronger or weaker airport.</p>
 ${inp("Allowed departure share change · ±" + s.tolerance + " points", "tolerance", s.tolerance, 'type="range" min="0" max="50"')}
 ${table(
   ["Carrier", "Lowest", "Highest"],
   range.map(([l, u], i) => [d.groups[i], pct(l, 2), pct(u, 2)]),
 )}
 <p>${d.groups[0]} minus ${d.groups[1]} ranges from <b>${pp(lo)}</b> to <b>${pp(hi)}</b>. ${lo <= 0 && hi >= 0 ? "The permitted mixes include a tie." : "The ordering holds across the permitted mixes."}</p>${b("Explore the independent classroom study", "_tab", "campus")}</section></div>`,
    label: names[s.case + 1],
    metrics: {
      First: d.groups[0],
      Second: d.groups[1],
      Tolerance: s.tolerance + " pp",
      Min: pp(lo),
      Max: pp(hi),
    },
    report: { range, lo, hi },
  };
}
// Validate the complete public scenario before restoring a link.
function canRestore(s, int, object) {
  return (
    s.stage === 0 &&
    s.first === null &&
    Array.isArray(s.answers) &&
    !s.answers.length &&
    Array.isArray(s.revisions) &&
    !s.revisions.length &&
    int(s.mix, 0, 100) &&
    [0, 1].includes(s.case) &&
    int(s.site, 1, 15) &&
    [50, 75, 80].includes(s.target) &&
    ["Course", "Campus"].includes(s.unit) &&
    ["Constant width", "Enrollment-scaled"].includes(s.scale) &&
    int(s.tolerance, 0, 50)
  );
}
start({
  canRestore,
  brand: "Business Reasoning",
  icon: svg(
    34,
    34,
    '<rect x="1" y="4" width="14" height="25" rx="3" fill="#176b68"/><rect x="18" y="8" width="15" height="21" rx="3" fill="#c45232"/><path d="M5 11H11M5 17H11M22 15H29M22 21H29" stroke="white" stroke-width="2"/>',
    "Notebook",
  ),
  tabs: [
    ["lesson", "Learn"],
    ["guide", "Teach"],
    ["campus", "Feedback study"],
  ],
  defaults: {
    tab: "lesson",
    stage: 0,
    first: null,
    answers: [],
    revisions: [],
    mix: 50,
    case: 0,
    site: 6,
    target: 75,
    unit: "Course",
    scale: "Constant width",
    tolerance: 25,
  },
  sources:
    '<p>Practice data · <a href="https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/UCBAdmissions.html">UCBAdmissions</a> and October 2024 <a href="https://www.transtats.bts.gov/DL_SelectFields.aspx?QO_fu146_anzr=&amp;gnoyr_VQ=FGJ">BTS airline records</a>. Research data · Emily R. Fyfe and colleagues, <a href="https://osf.io/q84t7/">ManyClasses 1</a>. Classroom comparisons analyze anonymized course aggregates. This site collects no study submissions.</p><div class="row"><a href="cases.json">Teaching tables</a><a href="classrooms.json">Classroom results</a><a href="feedback-source.json">Study provenance</a><a href="cases-hashes.json">Input hashes</a><a href="reasoning-license.txt">Lesson license</a><a href="feedback-license.txt">Study license</a></div><p>When you save or export a scenario it includes your written responses. Use an empty lesson for sharing with others.</p>',
  method:
    "Self-practice scores use the original four checks per case. Classroom interval coverage and point prediction come from a separate existing experiment.",
  render(s) {
    return s.tab === "lesson" ? learner(s) : s.tab === "guide" ? guide(s) : bands(s);
  },
  ready(s, go) {
    let form = $(".lesson form");
    if (form)
      form.onsubmit = (ev) => {
        ev.preventDefault();
        go(form.id, Object.fromEntries(new FormData(form)));
      };
  },
  async act(s, k, v) {
    if (k === "copy") {
      let url = location.origin + location.pathname + "#lesson";
      try {
        await navigator.clipboard.writeText(url);
        toast("Clean lesson link copied.");
      } catch {
        window.prompt("Copy the lesson link", url);
      }
      return false;
    }
    if (["diagnose", "answer", "revise"].includes(k)) {
      if (!v.why.trim()) throw Error("Write one reason before continuing.");
      if (k === "diagnose") s.first = v;
      else
        s[k === "answer" ? "answers" : "revisions"].push({
          raw: v.raw,
          adjusted: v.adjusted,
          percentages: [num(v.v0, 0, 100, false), num(v.v1, 0, 100, false)],
          why: v.why,
          confidence: +v.confidence,
        });
      s.stage++;
      return "top";
    }
    if (k === "next" || k === "begin") {
      s.stage++;
      return "top";
    }
    s[k] = ["scale", "unit"].includes(k) ? v : +v;
  },
});

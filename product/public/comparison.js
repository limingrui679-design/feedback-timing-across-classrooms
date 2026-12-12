// Each route declares its cohort, its controls and the comparable outputs.
// Only explicit, unit-compatible measurements can produce a numerical difference.
export const plans = {
  lesson: {
    title: "Did changing the mix change the answer?",
    tip: "Compare the crude and standardized rates using the same within-group data. Change the mix once. Explain which weights moved before revising your answer.",
    scope: ["stage", "case"],
    controls: ["mix", "answers", "revisions", "first"],
    outcomes: [],
  },
  guide: {
    title: "Which conclusion survives a change of weights?",
    tip: "Choose one case and vary the mix. Find the lowest and highest possible contrasts before testing a tolerance. Treat the tolerance as a discussion choice.",
    scope: ["case"],
    controls: ["mix", "tolerance"],
    outcomes: ["Min", "Max"],
  },
  campus: {
    title: "What does it mean to cover a campus?",
    tip: "Hold the target and split fixed. Change the calibration unit and compare interval width with the number of campuses where every course is covered. Coverage alone cannot identify a teaching effect.",
    scope: ["target"],
    controls: ["unit", "scale"],
    outcomes: ["Courses", "Campuses", "Width", "Score"],
  },
};
const names = {
  past: "review history",
  "past.length": "weeks reviewed",
  "choices.length": "settled hours",
  ep: "order day",
  qid: "query",
  k: "result count",
  unseal: "receipt visibility",
  show: "outcome visibility",
  reveal: "label visibility",
  extras: "added orders",
  count: "arrivals",
  finish: "end of day",
  idx: "event",
  q: "quantile",
  rule: "policy",
  start: "start date",
  rate: "call rate",
  ms: "latency limit",
  owners: "assignments",
  place: "city",
  alert: "alert rule",
  shifts: "payment dates",
  choices: "dispatch history",
  scale: "interval scale",
  unit: "calibration unit",
  target: "target coverage",
  first: "initial response",
};
export const describeKey = (k) => names[k] || k;
const read = (s, k) => (k.endsWith(".length") ? s[k.split(".")[0]]?.length : s[k]);
function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (value && typeof value === "object")
    return Object.fromEntries(
      Object.keys(value)
        .sort()
        .map((k) => [k, canonical(value[k])]),
    );
  return value;
}
const sign = (n) => (n > 0 ? "+" : n < 0 ? "−" : "");
function parseMetric(raw) {
  if (typeof raw === "number")
    return Number.isFinite(raw) ? { value: raw, unit: "", places: 6 } : null;
  if (typeof raw !== "string") return null;
  const match = /^([+\-−]?)(\$?)((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?)(%| bp| pp)?$/.exec(
    raw.trim(),
  );
  if (!match || (match[2] && match[4])) return null;
  const value = Number(match[3].replaceAll(",", "")) * (["−", "-"].includes(match[1]) ? -1 : 1);
  return Number.isFinite(value)
    ? { value, unit: match[2] || match[4] || "", places: (match[3].split(".")[1] || "").length }
    : null;
}
export function difference(current, previous) {
  const a = parseMetric(current),
    b = parseMetric(previous);
  if (!a || !b || a.unit !== b.unit) return null;
  const digits = Math.min(8, Math.max(a.places, b.places));
  const d = Number((a.value - b.value).toFixed(digits));
  if (!Number.isFinite(d)) return null;
  const amount = Math.abs(d).toLocaleString("en-US", { maximumFractionDigits: digits });
  return (
    sign(d) +
    (a.unit === "$" ? "$" : "") +
    amount +
    (a.unit === "%" ? " pp" : a.unit === "$" ? "" : a.unit)
  );
}
export function compare(now, previous) {
  const plan = plans[now.state.tab];
  if (!plan || now.state.tab !== previous?.state?.tab) return null;
  const changed = (k) =>
    JSON.stringify(canonical(read(now.state, k))) !==
    JSON.stringify(canonical(read(previous.state, k)));
  const context = plan.scope.filter(
    (k) => changed(k) || [now, previous].some((x) => read(x.state, k) === undefined),
  );
  const controls = plan.controls.filter(changed);
  const deltas = {};
  if (!context.length)
    for (const name of plan.outcomes) {
      const value = difference(now.metrics[name], previous.metrics[name]);
      if (value !== null) deltas[name] = value;
    }
  return { context, controls, deltas };
}

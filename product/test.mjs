import "./check-comparison.mjs";
// Independently reconstruct the numerical answers and every reference split.
import { readFileSync } from "node:fs";
import { strict as assert } from "node:assert";
import { key, standard, rates, oriented, evaluate } from "./public/engine.js";
const read = (f) => JSON.parse(readFileSync(new URL("./public/" + f, import.meta.url)));
const { training, transfer } = read("cases.json");
const sum = (a) => a.reduce((s, x) => s + x, 0);
const mean = (a) => sum(a) / a.length;
const near = (a, b, tol = 1e-8) => assert.ok(Math.abs(a - b) < tol, `${a} does not match ${b}`);
assert.equal(sum(training.cells.flat().map((c) => c[1])), 4526);
assert.throws(() => standard([0.2, 0.8], [0.9, 0.3]));
assert.throws(() => rates({ ...training, cells: [[[1, 0]], []] }));
for (const item of [training, ...transfer]) {
  const a = key(item);
  const crude = item.cells.map((r) => sum(r.map((c) => c[0])) / sum(r.map((c) => c[1])));
  const adjusted = item.cells.map((r) => mean(r.map(([v, n]) => v / n)));
  assert.equal(a.raw, item.groups[Number(crude[1] > crude[0])]);
  assert.equal(a.adjusted, item.groups[Number(adjusted[1] > adjusted[0])]);
  a.percentages.forEach((v, i) => near(v, adjusted[i] * 100));
  assert.equal(evaluate(item, a).earned, 4);
  assert.equal(
    evaluate(item, { ...a, percentages: a.percentages.map((x) => x + 0.051) }).earned,
    2,
  );
}
for (const item of transfer) {
  const a = key(item),
    flipped = key(oriented(item, true));
  assert.equal(a.raw, flipped.raw);
  assert.equal(a.adjusted, flipped.adjusted);
  assert.deepEqual(a.percentages, flipped.percentages.reverse());
}
const { points, splits } = read("classrooms.json");
assert.equal(points.length, 456);
assert.equal(splits.length, 132);
const baseline = splits.filter((s) => s.seed === 0);
assert.equal(baseline.length, 12);
assert.equal(
  new Set(splits.map((s) => JSON.stringify([s.target, s.unit, s.rule, s.seed]))).size,
  132,
);
for (const setting of baseline) {
  const rows = points.filter((x) => ["rule", "target", "unit"].every((k) => x[k] === setting[k]));
  assert.equal(new Set(rows.map((x) => x.course)).size, 38);
  assert.equal(sum(rows.map((x) => x.n)), 2081);
  const groups = Object.values(Object.groupBy(rows, (x) => x.site));
  assert.equal(groups.length, 15);
  for (const x of rows) {
    assert.ok(x.lower <= x.upper);
    assert.equal(Number(x.lower <= x.observed && x.observed <= x.upper), x.covered);
  }
  assert.equal(sum(rows.map((x) => x.covered)), setting.covered);
  assert.equal(
    groups.filter((group) => group.every((x) => x.covered)).length,
    setting.fully_covered,
  );
  for (const metric of ["width", "score"])
    near(mean(groups.map((g) => mean(g.map((x) => x[metric])))), setting[metric], 1e-5);
}
console.log("3 cases, 456 course intervals, 12 settings, 132 distinct split summaries");

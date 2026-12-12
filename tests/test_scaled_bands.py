import unittest
from study.bands import predict, summarise
from study.evaluate import ROOT, load_population
from study.scaled_bands import compare, summarize


class ScaledBandsTests(unittest.TestCase):
    def test_identical_benchmark_and_disjoint_scores(self):
        classes = load_population(ROOT / "data/classes.csv", False)
        raw = compare(classes, 0)
        reference = summarise(predict(classes, 0, [75]))
        for expected in reference:
            candidates = [
                r
                for r in summarize(raw)
                if r["rule"] == "Constant width"
                and r["unit"].lower() == expected["method"]
            ]
            [actual] = candidates
            self.assertEqual(actual["fully_covered"], expected["covered_campuses"])
            self.assertEqual(actual["covered"], expected["covered_courses"])
            self.assertAlmostEqual(actual["width"], expected["mean_width"], places=5)
        self.assertEqual(
            len({(r["course"], r["rule"], r["unit"]) for r in raw}), len(raw)
        )

    def test_heldout_outcomes_do_not_fit_own_width(self):
        from dataclasses import replace

        classes = load_population(ROOT / "data/classes.csv", False)
        raw = compare(classes, 0)
        changed = compare(
            [
                replace(c, total=c.total + 5 * c.n) if c.site == classes[0].site else c
                for c in classes
            ],
            0,
        )
        for a, b in zip(raw, changed):
            if a["site"] == classes[0].site:
                self.assertAlmostEqual(a["lower"], b["lower"])
                self.assertAlmostEqual(a["upper"], b["upper"])

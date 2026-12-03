import math
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from study.evaluate import (
    Classroom,
    TrainingMeans,
    describe,
    evaluate,
    load_population,
    predict,
    tune,
)


class CampusHoldoutTests(unittest.TestCase):
    def setUp(self):
        self.rows = [
            Classroom(
                site, site * 10 + j, "A" if j else "B", 5 + j, (site - 2) * (j + 1)
            )
            for site in range(1, 6)
            for j in (0, 1)
        ]

    def test_unseen_format_uses_equal_course_pool(self):
        train = [Classroom(2, 1, "A", 10, 10), Classroom(2, 2, "B", 1, 0)]
        g = TrainingMeans(train)
        self.assertAlmostEqual(g.weighted, 10 / 11)
        for k in (0, 2, math.inf):
            self.assertEqual(g.shrink("unseen", k), 0.5)
        self.assertAlmostEqual(g.shrink("A", 2), 2 / 3)

    def test_outer_outcomes_cannot_change_tuning_or_predictions_for_their_site(self):
        shifted = [
            replace(r, total=r.total + 1000) if r.site == 3 else r for r in self.rows
        ]
        old, old_inner = predict(self.rows, "all")
        new, new_inner = predict(shifted, "all")
        get = lambda records: [
            (r["course"], r["method"], r["predicted"], r["lambda"])
            for r in records
            if r["site"] == 3
        ]
        self.assertEqual(get(old), get(new))
        self.assertNotEqual([r["observed"] for r in old], [r["observed"] for r in new])
        self.assertEqual(
            [r for r in old_inner if r["held_out_site"] == 3],
            [r for r in new_inner if r["held_out_site"] == 3],
        )

    def test_ties_prefer_full_pooling(self):
        rows = [replace(r, total=0) for r in self.rows]
        strength, losses = tune(rows)
        self.assertTrue(math.isinf(strength))
        self.assertEqual(set(losses.values()), {0.0})

    def test_interval_weights_campuses_equally(self):
        rows = [Classroom(i, i, "A", 1, 1) for i in range(1, 16)]
        rows.append(Classroom(15, 50, "A", 100, -100))
        effects, u = describe(rows, "all")
        means = {r["weighting"]: r["mean"] for r in effects}
        self.assertAlmostEqual(means["site"], 14 / 15)
        self.assertAlmostEqual(means["class"], 14 / 16)
        self.assertAlmostEqual(means["enrollment"], -85 / 115)
        self.assertLess(u["low95"], u["low90"])
        self.assertEqual(u["inside_margin_0_10"], 0)
        _, u0 = describe([replace(r, total=0) for r in rows], "all")
        self.assertEqual(u0["inside_margin_0_10"], 1)

    def test_duplicate_course_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "class.csv"
            path.write_text("site,course,format,n,total\n1,2,A,1,0\n2,2,B,1,1\n")
            with self.assertRaisesRegex(ValueError, "Duplicate course"):
                load_population(path, False)

    def test_both_study_populations_have_complete_forecasts(self):
        source = Path(__file__).resolve().parents[1] / "data/classes.csv"
        tables = evaluate(source)
        keys = {
            (r["population"], r["course"], r["method"]) for r in tables["predictions"]
        }
        self.assertEqual(len(keys), 2 * 38 * 5)
        self.assertEqual(len(tables["tuning"]), 2 * 15 * 5)
        self.assertEqual(sum(r["selected"] for r in tables["tuning"]), 30)

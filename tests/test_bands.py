import csv
import math
import unittest
from dataclasses import replace
from fractions import Fraction
from statistics import mean

from study.bands import ROOT, partition, predict, radius
from study.evaluate import load_population
from study.reference import read_courses


class BandTests(unittest.TestCase):
    def test_rank_and_unbounded_tail(self):
        self.assertEqual(radius([1, 2, 3, 4, 5, 6, 7], 75), 6)
        self.assertEqual(radius([1, 2, 3, 4, 5, 6, 7], 80), 7)
        self.assertEqual(radius([1, 2, 3, 4, 5, 6, 7], 90), math.inf)

    def test_disjoint_partitions_and_unseen_outcomes(self):
        rows = load_population(ROOT / "data/classes.csv", False)
        folds = list(partition({r.site for r in rows}, 0))
        self.assertEqual(
            sorted(s for _, _, test in folds for s in test), list(range(1, 16))
        )
        for train, cal, test in folds:
            self.assertEqual(len(set(train + cal + test)), 15)
            self.assertEqual([len(train), len(cal), len(test)], [5, 7, 3])
        test = folds[0][-1]
        modified = [
            replace(r, total=r.total + 5 * r.n) if r.site in test else r for r in rows
        ]

        def limits(sample):
            return [
                (p["center"], p["lower"], p["upper"])
                for p in predict(sample, 0, (75,))
                if p["site"] in test
            ]

        self.assertEqual(limits(rows), limits(modified))

    def test_independent_fraction_forecasts_and_coverage(self):
        with (ROOT / "results/bands.csv").open() as stream:
            published = list(csv.DictReader(stream))
        self.assertEqual(len(published), 2 * 6 * 38)
        for population in ("all", "single_course"):
            rows = read_courses(ROOT / "data/classes.csv", population)
            for fold, (train, cal, test) in enumerate(partition(range(1, 16), 0), 1):
                center = mean(c.outcome for c in rows if int(c.site) in train)
                scores = {
                    s: [abs(c.outcome - center) for c in rows if int(c.site) == s]
                    for s in cal
                }
                for p in published:
                    if p["population"] != population or int(p["fold"]) != fold:
                        continue
                    self.assertIn(int(p["site"]), test)
                    course = next(c for c in rows if c.number == p["course"])
                    calibration = (
                        [max(v) for v in scores.values()]
                        if p["method"] == "campus"
                        else [d for values in scores.values() for d in values]
                    )
                    rank = math.ceil(
                        Fraction(int(p["target"]), 100) * (1 + len(calibration))
                    )
                    width = sorted(calibration)[rank - 1]
                    self.assertEqual(
                        float(p["lower"]), round(float(center - width), 12)
                    )
                    self.assertEqual(
                        float(p["upper"]), round(float(center + width), 12)
                    )
                    self.assertEqual(
                        int(p["covered"]), int(abs(course.outcome - center) <= width)
                    )

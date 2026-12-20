import math
import unittest
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from study import triples as design
from study.evaluate import ROOT, load_population
from study.rosters import extract, size_map
from study.triples_reference import radius_counts


class TripleTests(unittest.TestCase):
    def test_exact_rank_from_literal_calibration_sets(self):
        for fit, k in design.DESIGNS:
            n = 15 - fit
            hits = 0
            position = Counter()
            for a, b, c, r in design.assignments(n, k):
                eligible = sorted(set(range(n)) - {a, b, c})
                self.assertEqual(r, eligible[k - 1])
                hits += int(c < r)
                for x in (a, b, c):
                    position[x, r] += 1
            self.assertAlmostEqual(hits / math.comb(n, 3), design.joint_floor(n - 3, k))
            for x in range(n):
                for r, count in radius_counts(n, k, x):
                    self.assertEqual(position[x, r], count)
            self.assertEqual(len(design.assignments(n, k)), math.comb(n, 3))

    def test_original_and_maximum(self):
        self.assertAlmostEqual(design.joint_floor(7, 6), 56 / 120)
        self.assertAlmostEqual(design.joint_floor(7, 7), 0.7)
        self.assertAlmostEqual(design.joint_floor(8, 8), 8 / 11)
        self.assertAlmostEqual(design.joint_floor(9, 9), 0.75)
        for invalid in (0, 8):
            with self.assertRaises(ValueError):
                design.joint_floor(7, invalid)

    def test_all_ties_and_boundaries(self):
        for scores in ([1.0] * 7, [0, 0, 1, 1, 1, 2, 3]):
            counts = defaultdict(lambda: [0, 0, 0.0])
            trios = defaultdict(lambda: [0, 0.0])
            design.accumulate(
                [(s, i, 2.0) for i, s in enumerate(scores)], 3, counts, trios
            )
            for test in combinations(range(7), 3):
                threshold = sorted(v for i, v in enumerate(scores) if i not in test)[2]
                self.assertEqual(
                    trios[test],
                    [int(max(scores[i] for i in test) <= threshold), 2 * threshold],
                )

    def test_change_outcome_only_changes_held_out_score(self):
        rows = load_population(ROOT / "data/classes.csv", False)
        sizes = size_map(rows)
        groups = defaultdict(list)
        for row in rows:
            groups[row.site].append(row)
        fit = [c for c in rows if c.site <= 5]
        available = range(6, 16)
        original = design.stats(fit, groups, available, sizes)
        groups[11] = [replace(r, total=r.total + 1000) for r in groups[11]]
        changed = design.stats(fit, groups, available, sizes)
        for kind in design.SCALES:
            for a, b in zip(original[kind], changed[kind], strict=True):
                if a[1] == 11:
                    self.assertNotEqual(a[0], b[0])
                    self.assertEqual(a[2], b[2])
                else:
                    self.assertEqual(a, b)

    def test_reported_size_does_not_use_final_sample_as_scale(self):
        rows = load_population(ROOT / "data/classes.csv", False)
        groups = defaultdict(list)
        for row in rows:
            groups[row.site].append(row)
        sizes = size_map(rows)
        fit = [c for c in rows if c.site <= 5]
        before = design.stats(fit, groups, [11], sizes)
        groups[11] = [replace(r, n=1, total=r.mean) for r in groups[11]]
        after = design.stats(fit, groups, [11], sizes)
        for method in ("reported", "reported_count"):
            self.assertEqual(before[method], after[method])

    def test_bad_metadata(self):
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            extract(b"bad")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "raw.csv"
            path.write_text("site,course,class_size\n1,2,5\n1,2,5\n")
            with self.assertRaisesRegex(ValueError, "mismatch"):
                size_map(load_population(ROOT / "data/classes.csv", False), path)

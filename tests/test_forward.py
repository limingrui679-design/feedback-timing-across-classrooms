"""Exercise time boundaries and independently recompute event-level losses."""

import csv
import hashlib
import io
import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from study import forward as f
from study import forward_sources as raw


class ClockTest(unittest.TestCase):
    def test_guard_checks_complete_outcome_and_extra_buffer(self):
        src = [f.Cell("source", "2014-01-01", 1, 0, 9, 1)]
        dest = [f.Cell("target", "2014-03-12", 1, 0, 2, 2)]
        self.assertEqual(f.guard(src, dest)["days_apart"], 30)
        with self.assertRaisesRegex(ValueError, "recent"):
            f.guard(src, [dest[0]._replace(start="2014-03-11")])
        with self.assertRaisesRegex(ValueError, "shared"):
            f.guard(src, [dest[0]._replace(course="source")])
        with self.assertRaisesRegex(ValueError, "recent"):
            f.guard(src, [dest[0]._replace(start="2014B")])

    def test_source_day_boundaries(self):
        cells = Counter()
        raw.add_cell(cells, "A", "2014J", set(range(7)), 0)
        raw.add_cell(cells, "A", "2014J", set(range(7)) | {27}, 1)
        self.assertEqual(
            raw.pack(cells), [["A", "2014J", 1, 6, 1, 0], ["A", "2014J", 2, 27, 0, 1]]
        )
        for bad in [set(), {-1, 3}, {27, 28}]:
            with self.assertRaisesRegex(ValueError, "feature clock"):
                raw.add_cell(cells, "A", "2014J", bad, 1)

    def test_early_assignment_precedes_activity_and_outcomes(self):
        # Learner b has later activity but no early activity in the assigned class.
        enrolments = [
            ("BBB", "2013J", "a", -31),
            ("AAA", "2013J", "a", -31),
            ("CCC", "2014B", "a", -50),
            ("BBB", "2013J", "b", -50),
            ("CCC", "2014B", "b", -60),
            ("CCC", "2014B", "c", -30),
            ("CCC", "2014B", "d", -31),
            ("CCC", "2014B", "e", -40),
            ("CCC", "2014B", "f", "?"),
        ]
        events = [
            ("CCC", "2014B", "a", 0),
            ("BBB", "2013J", "a", 2),
            ("AAA", "2013J", "a", 27),
            ("AAA", "2013J", "a", 29),
            ("AAA", "2013J", "a", 40),
            ("CCC", "2014B", "b", 5),
            ("CCC", "2014B", "c", 6),
            ("CCC", "2014B", "d", 0),
            ("CCC", "2014B", "d", 39),
            ("CCC", "2014B", "e", 1),
            ("CCC", "2014B", "e", 30),
            ("CCC", "2014B", "f", 24),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.zip"
            with ZipFile(path, "w") as archive:

                def write(name, header, rows):
                    h = io.StringIO()
                    w = csv.writer(h)
                    w.writerow(header.split())
                    w.writerows(rows)
                    archive.writestr(name, h.getvalue())

                write(
                    "studentRegistration.csv",
                    "code_module code_presentation id_student date_registration date_unregistration",
                    [(*r, "") for r in reversed(enrolments)],
                )
                write(
                    "studentVle.csv",
                    "code_module code_presentation id_student id_site date sum_click",
                    [(m, t, u, 9, day, 1) for m, t, u, day in events]
                    + [("AAA", "2013J", "a", 9, 30, 0)],
                )
            with patch.object(
                raw, "OU_HASH", hashlib.sha256(path.read_bytes()).hexdigest()
            ):
                result = raw.open_university(path)
            with self.assertRaisesRegex(ValueError, "unexpected OULAD"):
                raw.open_university(path)
        self.assertEqual(result["registered_early_in_both_years_before_assignment"], 2)
        self.assertEqual(result["assigned"], 4)
        self.assertEqual(result["learners"], 3)
        self.assertEqual(
            result["rows"],
            [
                ["AAA", "2013J", 1, 27, 0, 1],
                ["CCC", "2014B", 1, 0, 1, 0],
                ["CCC", "2014B", 1, 1, 1, 0],
            ],
        )


class ForecastTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = f.load()
        cls.training = [r for r in cls.tables["XuetangX"] if int(r.course[1:]) <= 13]
        cls.test = [r for r in cls.tables["XuetangX"] if int(r.course[1:]) > 13]
        cls.old = [r for r in cls.tables["OU"] if r.start.startswith("2013")]
        cls.new = [r for r in cls.tables["OU"] if r.course == "CCC"]
        cls.report = f.run(cls.tables)

    def test_repartition_preserves_prior_course_band_label_counts(self):
        archive = f.ROOT / "product/validation/extension/counts.json"
        expected, observed = Counter(), Counter()
        for course, band, _part, label, n in json.loads(archive.read_text())["cells"]:
            expected[course + 1, band, label] += n
        for row in self.tables["XuetangX"]:
            for label, n in enumerate((row.active, row.inactive)):
                observed[int(row.course[1:]), row.band, label] += n
        self.assertEqual(observed, expected)

    def test_shift_changes_odds_and_preserves_order(self):
        rules = f.policies(self.training, self.test, self.old)
        raw_odds = (1511 + 1) / (8612 - 1511 + 1)
        local_odds = (21483 + 1) / (26733 - 21483 + 1)
        for key, p in rules["foreign"].items():
            q = rules["foreign_shifted"][key]
            self.assertAlmostEqual((q / (1 - q)) / (p / (1 - p)), local_odds / raw_odds)
        for row in rules["foreign"]:
            self.assertGreater(rules["foreign_shifted"][row], rules["foreign"][row])
        self.assertEqual(
            sorted(rules["foreign"], key=rules["foreign"].get),
            sorted(rules["foreign_shifted"], key=rules["foreign_shifted"].get),
        )

    def test_future_labels_cannot_change_forecasts(self):
        for train, target, foreign in [
            (self.training, self.test, self.old),
            (self.old, [a for a in self.new if a.start == "2014J"], self.training),
        ]:
            changed = [a._replace(active=a.inactive, inactive=a.active) for a in target]
            self.assertEqual(
                f.policies(train, target, foreign), f.policies(train, changed, foreign)
            )
        with self.assertRaisesRegex(ValueError, "recent"):
            f.policies(self.old, self.new, self.training)

    def test_empty_cell_shrinks_to_week(self):
        p = f.fit([f.Cell("A", "2013B", 1, 24, 5, 1)])
        self.assertEqual(p["joint"][4, 24], p["recency"][4, 24])
        self.assertEqual(p["joint"][1, 0], 0.5)
        with self.assertRaises(ValueError):
            f.fit([], 25)
        with self.assertRaises(ValueError):
            f.fit(self.training, 0)

    def test_expanded_losses(self):
        for train, test, key in [
            (self.training, self.test, "xuetang"),
            (self.old, self.new, "ou_new_module"),
        ]:
            self.assertFalse({r.course for r in train} & {r.course for r in test})
            # Derive forecasts independently from the expanded binary labels.
            history = Counter()
            for r in train:
                for y, n in enumerate((r.active, r.inactive)):
                    for _ in range(n):
                        history["week", r.last_day // 7, y] += 1
                        history["day", r.last_day, y] += 1
                        history["joint", r.band, r.last_day // 7, y] += 1
            losses, errors = [], []
            for r in test:
                week = r.last_day // 7
                exact = (history["day", r.last_day, 1] + 1) / (
                    sum(history["day", r.last_day, y] for y in (0, 1)) + 2
                )
                parent = (history["week", week, 1] + 1) / (
                    sum(history["week", week, y] for y in (0, 1)) + 2
                )
                joint = (history["joint", r.band, week, 1] + 25 * parent) / (
                    sum(history["joint", r.band, week, y] for y in (0, 1)) + 25
                )
                for y, n in enumerate((r.active, r.inactive)):
                    losses.extend([(exact - joint) * (exact + joint - 2 * y)] * n)
                    errors.extend([joint - y] * n)
            rec = self.report[key]
            self.assertEqual(len(errors), rec["test"])
            self.assertAlmostEqual(
                1000 * sum(losses) / len(errors),
                rec["joint_vs"]["day"]["gain_per_1000"],
                places=7,
            )
            self.assertAlmostEqual(
                100 * sum(errors) / len(errors),
                rec["summary"]["joint"]["signed_gap_pp"],
                places=7,
            )

    def test_all_same_day_courses_are_removed(self):
        removed = "2014-05-26"
        kept = [r for r in self.test if r.start != removed]
        self.assertEqual(len({r.course for r in kept}), 22)
        rules = f.fit(self.training)
        self.assertAlmostEqual(
            f.delta(kept, rules["joint"], rules["volume"]),
            self.report["xuetang_delete_start"]["test"][removed]["volume"],
        )

    def test_held_out_populations_and_opposite_directions(self):
        x = self.report["xuetang"]
        u = self.report["ou_new_module"]
        self.assertEqual((x["train"], x["test"], len(x["cohorts"])), (26733, 38508, 26))
        self.assertEqual((u["train"], u["test"], len(u["cohorts"])), (8612, 1738, 2))
        self.assertEqual(
            (x["calendar"]["days_apart"], u["calendar"]["days_apart"]), (76, 53)
        )
        self.assertGreater(x["joint_vs"]["day"]["gain_per_1000"], 0)
        self.assertLess(u["joint_vs"]["day"]["gain_per_1000"], 0)
        rest = self.report["ou_exclude_prior_module"]
        self.assertEqual(len(rest), 6)
        self.assertEqual(
            sum(r["test"] for r in rest.values()) + u["train"] + u["test"], 17778
        )

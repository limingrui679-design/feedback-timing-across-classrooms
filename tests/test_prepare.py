import csv
import hashlib
import io
import json
import unittest
from decimal import Decimal
from unittest.mock import MagicMock, patch

from study.prepare import (
    COURSE,
    DATA,
    FIELDS,
    FORMAT,
    MANIFEST,
    SITE,
    STUDENT,
    aggregate,
    build,
    download,
    render,
    verify_bytes,
)


def make_csv(columns, data):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(columns)
    writer.writerows(data)
    return buffer.getvalue().encode()


def prepare_fixture(students, classes):
    return aggregate(
        make_csv((SITE, COURSE, STUDENT, "outcome"), students),
        make_csv((SITE, COURSE, FORMAT), classes),
    )


class PrepareTests(unittest.TestCase):
    def setUp(self):
        self.classes = [(1, 2, "Correct answer"), (1, 1, "Explanation")]
        self.students = [
            (1, 1, "shared", ".20"),
            (1, 1, "only-first", "-.15"),
            (1, 2, "shared", "-.80"),
            (1, 2, "only-second", ".35"),
        ]

    def test_all_occurrences_of_multi_course_students_are_removed(self):
        cells, counts = prepare_fixture(self.students, self.classes)
        self.assertEqual(
            cells,
            [
                (1, 1, "Explanation", 2, Decimal(".05"), 1, Decimal("-.15")),
                (1, 2, "Correct answer", 2, Decimal("-.45"), 1, Decimal(".35")),
            ],
        )
        self.assertEqual(counts["students_in_multiple_courses"], 1)
        self.assertEqual(counts["distinct_students"], 3)
        self.assertEqual(counts["single_course_enrollments"], 2)
        self.assertEqual(
            cells, prepare_fixture(self.students[::-1], self.classes[::-1])[0]
        )

    def test_repeated_student_cannot_cross_validation_sites(self):
        with self.assertRaisesRegex(ValueError, "multiple sites"):
            prepare_fixture(
                [
                    (site if course == 1 else 2, course, person, score)
                    for site, course, person, score in self.students
                ],
                [(2, 2, "Correct answer"), (1, 1, "Explanation")],
            )

    def test_rejects_duplicate_enrollment_within_a_course(self):
        with self.assertRaisesRegex(ValueError, "Duplicate within-course"):
            prepare_fixture(self.students + [self.students[0]], self.classes)

    def test_rejects_inconsistent_course_and_institution(self):
        with self.assertRaisesRegex(ValueError, "disagrees"):
            prepare_fixture(self.students + [(2, 1, "other", "0")], self.classes)

    def test_metadata_course_keys_must_be_unique(self):
        with self.assertRaisesRegex(ValueError, "exactly one"):
            prepare_fixture(self.students, self.classes + [(2, 1, "Verification")])

    def test_empty_cells_or_missing_outcomes_fail(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            prepare_fixture(self.students, self.classes + [(1, 3, "Verification")])
        with self.assertRaisesRegex(ValueError, "after excluding"):
            prepare_fixture(
                [row for row in self.students if row[2] != "only-first"], self.classes
            )
        for value in ("NA", "NaN", "infinity", ""):
            with self.subTest(value=value), self.assertRaises(ValueError):
                prepare_fixture(self.students + [(1, 1, "other", value)], self.classes)

    def test_provenance_and_aggregate_hash_validation(self):
        cells, counts = prepare_fixture(self.students, self.classes)
        inputs = {
            "students": make_csv((SITE, COURSE, STUDENT, "outcome"), self.students),
            "classes": make_csv((SITE, COURSE, FORMAT), self.classes),
        }
        manifest = {
            "inputs": {
                k: {"sha256": hashlib.sha256(b).hexdigest()} for k, b in inputs.items()
            },
            "aggregate": {"sha256": hashlib.sha256(render(cells)).hexdigest()},
            "counts": counts.copy(),
        }
        self.assertEqual(build(inputs, manifest), render(cells))
        with self.assertRaisesRegex(ValueError, "students SHA-256"):
            build({**inputs, "students": inputs["students"] + b"\n"}, manifest)
        manifest["counts"]["distinct_students"] += 1
        with self.assertRaisesRegex(ValueError, "counts differ"):
            build(inputs, manifest)
        manifest["counts"] = counts
        manifest["aggregate"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "computed aggregate"):
            build(inputs, manifest)

    def test_published_aggregate_and_totals(self):
        manifest = json.loads(MANIFEST.read_text())
        blob = (DATA / manifest["aggregate"]["file"]).read_bytes()
        verify_bytes(blob, manifest["aggregate"]["sha256"], "published aggregate")
        reader = csv.DictReader(io.StringIO(blob.decode()))
        self.assertEqual(tuple(reader.fieldnames), FIELDS)
        cells = list(reader)
        self.assertEqual(len(cells), 38)
        self.assertEqual(len({r["site"] for r in cells}), 15)
        self.assertEqual(len({r["course"] for r in cells}), 38)
        self.assertEqual(sum(int(r["n"]) for r in cells), 2081)
        self.assertEqual(sum(int(r["n_unique"]) for r in cells), 2055)

    def test_truncated_osf_download_resumes_or_accepts_full_response(self):
        content = b"abcdefghij"
        info = {
            "url": "https://osf.io/download/example/",
            "version_url": "https://files.osf.io/example?version=1",
            "version": 1,
            "file": "fixture.csv",
            "bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }

        def response(data, status=200, byte_range=None):
            resp = MagicMock()
            resp.__enter__.return_value = resp
            resp.status = status
            resp.headers = {"Content-Range": byte_range}
            resp.read.return_value = data
            return resp

        for second in (response(content[4:], 206, "bytes 4-9/10"), response(content)):
            with patch(
                "urllib.request.urlopen", side_effect=[response(content[:4]), second]
            ) as fetch:
                self.assertEqual(download(info), content)
                resumed = fetch.call_args_list[1].args[0]
                self.assertEqual(resumed.full_url, info["version_url"])
                self.assertEqual(resumed.get_header("Range"), "bytes=4-")
        with patch(
            "urllib.request.urlopen", return_value=response(b"0123456789")
        ) as fetch:
            with self.assertRaisesRegex(RuntimeError, "four OSF requests"):
                download(info)
            self.assertEqual(fetch.call_count, 4)

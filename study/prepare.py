"""Verify the published class aggregates or rebuild them from the OSF source files."""

import argparse
import csv
import hashlib
import io
import json
import tempfile
import urllib.request
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from http.client import HTTPException, IncompleteRead
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
MANIFEST = DATA / "source.json"
FIELDS = ("site", "course", "format", "n", "total", "n_unique", "total_unique")
SITE = "manyclasses_institution_id"
COURSE = "manyclasses_course_id"
STUDENT = "manyclasses_student_id"
FORMAT = "Quiz_TypeOfFeedbackContent"


def rows(blob, required_fields):
    reader = csv.DictReader(io.StringIO(blob.decode("utf-8-sig"), newline=""))
    headers = reader.fieldnames or []
    if len(headers) != len(set(headers)) or not set(required_fields).issubset(headers):
        raise ValueError("Missing or duplicate source column name")
    for row in reader:
        if None in row or any(not (row[key] or "").strip() for key in required_fields):
            raise ValueError("Blank required source value or malformed row")
        yield row


def aggregate(students, classes):
    """Return CSV-ready class summaries and enrollment accounting."""
    metadata = {}
    for row in rows(classes, (SITE, COURSE, FORMAT)):
        site, course = int(row[SITE]), int(row[COURSE])
        if course in metadata:
            raise ValueError("Course must have exactly one entry in class metadata")
        metadata[course] = (site, row[FORMAT])

    enrollments = defaultdict(list)
    observed_courses = set()
    for row in rows(students, (SITE, COURSE, STUDENT, "outcome")):
        site, course = int(row[SITE]), int(row[COURSE])
        if course not in metadata or metadata[course][0] != site:
            raise ValueError("Enrollment course or site disagrees with class metadata")
        try:
            outcome = Decimal(row["outcome"])
        except InvalidOperation as exc:
            raise ValueError("Invalid outcome") from exc
        if not outcome.is_finite():
            raise ValueError("Outcome must be finite")
        enrollments[row[STUDENT]].append((site, course, outcome))
        observed_courses.add(course)
    if observed_courses != set(metadata) or not observed_courses:
        raise ValueError("Each course requires at least one enrollment")

    by_course = defaultdict(list)
    single_course = defaultdict(list)
    for entries in enrollments.values():
        if len({site for site, _, _ in entries}) != 1:
            raise ValueError(
                "Student appears at multiple sites across validation folds"
            )
        if len({course for _, course, _ in entries}) != len(entries):
            raise ValueError("Duplicate within-course enrollment")
        for _, course, outcome in entries:
            by_course[course].append(outcome)
            if len(entries) == 1:
                single_course[course].append(outcome)

    summaries = []
    for course, (site, feedback) in sorted(
        metadata.items(), key=lambda kv: (kv[1][0], kv[0])
    ):
        full, single = by_course[course], single_course[course]
        if not single:
            raise ValueError(
                "A course has no observations after excluding repeated students"
            )
        summaries.append(
            (site, course, feedback, len(full), sum(full), len(single), sum(single))
        )
    summary = {
        "institutions": len({site for site, _ in metadata.values()}),
        "courses": len(metadata),
        "enrollments": sum(map(len, enrollments.values())),
        "distinct_students": len(enrollments),
        "students_in_multiple_courses": sum(len(v) > 1 for v in enrollments.values()),
        "single_course_enrollments": sum(map(len, single_course.values())),
        "courses_by_feedback_content": dict(
            Counter(label for _, label in metadata.values())
        ),
    }
    return summaries, summary


def render(summaries):
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(summaries)
    return out.getvalue().encode("utf-8")


def verify_bytes(blob, expected, source):
    digest = hashlib.sha256(blob).hexdigest()
    if digest != expected:
        raise ValueError(f"{source} SHA-256 mismatch: {digest}")
    return blob


def download(info):
    """Recover bounded, interrupted downloads using OSF's versioned storage URL."""
    size = info["bytes"]
    urls = (info["url"] + "?version=" + str(info["version"]), info["version_url"])
    received = b""
    last_error = None
    for url in urls * 2:
        headers = {"User-Agent": "feedback-timing-study/1.0"}
        if received:
            headers["Range"] = f"bytes={len(received)}-"
        request = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=35) as response:
                if response.status == 206:
                    expected = f"bytes {len(received)}-{size - 1}/{size}"
                    if response.headers.get("Content-Range") != expected:
                        received = b""
                        raise ValueError("OSF returned an unexpected byte range")
                elif response.status == 200:
                    received = (
                        b""  # A server may ignore Range and start from byte zero.
                    )
                else:
                    raise ValueError(f"Unexpected HTTP status {response.status}")
                try:
                    chunk = response.read(size - len(received) + 1)
                except IncompleteRead as exc:
                    chunk = exc.partial
                received += chunk
            if len(received) < size:
                raise ValueError(f"Received {len(received)} of {size} source bytes")
            if (
                len(received) > size
                or hashlib.sha256(received).hexdigest() != info["sha256"]
            ):
                received = b""
                raise ValueError(
                    "Downloaded source bytes differ from the pinned release"
                )
            return received
        except (OSError, HTTPException, ValueError) as exc:
            last_error = exc
    raise RuntimeError(
        f"Could not verify {info['file']} after four OSF requests"
    ) from last_error


def build(source_data, manifest):
    inputs = {}
    for name, info in manifest["inputs"].items():
        inputs[name] = verify_bytes(source_data[name], info["sha256"], name)
    summaries, counts = aggregate(inputs["students"], inputs["classes"])
    if counts != manifest["counts"]:
        raise ValueError("Raw enrollment counts differ from the pinned release")
    return verify_bytes(
        render(summaries), manifest["aggregate"]["sha256"], "computed aggregate"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--fetch", action="store_true", help="Reconstruct from OSF in memory"
    )
    source.add_argument(
        "--raw-dir",
        type=Path,
        help="Read students.csv and classes.csv from this folder",
    )
    parser.add_argument(
        "--output", type=Path, help="Write freshly reconstructed class aggregates here"
    )
    args = parser.parse_args()
    manifest = json.loads(MANIFEST.read_text(encoding="utf8"))
    published = DATA / manifest["aggregate"]["file"]
    if not args.fetch and args.raw_dir is None:
        if args.output:
            parser.error("--output requires --fetch or --raw-dir")
        verify_bytes(
            published.read_bytes(),
            manifest["aggregate"]["sha256"],
            "published aggregate",
        )
        print("Verified the published class aggregates (offline).")
        return

    raw = {}
    for name, info in manifest["inputs"].items():
        if args.fetch:
            raw[name] = download(info)
        else:
            raw[name] = (args.raw_dir / f"{name}.csv").read_bytes()
    result = build(raw, manifest)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=args.output.parent, delete=False
        ) as handle:
            handle.write(result)
        Path(handle.name).replace(args.output)
        print(f"Wrote verified course aggregates to {args.output}.")
    else:
        if result != published.read_bytes():
            raise ValueError(
                "Published class aggregates differ from the reconstruction"
            )
        print(
            "Reconstructed 38 course rows from verified source files; published bytes match."
        )


if __name__ == "__main__":
    main()

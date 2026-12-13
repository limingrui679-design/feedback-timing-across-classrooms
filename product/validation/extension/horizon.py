"""Build an aligned ten-day inactivity outcome from Open University click logs."""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

from prepare import require

ROOT = Path(__file__).resolve().parent
ARCHIVE = "f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4"


def build_ou(path):
    """One enrollment per person. Use day 27 to set eligibility, then open the outcome window."""
    require(
        hashlib.sha256(path.read_bytes()).hexdigest() == ARCHIVE,
        "unexpected OULAD source",
    )
    days = defaultdict(set)
    follow = set()
    with ZipFile(path) as archive:
        with archive.open("courses.csv") as stream:
            courses = list(
                csv.DictReader(io.TextIOWrapper(stream, encoding="utf-8", newline=""))
            )

        def term(t):
            return (t["code_module"], t["code_presentation"][4])

        # Match module and season across both years before reading outcome data.
        runs = sorted(
            set.intersection(
                *(
                    {term(t) for t in courses if t["code_presentation"][:4] == year}
                    for year in ("2013", "2014")
                )
            )
        )
        require(len(runs) == 9, "expected nine module and season pairs")
        with archive.open("studentVle.csv") as stream:
            entries = csv.reader(io.TextIOWrapper(stream, encoding="utf-8", newline=""))
            require(
                next(entries)
                == [
                    "code_module",
                    "code_presentation",
                    "id_student",
                    "id_site",
                    "date",
                    "sum_click",
                ],
                "schema",
            )
            for module, term_id, person, _, date, clicks in entries:
                day = int(date)
                if not (0 <= day <= 39) or day in (28, 29) or int(clicks) <= 0:
                    continue
                if (module, term_id[4]) not in runs:
                    continue
                key = (term_id, module, person)
                if day < 28:
                    days[key].add(day)
                else:
                    follow.add(key)
    # Ascending codes order February before October. Use module code only for ties.
    first = {}
    for key in sorted(days):
        first.setdefault(key[2], key)
    counts = Counter()
    for key in first.values():
        term_id, module, _ = key
        split = {"2013": "train", "2014": "test"}[term_id[:4]]
        band = (len(days[key]) + 6) // 7
        counts[
            (runs.index((module, term_id[4])), band, split, int(key not in follow))
        ] += 1
    require(sum(counts.values()) == len(first), "person counted twice")
    return {
        "pairs": ["-".join(t) for t in runs],
        "learners": len(first),
        "active_enrollments": len(days),
        "cells": [[*k, v] for k, v in sorted(counts.items())],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    data = build_ou(a.archive)
    out = ROOT / "horizon.json"
    if a.check:
        require(data == json.loads(out.read_text()), "OU activity table changed")
    else:
        out.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
    print(
        data["learners"],
        "learners",
        data["active_enrollments"],
        "enrollments",
        data["pairs"],
    )


if __name__ == "__main__":
    main()

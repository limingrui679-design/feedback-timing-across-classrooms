"""Extract small course-level sufficient statistics. Never write person-level data."""

import argparse
import csv
import hashlib
import json
import tempfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = json.loads((HERE / "checksums.json").read_text())
ARCHIVE = "dba6afe9562e96c3b6b5c1a243c465e4496b780e3374003d105f887573d01655"


def sha(path):
    with path.open("rb") as fh:
        h = hashlib.sha256()
        for raw in iter(lambda: fh.read(1048576), b""):
            h.update(raw)
        return h.hexdigest()


def require(flag, reason):
    if not flag:
        raise ValueError(reason)


def raw(root):
    for f, checksum in FILES.items():
        require(sha(root / f) == checksum, "source mismatch " + f)

    def read(f):
        with (root / f).open(newline="", encoding="utf8") as t:
            yield from csv.reader(t)

    def header(f):
        t = read(f)
        next(t)
        return t

    courses = {c: date.fromisoformat(d) for c, d, _ in header("train/date.csv")}
    order = {c: i for i, c in enumerate(sorted(courses, key=lambda c: (courses[c], c)))}
    index = {}
    labels = {}
    seen = defaultdict(set)
    sizes = {}
    users = []
    for part in ["train", "test"]:
        people = set()
        for e, u, c in header(part + "/enrollment_" + part + ".csv"):
            require(e not in index and c in courses, "enrollment")
            index[e] = (part, u, c)
            people.add(u)
        users.append(people)
        for e, y in read(part + "/truth_" + part + ".csv"):
            require(
                e in index
                and e not in labels
                and index[e][0] == part
                and y in ["0", "1"],
                "outcome",
            )
            labels[e] = int(y)
        event_days = Counter()
        for row in header(part + "/log_" + part + ".csv"):
            e = row[0]
            split, u, c = index[e]
            t = (date.fromisoformat(row[1][:10]) - courses[c]).days
            require(part == split and 0 <= t <= 29, "event out of window")
            event_days[t] += 1
            if t < 28:
                seen[e].add(t)
        sizes[part] = {
            "events": sum(event_days.values()),
            "past": sum(v for t, v in event_days.items() if t < 28),
        }
    require(set(labels) == set(index) and len(courses) == 39, "label coverage")
    # Hold on to the first course with pre-cutoff activity. Never select on y.
    kept = {}
    counts = Counter()
    for e in seen:
        part, u, c = index[e]
        key = (courses[c], order[c], int(e))
        if u not in kept or key < kept[u][0]:
            kept[u] = (key, e)
    for _, e in kept.values():
        part, u, c = index[e]
        b = (len(seen[e]) + 6) // 7
        counts[(order[c], b, part, labels[e])] += 1
    require(sum(counts.values()) == len(kept), "one row per learner")
    result = {
        "enrollments": len(index),
        "unique_users": len(set.union(*users)),
        "overlap_before": len(users[0] & users[1]),
        "activity_by_day_27": len(seen),
        "learners": len(kept),
        "events": sizes,
        "courses": len(courses),
        "cells": [[*k, n] for k, n in sorted(counts.items())],
    }
    return result


def build(cache):
    folder = cache / "KDDCUP2015data"
    if folder.is_dir():
        return raw(folder)
    import py7zr

    src = cache / "src.7z"
    require(sha(src) == ARCHIVE, "archive mismatch")
    with tempfile.TemporaryDirectory() as temp:
        with py7zr.SevenZipFile(src) as z:
            z.extract(path=temp, targets=["KDDCUP2015data/" + name for name in FILES])
        return raw(Path(temp) / "KDDCUP2015data")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--check", action="store_true")
    opts = p.parse_args()
    content = build(opts.cache)
    print({k: v for k, v in content.items() if k != "cells"})
    f = HERE / "counts.json"
    if opts.check:
        require(content == json.loads(f.read_text()), "aggregate mismatch")
    else:
        f.write_text(json.dumps(content, sort_keys=True, separators=(",", ":")) + "\n")

"""Reconstruct course counts from two pinned public archives. Never write learner IDs."""

import argparse
import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from product.validation.extension import prepare

ROOT = Path(__file__).resolve().parents[1]
OU_HASH = "f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def add_cell(cells, course, start, days, inactive):
    """Split by total active days and the last active day through day 27."""
    require(days and 0 <= min(days) and max(days) < 28, "feature clock")
    key = course, start, (len(days) + 6) // 7, max(days)
    cells[key, inactive] += 1


def pack(cells):
    return [[*k, cells[k, 0], cells[k, 1]] for k in sorted({k for k, _ in cells})]


@contextmanager
def xuetang_files(cache):
    folder = cache / "KDDCUP2015data"
    if folder.is_dir():
        yield folder
        return
    src = cache / "src.7z"
    require(prepare.sha(src) == prepare.ARCHIVE, "unexpected KDD archive")
    import py7zr

    with TemporaryDirectory() as tmp, py7zr.SevenZipFile(src) as archive:
        archive.extract(
            path=tmp, targets=["KDDCUP2015data/" + f for f in prepare.FILES]
        )
        yield Path(tmp) / folder.name


def xuetang(folder):
    for name, digest in prepare.FILES.items():
        require(prepare.sha(folder / name) == digest, f"KDD source changed: {name}")

    def read(path, header=True):
        with (folder / path).open(encoding="utf8", newline="") as f:
            rows = csv.reader(f)
            if header:
                next(rows)
            yield from rows

    starts = {}
    for code, begin, end in read("train/date.csv"):
        first = date.fromisoformat(begin)
        require(
            code not in starts and (date.fromisoformat(end) - first).days == 29,
            "course calendar",
        )
        starts[code] = first
    order = {
        code: i for i, code in enumerate(sorted(starts, key=lambda k: (starts[k], k)))
    }
    owner, active = {}, defaultdict(set)
    for split in ("train", "test"):
        for e, u, c in read(f"{split}/enrollment_{split}.csv"):
            require(e not in owner and c in order, "enrollment")
            owner[e] = (u, c, split)
        for e, stamp, *_ in read(f"{split}/log_{split}.csv"):
            _, c, part = owner[e]
            age = (date.fromisoformat(stamp[:10]) - starts[c]).days
            require(split == part and 0 <= age <= 29, "KDD observation window")
            if age < 28:
                active[e].add(age)

    # Earliest activity-eligible course can be resolved at each course's day 27.
    first = {}
    observed = [set(), set()]
    for e in active:
        u, c, _ = owner[e]
        observed[int(starts[c] >= date(2014, 2, 1))].add(u)
        key = order[c], int(e), e
        first[u] = min(first.get(u, key), key)
    keep = {e for _, _, e in first.values()}
    require(len(keep) == len(first), "duplicate XuetangX learner")
    cells, original, seen = Counter(), Counter(), set()
    for split in ("train", "test"):
        for e, y in read(f"{split}/truth_{split}.csv", header=False):
            _, c, part = owner[e]
            require(split == part and e not in seen and y in ("0", "1"), "KDD outcomes")
            seen.add(e)
            if e in keep:
                course = f"X{order[c] + 1:02d}"
                add_cell(cells, course, starts[c].isoformat(), active[e], int(y))
                original[order[c], (len(active[e]) + 6) // 7, split, int(y)] += 1
    require(len(seen) == len(owner), "missing KDD outcome")
    source = ROOT / "product/validation/extension/counts.json"
    require(
        prepare.sha(source)
        == "b86409dab1779ce5b5dcfbabcab7414bb5c1d2decc421dc1ce8ed918968d1acd",
        "original cells changed",
    )
    prior = json.loads(source.read_text())
    require(
        [[*k, n] for k, n in sorted(original.items())] == prior["cells"],
        "original totals",
    )
    return {
        "rows": pack(cells),
        "active_enrollments": len(active),
        "users_active_in_both_periods_before_assignment": len(
            observed[0] & observed[1]
        ),
        "learners": len(first),
    }


def open_university(path):
    require(prepare.sha(path) == OU_HASH, "unexpected OULAD source")
    first, days, follow = {}, defaultdict(set), set()
    registrations = 0
    registered = [set(), set()]
    with ZipFile(path) as z:

        def table(filename, fields):
            with z.open(filename) as raw:
                rows = csv.reader(io.TextIOWrapper(raw, encoding="utf8", newline=""))
                require(next(rows) == fields.split(), "OULAD schema")
                yield from rows

        for m, t, u, reg, _ in table(
            "studentRegistration.csv",
            "code_module code_presentation id_student date_registration date_unregistration",
        ):
            if reg == "?" or int(reg) > -31:
                continue
            registrations += 1
            registered[int(t[:4] == "2014")].add(u)
            # All eligible registrations are known by the start of the intake month.
            key = t, m
            first[u] = min(first.get(u, key), key)
        for m, t, u, _, age, n in table(
            "studentVle.csv",
            "code_module code_presentation id_student id_site date sum_click",
        ):
            if first.get(u) != (t, m) or int(n) <= 0:
                continue
            day = int(age)
            if 0 <= day <= 27:
                days[u].add(day)
            elif 30 <= day <= 39:
                follow.add(u)

    cells = Counter()
    for u, active in days.items():
        t, m = first[u]
        add_cell(cells, m, t, active, int(u not in follow))
    return {
        "rows": pack(cells),
        "early_registrations": registrations,
        "registered_early_in_both_years_before_assignment": len(
            registered[0] & registered[1]
        ),
        "assigned": len(first),
        "learners": len(days),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--ou", type=Path, required=True)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    with xuetang_files(args.cache) as folder:
        x = xuetang(folder)
    data = {"XuetangX": x, "OU": open_university(args.ou)}
    file = ROOT / "data/forward.json"
    for name, table in data.items():
        require(
            sum(row[-1] + row[-2] for row in table["rows"]) == table["learners"],
            "learner totals",
        )
        print(name, {k: v for k, v in table.items() if k != "rows"})
    if args.check:
        require(json.loads(file.read_text()) == data, "source replay mismatch")
    else:
        file.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
        print(hashlib.sha256(file.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()

"""Rebuild local data and reconcile the complete product with its detail pages."""

import argparse
import json
import math
import runpy
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE.parent / "public"


def data(stem):
    text = (PUBLIC / (stem + "-data.js")).read_text(encoding="utf-8")
    return json.loads(text.split(" = ", 1)[1].strip().removesuffix(";"))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def coverage(rows):
    reports = {
        (r["population"], r["fit"], r["rank"]): r
        for r in data("triples")
        if r["scale"] == "reported_count"
    }
    require(len(reports) == len(rows) == 8, "population and rank count")
    for row in rows:
        r = reports.pop((row["population"], row["fit"], row["k"]))
        hist = row["histogram"]
        require(
            sum(hist) == r["assignments"]
            and hist[3] == r["joint_hits"]
            and r["cal"] == row["m"],
            "overall count",
        )
        require(len(row["by_member"]) == 15 and len(hist) == 4, "campus roster")
        for i, part in enumerate(row["by_member"], 1):
            site = next(x for x in r["sites"] if x["site"] == i)
            require(
                len(part) == 4
                and min(part) >= 0
                and sum(part) == site["tests"]
                and part[3] <= site["hits"] <= sum(part[1:]),
                "conditional sample",
            )
        for i, h in enumerate(hist):
            require(
                sum(a[i] for a in row["by_member"]) == 3 * h, "membership conservation"
            )
        require(
            sum(j * n for j, n in enumerate(hist)) == r["site_hits"], "single coverage"
        )
        for size in (1, 2, 3):
            hits = sum(n * math.comb(j, size) for j, n in enumerate(hist))
            total = sum(hist) * math.comb(3, size)
            require([hits, total] == row["checked"][size - 1], "subset count")
            require(
                hits * math.comb(row["m"] + size, size)
                == total * math.comb(row["k"] + size - 1, size),
                "finite rank law",
            )


def check():
    if sys.version_info < (3, 11):
        raise SystemExit("Use Python 3.11 or newer for the study replays.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--also",
        action="append",
        type=Path,
        default=[],
        help="Additional checkout for rebuilding a companion dataset",
    )
    parser.add_argument(
        "--write",
        action="store_true",
        help="Refresh results for available sources after checking the underlying data",
    )
    args = parser.parse_args()
    payload = data("decision")
    jobs = {"campus": ("group_size.py", "results/triples.json", coverage)}
    require(sorted(payload) == sorted(jobs), "incomplete study")
    roots = [HERE.parent.parent] + [x.resolve() for x in args.also]
    for key, (script, source, guard) in jobs.items():
        local = [root for root in roots if (root / source).is_file()]
        for root in local:
            build = runpy.run_path(str(HERE / script))["build"]
            result = build(root)
            if args.write:
                payload[key] = result
            require(result == payload[key], key + " recomputation differs")
        guard(payload[key])
        print(
            key,
            "source replay and independent totals"
            if local
            else "companion totals only",
        )
    require((roots[0] / jobs["campus"][1]).is_file(), "primary raw archive required")
    for extra in roots[1:]:
        require(
            any((extra / s).is_file() for _, s, _ in jobs.values()),
            "unrecognized companion",
        )
    if args.write:
        (PUBLIC / "decision-data.js").write_text(
            "export const measurements = "
            + json.dumps(payload, separators=(",", ":"))
            + ";\n",
            encoding="utf-8",
        )


if __name__ == "__main__":
    check()

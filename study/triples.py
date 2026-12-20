"""Exact random-split analysis for simultaneous coverage at three new campuses."""

import argparse
import csv
import io
import json
import math
from collections import defaultdict
from functools import cache
from itertools import combinations
from statistics import fmean

from .evaluate import ROOT, Classroom, load_population
from .rosters import size_map
from .scaled_bands import variance_fit

SCALES = ("constant", "enrollment", "roster", "reported", "reported_count")
DESIGNS = ((5, 6), (5, 7), (4, 8), (3, 9))
OUT = ROOT / "results"


def joint_floor(m, k, h=3):
    """Chance that all h test ranks precede the kth calibration value, no ties."""
    if h < 1 or not 1 <= k <= m:
        raise ValueError("invalid rank or group size")
    return math.comb(k + h - 1, h) / math.comb(m + h, h)


@cache
def assignments(n, k):
    """Rank positions for test triples and the kth remaining score."""
    if not 1 <= k <= n - 3:
        raise ValueError("calibration order statistic unavailable")
    rows = []
    for test in combinations(range(n), 3):
        radius = k - 1
        for pos in test:
            if pos <= radius:
                radius += 1
        rows.append((*test, radius))
    return rows


def stats(fit, groups, others, sizes):
    """Fit only on fit. Return a score and average diameter per radius unit."""
    center = fmean(c.mean for c in fit)
    var, noise = variance_fit(fit, center)
    registered = [
        Classroom(
            c.site,
            c.course,
            c.format,
            sizes[c.site, c.course],
            c.mean * sizes[c.site, c.course],
        )
        for c in fit
    ]
    base, slope = variance_fit(registered, center)
    data = {key: [] for key in SCALES}
    for site in others:
        rows = groups[site]
        scales = [math.sqrt(max(1e-12, var + noise / c.n)) for c in rows]
        errors = [abs(c.mean - center) for c in rows]
        roster = math.sqrt(math.log2(2 * len(rows)))
        scaled = max(e / s for e, s in zip(errors, scales, strict=True))
        width = 2 * fmean(scales)
        data["constant"].append((max(errors), site, 2.0))
        data["enrollment"].append((scaled, site, width))
        data["roster"].append((scaled / roster, site, width * roster))
        sizes_here = [
            math.sqrt(max(1e-12, base + slope / sizes[c.site, c.course])) for c in rows
        ]
        peak = max(e / s for e, s in zip(errors, sizes_here, strict=True))
        diameter = 2 * fmean(sizes_here)
        data["reported"].append((peak, site, diameter))
        data["reported_count"].append((peak / roster, site, diameter * roster))
    return data


def accumulate(ordered, rank, counts, trios):
    # Enumerate every test triple once. Use a separate lookup for each size and
    # rank. Comparing to the actual score preserves coverage on a boundary tie.
    scores, ids, widths = zip(*ordered, strict=True)
    for a, b, c, r in assignments(len(ordered), rank):
        threshold = scores[r]
        triple = tuple(sorted((ids[a], ids[b], ids[c])))
        trios[triple][0] += int(scores[c] <= threshold)
        trios[triple][1] += threshold * (widths[a] + widths[b] + widths[c]) / 3
        for j in (a, b, c):
            row = counts[ids[j]]
            row[0] += 1
            row[1] += int(scores[j] <= threshold)
            row[2] += threshold * widths[j]


def evaluate(classes, population):
    groups = defaultdict(list)
    for c in classes:
        groups[c.site].append(c)
    sites = sorted(groups)
    if len(sites) != 15:
        raise ValueError("need fifteen campuses")
    sizes = size_map(classes)
    specs = [(f, k, s) for f, k in DESIGNS for s in SCALES]
    counts = {j: {i: [0, 0, 0.0] for i in sites} for j in specs}
    trios = {j: {tri: [0, 0.0] for tri in combinations(sites, 3)} for j in specs}
    for size in sorted({f for f, _ in DESIGNS}):
        for train in combinations(sites, size):
            fit = [c for s in train for c in groups[s]]
            rest = [s for s in sites if s not in train]
            for rule, rows in stats(fit, groups, rest, sizes).items():
                rows.sort()
                for f, k in DESIGNS:
                    if f == size:
                        key = (f, k, rule)
                        accumulate(rows, k, counts[key], trios[key])

    records, triples = [], []
    for key in specs:
        size, k, rule = key
        cal = 12 - size
        ways = math.comb(12, size)
        total = ways * math.comb(15, 3)
        site_rows = []
        for i, (trials, hits, widths) in counts[key].items():
            if trials != total // 5:
                raise ValueError("incomplete campus coverage ledger")
            site_rows.append(
                {
                    "site": i,
                    "courses": len(groups[i]),
                    "tests": trials,
                    "hits": hits,
                    "width": round(widths / trials, 9),
                }
            )
        joint = sum(t[0] for t in trios[key].values())
        hits = sum(t["hits"] for t in site_rows)
        if joint < round(total * joint_floor(cal, k)) or hits < round(
            3 * total * k / (cal + 1)
        ):
            raise ValueError("rank bound violation")
        paired = [0, 0, 0]
        for triple, (n, w) in trios[key].items():
            baseline = trios[(5, 6, rule)][triple][0]
            diff = n * math.comb(12, 5) - baseline * ways
            paired[0 if diff > 0 else 1 if diff == 0 else 2] += 1
            triples.append(
                {
                    "population": population,
                    "fit": size,
                    "rank": k,
                    "scale": rule,
                    "a": triple[0],
                    "b": triple[1],
                    "c": triple[2],
                    "assignments": ways,
                    "covered": n,
                    "width": round(w / ways, 9),
                }
            )
        width = math.fsum(row[1] for row in trios[key].values()) / total
        if abs(width - fmean(s["width"] for s in site_rows)) > 1e-8:
            raise ValueError("inconsistent weighting")
        records.append(
            {
                "population": population,
                "fit": size,
                "cal": cal,
                "rank": k,
                "scale": rule,
                "assignments": total,
                "joint_hits": joint,
                "site_hits": hits,
                "width": round(width, 9),
                "compared_to_original": paired,
                "sites": site_rows,
            }
        )
    return records, triples


def products():
    report = []
    out = io.StringIO()
    for unique in (False, True):
        rows, trios = evaluate(
            load_population(ROOT / "data/classes.csv", unique),
            "single" if unique else "all",
        )
        report.extend(rows)
        writer = csv.DictWriter(out, fieldnames=list(trios[0]), lineterminator="\n")
        if not unique:
            writer.writeheader()
        writer.writerows(trios)
    raw = json.dumps(report, separators=(",", ":"))
    return {
        OUT / "triples.csv": out.getvalue(),
        OUT / "triples.json": json.dumps(report, indent=2) + "\n",
        ROOT / "docs" / "triples-data.js": "window.triples = " + raw + ";\n",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for path, content in products().items():
        if args.write:
            path.write_text(content)
        elif path.read_text() != content:
            raise SystemExit(f"Reproduction mismatch at {path.name}")
        print("Rebuilt", path.name)


if __name__ == "__main__":
    main()

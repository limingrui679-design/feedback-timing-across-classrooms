"""Check the entire site ledger by counting calibration sets at each possible radius."""

import csv
import hashlib
import json
import math
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import fmean

BASE = Path(__file__).resolve().parents[1]


def require(test, message):
    if not test:
        raise ValueError(message)


def sizes_and_means(single):
    suffix = "_unique" if single else ""
    sizefile = BASE / "data/sizes.csv"
    require(
        hashlib.sha256(sizefile.read_bytes()).hexdigest()
        == "2e554ef9eab292cd4bfa04e210e232ae4d82f82227995556d80eca77f6b86251",
        "metadata hash",
    )
    with sizefile.open() as stream:
        sizes = {
            (int(r["site"]), r["course"]): int(r["class_size"])
            for r in csv.DictReader(stream)
        }
    table = defaultdict(list)
    with (BASE / "data/classes.csv").open() as stream:
        for row in csv.DictReader(stream):
            s = int(row["site"])
            n = int(row["n" + suffix])
            table[s].append(
                (float(row["total" + suffix]) / n, 1 / n, 1 / sizes[s, row["course"]])
            )
    return table


def fit_line(rows, center, col):
    """Solve the two-variable nonnegative regression by normal equations."""
    xs = [c[col] for c in rows]
    ys = [(c[0] - center) ** 2 for c in rows]
    xy = math.sumprod(xs, ys)
    xx = math.sumprod(xs, xs)
    sx, sy, n = math.fsum(xs), math.fsum(ys), len(rows)
    det = n * xx - sx * sx
    if max(xs) == min(xs):
        return sy / n, 0
    if xy * n <= sx * sy:
        return sy / n, 0
    if xx * sy <= sx * xy:
        return 0, xy / xx
    return (xx * sy - sx * xy) / det, (n * xy - sx * sy) / det


def radius_counts(n, k, i):
    # Fix site i in test. A different rank j supplies the kth calibration score
    # if k-1 smaller and m-k larger positions are in calibration. The other two
    # positions then join i in test. No test triple is generated in this check.
    m = n - 3
    for j in range(k - 1, k + 3):
        if i != j:
            yield (
                j,
                math.comb(j - int(i < j), k - 1)
                * math.comb(n - 1 - j - int(i > j), m - k),
            )


def check_sites(pop, records):
    groups = sizes_and_means(pop == "single")
    for f in (3, 4, 5):
        ranks = [6, 7] if f == 5 else [12 - f]
        n = 15 - f
        weights = {
            (k, i): list(radius_counts(n, k, i)) for k in ranks for i in range(n)
        }
        sums = defaultdict(lambda: [0, 0, 0.0])
        for training in combinations(sorted(groups), f):
            fit = [r for s in training for r in groups[s]]
            center = fmean(r[0] for r in fit)
            for col, scales in enumerate(
                (
                    ("constant",),
                    ("enrollment", "roster"),
                    ("reported", "reported_count"),
                )
            ):
                offset, slope = fit_line(fit, center, col) if col else (1, 0)
                scores = defaultdict(list)
                for s, rows in groups.items():
                    if s in training:
                        continue
                    base = [
                        math.sqrt(max(offset + slope * r[col], 1e-12)) for r in rows
                    ]
                    maximum = max(
                        abs(r[0] - center) / sd
                        for r, sd in zip(rows, base, strict=True)
                    )
                    for j, method in enumerate(scales):
                        adjustment = math.sqrt(1 + math.log2(len(rows))) if j else 1
                        scores[method].append(
                            (maximum / adjustment, s, fmean(base) * adjustment)
                        )
                for method, ordered in scores.items():
                    ordered.sort()
                    for i, (error, s, magnitude) in enumerate(ordered):
                        for rank in ranks:
                            total = sums[method, rank, s]
                            for j, mult in weights[rank, i]:
                                radius = ordered[j][0]
                                total[0] += mult
                                total[1] += mult * (error <= radius)
                                total[2] += mult * 2 * radius * magnitude
        for r in (
            row for row in records if row["population"] == pop and row["fit"] == f
        ):
            for item in r["sites"]:
                count, hits, width = sums[r["scale"], r["rank"], item["site"]]
                require(
                    (count, hits) == (item["tests"], item["hits"]),
                    "independent counts disagree",
                )
                require(
                    abs(width / count - item["width"]) < 1e-8,
                    "independent widths disagree",
                )


def main():
    records = json.loads((BASE / "results/triples.json").read_text())
    ledger = defaultdict(dict)
    with (BASE / "results/triples.csv").open() as stream:
        for r in csv.DictReader(stream):
            key = r["population"], int(r["fit"]), int(r["rank"]), r["scale"]
            sites = tuple(int(r[i]) for i in "abc")
            n = int(r["assignments"])
            require(
                sites not in ledger[key] and n == math.comb(12, key[1]),
                "test triple or split count",
            )
            ledger[key][sites] = (int(r["covered"]), n, float(r["width"]))
    require(len(ledger) == len(records) == 40, "incomplete report")
    for r in records:
        key = r["population"], r["fit"], r["rank"], r["scale"]
        data = ledger[key]
        require(data.keys() == set(combinations(range(1, 16), 3)), "triplet coverage")
        require(sum(v[0] for v in data.values()) == r["joint_hits"], "joint total")
        require(
            sum(v[1] for v in data.values()) == r["assignments"], "total assignments"
        )
        require(abs(fmean(v[2] for v in data.values()) - r["width"]) < 1e-8, "width")
        expected = math.comb(r["rank"] + 2, 3) * math.comb(15, r["fit"])
        require(
            r["joint_hits"] == expected, "unexpected joint count on these untied data"
        )
        comparison = [0, 0, 0]
        baseline = ledger[r["population"], 5, 6, r["scale"]]
        for triplet, (x, n, _) in data.items():
            y, m, _ = baseline[triplet]
            comparison[0 if x / n > y / m else 1 if x / n == y / m else 2] += 1
        require(comparison == r["compared_to_original"], "incorrect matched comparison")
    for pop in ("all", "single"):
        check_sites(pop, records)
    print(
        "Independent combinatorial check passed for 600 site rows and 18,200 triplet summaries."
    )


if __name__ == "__main__":
    main()

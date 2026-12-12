"""Fit a class-size scale on five campuses, calibrate on seven and test on three."""

import argparse
import csv
import io
import json
import math
from collections import defaultdict
from statistics import mean

from .bands import partition, radius
from .evaluate import ROOT, load_population


def variance_fit(classes, center):
    """Nonnegative intercept + slope / enrollment, fitted by exact constrained LS."""
    x = [1 / c.n for c in classes]
    y = [(c.mean - center) ** 2 for c in classes]
    xx = sum((v - mean(x)) ** 2 for v in x)
    scales = [
        (mean(y), 0),
        (0, sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x)),
    ]
    if xx:
        slope = sum((a - mean(x)) * (b - mean(y)) for a, b in zip(x, y)) / xx
        intercept = mean(y) - slope * mean(x)
        if min(slope, intercept) >= 0:
            scales.append((intercept, slope))
    return min(
        scales, key=lambda t: sum((b - t[0] - t[1] * a) ** 2 for a, b in zip(x, y))
    )


def compare(classes, seed, target=75):
    group = defaultdict(list)
    for c in classes:
        group[c.site].append(c)
    points = []
    for fold, (train, cal, test) in enumerate(partition(group, seed), 1):
        fit = [c for s in train for c in group[s]]
        center = mean(c.mean for c in fit)
        var, noise = variance_fit(fit, center)
        for scaled in (False, True):

            def scale(c, scaled=scaled, var=var, noise=noise):
                return math.sqrt(max(1e-12, var + noise / c.n)) if scaled else 1.0

            errors = [[abs(c.mean - center) / scale(c) for c in group[s]] for s in cal]
            for unit, scores in [
                ("Course", [v for g in errors for v in g]),
                ("Campus", [max(g) for g in errors]),
            ]:
                multiplier = radius(scores, target)
                for site in test:
                    for c in group[site]:
                        half = multiplier * scale(c)
                        miss = max(0.0, abs(c.mean - center) - half)
                        points.append(
                            dict(
                                site=site,
                                course=c.course,
                                n=c.n,
                                fold=fold,
                                unit=unit,
                                rule="Enrollment-scaled"
                                if scaled
                                else "Constant width",
                                target=target,
                                lower=center - half,
                                upper=center + half,
                                observed=c.mean,
                                covered=int(miss < 1e-12),
                                width=2 * half,
                                score=2 * half + 2 * miss / (1 - target / 100),
                            )
                        )
    return points


def summarize(points):
    rows = []
    methods = defaultdict(list)
    for r in points:
        methods[r["target"], r["unit"], r["rule"]].append(r)
    for (target, unit, rule), records in methods.items():
        sites = defaultdict(list)
        for r in records:
            sites[r["site"]].append(r)

        def campus_mean(metric, sites=sites):
            return mean(mean(r[metric] for r in group) for group in sites.values())

        rows.append(
            dict(
                target=target,
                unit=unit,
                rule=rule,
                covered=sum(r["covered"] for r in records),
                fully_covered=sum(all(r["covered"] for r in g) for g in sites.values()),
                score=round(campus_mean("score"), 6),
                width=round(campus_mean("width"), 6),
            )
        )
    return rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    check = p.parse_args().check
    classes = load_population(ROOT / "data/classes.csv", False)
    summaries = []
    primary = []
    for seed in range(31):
        points = [
            r
            for target in ((50, 75, 80) if seed == 0 else (75,))
            for r in compare(classes, seed, target)
        ]
        summaries.extend(dict(seed=seed, **r) for r in summarize(points))
        if seed == 0:
            primary = points

    def table(rows):
        stream = io.StringIO()
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return stream.getvalue()

    files = {
        "results/size-scale-splits.csv": table(summaries),
        "results/size-scale-courses.csv": table(primary),
        "docs/size-scale.json": json.dumps(
            {"rows": [r for r in summaries if r["seed"] == 0]}, indent=2
        )
        + "\n",
    }
    for name, content in files.items():
        path = ROOT / name
        if check:
            if path.read_text() != content:
                raise SystemExit("Rebuild mismatch: " + name)
        else:
            path.write_text(content)


if __name__ == "__main__":
    main()

"""Campus-held-out prediction bands for observed, standardized class contrasts."""

import argparse
import hashlib
import json
from collections import defaultdict
from math import inf
from statistics import mean

from .evaluate import ROOT, load_population, serialise

LEVELS = (50, 75, 80)


def partition(sites, seed):
    sites = sorted(
        sites,
        key=lambda s: hashlib.sha256(f"manyclasses-bands/{seed}/{s}".encode()).digest(),
    )
    if len(sites) != 15 or len(set(sites)) != 15:
        raise ValueError("This partition requires 15 distinct campuses")
    for offset in range(0, 15, 3):
        order = sites[offset:] + sites[:offset]
        yield order[10:], order[3:10], order[:3]


def radius(residuals, target):
    if not residuals or not 0 < target < 100:
        raise ValueError("Provide calibration scores and a target between 0 and 100")
    rank = ((len(residuals) + 1) * target + 99) // 100
    return sorted(residuals)[rank - 1] if rank <= len(residuals) else inf


def predict(classes, seed, levels):
    grouped = defaultdict(list)
    for c in classes:
        grouped[c.site].append(c)
    points = []
    for fold, (train, cal, test) in enumerate(partition(grouped, seed), 1):
        center = mean(c.mean for site in train for c in grouped[site])
        errors = [[abs(c.mean - center) for c in grouped[site]] for site in cal]
        alternatives = {
            "course": [v for group in errors for v in group],
            "campus": [max(group) for group in errors],
        }
        for method, scores in alternatives.items():
            for target in levels:
                r = radius(scores, target)
                for site in test:
                    for c in grouped[site]:
                        points.append(
                            {
                                "fold": fold,
                                "site": site,
                                "course": c.course,
                                "format": c.format,
                                "target": target,
                                "method": method,
                                "observed": c.mean,
                                "center": center,
                                "lower": center - r,
                                "upper": center + r,
                                "covered": int(abs(c.mean - center) <= r),
                            }
                        )
    return points


def summarise(points):
    groups = defaultdict(list)
    for p in points:
        groups[p["target"], p["method"]].append(p)
    for (target, method), rows in sorted(groups.items()):
        schools = defaultdict(list)
        for p in rows:
            schools[p["site"]].append(p)
        yield {
            "target": target,
            "method": method,
            "courses": len(rows),
            "campuses": len(schools),
            "covered_courses": sum(p["covered"] for p in rows),
            "covered_campuses": sum(
                all(p["covered"] for p in group) for group in schools.values()
            ),
            "mean_width": mean(
                group[0]["upper"] - group[0]["lower"] for group in schools.values()
            ),
        }


def outputs():
    primary, scores, splits = [], [], []
    for population in ("all", "single_course"):
        classes = load_population(
            ROOT / "data/classes.csv", population == "single_course"
        )
        for seed in range(31):
            points = predict(classes, seed, LEVELS if seed == 0 else (75,))
            rows = [
                dict(population=population, seed=seed, **s) for s in summarise(points)
            ]
            splits.extend(r for r in rows if r["target"] == 75)
            if seed == 0:
                primary.extend(dict(population=population, **p) for p in points)
                scores.extend(rows)
    results = ROOT / "results"
    for name, data in (
        ("bands", primary),
        ("band-summary", scores),
        ("band-splits", splits),
    ):
        yield results / (name + ".csv"), serialise(data)
    yield (
        ROOT / "docs/bands.json",
        json.dumps(
            {
                "points": [p for p in primary if p["population"] == "all"],
                "scores": [s for s in scores if s["population"] == "all"],
            },
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n",
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    for path, content in outputs():
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        elif path.read_bytes() != content.encode():
            raise SystemExit(f"{path.name}: expected reproducible output")
    print("Verified both populations, 31 campus partitions and the explorer data.")


if __name__ == "__main__":
    main()

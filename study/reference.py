"""Independently reconstruct the published tables from class aggregates using exact fractions."""

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]
STRENGTHS = ("0", "2", "5", "10", "inf")  # Increasing amount of pooling.


@dataclass(frozen=True)
class Course:
    site: str
    number: str
    feedback: str
    size: int
    total: Fraction

    @property
    def outcome(self):
        return self.total / self.size


def read_courses(path, sample):
    size, total = ("n", "total") if sample == "all" else ("n_unique", "total_unique")
    with path.open(newline="", encoding="utf8") as stream:
        return [
            Course(
                row["site"],
                row["course"],
                row["format"],
                int(row[size]),
                Fraction(row[total]),
            )
            for row in csv.DictReader(stream)
        ]


def enrollment_mean(courses):
    return sum(c.total for c in courses) / sum(c.size for c in courses)


def format_estimates(training, label):
    """Finite strengths are convex combinations of the format and whole-training means."""
    common = mean(c.outcome for c in training)
    group = [c.outcome for c in training if c.feedback == label]
    if not group:
        return dict.fromkeys(STRENGTHS, common)
    subgroup = mean(group)
    estimates = {"inf": common}
    for key in STRENGTHS[:-1]:
        weight = Fraction(len(group), len(group) + int(key))
        estimates[key] = weight * subgroup + (1 - weight) * common
    return estimates


def tune(training):
    # Each inner validation class contributes once. Each candidate is scored on identical rows.
    losses = {key: [] for key in STRENGTHS}
    for site in {c.site for c in training}:
        inner = [c for c in training if c.site != site]
        for c in training:
            if c.site != site:
                continue
            for key, predicted in format_estimates(inner, c.feedback).items():
                losses[key].append(abs(c.outcome - predicted))
    risks = {key: mean(values) for key, values in losses.items()}
    # Reversing the search returns the strongest member of an exact tie.
    best = min(reversed(STRENGTHS), key=risks.get)
    return risks, best


def omitted_range(values):
    means = [(sum(values) - val) / (len(values) - 1) for val in values]
    return min(means), max(means)


def reference(courses, sample):
    """Yield keyed expected records; no production code or saved predictions are inputs."""
    sites = sorted({c.site for c in courses})
    site_means = [mean(c.outcome for c in courses if c.site == site) for site in sites]
    site_mean = mean(site_means)
    for weighting, value in [
        ("site", site_mean),
        ("class", mean(c.outcome for c in courses)),
        ("enrollment", enrollment_mean(courses)),
    ]:
        yield "effects", (sample, weighting), {"mean": value}

    # Tabulated two-sided t critical values for 15 institutions, 14 degrees of freedom.
    if len(sites) != 15:
        raise ValueError("The published interval uses 15 institutions")
    se = stdev(site_means) / math.sqrt(len(sites))
    w95, w90 = 2.1447866879169273 * se, 1.7613101357748562 * se
    lo, hi = omitted_range(site_means)
    yield (
        "intervals",
        (sample,),
        {
            "n_sites": len(sites),
            "mean": site_mean,
            "se": se,
            "low95": site_mean - w95,
            "high95": site_mean + w95,
            "low90": site_mean - w90,
            "high90": site_mean + w90,
            "inside_margin_0_10": int(
                -0.10 < site_mean - w90 and site_mean + w90 < 0.10
            ),
            "omit_site_min": lo,
            "omit_site_max": hi,
        },
    )

    errors = defaultdict(lambda: defaultdict(list))
    for site in sites:
        training = [c for c in courses if c.site != site]
        risks, best = tune(training)
        for key, risk in risks.items():
            yield (
                "tuning",
                (sample, site, key),
                {
                    "mae": risk,
                    "validation_classes": len(training),
                    "selected": int(key == best),
                },
            )
        for c in courses:
            if c.site != site:
                continue
            estimates = format_estimates(training, c.feedback)
            candidates = {
                "zero": 0,
                "pooled_class": estimates["inf"],
                "pooled_enrollment": enrollment_mean(training),
                "format_only": estimates["0"],
                "format_shrinkage": estimates[best],
            }
            for method, prediction in candidates.items():
                error = abs(c.outcome - prediction)
                errors[method][site].append(error)
                yield (
                    "predictions",
                    (sample, site, c.number, method),
                    {
                        "format": c.feedback,
                        "observed": c.outcome,
                        "predicted": prediction,
                        "absolute_error": error,
                        "lambda": best if method == "format_shrinkage" else "",
                    },
                )
    zero = mean(e for vals in errors["zero"].values() for e in vals)
    for method, grouped in errors.items():
        all_errors = [e for vals in grouped.values() for e in vals]
        mae = mean(all_errors)
        yield (
            "metrics",
            (sample, method),
            {
                "courses": len(all_errors),
                "mae": mae,
                "rmse": math.sqrt(mean(e**2 for e in all_errors)),
                "site_mae": mean(mean(group) for group in grouped.values()),
                "mae_ratio_to_zero": mae / zero,
            },
        )
    deltas = []
    for site in sites:
        paired = [
            a - b
            for a, b in zip(
                errors["format_shrinkage"][site], errors["zero"][site], strict=True
            )
        ]
        delta = mean(paired)
        deltas.append(delta)
        yield (
            "site-comparison",
            (sample, site),
            {"courses": len(paired), "delta_mae": delta},
        )
    lo, hi = omitted_range(deltas)
    yield (
        "robustness",
        (sample,),
        {
            "better_sites": sum(d < 0 for d in deltas),
            "tied_sites": deltas.count(0),
            "sites": len(sites),
            "equal_site_delta_mae": mean(deltas),
            "omit_site_min": lo,
            "omit_site_max": hi,
        },
    )


KEYS = {
    "effects": ("population", "weighting"),
    "intervals": ("population",),
    "predictions": ("population", "site", "course", "method"),
    "tuning": ("population", "held_out_site", "strength"),
    "metrics": ("population", "method"),
    "site-comparison": ("population", "site"),
    "robustness": ("population",),
}


def verify(data, results):
    published = {}
    for name, columns in KEYS.items():
        rows = {}
        with (results / f"{name}.csv").open(newline="", encoding="utf8") as stream:
            for row in csv.DictReader(stream):
                key = tuple(row[col] for col in columns)
                if key in rows:
                    raise ValueError(f"{name}: duplicate {key}")
                rows[key] = row
        published[name] = rows
    counts = defaultdict(int)
    for sample in ("all", "single_course"):
        for name, key, expected in reference(read_courses(data, sample), sample):
            row = published[name].pop(key, None)
            if row is None:
                raise ValueError(f"{name}: missing {key}")
            for field, value in expected.items():
                raw = row[field]
                matches = (
                    raw == value
                    if isinstance(value, str)
                    else math.isclose(
                        float(raw), float(value), abs_tol=2e-11, rel_tol=0
                    )
                )
                if not matches:
                    raise ValueError(
                        f"{name} {key} {field}: found {raw}, expected {value}"
                    )
            counts[name] += 1
    for name, rows in published.items():
        if rows:
            raise ValueError(f"{name}: unexpected rows: {next(iter(rows))}")
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data/classes.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    counts = verify(args.data, args.results)
    print(
        f"Independent audit verified {counts['predictions']} predictions, {counts['tuning']} tuning records and all seven tables."
    )


if __name__ == "__main__":
    main()

"""Predict observed classroom feedback contrasts in entirely held-out institutions."""

import argparse
import csv
import io
import math
import statistics as st
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GRID = (math.inf, 10, 5, 2, 0)  # Strongest pooling first for numerical ties.
METHODS = (
    "zero",
    "pooled_class",
    "pooled_enrollment",
    "format_only",
    "format_shrinkage",
)
TOL = 1e-12


@dataclass(frozen=True)
class Classroom:
    site: int
    course: int
    format: str
    n: int
    total: float

    @property
    def mean(self):
        return self.total / self.n


def load_population(source, unique):
    suffix = "_unique" if unique else ""
    with source.open(newline="") as stream:
        rows = [
            Classroom(
                int(r["site"]),
                int(r["course"]),
                r["format"],
                int(r["n" + suffix]),
                float(r["total" + suffix]),
            )
            for r in csv.DictReader(stream)
        ]
    if len({r.course for r in rows}) != len(rows):
        raise ValueError("Duplicate course identifier")
    if any(r.n <= 0 or not math.isfinite(r.total) or not r.format for r in rows):
        raise ValueError("Invalid class aggregate")
    return rows


def site_folds(classes):
    for site in sorted({r.site for r in classes}):
        yield (
            site,
            [r for r in classes if r.site != site],
            [r for r in classes if r.site == site],
        )


class TrainingMeans:
    def __init__(self, classes):
        self.pooled = st.mean(r.mean for r in classes)
        self.weighted = sum(r.total for r in classes) / sum(r.n for r in classes)
        self.formats = defaultdict(list)
        for r in classes:
            self.formats[r.format].append(r.mean)

    def shrink(self, feedback_format, strength):
        means = self.formats.get(feedback_format)
        if not means or math.isinf(strength):
            return self.pooled
        return (sum(means) + strength * self.pooled) / (len(means) + strength)


def tune(classes):
    errors = {strength: [] for strength in GRID}
    for _, train, validation in site_folds(classes):
        group = TrainingMeans(train)
        for strength in GRID:
            errors[strength].extend(
                abs(r.mean - group.shrink(r.format, strength)) for r in validation
            )
    losses = {k: st.mean(e) for k, e in errors.items()}
    best = min(losses.values())
    return next(k for k in GRID if losses[k] <= best + TOL), losses


def predict(classes, population):
    predictions, inner = [], []
    for site, train, test in site_folds(classes):
        strength, losses = tune(train)
        group = TrainingMeans(train)
        for k, loss in losses.items():
            inner.append(
                {
                    "population": population,
                    "held_out_site": site,
                    "strength": k,
                    "validation_classes": len(train),
                    "mae": loss,
                    "selected": int(k == strength),
                }
            )
        for r in test:
            forecasts = (
                0.0,
                group.pooled,
                group.weighted,
                group.shrink(r.format, 0),
                group.shrink(r.format, strength),
            )
            for method, pred in zip(METHODS, forecasts):
                row = {
                    "population": population,
                    "site": site,
                    "course": r.course,
                    "format": r.format,
                    "method": method,
                    "observed": r.mean,
                    "predicted": pred,
                    "absolute_error": abs(r.mean - pred),
                }
                row["lambda"] = strength if method == "format_shrinkage" else ""
                predictions.append(row)
    return predictions, inner


def omit_one(means):
    return [st.mean(means[:i] + means[i + 1 :]) for i in range(len(means))]


def describe(classes, population):
    campus = [st.mean(r.mean for r in group) for _, _, group in site_folds(classes)]
    if len(campus) != 15:
        raise ValueError(
            "Published Student t critical values use 14 degrees of freedom"
        )
    estimates = {
        "enrollment": sum(r.total for r in classes) / sum(r.n for r in classes),
        "class": st.mean(r.mean for r in classes),
        "site": st.mean(campus),
    }
    effects = [
        {"population": population, "weighting": k, "mean": v}
        for k, v in estimates.items()
    ]
    avg = estimates["site"]
    se = st.stdev(campus) / math.sqrt(len(campus))
    ci90 = 1.7613101357748562 * se
    ci95 = 2.1447866879169273 * se
    deleted = omit_one(campus)
    uncertainty = {
        "population": population,
        "n_sites": len(campus),
        "mean": avg,
        "se": se,
        "low95": avg - ci95,
        "high95": avg + ci95,
        "low90": avg - ci90,
        "high90": avg + ci90,
        "inside_margin_0_10": int(abs(avg) + ci90 < 0.10),
        "omit_site_min": min(deleted),
        "omit_site_max": max(deleted),
    }
    return effects, uncertainty


def score(predictions, population):
    by_method = defaultdict(list)
    by_pair = defaultdict(dict)
    for row in predictions:
        by_method[row["method"]].append(row)
        by_pair[row["site"], row["course"]][row["method"]] = row["absolute_error"]
    baseline = st.mean(r["absolute_error"] for r in by_method["zero"])
    scores = []
    for method in METHODS:
        rows = by_method[method]
        by_site = defaultdict(list)
        for r in rows:
            by_site[r["site"]].append(r["absolute_error"])
        mae = st.mean(r["absolute_error"] for r in rows)
        scores.append(
            {
                "population": population,
                "method": method,
                "courses": len(rows),
                "mae": mae,
                "rmse": math.sqrt(st.mean(r["absolute_error"] ** 2 for r in rows)),
                "site_mae": st.mean(st.mean(g) for g in by_site.values()),
                "mae_ratio_to_zero": mae / baseline if baseline else "",
            }
        )
    site_deltas = defaultdict(list)
    for (site, _), pair in by_pair.items():
        site_deltas[site].append(pair["format_shrinkage"] - pair["zero"])
    pairs = [
        {
            "population": population,
            "site": site,
            "courses": len(d),
            "delta_mae": st.mean(d),
        }
        for site, d in sorted(site_deltas.items())
    ]
    deltas = [r["delta_mae"] for r in pairs]
    deleted = omit_one(deltas)
    sensitivity = {
        "population": population,
        "better_sites": sum(v < -TOL for v in deltas),
        "tied_sites": sum(abs(v) <= TOL for v in deltas),
        "sites": len(deltas),
        "equal_site_delta_mae": st.mean(deltas),
        "omit_site_min": min(deleted),
        "omit_site_max": max(deleted),
    }
    return scores, pairs, sensitivity


def evaluate(source):
    tables = defaultdict(list)
    for pop in ("all", "single_course"):
        courses = load_population(source, unique=pop == "single_course")
        p, t = predict(courses, pop)
        e, u = describe(courses, pop)
        s, pairs, robustness = score(p, pop)
        for name, rows in (
            ("predictions", p),
            ("tuning", t),
            ("effects", e),
            ("intervals", [u]),
            ("metrics", s),
            ("site-comparison", pairs),
            ("robustness", [robustness]),
        ):
            tables[name].extend(rows)
    return tables


def serialise(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                key: format(val, ".12f") if isinstance(val, float) else val
                for key, val in row.items()
            }
        )
    return buf.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write", action="store_true", help="regenerate the committed results"
    )
    args = parser.parse_args()
    tables = evaluate(ROOT / "data/classes.csv")
    for name, rows in tables.items():
        path = ROOT / "results" / (name + ".csv")
        content = serialise(rows)
        if args.write:
            path.write_text(content)
        elif not path.is_file() or path.read_bytes() != content.encode():
            raise SystemExit(f"Output differs: {path.name}")
    print(
        f"Verified {len(tables['predictions'])} course forecasts and {len(tables['tuning'])} tuning scores."
    )
    print(serialise(tables["metrics"]).rstrip())


if __name__ == "__main__":
    main()

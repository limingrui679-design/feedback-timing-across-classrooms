"""Assess the stability of October-cohort forecasts in public OULAD data."""

import argparse
import csv
import hashlib
import io
import json
import urllib.request
from collections import Counter, defaultdict, namedtuple
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
SOURCE = "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip"
SHA = "f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4"
Row = namedtuple("Row", "module days label")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def cohort(raw):
    require(hashlib.sha256(raw).hexdigest() == SHA, "OULAD archive SHA-256")
    z = ZipFile(io.BytesIO(raw))

    def records(name):
        with z.open(name + ".csv") as f:
            yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline=""))

    def key(x):
        return x["code_presentation"], x["code_module"], x["id_student"]

    labels = {key(x): x["final_result"] for x in records("studentInfo")}
    reg = {
        key(x): (x["date_registration"], x["date_unregistration"])
        for x in records("studentRegistration")
    }
    require(len(labels) == 32593 and reg.keys() == labels.keys(), "registration join")
    require(
        set(labels.values()) == {"Distinction", "Pass", "Withdrawn", "Fail"},
        "outcome labels",
    )
    # Select the earliest eligible October record, then module code for same-term ties.
    seen = set()
    chosen = {}
    flow = Counter()
    for k in sorted(reg):
        term, module, person = k
        if term not in ("2013J", "2014J"):
            continue
        flow["october_records"] += 1
        start, end = reg[k]
        if start == "?" or int(start) > 27:
            flow["no_registration_by_day27"] += 1
            continue
        if end != "?" and int(end) <= 27:
            flow["already_left_by_day27"] += 1
            continue
        if person in seen:
            flow["repeat_eligible_records_removed"] += 1
            continue
        seen.add(person)
        chosen[k] = set()
    with z.open("studentVle.csv") as f:
        rows = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
        require(
            next(rows)
            == [
                "code_module",
                "code_presentation",
                "id_student",
                "id_site",
                "date",
                "sum_click",
            ],
            "VLE schema",
        )
        for j, (module, term, person, _, day, clicks) in enumerate(rows, 1):
            if term.endswith("J") and 0 <= int(day) <= 27 and int(clicks) > 0:
                k = (term, module, person)
                if k in chosen:
                    chosen[k].add(int(day))
    flow["interaction_rows_scanned"] = j
    flow["unique_people"] = len(chosen)
    flow["no_recorded_active_day"] = sum(not days for days in chosen.values())
    fold = defaultdict(list)
    for k, days in chosen.items():
        term, module, person = k
        bucket = (
            int(hashlib.sha256(("oulad-v1/" + person).encode()).hexdigest(), 16) % 3
        )
        split = ("calibration" if bucket == 0 else "fit") if term == "2013J" else "test"
        fold[split].append(
            Row(module, len(days), int(labels[k] in {"Withdrawn", "Fail"}))
        )
    require(
        sum(map(len, fold.values())) == len(seen)
        and flow["october_records"]
        == len(seen)
        + sum(
            flow[k]
            for k in (
                "no_registration_by_day27",
                "already_left_by_day27",
                "repeat_eligible_records_removed",
            )
        ),
        "cohort accounting",
    )
    return fold, dict(flow)


def fit_predictor(train):
    # A zero-day band, then groups of seven active days.
    def band(x):
        return (x.days + 6) // 7

    count = Counter()
    events = Counter()
    for x in train:
        for key in [band(x), (band(x), x.module)]:
            count[key] += 1
            events[key] += x.label

    def risk(x, strength=None):
        b = band(x)
        pooled = (events[b] + 1) / (count[b] + 2)
        if strength is None:
            return pooled
        key = (b, x.module)
        return (events[key] + strength * pooled) / (count[key] + strength)

    return risk


def metrics(rows, score):
    pairs = sorted((score(x), x.label) for x in rows)
    n = len(rows)
    y = sum(x.label for x in rows)
    require(0 < y < n and all(0 <= v <= 1 for v, _ in pairs), "invalid scale")
    residual = Counter()
    # Rank statistic with exact tie handling.
    negatives = 0
    wins = 0
    grouped = defaultdict(list)
    for p, t in pairs:
        grouped[p].append(t)
        residual[min(9, int(10 * p))] += p - t
    for tied in grouped.values():
        pos = sum(tied)
        neg = len(tied) - pos
        wins += pos * (negatives + neg / 2)
        negatives += neg
    return {
        "n": n,
        "events": y,
        "rate_pct": round(100 * y / n, 4),
        "forecast_pct": round(100 * mean(p for p, t in pairs), 4),
        "bias_pp": round(100 * mean(p - t for p, t in pairs), 4),
        "brier": round(mean((p - t) ** 2 for p, t in pairs), 6),
        "auc": round(wins / (y * (n - y)), 5),
        "ece10_pp": round(100 * sum(map(abs, residual.values())) / n, 4),
    }


def compare(folds, flow):
    fit, cal, test = (folds[name] for name in ["fit", "calibration", "test"])
    source = fit + cal
    modules = sorted({x.module for x in fit})
    require(
        len(modules) == 6 and {x.module for x in test} - set(modules) == {"CCC"},
        "module cohorts",
    )
    predict = fit_predictor(fit)
    base = mean(x.label for x in fit)
    # Brier selection on the earlier cohort only. Never refit using the later one.
    tuning = [
        (strength, mean((predict(x, strength) - x.label) ** 2 for x in cal))
        for strength in [1, 5, 25, 125, 625, None]
    ]
    selected = min(tuning, key=lambda pair: pair[1])[0]
    models = {
        "constant": lambda x: base,
        "pooled": predict,
        "calibrated": lambda x: predict(x, selected),
    }

    def report(rows):
        return {name: metrics(rows, fn) for name, fn in models.items()}

    common = [x for x in test if x.module in modules]
    new = [x for x in test if x.module not in modules]
    by_module = {}

    def rate(rows):
        return mean(x.label for x in rows)

    standardized = 0
    weights = 0
    for m in modules:
        old = [x for x in source if x.module == m]
        now = [x for x in common if x.module == m]
        standardized += len(old) / len(source) * rate(now)
        weights += len(old) / len(source)
        by_module[m] = {
            "earlier_n": len(old),
            "earlier_events": sum(x.label for x in old),
            "earlier_rate_pct": round(100 * rate(old), 4),
            "later": metrics(now, models["calibrated"]),
        }
    require(abs(weights - 1) < 1e-10, "weight mass")

    # Compare paired Brier losses on the same test records, leaving each
    # shared module out of scoring in turn. The fitted lookup stays fixed.
    def difference(rows):
        return round(
            mean(
                (predict(x, selected) - x.label) ** 2 - (predict(x) - x.label) ** 2
                for x in rows
            ),
            6,
        )

    paired = {
        "delta_brier": difference(common),
        "omit_module": {
            m: difference([x for x in common if x.module != m]) for m in modules
        },
    }
    mix = {
        "earlier_pct": round(100 * rate(source), 4),
        "later_pct": round(100 * rate(common), 4),
        "later_standardized_pct": round(100 * standardized, 4),
        "raw_change_pp": round(100 * (rate(common) - rate(source)), 4),
        "within_pp": round(100 * (standardized - rate(source)), 4),
        "mix_pp": round(100 * (rate(common) - standardized), 4),
    }
    return {
        "source": SOURCE,
        "sha256": SHA,
        "flow": flow,
        "fit_n": len(fit),
        "calibration_n": len(cal),
        "test_n": len(test),
        "tuning": [{"strength": s, "brier": round(loss, 6)} for s, loss in tuning],
        "selected_strength": selected,
        "calibration": report(cal),
        "common": report(common),
        "new_module": report(new),
        "mix": mix,
        "paired": paired,
        "by_module": by_module,
    }


def checks():
    rows = [Row("A", 0, 1), Row("B", 14, 0)]
    require(
        metrics(rows, lambda x: x.label)["auc"] == 1
        and metrics(rows, lambda x: 0.5)["auc"] == 0.5,
        "tie audit",
    )
    model = fit_predictor(rows)
    require(
        model(Row("C", 14, 1), 5) == model(Row("C", 14, 0)), "unseen module fallback"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, help="Use an already downloaded UCI zip")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    checks()
    if args.archive:
        raw = args.archive.read_bytes()
    else:
        with urllib.request.urlopen(SOURCE, timeout=300) as f:
            raw = f.read()
    out = compare(*cohort(raw))
    dest = HERE / "results.json"
    if args.check:
        require(json.loads(dest.read_text()) == out, "result drift")
    else:
        dest.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out))

"""Freeze rule tables on older courses, then test on later, unseen courses."""

import argparse
import hashlib
import json
from calendar import monthrange
from collections import Counter, defaultdict
from datetime import date, timedelta
from math import fsum
from pathlib import Path
from statistics import mean
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/forward.json"
DIGEST = "8c9337b118a7c3e10582422b039c80f907190883a34927781d7808a1f49409e8"
WEIGHT = 25
BUFFER = 30
CELLS = [(b, d) for b in range(1, 5) for d in range(7 * (b - 1), 28)]
REFERENCES = ("volume", "recency", "day")


class Cell(NamedTuple):
    course: str
    start: str
    band: int
    last_day: int
    active: int
    inactive: int

    @property
    def n(self):
        return self.active + self.inactive

    @property
    def key(self):
        return self.band, self.last_day


def load():
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("source mismatch")
    tables = json.loads(raw)
    result = {}
    for name, t in tables.items():
        rows = [Cell(*a) for a in t["rows"]]
        if (
            len({r[:4] for r in rows}) != len(rows)
            or sum(r.n for r in rows) != t["learners"]
        ):
            raise ValueError("invalid learner totals")
        if any(
            r.key not in CELLS or min(r.active, r.inactive) < 0 or not r.n for r in rows
        ):
            raise ValueError("invalid cell")
        result[name] = rows
    return result


def bounds(start):
    # OU publishes February and October codes. No exact day is imputed.
    if len(start) == 5:
        year = int(start[:4])
        month = {"B": 2, "J": 10}[start[4]]
        return date(year, month, 1), date(year, month, monthrange(year, month)[1])
    day = date.fromisoformat(start)
    return day, day


def guard(train, target):
    if (
        not train
        or not target
        or {a.course for a in train} & {a.course for a in target}
    ):
        raise ValueError("empty split or shared course")
    end = max(bounds(a.start)[1] for a in train) + timedelta(days=40)
    begin = min(bounds(a.start)[0] for a in target)
    if (begin - end).days < BUFFER:
        raise ValueError("training outcomes too recent")
    return {
        "outcomes_closed_by": end.isoformat(),
        "first_possible_target_start": begin.isoformat(),
        "days_apart": (begin - end).days,
    }


def rate(rows):
    return (sum(r.inactive for r in rows) + 1) / (sum(r.n for r in rows) + 2)


def fit(train, weight=WEIGHT):
    if not train or weight <= 0:
        raise ValueError("missing training or invalid weight")
    total, events = Counter(), Counter()
    for r in train:
        week = r.last_day // 7
        for key in (
            ("days", r.band),
            ("week", week),
            ("day", r.last_day),
            (r.band, week),
        ):
            total[key] += r.n
            events[key] += r.inactive
    days, week, day, joint = {}, {}, {}, {}
    for key in CELLS:
        b, d = key
        w = d // 7
        days[key] = (events["days", b] + 1) / (total["days", b] + 2)
        week[key] = (events["week", w] + 1) / (total["week", w] + 2)
        day[key] = (events["day", d] + 1) / (total["day", d] + 2)
        joint[key] = (events[b, w] + weight * week[key]) / (total[b, w] + weight)
    return {"volume": days, "recency": week, "day": day, "joint": joint}


def shift(table, source, local):
    """Change prior odds with two historical base rates only."""
    factor = (rate(local) / (1 - rate(local))) / (rate(source) / (1 - rate(source)))
    return {k: p * factor / (1 - p + p * factor) for k, p in table.items()}


def policies(train, test, foreign=None):
    guard(train, test)
    rules = fit(train)
    if foreign is not None:
        guard(foreign, test)
        rules["foreign"] = fit(foreign)["joint"]
        rules["foreign_shifted"] = shift(rules["foreign"], foreign, train)
    return rules


def size(rows):
    return sum(r.n for r in rows)


def loss(rows, probs):
    return fsum(
        r.active * probs[r.key] ** 2 + r.inactive * (1 - probs[r.key]) ** 2
        for r in rows
    ) / size(rows)


def gap(rows, probs):
    return 100 * fsum(r.n * probs[r.key] - r.inactive for r in rows) / size(rows)


def delta(rows, model, reference):
    return 1000 * (loss(rows, reference) - loss(rows, model))


def score(rows, rules):
    result = []
    groups = defaultdict(list)
    for r in rows:
        groups[r.course, r.start].append(r)
    for (c, t), part in sorted(groups.items()):
        result.append(
            {
                "course": c,
                "start": t,
                "n": size(part),
                "events": sum(r.inactive for r in part),
                "brier": {m: loss(part, p) for m, p in rules.items()},
                "signed_gap_pp": {m: gap(part, p) for m, p in rules.items()},
            }
        )
    summary = {}
    for m, p in rules.items():
        summary[m] = {
            "brier": loss(rows, p),
            "gain_per_1000_vs_volume": delta(rows, p, rules["volume"]),
            "signed_gap_pp": gap(rows, p),
            "mean_abs_course_gap_pp": fsum(
                a["n"] * abs(a["signed_gap_pp"][m]) for a in result
            )
            / size(rows),
        }
    paired = {}
    for ref in REFERENCES:

        def gains(a, ref=ref):
            return 1000 * (a["brier"][ref] - a["brier"]["joint"])

        paired[ref] = {
            "gain_per_1000": delta(rows, rules["joint"], rules[ref]),
            "equal_course_gain_per_1000": mean(gains(a) for a in result),
            "lower_loss": sum(gains(a) > 0 for a in result),
            "ties": sum(gains(a) == 0 for a in result),
            "smaller_gap": sum(
                abs(a["signed_gap_pp"]["joint"]) < abs(a["signed_gap_pp"][ref])
                for a in result
            ),
        }
    return {
        "test": size(rows),
        "events": sum(r.inactive for r in rows),
        "summary": summary,
        "joint_vs": paired,
        "cohorts": result,
    }


def evaluate(train, test, foreign=None):
    rules = policies(train, test, foreign)
    ledger = score(test, rules)
    ledger.update(
        train=size(train),
        calendar=guard(train, test),
        train_events=sum(r.inactive for r in train),
    )
    if foreign is not None:
        ledger.update(
            foreign_train=size(foreign),
            foreign_calendar=guard(foreign, test),
            foreign_events=sum(r.inactive for r in foreign),
        )
    return ledger


def delete_dates(train, test):
    # A date is a block. Remove all same-start courses, including when refitting.
    result = {}
    for which, rows in (("training", train), ("test", test)):
        folds = {}
        for omit in sorted({r.start for r in rows}):
            src = [r for r in train if which != "training" or r.start != omit]
            dest = [r for r in test if which != "test" or r.start != omit]
            p = policies(src, dest)
            folds[omit] = {m: delta(dest, p["joint"], p[m]) for m in REFERENCES}
        result[which] = folds
    return result


def rounded(value):
    if isinstance(value, float):
        return round(value, 9)
    if isinstance(value, list):
        return [rounded(v) for v in value]
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    return value


def run(data):
    x, ou = data["XuetangX"], data["OU"]
    early = [r for r in x if r.start < "2014-02-01"]
    late = [r for r in x if r.start >= "2014-02-01"]
    past = [r for r in ou if r.start.startswith("2013")]
    later = [r for r in ou if r.start.startswith("2014")]
    novel = [r for r in later if r.course == "CCC"]
    if len({r.course for r in early}) != 13 or len({r.course for r in late}) != 26:
        raise ValueError("unexpected XuetangX split")
    # January XuetangX labels mature after February's OU intake begins.
    october = [r for r in novel if r.start == "2014J"]
    sensitivity = {}
    for course in sorted({r.course for r in past}):
        train = [r for r in past if r.course != course]
        target = [r for r in later if r.course == course]
        sensitivity[course] = evaluate(train, target)
    return rounded(
        {
            "xuetang": evaluate(early, late, past),
            "xuetang_delete_start": delete_dates(early, late),
            "ou_new_module": evaluate(past, novel),
            "ou_october_only": evaluate(past, october, early),
            "ou_exclude_prior_module": sensitivity,
            "shrinkage_sensitivity": {
                source: {
                    str(w): delta(target, fit(train, w)["joint"], fit(train)["recency"])
                    for w in (5, 25, 100)
                }
                for source, train, target in (
                    ("XuetangX", early, late),
                    ("OU", past, novel),
                )
            },
        }
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    out = ROOT / "results/forward.json"
    report = run(load())
    if args.check:
        if report != json.loads(out.read_text()):
            raise ValueError("future-course results changed")
    else:
        out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for key in ("xuetang", "ou_new_module", "ou_october_only"):
        r = report[key]
        print(key, r["train"], r["test"], r["joint_vs"]["recency"]["gain_per_1000"])


if __name__ == "__main__":
    main()

"""Year-forward transfer of day-27 completion forecasts across two OU intakes."""

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, variance
from urllib.request import urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
URL = "https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip"
SHA = "f2ed1902616c1fe8d2824d872c0b7d2d72be435bf0124d077044fe4be2c6d3e4"


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def study(archive):
    def rows(name):
        with archive.open(name + ".csv") as f:
            yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", newline=""))

    def key(row):
        return row["code_presentation"], row["code_module"], row["id_student"]

    y = {key(r): r["final_result"] for r in rows("studentInfo")}
    enroll = {
        key(r): (r["date_registration"], r["date_unregistration"])
        for r in rows("studentRegistration")
    }
    check(len(enroll) == 32593 and enroll.keys() == y.keys(), "join")
    check(set(y.values()) == {"Distinction", "Pass", "Withdrawn", "Fail"}, "outcomes")
    used = set()
    flow = Counter()
    seen = {}
    for k in sorted(enroll):
        # Same tie rule in all four terms. Each learner can enter only once.
        start, stop = enroll[k]
        if start == "?" or int(start) > 27:
            flow["registered_late_or_unknown"] += 1
        elif stop != "?" and int(stop) <= 27:
            flow["left_by_27"] += 1
        elif k[2] in used:
            flow["repeat"] += 1
        else:
            seen[k] = set()
            used.add(k[2])
    check(sum(flow.values()) + len(seen) == len(enroll) == 32593, "accounting")
    flow["unique_students"] = len(used)
    with archive.open("studentVle.csv") as f:
        it = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
        check(
            next(it)
            == [
                "code_module",
                "code_presentation",
                "id_student",
                "id_site",
                "date",
                "sum_click",
            ],
            "columns",
        )
        for i, (c, t, p, _, d, clicks) in enumerate(it, 1):
            if 0 <= int(d) <= 27 and int(clicks) > 0 and (t, c, p) in seen:
                seen[t, c, p].add(int(d))
        flow["interactions_scanned"] = i
    terms = defaultdict(list)
    for (t, c, p), ds in seen.items():
        terms[t].append(
            (c, (len(ds) + 6) // 7, int(y[t, c, p] in {"Fail", "Withdrawn"}))
        )
    check(len(used) == len(seen) and len(terms) == 4, "no overlap")
    return terms, dict(flow)


def compare(train, test, strength):
    # Fit using the previous year's corresponding intake only.
    n, events = Counter(), Counter()
    for c, b, y in train:
        for k in [b, (c, b)]:
            n[k] += 1
            events[k] += y
    by = defaultdict(list)
    for c, b, y in test:
        p = (events[b] + 1) / (n[b] + 2)
        q = (events[c, b] + strength * p) / (n[c, b] + strength) if n[c, b] else p
        by[c].append((p, q, y, n[c, b] == 0))
    results = {}
    for course, obs in sorted(by.items()):
        # Paired loss difference. Also verify the factored expression independently.
        x = [1000 * (p - q) * (p + q - 2 * y) for p, q, y, _ in obs]
        base, local = (mean((v[i] - v[2]) ** 2 for v in obs) for i in (0, 1))
        check(
            abs(mean(x) - 1000 * (base - local)) < 1e-9 and len(x) > 1,
            "paired score identity",
        )
        gap = mean((v[1] - v[2]) * 100 for v in obs)
        m = len(obs)
        results[course] = {
            "train": sum(c == course for c, _, _ in train),
            "test": m,
            "events": sum(v[2] for v in obs),
            "fallback": sum(v[3] for v in obs),
            "pooled": round(base, 8),
            "context": round(local, 8),
            "gap_pp": round(gap, 4),
            "gain": mean(x),
            "se2": variance(x) / m,
        }
    repeated = [r for r in results.values() if r["train"]]
    check(
        all(
            r["train"] or (r["test"] == r["fallback"] and r["gain"] == 0)
            for r in results.values()
        ),
        "new course fallback",
    )
    main = sum(r["test"] for r in repeated)
    avg = sum(r["gain"] * r["test"] / main for r in repeated)
    se = math.sqrt(sum(r["se2"] * (r["test"] / main) ** 2 for r in repeated))
    lo, hi = avg - 1.96 * se, avg + 1.96 * se
    for r in results.values():
        s = 1.96 * math.sqrt(r.pop("se2"))
        r["interval"] = [round(r["gain"] + z * s, 3) for z in (-1, 1)]
        r["gain"] = round(r["gain"], 5)
    return {
        "train": len(train),
        "test": len(test),
        "matched": main,
        "gain": round(avg, 5),
        "interval": [round(lo, 3), round(hi, 3)],
        "equal_course": round(mean(r["gain"] for r in repeated), 5),
        "by_course": results,
    }


def run(raw):
    check(hashlib.sha256(raw).hexdigest() == SHA, "unexpected OULAD archive")
    with ZipFile(io.BytesIO(raw)) as z:
        terms, flow = study(z)
    studies = {}
    rows = []
    for code, label in [("B", "Feb"), ("J", "Oct")]:
        fits = {
            str(s): compare(terms["2013" + code], terms["2014" + code], s)
            for s in [25, 5, 100]
        }
        studies[label] = fits
        for c, x in fits["25"]["by_course"].items():
            if x["train"]:
                rows.append(
                    [
                        label + " · " + c,
                        x["gain"],
                        f"{x['test']:,} learners · forecast gap {x['gap_pp']:+.1f} pp · 95% CI {x['interval'][0]:.1f} to {x['interval'][1]:.1f}",
                    ]
                )

    count = sum(d["25"]["matched"] for d in studies.values())
    good = sum(x[1] > 0 for x in rows)
    return {
        "title": "Does knowing the course improve a four-week forecast?",
        "answer": f"For {count:,} learners, course context lowered prediction error in {good} of {len(rows)} matched classes. Yet February’s BBB forecast still overestimated the risk of failure or withdrawal by 9.8 percentage points.",
        "metric": "Brier loss saved × 1,000 · higher is better",
        "digits": 2,
        "unit": "",
        "rows": rows,
        "method": "Use activity through day 27 to forecast withdrawal or failure. Fit on 2013 and test on different learners in the same 2014 intake. Course estimates borrow 25 observations from the pooled activity band. A positive forecast gap means overprediction. Intervals cover the paired change in loss, conditional on each fitted model.",
        "boundary": "The records describe Open University cohorts. A better forecast does not measure the impact of tutoring or the exercises on this site.",
        "source": "Open University Learning Analytics Dataset · UCI (CC BY 4.0)",
        "sourceUrl": "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset",
        "details": {"sha256": SHA, "flow": flow, "intakes": studies},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--root",
        type=Path,
        help="Accepted for suite compatibility. The entire input is the public archive.",
    )
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--check", action="store_true")
    a = parser.parse_args()
    data = (
        (a.cache / "ou.zip").read_bytes()
        if a.cache
        else urlopen(URL, timeout=150).read()
    )
    out = run(data)
    file = HERE / "results.json"
    if a.check:
        check(json.loads(file.read_text()) == out, "artifact drift")
    else:
        file.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(out["answer"], out["rows"])


if __name__ == "__main__":
    main()

"""Test activity forecasts with learner-disjoint samples on two platforms."""

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from horizon import build_ou
from prepare import build, require

HERE = Path(__file__).resolve().parent
SHA = "b86409dab1779ce5b5dcfbabcab7414bb5c1d2decc421dc1ce8ed918968d1acd"


def calc(data, strength, groups=39):
    a = np.zeros((2, groups, 4, 2), dtype=np.int64)
    for course, band, split, y, n in data["cells"]:
        a[int(split == "test"), course, band - 1, y] += n
    require(
        a.sum() == data["learners"] and (a.sum(axis=(2, 3)) > 0).all(),
        "folds or totals changed",
    )
    train, test = a
    totals = train.sum(axis=0)
    p = (totals[:, 1] + 1) / (totals.sum(axis=1) + 2)
    q = (train[:, :, 1] + p * strength) / (train.sum(axis=2) + strength)
    n = test.sum(axis=(1, 2))
    y = test[:, :, 1].sum(axis=1)
    require(
        np.allclose(
            q[train.sum(axis=2) == 0],
            np.broadcast_to(p, q.shape)[train.sum(axis=2) == 0],
        ),
        "empty cell fallback",
    )
    losses = []
    gaps = []
    for pred in (p, q):
        sq = test[:, :, 0] * pred**2 + test[:, :, 1] * (1 - pred) ** 2
        losses.append(sq.sum(axis=1) / n)
        gaps.append(100 * ((test.sum(axis=2) * pred).sum(axis=1) - y) / n)
    g = 1000 * (losses[0] - losses[1])
    paired = (1000 * (p - q) * (test.sum(axis=2) * (p + q) - 2 * test[:, :, 1])).sum(
        axis=1
    ) / n
    require(np.allclose(g, paired, atol=1e-10), "failed Brier difference identity")
    rng = np.random.default_rng(233)
    group = rng.integers(0, len(n), (10000, len(n)))

    def boost(vals):
        draws = (n * vals)[group].sum(axis=1) / n[group].sum(axis=1)
        return np.quantile(draws, [0.025, 0.975]).round(6).tolist()

    def wt(x):
        return round(float(np.average(x, weights=n)), 7)

    change = abs(gaps[1]) - abs(gaps[0])
    result = {
        "train": int(train.sum()),
        "test": int(n.sum()),
        "events": int(y.sum()),
        "brier": [wt(x) for x in losses],
        "gain": wt(g),
        "gain_ci": boost(g),
        "unweighted_gain": round(float(g.mean()), 6),
        "abs_course_gap_pp": [wt(abs(x)) for x in gaps],
        "change_abs_pp": wt(change),
        "change_ci": boost(change),
        "better_loss": int((g > 0).sum()),
        "larger_gap": int((change > 0).sum()),
        "opposite": int(((g > 0) & (change > 0)).sum()),
        "bands_pooled": p.round(6).tolist(),
    }
    if strength == 25:
        result["courses"] = [
            {
                "order": i + 1,
                "test": int(n[i]),
                "events": int(y[i]),
                "baseline": round(float(losses[0][i]), 9),
                "adjusted": round(float(losses[1][i]), 9),
                "gain": round(float(g[i]), 6),
                "signed_gap_pp": [round(float(x[i]), 6) for x in gaps],
            }
            for i in range(groups)
        ]
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path)
    p.add_argument("--cache", type=Path)
    p.add_argument("--ou", type=Path)
    p.add_argument("--check", action="store_true")
    a = p.parse_args()
    c = HERE / "counts.json"
    require(hashlib.sha256(c.read_bytes()).hexdigest() == SHA, "course counts changed")
    data = json.loads(c.read_text())
    if a.cache:
        require(build(a.cache) == data, "activity counts changed")
    require(data["learners"] == 65241, "unexpected sample size")
    book = HERE / "horizon.json"
    require(
        hashlib.sha256(book.read_bytes()).hexdigest()
        == "74902bdf101f02cec1ab5790e244fc27133fec367c6aca487072d4c4cfc7c3fc",
        "Open University counts changed",
    )
    ou = json.loads(book.read_text())
    if a.ou:
        require(build_ou(a.ou) == ou, "OU activity counts changed")
    forward = {str(w): calc(ou, w, len(ou["pairs"])) for w in (5, 25, 100)}
    print("OU", {k: v for k, v in forward["25"].items() if k != "courses"})
    stats = {str(w): calc(data, w) for w in (5, 25, 100)}
    for name, v in stats.items():
        print(name, {k: t for k, t in v.items() if k != "courses"})
    z = stats["25"]
    rows = [["Pooled", 0, "One probability per active-day band"]]
    for w in [5, 25, 100]:
        sub = stats[str(w)]
        rows.append(
            [
                f"Prior weight {w}",
                round(sub["gain"], 3),
                f"{sub['better_loss']} of 39 courses improved. Absolute course gap {sub['abs_course_gap_pp'][1]:.2f} pp.",
                [round(u, 3) for u in sub["gain_ci"]],
            ]
        )
    u = forward["25"]
    out = {
        "title": "Does course context help on another learning platform?",
        "answer": f"On {z['test']:,} held-out XuetangX learners, course context reduced Brier loss in {z['better_loss']} of 39 courses. The weighted absolute class gap fell from {z['abs_course_gap_pp'][0]:.2f} to {z['abs_course_gap_pp'][1]:.2f} pp. On {u['test']:,} Open University learners, loss fell in {u['better_loss']} of nine groups. The interval for the UK average includes zero.",
        "metric": "Reduction in Brier loss per 1,000 learners",
        "unit": "",
        "digits": 3,
        "rows": rows,
        "method": "On each platform, take one course per learner, count activity on days 0–27 and predict no activity on days 30–39. Shrink course estimates toward each activity band’s rate with weight 25. Refit locally. Compare the XuetangX split with a 2013 to 2014 Open University replay.",
        "boundary": "Inactivity refers to each platform’s recorded events. We compare people within each platform. The nine Open University groups span two intakes. These data cannot establish effects on grades or on participants in this studio.",
        "source": "XuetangX (KDD Cup 2015) and Open University (OULAD)",
        "sourceUrl": "https://github.com/noonlay/MOOCdata/tree/fe4644fa2d592970ad319a0fd59d81ca7278a999",
        "details": {
            "sample": {k: v for k, v in data.items() if k != "cells"},
            "strengths": stats,
            "aligned_ou": {"pairs": ou["pairs"], "strengths": forward},
        },
    }
    f = HERE / "results.json"
    if a.check:
        require(out == json.loads(f.read_text()), "report mismatch")
    else:
        f.write_text(
            json.dumps(out, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
        )


if __name__ == "__main__":
    main()

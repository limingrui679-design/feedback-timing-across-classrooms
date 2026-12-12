"""Translate checked study outputs into public comparison views."""

import json
import math
import sys
from pathlib import Path


def row(name, val, note, ci=None):
    return [name, val, *(ci or [None, None]), note]


def chart(
    label,
    axis,
    unit,
    note,
    question,
    read,
    rows,
    goal=0,
    step=0.1,
    precision=2,
    lower=False,
):
    assert rows and len({r[0] for r in rows}) == len(rows)
    assert all(math.isfinite(r[1]) and (r[2] is None or r[3] >= r[2]) for r in rows)
    return dict(
        id=label.lower().replace(" ", "-"),
        label=label,
        axis=axis,
        unit=unit,
        note=note,
        question=question,
        read=read,
        rows=rows,
        goal=goal,
        step=step,
        precision=precision,
        direction="le" if lower else "ge",
    )


def story(tag, title, lead, source, method, scope, views):
    return dict(
        tag=tag,
        title=title,
        lead=lead,
        source=source,
        method=method,
        scope=scope,
        views=views,
    )


def build(x):
    m = x["mix"]
    common = x["common"]
    new = x["new_module"]["calibrated"]
    assert x["flow"]["unique_people"] == 15849 and new["n"] == 1641
    return story(
        "Open University · 15,849 learners",
        "Can a forecast travel to a new cohort?",
        "Failure or withdrawal fell by 4.78 percentage points across six modules. Once we hold the module mix fixed, the fall is still 4.56 points. Most of the difference is inside the modules.",
        "Open University Learning Analytics Dataset · October 2013 and 2014 · CC BY 4.0",
        "Use recorded activity through day 27. Assign each eligible learner to one record, fit and calibrate on October 2013, then evaluate October 2014. A new module falls back to the pooled activity estimate. The mix comparison holds the 2013 shares fixed.",
        "The cohorts exclude students who had already left by the cutoff. These outcomes reflect historical learning records. They do not measure how much the exercises on this site help learners.",
        [
            chart(
                "Course mix",
                "Failure or withdrawal rate",
                "percent",
                "The standardized row gives 2014 outcomes the earlier mix of modules.",
                "Could enrolment mix explain the fall?",
                "Changing the weights shifts the later outcome by just 0.22 percentage points. This describes two cohorts without attributing the change to a teaching intervention.",
                [
                    row(n, m[k], note)
                    for n, k, note in [
                        ("2013", "earlier_pct", "Earlier October cohort"),
                        ("2014", "later_pct", "Later October cohort"),
                        (
                            "2014 reweighted",
                            "later_standardized_pct",
                            "2013 module shares",
                        ),
                    ]
                ],
                40,
                1,
                2,
                True,
            ),
            chart(
                "Model check",
                "Mean squared probability error",
                "Brier score",
                "6,529 students in six shared modules. Smaller values mean smaller errors.",
                "Which forecast would you keep?",
                "The module-specific estimate reduces error compared with pooled activity alone. It still overpredicts the outcome by 3.38 points.",
                [
                    row(
                        n,
                        common[k]["brier"],
                        f"{common[k]['bias_pp']:+.2f} pp forecast bias",
                    )
                    for k, n in [
                        ("constant", "Constant"),
                        ("pooled", "Activity only"),
                        ("calibrated", "With module"),
                    ]
                ],
                0.215,
                0.001,
                4,
                True,
            ),
            chart(
                "Unseen module",
                "Absolute forecast bias",
                "percentage points",
                "Absolute gap between predicted and observed cohort rates. The table shows the sign.",
                "Where does the forecast fail?",
                "The new module CCC has no local calibration history. Its fallback prediction underestimates risk by 7.14 points. Direction matters when resources follow the forecast.",
                [
                    row(
                        n,
                        abs(t["bias_pp"]),
                        f"{t['n']:,} students · signed gap {t['bias_pp']:+.2f} pp",
                    )
                    for n, t in [
                        ("Shared modules", common["calibrated"]),
                        ("New module CCC", new),
                    ]
                ],
                5,
                0.5,
                2,
                True,
            ),
            chart(
                "By module",
                "Absolute forecast bias across shared modules",
                "percentage points",
                "Compare errors within each module before using the pooled result.",
                "Which modules need review?",
                "A small overall error can conceal larger errors in individual modules. Review the signed differences with the sample sizes.",
                [
                    row(
                        k,
                        abs(t["later"]["bias_pp"]),
                        f"{t['later']['n']} students · signed gap {t['later']['bias_pp']:+.2f} pp",
                    )
                    for k, t in x["by_module"].items()
                ],
                5,
                0.5,
                2,
                True,
            ),
        ],
    )


HERE = Path(__file__).resolve().parent
MODEL = {
    "name": "Business Reasoning",
    "key": "education",
    "ink": "#8c3417",
    "pale": "#fff1e4",
    "bg": "#163f42",
    "accent": "#ffbb8d",
    "headline": "A new cohort changes the odds.",
    "context": "Open University  /  15,849 learners",
    "cap": "Failure or withdrawal rates by cohort",
    "nav": "Cohort shift",
    "repo": "https://github.com/limingrui679-design/business-reasoning-studio/tree/main/product/validation",
}


def payload():
    base = json.loads((HERE / "results.json").read_text())
    return dict(**MODEL, **build(base))


if __name__ == "__main__":
    data = payload()
    out = HERE / "evidence.json"
    if "--check" in sys.argv:
        if data != json.loads(out.read_text()):
            raise SystemExit("Public view differs from the study")
    else:
        out.write_text(
            json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        )
    print(data["key"], len(data["views"]), "comparisons")

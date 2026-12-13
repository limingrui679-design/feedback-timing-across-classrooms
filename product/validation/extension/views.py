"""Generate the public comparison module directly from the verified results."""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(data):
    core = {k: v for k, v in data.items() if k not in ("details", "rows")}
    d = data["details"]
    views = []
    labels = [r[0] for r in data["rows"]]

    def add(title, caption, rows=None, metric=None, unit=None, digits=None):
        active = rows if rows is not None else data["rows"]
        if len({r[0] for r in active}) != len(active) or len(active) < 2:
            raise ValueError(title)
        for r in active:
            if len(r) == 4 and not r[3][0] <= r[1] <= r[3][1]:
                raise ValueError(r)
        views.append(
            {
                "name": title,
                "note": caption,
                "rows": active,
                "metric": metric or data["metric"],
                "unit": data["unit"] if unit is None else unit,
                "digits": data["digits"] if digits is None else digits,
            }
        )

    tag, teaser, button = (
        "Two platforms",
        "With the same ten-day outcome, course context helped in 34 of 39 XuetangX courses and five of nine Open University groups.",
        "Compare platforms",
    )
    add(
        "Individual loss",
        "A positive gain means a lower Brier loss than the pooled estimate. The whiskers resample whole courses. Prior weight 25 was set before testing.",
    )
    options = d["strengths"]
    add(
        "Class calibration",
        "Weight the absolute gap between predicted and observed class rates by class size. A smaller gap is better.",
        [
            [
                labels[0],
                options["25"]["abs_course_gap_pp"][0],
                "Each activity band shares a rate across courses.",
            ]
        ]
        + [
            [
                f"Prior weight {w}",
                v["abs_course_gap_pp"][1],
                f"{v['larger_gap']} of 39 courses had a larger absolute gap.",
            ]
            for w, v in options.items()
        ],
        "Absolute class gap (percentage points)",
        " pp",
        2,
    )
    add(
        "Change in gap",
        "Compare each setting with the same pooled baseline. Negative values mean the class estimate moved closer to the observed rate.",
        [
            [
                f"Prior weight {w}",
                v["change_abs_pp"],
                f"Brier loss fell in {v['better_loss']} courses.",
                v["change_ci"],
            ]
            for w, v in options.items()
        ],
        "Change in absolute gap (percentage points)",
        " pp",
        2,
    )
    add(
        "Across courses",
        "The same courses can improve on one measure and deteriorate on another. Each course counts once here.",
        [
            [
                f"Prior weight {w}",
                v["better_loss"],
                f"Individual loss fell but the class gap grew in {v['opposite']} courses.",
            ]
            for w, v in options.items()
        ],
        "Courses with lower Brier loss out of 39",
        "",
        0,
    )
    for view in views:
        view["name"] = "XuetangX · " + view["name"]
    ou = d["aligned_ou"]
    p = ou["strengths"]["25"]
    f = d["strengths"]["25"]
    link = [
        "Open University clicks · UCI",
        "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset",
    ]

    def linked(*args):
        add(*args)
        views[-1]["filings"] = [link]

    linked(
        "Same 10 days · loss",
        "Fit within each platform. Both count days 0–27 and measure inactivity on days 30–39. Intervals resample courses. The nine British groups give wide intervals that include zero. The displayed difference is descriptive.",
        [
            [
                name,
                v["gain"],
                f"{v['test']:,} held out. Loss fell in {v['better_loss']} of {n} groups.",
                v["gain_ci"],
            ]
            for name, v, n in [("XuetangX", f, 39), ("Open University", p, 9)]
        ],
        "Brier improvement × 1,000 at weight 25",
        "",
        3,
    )
    linked(
        "Same 10 days · class gap",
        "A negative change means closer agreement between the predicted and recorded inactivity rates. Both platforms improve on average. The smaller study remains uncertain.",
        [
            [
                name,
                v["change_abs_pp"],
                f"Absolute gap {v['abs_course_gap_pp'][0]:.2f} → {v['abs_course_gap_pp'][1]:.2f} pp. Larger gaps in {v['larger_gap']} groups.",
                v["change_ci"],
            ]
            for name, v in [("XuetangX", f), ("Open University", p)]
        ],
        "Change in class gap at weight 25",
        " pp",
        2,
    )
    linked(
        "Open University · weights",
        "Keep the same people and outcome at each weight. The pooled comparator uses activity bands alone. Course information receives less weight as the prior grows.",
        [
            [
                f"Prior weight {w}",
                v["gain"],
                f"Absolute gap {v['abs_course_gap_pp'][1]:.2f} pp. Loss improved in {v['better_loss']} groups.",
                v["gain_ci"],
            ]
            for w, v in ou["strengths"].items()
        ],
        "Brier improvement × 1,000",
        "",
        3,
    )
    linked(
        "Open University · modules",
        "Fit the 2013 module and intake, then score different learners in 2014. B denotes February and J October. Values above zero favor the course estimate.",
        [
            [
                ou["pairs"][g["order"] - 1],
                g["gain"],
                f"{g['events']} of {g['test']} inactive. Signed gap {g['signed_gap_pp'][0]:+.2f} → {g['signed_gap_pp'][1]:+.2f} pp.",
            ]
            for g in p["courses"]
        ],
        "Brier improvement × 1,000 at weight 25",
        "",
        3,
    )

    core.update(
        {
            "key": "education",
            "tag": tag,
            "teaser": teaser,
            "action": button,
            "filter": "Measure",
            "code": "https://github.com/limingrui679-design/business-reasoning-studio/tree/main/product/validation/extension",
            "views": views,
        }
    )
    return core


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument(
        "--public", type=Path, default=(HERE / "../../public").resolve()
    )
    a = parser.parse_args()
    src = HERE / "results.json"
    module = build(json.loads(src.read_text(encoding="utf-8")))
    text = (
        "// Generated from product/validation/extension/results.json by views.py.\nexport default "
        + json.dumps(module, ensure_ascii=False, indent=2, allow_nan=False)
        + ";\n"
    )
    js = a.public / "extension.js"
    raw = a.public / "extension.json"
    if a.check:
        if (
            js.read_text(encoding="utf-8") != text
            or raw.read_bytes() != src.read_bytes()
        ):
            raise SystemExit("The public views or the machine-readable results changed")
    else:
        js.write_text(text, encoding="utf-8")
        raw.write_bytes(src.read_bytes())
    print(
        len(module["views"]),
        "public views checked" if a.check else "public views generated",
    )


if __name__ == "__main__":
    main()

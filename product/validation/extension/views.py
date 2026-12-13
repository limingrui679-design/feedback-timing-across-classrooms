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
        "39 courses",
        "Course context improved predictions in 34 courses. In five, the class estimate moved further from the observed rate.",
        "Compare courses",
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

"""Count full and partial coverage in all assignments of three test campuses."""

import itertools
import json
import math
import sys
from collections import defaultdict


def build(root):
    sys.path.insert(0, str(root))
    from study.triples import DESIGNS, load_population, size_map, stats

    src = json.loads((root / "results/triples.json").read_bytes())
    out = []
    for unique in (False, True):
        classes = load_population(root / "data/classes.csv", unique)
        sizes = size_map(classes)
        groups = defaultdict(list)
        for c in classes:
            groups[c.site].append(c)
        ids = sorted(groups)
        pop = "single" if unique else "all"
        for fit_count, k in DESIGNS:
            m = 12 - fit_count
            hist = [0] * 4
            split = {j: [0, 0, 0, 0] for j in ids}
            for fitting in itertools.combinations(ids, fit_count):
                fit = [c for j in fitting for c in groups[j]]
                remaining = [j for j in ids if j not in fitting]
                # Evaluate with reported class sizes available at planning time.
                residuals = {
                    j: score
                    for score, j, _ in stats(fit, groups, remaining, sizes)[
                        "reported_count"
                    ]
                }
                if len(set(residuals.values())) != len(remaining):
                    raise ValueError("tied scores need explicit correction")
                for trio in itertools.combinations(remaining, 3):
                    threshold = sorted(
                        residuals[j] for j in remaining if j not in trio
                    )[k - 1]
                    covered = sum(residuals[j] <= threshold for j in trio)
                    hist[covered] += 1
                    for j in trio:
                        split[j][covered] += 1
            total = math.comb(15, fit_count) * math.comb(m + 3, 3)
            if sum(hist) != total:
                raise ValueError("incomplete assignments")
            checks = []
            for h in (1, 2, 3):
                hits = sum(n * math.comb(i, h) for i, n in enumerate(hist))
                trials = total * math.comb(3, h)
                if hits * math.comb(m + h, h) != trials * math.comb(k + h - 1, h):
                    raise ValueError("rank identity")
                checks.append([hits, trials])
            r = next(
                x
                for x in src
                if (x["population"], x["fit"], x["rank"], x["scale"])
                == (pop, fit_count, k, "reported_count")
            )
            if checks[0][0] != r["site_hits"] or hist[3] != r["joint_hits"]:
                raise ValueError("source totals")
            out.append(
                {
                    "population": pop,
                    "fit": fit_count,
                    "m": m,
                    "k": k,
                    "histogram": hist,
                    "by_member": list(split.values()),
                    "checked": checks,
                }
            )
    return out

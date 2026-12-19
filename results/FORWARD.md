# Predicting ten-day inactivity in a new course

**The better forecast depended on the platform.** A table combining the number of active days and the last active week beat an exact last-day forecast in 24 of 26 later XuetangX courses. The exact day won in both intakes of the Open University's new module. An instructor using only course-wide rates would also miss substantial variation between classes.

[Aggregate input](../data/forward.json) · [Course ledger and comparisons](forward.json) · [Source reconstruction](../study/forward_sources.py) · [Scoring](../study/forward.py) · [Independent checks](../tests/test_forward.py)

## A stricter test

The [earlier comparison](../product/validation/extension/README.md) fit course-specific rates on other learners within the same XuetangX courses. A new course has no local labels at launch. With no labels, the earlier rule falls back to the pooled rate for each active-day band. Here we keep course identity out of every model. For each platform we freeze the probabilities on older courses and score later courses with different learners.

| Evaluation | Training people | Test people | Test groups | Training labels close by | First possible test start |
|---|---:|---:|---|---|---|
| XuetangX | 26,733 | 38,508 | 26 new course IDs on 14 dates | 26 Feb 2014 | 13 May 2014 |
| Open University (OU) | 8,612 | 1,738 | CCC in February and October | 10 Dec 2013 | 1 Feb 2014 |

Day 0 is the course start. We require positive activity on days 0–27 and forecast no recorded activity on days 30–39. Days 28–29 have no role. A training outcome closes at the start of day 40. We require at least 30 more days before the earliest target start. The two local gaps are 76 and 53 days. The archives do not provide historical label delivery times. This design checks event time with an explicit reporting buffer. It does not establish when production records arrived.

## How much does the last active day tell us?

Lower Brier loss rewards more accurate probabilities. Lower class error means that predicted rates are closer to observed rates within course runs. We average absolute rate gaps by enrollment, in percentage points (pp).

| Rule | XuetangX Brier | Class error (pp) | OU CCC Brier | Class error (pp) |
|---|---:|---:|---:|---:|
| Active-day count band | 0.130234 | 4.50 | 0.129855 | 3.02 |
| Last active week | 0.128200 | 4.55 | 0.104733 | **2.03** |
| Exact last active day | 0.124377 | 4.42 | **0.102900** | 2.21 |
| Count band and last week | **0.116006** | **4.02** | 0.105663 | 2.65 |

The joint rule lowered the XuetangX Brier loss by 8.372 per thousand against the exact-day rule. Only 17 of 26 classes also had smaller absolute rate gaps. Across all learners, signed error rose from −0.02 to +1.14 pp. Overestimates and underestimates in different courses can cancel when added. In course X18, with 993 learners, Brier loss fell from 0.1479 to 0.1381 while the overestimate of inactivity rose from 1.70 to 3.01 pp. A coordinator planning staffing for that class would need the second number.

- **Single feature.** For each count band (1–7, 8–14, 15–21 or 22–28 days), last week (four successive seven-day periods), or exact last day (0–27), estimate the probability as (inactive + 1) / (people + 2).
- **Joint rule.** The last active week limits the feasible day count. This leaves ten possible combinations. Within each, use (inactive + 25 × week probability) / (people + 25). An empty cell inherits its week's probability. The weight of 25 follows the earlier comparison. As a sensitivity check, weights 5 and 100 also improved on the last-week rule in XuetangX and lost to it in OU CCC. We added the exact-day comparison after inspecting the weekly results. All comparisons are retrospective.
- **Dependence.** Removing an entire XuetangX training date and refitting, the joint gain over exact day ranged from 8.157 to 8.902 per thousand. Removing an entire test date with forecasts fixed gave 7.764 to 9.319. These ranges describe the influence of 12 training and 14 test dates. They carry no confidence level. Weighting all 26 test courses equally gives a gain of 10.231.
- **New and returning modules.** CCC supplies one genuinely new module in two intakes. For the six returning modules we separately excluded each module's complete history before predicting its 2014 intakes. Across these six refits the joint gain over exact day ranged from 0.301 to 10.703 per thousand. Their training samples overlap. Pooling them with CCC would obscure the failure in the new module.

## Can the fitted probabilities travel?

The early inactivity rates were 80.36% at XuetangX and 17.55% at OU. First, apply the other platform's joint table directly. Then adjust its odds by the ratio of local to foreign **historical** inactivity odds. Both historical rates use the same add-one rule. No test outcomes enter the adjustment. The shift is a diagnostic for a difference in base rates. Learner populations and event logging can differ within every activity band.

| Target and observations | Local joint Brier | Foreign joint Brier | Foreign with odds shift | Signed gap before → after shift |
|---|---:|---:|---:|---:|
| XuetangX, 38,508 | 0.116006 | 0.202953 | 0.140277 | −26.81 → +11.64 pp |
| OU CCC October, 989 | 0.098806 | 0.208726 | 0.104230 | +26.70 → −6.52 pp |

Both adjusted forecasts still missed the local joint model. For OU the foreign model uses all 13 earlier XuetangX courses. Their outcomes close too late to score February, so only October is eligible. Those 989 learners also appear in the local comparison above. The two platforms have distinct identifier systems and cannot be linked at person level.

## Source and selection

1. [XuetangX KDD Cup 2015 task](https://www.biendata.net/competition/kddcup2015/) and [pinned public subset](https://github.com/noonlay/MOOCdata/tree/fe4644fa2d592970ad319a0fd59d81ca7278a999). Pool the supplied partitions and verify the eight input files. Validate every 30-day observation window. Use the supplied inactivity labels because the subsequent events are unavailable. Of 93,306 eligible enrollments, 3,497 learners appeared in both time blocks. Keep each learner's earliest eligible course by start date, breaking ties by course code and enrollment ID. This reproduces all earlier course, band, partition and label counts for 65,241 learners. Courses through January 2014 train the model. A break in course starts separates these 13 courses from the remaining 26 in May–July. Distinct course codes may still represent related teaching material.
2. [Open University Learning Analytics Dataset](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset), Kuzilek, Hlosta and Zdrahal, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The released start codes give February (B) and October (J). We use the last possible training start and first possible target start. Restrict to registrations at least 31 days in advance so course selection can be fixed before the intake month. There were 23,526 such registrations, with 1,185 people registered early in both years. Assign each person to their first eligible intake and alphabetically first module before reading clicks. Of 21,112 assigned people, 17,778 had positive clicks during the first 28 days in their assigned course. Retain this course only. Count positive clicks in the following outcome window to construct inactivity. This changes eligibility from the previous study and limits the comparison to early registrants.

Each released row contains course, start code, count band, last active day, people active in the outcome window and people inactive in that window. No learner identifiers are exported. A missing event in a platform log describes recorded activity. This outcome cannot identify the educational effect of feedback timing.

## Reproduce

Run from the repository root with Python 3.12. The standard library suffices for the committed counts. The check compares every reported result, including the ledger by course, at nine decimal places.

```sh
python -B -m study.forward --check
python -B -m unittest discover -s tests -p 'test_forward.py'
```

For the source audit, install py7zr (tested with 1.1.4) to open the original 7z file. Already extracted CSVs in `$cache/KDDCUP2015data` also work without py7zr. Keep the source data outside the repository.

```sh
cache=$(mktemp -d)
curl -fLsS 'https://media.githubusercontent.com/media/noonlay/MOOCdata/fe4644fa2d592970ad319a0fd59d81ca7278a999/KDDCUP2015data.7z' -o "$cache/src.7z"
curl -fLsS 'https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip' -o "$cache/ou.zip"
python -B -m study.forward_sources --cache "$cache" --ou "$cache/ou.zip" --check
```

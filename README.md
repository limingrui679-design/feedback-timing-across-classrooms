# Feedback timing across classrooms

**[Live Demo · Feedback study](https://business-reasoning.limingrui2.chatgpt.site/#campus)**  ·  [Source](product/public/)  ·  [Architecture & walkthrough](product/README.md)  ·  [Test runs](https://github.com/limingrui679-design/feedback-timing-across-classrooms/actions/workflows/product.yml)

Change the unit of calibration from a course to a campus. Track both interval width and coverage across institutions.

<details>
<summary>Preview on desktop and mobile</summary>

[![Feedback timing across classrooms · Feedback study on desktop](product/screens/desktop.png)](https://business-reasoning.limingrui2.chatgpt.site/#campus)

[Mobile view](product/screens/mobile.png) · [Reproduce these results](product/README.md#verification)

</details>

Can results from other campuses tell an instructor what to expect when returning quiz feedback immediately or after a delay? A reanalysis of **2,081 enrollments, 38 courses and 15 campuses** in the ManyClasses 1 experiment.

**[Explore the campus forecasts →](https://limingrui679-design.github.io/feedback-timing-across-classrooms/)** · [Course-level data](data/classes.csv) · [Evaluation protocol](PROTOCOL.md)

**[Will every course be covered at three new campuses?](https://business-reasoning.limingrui2.chatgpt.site/?view=campus&site=11&design=0&subset=0#campus)** · [Replication](product/decisions/README.md)

The original split covered a single campus 75% of the time. The rate dropped to 46.7% for all three. Select campus 11 and compare two calibration ranks to see how much the pooled figure can hide.

## Will the band cover all three new campuses?

A 75% individual-campus band covered every class at all three test campuses in **46.7% of 360,360 assignments**. Reserving nine campuses for calibration and using the largest score brought that figure to 75%. Accounting for class size and number of courses reduced average width by 23% against constant bands at the same joint coverage. One campus still saw just 34.6% coverage.

[Compare the 15 campuses](https://limingrui679-design.github.io/feedback-timing-across-classrooms/triples.html) · [Read the rank calculation and matched comparisons](results/TRIPLES.md)

[![Paired campus-by-campus plot showing course outcomes and 75% prediction bands. Course calibration covered all courses in 9 campuses and campus calibration in 10.](results/campus-bands.png)](https://limingrui679-design.github.io/feedback-timing-across-classrooms/)

[Test enrollment-scaled bands at the same target](https://limingrui679-design.github.io/feedback-timing-across-classrooms/size-scale.html) · [31 paired partitions](results/ENROLLMENT.md)

## How much coverage did the wider band buy?

| Calibration unit | Courses inside | Campuses with every course inside | Mean band width |
| --- | ---: | ---: | ---: |
| Individual course | 28 / 38 | 9 / 15 | 0.441 |
| Largest course error per campus | 31 / 38 | 10 / 15 | 0.746 |

Both rules use the same training campuses and the same center. At a nominal 75% target, campus calibration covered three additional courses and one additional entire campus. Its mean band was 69% wider. Across 30 alternative splits of these same campuses, the campus-calibrated rule covered 9–13 entire campuses, versus 7–11 with course calibration. Coverage here concerns observed course means. [Intervals for every course](results/bands.csv) · [Split sensitivity](results/band-splits.csv)

Each rotation assigns five campuses to estimate the center, seven to calibrate the width and three to test coverage. A campus counts as covered only when the band contains every course outcome at that campus. Band widths are averaged across campuses. The seven calibration campuses support finite bands at the 50%, 75% and 80% targets shown in the [explorer](https://limingrui679-design.github.io/feedback-timing-across-classrooms/).

## How accurate were the point predictions?

| Forecast | Mean absolute error | Root mean squared error |
| --- | ---: | ---: |
| Zero timing difference | **0.1606** | 0.2344 |
| Training-course mean | 0.1664 | 0.2333 |
| Enrollment-weighted mean | 0.1643 | **0.2332** |
| Feedback-format mean | 0.1772 | 0.2396 |
| Format mean with tuned pooling | 0.1664 | 0.2333 |

This benchmark holds out one entire campus at a time. Inner campus-level validation chose full pooling over feedback formats in all 15 folds. Excluding both enrollments for the 13 students present in two courses kept zero first on absolute error. [Point forecasts](results/predictions.csv) · [Campus comparison](results/site-comparison.csv) · [Tuning](results/tuning.csv) · [Weighting and uncertainty](results/intervals.csv)

## Separate study · Forecasting inactivity in a new course

What if a course has no prior learner outcomes? On **38,508 later XuetangX learners**, combining active-day count with the last active week beat the exact last active day in 24 of 26 new courses. Brier loss fell from 0.1244 to 0.1160. In both intakes of the Open University's new module, the exact day won. The two platforms also differed enough that transferring probabilities directly produced average errors of about 27 percentage points in opposite directions.

[See the time splits, course errors and cross-platform test](results/FORWARD.md) · [Rebuild the estimates](study/forward.py) · [Aggregate counts](data/forward.json)

## Data and reproduction

Students experienced both feedback schedules on different material. The observed outcome is a within-student standardised assessment difference. Positive values favour immediate feedback. The five university systems in the original study contribute 15 campuses. [Authors' study](https://doi.org/10.1177/25152459211027575) · [OSF materials](https://osf.io/q84t7/) · [Data construction and terms](data/README.md)

```sh
make verify       # reproduce and audit the point forecasts, prediction bands and website data
make source       # retrieve the original files and reconstruct the anonymised aggregates
make reproduce   # regenerate the numeric tables
```

Python 3.12 and its standard library run the analysis. With Matplotlib installed, `python tools/plot_bands.py` redraws the comparison above.

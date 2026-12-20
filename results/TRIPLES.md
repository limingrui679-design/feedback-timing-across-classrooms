# Prediction bands for three new campuses

A coordinator plans for three campuses at once. Will **every course at all three** fall inside its predicted range? A band calibrated to cover 75% of individual campuses succeeded for only **46.7% of triples** across all assignments in this study. Changing the split raised joint coverage to 75%. That change cost wider bands, and two campuses still accounted for frequent misses.

[Explore all 15 campuses](https://limingrui679-design.github.io/feedback-timing-across-classrooms/triples.html) · [Design and follow-up](TRIPLES_PROTOCOL.md) · [Site counts](triples.json) · [All 455 test groups by design](triples.csv)

## The cost of covering a group

The outcome is the observed classroom mean of the standardised student score difference between material with immediate and delayed feedback. The 38 courses in [ManyClasses 1](https://osf.io/q84t7/) contribute 2,081 enrolments. Each fitting set estimates one center by averaging its classroom means. Each calibration campus contributes the largest scaled absolute prediction error across its courses. Multiply the selected order statistic by each target course's scale to obtain its half-width.

| Campuses for fit / calibration | Selected rank | One campus | All three | Joint successes / assignments | Mean width¹ |
|---|---:|---:|---:|---:|---:|
| 5 / 7 | 6 | 75.0% | 46.7% | 168,168 / 360,360 | 0.726 |
| 5 / 7 | 7 | 87.5% | 70.0% | 252,252 / 360,360 | 0.934 |
| 4 / 8 | 8 | 88.9% | 72.7% | 163,800 / 225,225 | 0.970 |
| 3 / 9 | 9 | 90.0% | 75.0% | 75,075 / 100,100 | 1.004 |

¹ Widths use the exploratory reported-size and course-count rule. Average full widths across courses within a test campus, then across campuses and assignments. The outcome sets overlap across assignments. Each row enumerates the assignments of the same 15 campuses, with three always held out.

With the fit fixed, place the three test campuses among the ordered scores of m calibration and three test campuses. All three are covered if they appear before calibration rank k. With distinct scores, exactly C(k+2,3) of the C(m+3,3) possible placements satisfy this condition. For k = 6 and m = 7 that gives 56/120. Raising k to 7 gives 84/120. Even the largest finite calibration score falls short of 75%. With nine calibration campuses it succeeds 165/220 times. Boundary ties count as covered.

This identity explains why every scale gives the same average coverage on the untied data. **The empirical comparison concerns width and which campuses miss.** Even with a fixed test trio, its success frequency can differ sharply between designs. Under the reported-size and course-count rule, 419 of the 455 trios improved and 36 tied when moving from rank 6 of 7 to rank 9 of 9. For each trio, the comparison averages over the possible assignments of the other 12 campuses.

## Who bears the remaining misses?

At rank 9 of 9 the scales redistribute uncertainty. Here each campus has exactly 20,020 test assignments.

| Scale | Average width | Least covered campus | Coverage there |
|---|---:|---:|---:|
| Constant | 1.304 | 11 | 0.0% |
| Analysed sample size | 1.142 | 02 | 19.8% |
| Sample size and course count | 0.919 | 02 | 33.2% |
| Reported class size | 1.253 | 02 | 25.8% |
| Reported size and course count | 1.004 | 11 | 34.6% |

The last rule reduced average width by 23.0% compared with constant bands under the same split. Campus 11 still had only 6,924 successes in 20,020 tests. Campus 02 reached 45.6%. This matters if coverage at each individual campus is a requirement. A coordinator could check those classes separately before relying on the pooled band. The exercise evaluates forecasts of observed outcomes. It cannot identify a better feedback policy for a particular student.

The baseline scale is one. The other rules fit a nonnegative intercept and slope to squared fitting errors against inverse class size. Their scale is the square root of fitted variance with a floor of 1e−12 on variance. The additional multiplier is sqrt(log₂(2 × number of courses at the campus)). It gives a campus with several courses a wider band at the same calibrated radius. It uses a fixed formula and gives no separate guarantee for a campus.

The original student counts depend on observed outcomes. The follow-up instead uses the authors’ separate [class moderator](../data/README.md), whose 38 sizes sum to 2,917 seats. It assumes those sizes are available for planning. The archive does not date them. Excluding the 13 learners represented in more than one class leaves 2,055 enrolments. The last rule then gives a mean width of 0.993, 32.7% coverage on campus 11, and 10 trios whose success frequency fell compared with the original split. These are repeated partitions of a single study drawn from five university systems. Transfer to additional systems remains open.

## Verification

Python 3.12 and its standard library suffice. From the repository root run the following commands.

```sh
python -m study.triples
python -m study.triples_reference
python -m unittest discover -s tests -p test_triples.py
make source
```

The first command rebuilds the two populations, four designs and five scales, including 18,200 triplet summaries. The second uses the normal equations to fit the variance curves. It fixes one test site and counts how many calibration subsets have each possible cutoff by selecting scores below and above that cutoff. This checks 600 site summaries without generating test triples. The tests include tied scores and held-out changes. Only the last command needs the internet. It verifies the original OSF files against their archived checksums. Code is in [triples.py](../study/triples.py), [triples_reference.py](../study/triples_reference.py) and [rosters.py](../study/rosters.py).

# Do first-month forecasts transfer to next October?

Across six shared Open University modules, the percentage of selected students who eventually failed or withdrew fell from 41.80% to 37.02%. Applying the earlier module shares to the later rates gave 37.24%. Changes in the module mix accounted for **−0.22 percentage points** of the −4.78-point difference under this choice of weights.

A forecast incorporating module and activity reduced squared prediction error on the six shared modules. It still overpredicted the outcome by 3.38 points. On module CCC, absent from the earlier October cohort, the same strategy fell back to the pooled prediction and underpredicted by 7.14 points.

| October 2014 test group | Students | Observed | Predicted | Brier score | AUC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared modules, constant | 6,529 | 37.02% | 41.68% | 0.235321 | 0.500 |
| Shared modules, pooled activity | 6,529 | 37.02% | 41.07% | 0.217139 | 0.651 |
| Shared modules, module and activity | 6,529 | 37.02% | 40.40% | 0.209199 | 0.683 |
| Unseen module, pooled fallback | 1,641 | 48.81% | 41.67% | 0.232288 | 0.673 |

### Who enters the comparison?

Use presentations 2013J and 2014J. Of 20,105 October records, exclude 27 without a known registration by day 27 and 3,182 already withdrawn by then. Retain the earliest eligible October enrollment for each learner, breaking same-term ties by module code. This removes 1,047 additional records and keeps 15,849 distinct students. It changes the population relative to an all-enrollments comparison.

Count days with at least one positive platform click during days 0 through 27. Keep 705 students with no recorded active day. The lookup uses only active-day count and module. It never uses subsequent clicks, scores, assessment submissions, demographics or final outcomes as inputs. The outcome equals one for Fail or Withdrawn and zero for Pass or Distinction. Earlier departures are outside this forecast population.

### A calibrated strategy and its limits

Within October 2013, split participants by SHA-256 of `oulad-v1/<student_id>` modulo three. Remainder zero supplies 2,518 calibration cases and the rest supply 5,161 fitting cases. Keep October 2014 separate throughout fitting and calibration.

The pooled model groups active days into 0, 1–7, 8–14, 15–21 and 22–28 and adds one event and one nonevent per band. A module-specific forecast adds a chosen number of reference observations at its band’s pooled rate. Calibration chooses the lowest Brier score among strengths 1, 5, 25, 125, 625 and complete pooling. Strength 1 won. Empty module cells revert to the pooled band rate. The constant comparator uses the fitting event rate.

Brier is mean squared probability error. AUC counts tied scores as half a win. Bias is forecast minus observed rate. ECE uses ten equal-width probability bins and weights absolute bin errors by sample share. The paired Brier difference against pooled activity was −0.007940. Omitting each common module from scoring in turn kept the difference between −0.009267 and −0.007001. Module BBB had the largest overprediction at +6.80 points.

For standardization, multiply the later rate in each common module by that module’s share of earlier eligible students and sum. The standardized change captures within-module differences at fixed earlier weights. The remaining difference is the mix component. Unmeasured composition can still change within a module. These are retrospective forecasts and descriptive comparisons. They cannot establish an effect of teaching, feedback timing or using the website. This dataset is independent of both the practice exercises and the ManyClasses experiment.

### Reproduce

Run in this directory with the Python 3.9+ standard library. The script downloads the [UCI archive](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset), verifies SHA-256 against the pinned value and streams 10,655,280 interaction rows. With an existing copy, add `--archive /path/to/oulad.zip`. Omit `--check` to regenerate [results.json](results.json). Only aggregate results are written.

```sh
python3 analysis.py --check
```

Kuzilek, J., Hlosta, M., and Zdrahal, Z. (2015). [Open University Learning Analytics dataset](https://doi.org/10.24432/C5KK69). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis filters, deduplicates, aggregates and models the original observations.

### Inspect the published figures

[Open the interactive study](https://business-reasoning.limingrui2.chatgpt.site/?study=course-mix). The target control changes the decision threshold on a fixed comparison. The values in the table and downloaded chart use the same rows. From this directory, run `python3 figures.py --check` to compare computed results with the published panels. Run `node cover.mjs preview.png` with Chrome installed after installing the product’s pinned Playwright dependency to render the social preview. The readout uses the same numeric data as the study. The main experiment retains its own settings when the study closes.

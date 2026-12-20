# Evaluation design

For the separate ten-day inactivity study, see the [future-course protocol](results/FORWARD.md). Its learner records, outcome and time boundaries are independent of the ManyClasses feedback analysis below.

**Instructor decision.** Can outcomes from other campuses help anticipate the difference between immediate and delayed quiz feedback in a new class? Benchmark a neutral prediction, pooled means and feedback-format-specific predictions on classes from previously unseen institutions.

## Population and outcome

Use the two files in the *Data* folder of the ManyClasses 1 project on OSF, as identified by the authors. Use only the institution and course codes, anonymous student code, observed within-student standardized posttest contrast and class feedback format. Positive contrasts favor immediate feedback. A row corresponds to a student in one course. Identify repeated student codes and verify that no code crosses institution folds. Record the sign convention and source in the data guide. This is a secondary analysis of an existing study; these design choices are specific to this project.

## Estimands and baselines

1. Report the descriptive average giving equal weight to each enrollment, class and institution. For institution weighting, average classes within institution first. Summarize between-campus variation with a t interval on the 15 campus means and the range after omitting any one campus. Check whether the 90% interval fits inside an illustrative ±0.10 standardized-unit equivalence margin. Courses were recruited by the original study; this interval describes the working assumption of exchangeable campuses.
2. Leave one entire institution out for each of 15 outer folds. Predict the observed class mean in the held-out institution. Compare fixed zero, equal-class pooled mean, enrollment-weighted mean, feedback-format mean, and a partially pooled feedback-format mean. A format absent from training falls back to the pooled equal-class mean.
3. Mix the mean for a format with the equal-class pooled mean using (sum of same-format class means + lambda × pooled mean) / (number of same-format classes + lambda). Fit the shrinkage strength by nested leave-one-institution-out validation among the training institutions, on the grid 0, 2, 5, 10 and full pooling. Minimise mean absolute error over validation classes. Choose stronger pooling on ties. Class format is known before posttest outcomes; omit measures of feedback viewing, attainment and engagement from predictors.
4. Primary prediction score is the mean absolute error across the held-out class means in standardized outcome units. Report root mean squared error, mean absolute error with campuses weighted equally, and relative error against zero. Compare the same class for every model. For the partial-pooling versus zero comparison, report the paired change in absolute error and the leave-one-campus-out range with equal campus weights. Negative change favours the predictor.
5. Sensitivity: completely remove all rows whose student code occurs in multiple classes, retain the original classes and campuses, recompute class means, retrain and repeat evaluation. Keep results for both populations. Reported errors measure prediction of observed classroom contrasts. These contrasts have sampling noise. No counterfactual course decisions or clinical, deployment, or independent-transfer outcomes are observed.

## Verification

Publish anonymous class aggregates and checksums. Keep the raw student records outside Git. Validate row counts and one-to-one class/institution mapping from the original files, test that changing a held-out site's outcomes cannot change its prediction or selected tuning parameter, and reproduce the reported results from a clean checkout.

## Simultaneous prediction on a new campus

Predict the observed mean contrast for each course of a held-out campus. A campus is covered when **every** observed course contrast lies inside its forecast band. This target gives the instructor responsible for multiple courses a different question from marginal coverage of a single course.

Freeze the partition before computing intervals. Sort the 15 distinct campus IDs by SHA-256 of `manyclasses-bands/{seed}/{site}` (UTF-8). The primary seed is 0. Across five rotations, the next three campuses are tested, the following seven calibrate and the other five train. Rotate three slots after each fold. The center is the mean of course means in training. The course-level baseline takes one absolute forecast error per calibration course. The grouped method takes the largest absolute error at each calibration campus. Use sorted error rank ceiling((m+1) × target) for m calibration scores. For a rank above m the finite-sample rule gives infinite width. The available finite targets of interest are 50%, 75% (primary) and 80%.

Report observed courses covered, campuses completely covered, and average width with equal weight per campus. Evaluate both published populations. Repeat the primary comparison under seeds 1 through 30 to describe split sensitivity. Each seed reuses the same 15 campuses. A formal simultaneous-coverage interpretation requires exchangeable campuses including their course counts. These courses belong to five university systems. The reported fractions describe held-out predictions on this study. The method draws on [split conformal prediction](https://arxiv.org/abs/2107.07511) and the [MAPIE project's treatment of interval calibration](https://github.com/scikit-learn-contrib/MAPIE).

## Does course size explain forecast error?

Fit a variance function on the training campuses alone by least squares of squared residuals against inverse course enrollment. Constrain intercept and slope to be nonnegative, using the least-squares solution on each feasible boundary when needed. Divide each calibration error by its fitted scale, then apply the finite-sample radius to the chosen calibration unit. Compare with constant-scale bands on identical campuses, centers, targets and held-out courses. Evaluate width, coverage, and mean interval score giving each held-out campus equal weight. A lower score rewards sharper calibrated intervals and charges misses in proportion to their size. Thirty alternative rotations reuse the same 15 campuses.

## Covering three campuses at the same time

[The group experiment](results/TRIPLES_PROTOCOL.md) enumerates every held-out trio, compares four calibration choices, and checks each test campus separately. See the [combinatorial check and observed widths](results/TRIPLES.md).

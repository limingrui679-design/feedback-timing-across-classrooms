# Class-size calibration on held-out campuses

[Compare rules](https://limingrui679-design.github.io/feedback-timing-across-classrooms/size-scale.html) · [Each held-out course](size-scale-courses.csv) · [31 partitions](size-scale-splits.csv) · [Rebuild](../study/scaled_bands.py)

The ManyClasses 1 source supplies 38 classroom means and enrollments at 15 campuses. Compare a common-width band to a scale proportional to the square root of nonnegative between-class variance plus an enrollment-dependent component divided by class size. Fit the two components to squared training errors by constrained least squares, using only five training campuses. Divide absolute calibration errors by their fitted scale before taking the conformal radius. Seven separate campuses calibrate each rule, with three campuses held out in each rotation.

At the 75% target, campus-level calibration covered all courses in 12 of 15 sites after scaling versus 10 for the original common width. Mean interval score fell from 0.907 to 0.774 and mean width from 0.746 to 0.726. Under course-level calibration, scaling reduced full-campus coverage from nine to eight and increased the primary score from 0.723 to 0.739. The campus-calibrated scaled rule had lower interval score in all 31 alternative partitions including the primary split. They reuse the same sample and do not supply 31 independent replications.

An interval score adds width to 2/alpha times the distance outside the interval. Each campus receives equal weight in mean width and score. These are predictions for observed classroom contrasts. Rebuild both CSVs and the public view with `python -m study.scaled_bands --check`.

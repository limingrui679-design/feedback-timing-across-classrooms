# Does the course change a four-week forecast?

At day 27, course context reduced Brier loss in all nine course runs that had a prior-year match. February's BBB had a large gain and still overpredicted failure or withdrawal by 9.8 percentage points. For five of the nine comparisons the paired interval crosses zero. A gain in prediction and an appropriate level of predicted risk are different things.

## Replication design

The companion October analysis in the parent directory fits and selects smoothing on separate learners. This check instead fixes the shrinkage at 25 observations and fits once per intake, with strengths 5 and 100 as sensitivity checks. It includes a February transfer and a stricter student separation rule. The overlapping October records make those two October analyses related.

1. Join all 32,593 registrations to outcomes by student, course and term. Require registration by day 27 and no recorded withdrawal through that day. Keep the first eligible term per learner across February and October, with alphabetical module ties. That leaves 24,835 people.
2. Count distinct active days with positive clicks on days 0–27. Form bands of zero, 1–7, 8–14, 15–21 and 22–28 days. Predict failure or withdrawal from 2013 outcomes in the matching intake. Use the same 2014 people for both models.
3. Start with the band rate `(events + 1) / (n + 2)`. Estimate each course-band probability as `(cell events + 25 × band rate) / (cell size + 25)`. Empty cells use the band rate. Unseen courses stay in the ledger and have identical predictions. They do not enter the matched average.
4. Subtract each learner's adjusted squared error from their original squared error. Average within course, then weight by 2014 course size. Multiply by 1,000 for display. The ledger gives equal-course averages too. The calibration gap is predicted minus observed event frequency in percentage points.
5. The 95% intervals use ±1.96 standard errors on paired differences with course sizes fixed. They describe sampling variation between learners conditional on the fitted rates, without refitting, dependence corrections or simultaneous coverage. These data cannot identify a tutoring effect.

## Run

Python 3.10+ standard library. From this directory run `python3 experiment.py --check`. For offline execution pass `--cache /path/to/folder` with the original ZIP named `ou.zip`. The script pins the archive by SHA-256, recomputes the full record and independently checks the paired loss identity. No individual records are exported.

[Open University Learning Analytics Dataset](https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset), Kuzilek, Hlosta and Zdrahal, UCI. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The transformations above are our own.

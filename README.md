# Feedback timing across classrooms

An instructor planning a quiz can return feedback immediately or wait. Can results from other campuses predict the difference in subsequent assessment scores for a new class? This project tests that question on a public classroom experiment. It holds out an entire campus at a time and gives every method exactly the same courses to predict.

**The simplest forecast had the lowest mean absolute error.** Predicting zero timing difference gave an error of **0.1606** standardized units across 38 held-out classes. Using the average for the same feedback format gave **0.1772**. When allowed to choose how much to trust that format, validation selected full pooling in all 15 folds, for an error of **0.1664**. The observed class outcomes include sampling variation. These errors describe how well another school's evidence predicts an observed classroom result. [Course predictions](results/predictions.csv) · [All tuning decisions](results/tuning.csv)

![Five forecasting methods ordered as in the results table, with the error change for each of 15 held-out campuses. Six campuses improved, six worsened and three tied.](results/classroom-forecasts.png)

## What the students experienced

In ManyClasses 1, each student experienced both feedback schedules on different course material. Feedback became available immediately or after a teacher-set delay of one to five days. Students chose whether to open it. The researchers then compared their performance on the corresponding course assessments. The authors' outcome is a standardized within-student contrast. Positive values favor immediate feedback. The release contains **2,081 student-course observations, 2,068 distinct student identifiers, 38 courses and 15 campuses belonging to five university systems**. Instructors used three feedback formats: correct answers in 17 courses, explanations in 16 and verification in five. The published aggregates here contain one row per course. [Study design](https://www.manyclasses.org/projects/many-classes-1/) · [Original research, Fyfe et al.](https://doi.org/10.1177/25152459211027575) · [Data and extraction](data/README.md)

## Predicting an unseen classroom

Each outer split holds out every course at one campus. Within the other campuses, a second set of whole-campus splits picks how strongly the format average should move toward the overall average. The prediction uses only the feedback format, enrollment counts for weighting the training courses, and outcomes available from other campuses. The course itself contributes outcomes only when its prediction is scored. [Evaluation design](PROTOCOL.md) · [Implementation](study/evaluate.py)

| Forecast for a held-out course | Mean absolute error | Root mean squared error | Absolute error, equal campus weights |
| --- | ---: | ---: | ---: |
| Zero timing difference | **0.1606** | 0.2344 | **0.1513** |
| Mean of training courses | 0.1664 | 0.2333 | 0.1550 |
| Mean weighted by training enrollments | 0.1643 | **0.2332** | 0.1529 |
| Mean for the course's feedback format | 0.1772 | 0.2396 | 0.1769 |
| Format mean with tuned pooling | 0.1664 | 0.2333 | 0.1550 |

A different error measure changes the ranking. The enrollment-weighted model had the smallest root mean squared error, which gives larger misses more weight. On the primary absolute-error measure, the tuned model improved on zero at six campuses, tied at three and did worse at six. Removing one campus at a time from the paired error summary changed the average difference from −0.0004 to +0.0076. [Model scores](results/metrics.csv) · [Campus comparisons](results/site-comparison.csv) · [Omission sensitivity](results/robustness.csv)

## What would this change for an instructor?

For a course offering explanations, using only other explanation courses might seem like the natural forecast. That rule had the largest absolute error across the study. An instructor planning feedback timing has little evidence here for promising a gain based on format alone. A practical next step would be to specify the learning outcome in advance and compare timings on comparable material in their own class.

The size of the average also depends on whose experience counts equally. It was **−0.0237** per enrollment, **−0.0535** per course and **−0.0523** per campus. The campus-weighted 95% interval was **[−0.1160, +0.0114]** under an exchangeability assumption for campuses. Its 90% interval **[−0.1046, +0.00003]** extends beyond the illustrative ±0.10 margin. The data leave room for a meaningful timing difference under that margin. A second run removed both enrollments for each of the 13 students who appeared in two courses. All 38 classes remained, and zero again had the lowest primary absolute error (0.1625). [Weighting estimates](results/effects.csv) · [Intervals](results/intervals.csv) · [Sensitivity scores](results/metrics.csv)

## Reproduce the analysis

Python 3.12 and its standard library suffice. From the repository root:

```sh
make verify                    # test data integrity, rerun the study and cross-check the outputs
make source                    # independently retrieve and check both OSF source files
make reproduce                 # rewrite the result tables from the 38 published aggregates
```

To redraw the figure from the verified tables, install Matplotlib and run `python tools/plot_results.py`. The two populations, five forecasters and 38 courses yield **380 forecasts**. Independent code recomputes the out-of-campus comparisons. Raw student identifiers stay out of the repository. [Reference calculation](study/reference.py) · [Source checksums](data/source.json) · [Original study materials](https://osf.io/q84t7/)

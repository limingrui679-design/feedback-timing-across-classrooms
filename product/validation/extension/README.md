# Does course context help on a second learning platform?

The same four-week activity rule used for the Open University improved the individual Brier score in **34 of 39** XuetangX courses. At the preselected smoothing weight of 25, the weighted absolute class-rate error fell from 4.93 to 1.70 percentage points. Five courses still had larger errors. At weight 5, two courses improved at individual prediction while their class-rate errors grew. These are different checks of a prediction.

## A separate source with a different outcome

The public [XuetangX KDD Cup 2015 extract](https://github.com/noonlay/MOOCdata/tree/fe4644fa2d592970ad319a0fd59d81ca7278a999) has 96,408 enrollments from 67,059 users, with labels in both supplied partitions. This is a subset, not the full contest dataset or a leaderboard submission. The task labels subsequent inactivity over ten days after a 30-day observation window. See the [task description](https://pmc.ncbi.nlm.nih.gov/articles/PMC9875174/). No records from days 28 or 29 enter the features. The earlier Open University outcome combined failure and withdrawal. We transfer the estimation rule and refit the probabilities on a distinct education platform. Rates, course identities and endpoints are local to each study.

1. Original partitions shared 8,077 user IDs. Of the 93,306 enrollments active during days 0–27, keep each user's earliest eligible course by course start, course code, then enrollment ID. Keep the original split of that row. This leaves **49,006 training and 16,235 holdout learners**. Test learners are distinct, but courses and calendar periods overlap. This checks cross-learner performance retrospectively within known courses. A genuinely future class could behave differently.
2. Count active calendar days from timestamped events and use bands of 1–7, 8–14, 15–21 and 22–28 days. There is no reliable early roster for learners without activity. The pooled prediction is `(events + 1) / (n + 2)` using training dropout labels in each band. Course context sets `(course events + weight × pooled) / (course n + weight)` in that band. Keep the original weights 5, 25 and 100.
3. Compute both scores on identical holdout labels. Positive improvement is 1,000 times the difference in mean squared probability error. Also compare the absolute difference between the mean forecast and observed rate within course, weighted by holdout count. At 25, Brier loss falls from 0.12896 to 0.12609. Resampling 39 whole courses 10,000 times gives a conditional 95% interval of +1.63 to +4.51 per thousand. The bootstrap holds the fitted probabilities fixed. No tutoring, volunteer response or causal impact is measured.

## Reproduce

Use Python 3.11+ and NumPy. From this directory run `python3 -B experiment.py --check`. The [aggregate counts](counts.json) index course order, activity band, partition, binary outcome and frequency. No user IDs, free text or individual events are included. [Results](results.json) contain all course summaries for the main setting.

For the optional source audit install py7zr, then run the following commands. The archive and all eight input files are checked by SHA-256. Existing, extracted CSV files in `CACHE/KDDCUP2015data` can be used instead.

```sh
mkdir -p CACHE
curl -fLsS 'https://media.githubusercontent.com/media/noonlay/MOOCdata/fe4644fa2d592970ad319a0fd59d81ca7278a999/KDDCUP2015data.7z' -o CACHE/src.7z
python3 -B experiment.py --check --cache CACHE
```

[prepare.py](prepare.py) rebuilds the same aggregate from timestamps. It verifies IDs, date ranges and split membership before any scoring. Public source credit goes to XuetangX and the KDD Cup 2015 organizers. The repository above supplies the pinned mirror.

# Feedback timing across classrooms · Interactive edition

[Learn](https://business-reasoning.limingrui2.chatgpt.site/#lesson)  ·  [Teach](https://business-reasoning.limingrui2.chatgpt.site/#guide)  ·  [Feedback study](https://business-reasoning.limingrui2.chatgpt.site/#campus)

Change the unit of calibration from a course to a campus. Track both interval width and coverage across institutions.

[![Feedback study · desktop screenshot](screens/desktop.png)](https://business-reasoning.limingrui2.chatgpt.site/#campus)

## [Will every course be covered at three new campuses?](https://business-reasoning.limingrui2.chatgpt.site/?view=campus&site=11&design=0&subset=0#campus)

The original split covered a single campus 75% of the time. The rate dropped to 46.7% for all three. Select campus 11 and compare two calibration ranks to see how much the pooled figure can hide.

[![Interactive comparison](screens/decision.png)](https://business-reasoning.limingrui2.chatgpt.site/?view=campus&site=11&design=0&subset=0#campus)

[Method, source records and replication](decisions/README.md)

## Try it

At the 75% target and constant width, course calibration covers 28 of 38 courses and every course at 9 of 15 campuses in the displayed split. Campus calibration covers all courses at 10 campuses. Turn on enrollment scaling and inspect which campuses bring the total to 12.

The learning exercise keeps responses on the visitor’s device. Its self-checks report practice scores. The classroom study uses a separate published dataset with 2,081 observations. No learner outcomes are inferred from site traffic.

<details>
<summary>Mobile view</summary>

<a href="https://business-reasoning.limingrui2.chatgpt.site/#campus"><img src="screens/mobile.png" alt="Feedback study on a phone" width="315"></a>

</details>

## Architecture

```mermaid
flowchart TD
  A["38 courses at 15 campuses"] --> B["Select calibration unit and scale"]
  B --> C["Check interval coverage and width"]
  C --> D["Inspect course and campus errors"]
  D --> E["Save locally, compare runs or export JSON"]
```

| Component | Responsibility |
| --- | --- |
| [Release manifest](release.json) | Maps each experiment to its research revision and records SHA-256 for every publicly served file. |
| [Engine](public/engine.js) | Runs the calculations used in the experiment. |
| [Screen logic](public/app.js) | Maps input and scenario selections to the results shown on screen. |
| [Browser controls](public/studio.js) | Handles navigation, reset, local run history, comparisons, source links and export. |
| [Interaction tests](exercise.cjs) | Exercises this product’s controls and checks exported values. |

Open the [entry view](https://business-reasoning.limingrui2.chatgpt.site/#campus) and change one setting. Use **Save** to keep a run in this browser, then **Compare** to inspect a second configuration. **Export report** downloads settings, results and research revisions. The header’s **GitHub** link follows the active experiment.

The airline lesson and the feedback study run in separate views. No practice response enters the classroom dataset. The [companion repository](https://github.com/limingrui679-design/business-reasoning-studio/tree/main/product) carries the same runnable files. Its [direct link](https://business-reasoning.limingrui2.chatgpt.site/#lesson) opens the other experiment. Compare `release.json` across both repositories when updating this site.

## Verification

Independently recalculate crude and standardized rates, reverse the order of both groups and test scoring tolerance. Verify 456 classroom intervals across 12 settings, with 132 distinct partition summaries.

[Algorithm checks](test.mjs) · [Browser checks](browser.cjs) · [GitHub Actions](https://github.com/limingrui679-design/feedback-timing-across-classrooms/actions/workflows/product.yml)

From the repository root, start the app with the Python standard library. Serve the public directory only.

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory product/public
```

Open [the local experiment](http://127.0.0.1:8080/#campus). The static site runs without an application server. For verification use Node.js 22 or later and Chrome in a separate terminal.

```sh
cd product
npm test
npm ci --ignore-scripts --no-audit --no-fund
npm run test:browser
```

`npm test` works offline with the checked-in references. Browser tests launch a temporary loopback server, check five widths from 320 to 1,440 pixels and open each tab in a fresh 414-pixel context. They exercise exports, saved runs and repository links. The [workflow](../.github/workflows/product.yml) runs on pull requests and pushes to `main`. Run `npm run verify:live` after deployment to repeat the browser checks and compare every published file with this snapshot.

## Rebuild the research inputs

The full release is already in [public/](public/). To regenerate research data, run `python3 restore.py` from this directory in a clean working copy. It checks out the revisions below into the ignored `.inputs/` directory, using the local Git object store when possible. Additional repositories or missing revisions require access to GitHub.

- [business-reasoning-studio at `840e222d`](https://github.com/limingrui679-design/business-reasoning-studio/tree/840e222df2f6bae42c9a051a7afd34975376321d)
- [feedback-timing-across-classrooms at `3e52be18`](https://github.com/limingrui679-design/feedback-timing-across-classrooms/tree/3e52be1862224181dd1e5498886f8f9c8315565b)

Run `python3 -B build.py` with Python 3.11+. It checks original counts, the classroom intervals and 190 course-level prediction errors before writing the teaching data.

Review any regenerated data and reference changes before running `npm run record`. Rerun both local checks before publishing the contents of `public/`. The checksum file identifies the release under test. Updating it does not publish a site.

## Data credits

The [lesson sources](public/cases.json) cover Berkeley admissions and airline comparisons. [Classroom source metadata](public/feedback-source.json) describes the separate feedback study. Both source projects’ software license notices are retained in `public/`.

## How to compare runs

Save a baseline in the relevant view, change one input and open **Compare**. Each saved column shows current minus saved for eligible measurements. Percentages use percentage points. A change in the comparison scope suppresses the arithmetic while retaining both observations. The exported JSON includes the reading guide, the relevant input changes and the signed differences.

- **Did changing the mix change the answer?** Compare the crude and standardized rates using the same within-group data. Change the mix once. Explain which weights moved before revising your answer.
- **Which conclusion survives a change of weights?** Choose one case and vary the mix. Find the lowest and highest possible contrasts before testing a tolerance. Treat the tolerance as a discussion choice.
- **What does it mean to cover a campus?** Hold the target and split fixed. Change the calibration unit and compare interval width with the number of campuses where every course is covered. Coverage alone cannot identify a teaching effect.

## Can a forecast travel to a new cohort?

Failure or withdrawal fell by 4.78 percentage points across six modules. Once we hold the module mix fixed, the fall is still 4.56 points. Most of the difference is inside the modules.

[Open the comparison](https://business-reasoning.limingrui2.chatgpt.site/?study=course-mix) · [Data and method](validation/README.md) · [Recomputed results](validation/results.json)

## Does knowing the course improve a four-week forecast?

For 9,636 learners, course context lowered prediction error in 9 of 9 matched classes. Yet February’s BBB forecast still overestimated the risk of failure or withdrawal by 9.8 percentage points.

Use activity through day 27 to forecast withdrawal or failure. Fit on 2013 and test on different learners in the same 2014 intake. Course estimates borrow 25 observations from the pooled activity band. A positive forecast gap means overprediction. Intervals cover the paired change in loss, conditional on each fitted model.

The records describe Open University cohorts. A better forecast does not measure the impact of tutoring or the exercises on this site.

[Compare the results](https://business-reasoning.limingrui2.chatgpt.site/?replica=0.0) · [Reproduce the check](validation/replication/README.md) · [Aggregate results](validation/replication/results.json)

## Does course context help on another learning platform?

On 16,235 held-out XuetangX learners, course context reduced Brier loss in 34 of 39 courses. The weighted absolute class gap fell from 4.93 to 1.70 pp. On 10,376 Open University learners, loss fell in 5 of nine groups. The interval for the UK average includes zero.

On each platform, take one course per learner, count activity on days 0–27 and predict no activity on days 30–39. Shrink course estimates toward each activity band’s rate with weight 25. Refit locally. Compare the XuetangX split with a 2013 to 2014 Open University replay.

Inactivity refers to each platform’s recorded events. We compare people within each platform. The nine Open University groups span two intakes. These data cannot establish effects on grades or on participants in this studio.

[Explore all 8 comparisons](https://business-reasoning.limingrui2.chatgpt.site/?test=0.0) · [Run the experiment](validation/extension/README.md) · [Inspect the results](validation/extension/results.json)

Run `python3 product/validation/extension/views.py --check` from the repository root with Python 3.11+ to compare every chart with the checked results. Omit `--check` to rebuild the views.

## Checking the published response

Run `npm run verify:live` in this directory. The browser report records both the source SHA-256 and the SHA-256 received over HTTPS for every file. Local checks always require exact bytes. The hosting service can add a script immediately before the final closing body tag of a live HTML page. The checker verifies both surrounding byte ranges and pins the 1,114-byte script template, allowing only its request identifier and timestamp to vary. A changed template, a shifted insertion or any other difference fails verification.

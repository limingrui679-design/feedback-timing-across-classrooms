# Prediction across campuses

## Will every course be covered at three new campuses?

[Open the experiment](https://business-reasoning.limingrui2.chatgpt.site/?view=campus&site=11&design=0&subset=0#campus) · [Pinned data and methods](https://github.com/limingrui679-design/feedback-timing-across-classrooms/tree/a403f449d736241b180687a69f51c4d9555a155c/results)

[group_size.py](group_size.py) repeats the ManyClasses 1 evaluation using reported class sizes and course counts. A campus is covered when the intervals include every observed course effect at that campus. The analysis enumerates all disjoint training, calibration and test assignments across 15 campuses. The four designs have 1,046,045 assignments in total per population. Both the full enrolment data and the single-course subset are available.

For each held-out trio, count how many campuses pass. If exactly two pass there are two successful single-campus choices, one successful pair and no successful trio. Counting every choice uniformly gives the following rates.

| Fit | Calibration rank | One | Both | All three | Trios containing campus 11, all three covered |
|---:|---:|---:|---:|---:|---:|
| 5 | 6 of 7 | 75.0% | 58.3% | 46.7% | 630 / 72,072 |
| 3 | 9 of 9 | 90.0% | 81.8% | 75.0% | 6,705 / 20,020 |

The last column uses all enrolments. It measures the whole group conditional on membership. A campus can pass individually even when a different member fails. For a group of size `h`, rank `k` and calibration size `m`, exhaustive coverage under distinct scores must equal `C(k+h−1,h) / C(m+h,h)`. We check this identity for every design and verify that membership counts add to three times the total in every bin.

The unconditional percentages follow from ranks. The conditional differences help identify which campus combinations are hard to cover. All assignments reuse the same campuses. The detail page also reports interval widths, which help weigh the cost of wider coverage.

## Reproduce the comparisons

Run these commands from `product/` with Python 3.11 or newer, Node 22+ and Chrome. The Python checks use the standard library.

```sh
python3 -B decisions/check.py
npm ci --ignore-scripts
npm test
npm run test:browser
```

Each repository verifies the bundled measurements against the underlying detail pages. The raw replay runs where the corresponding archive is present. To check the original files stored in a companion repository, point `--also` at its root.

The `--write` flag updates the local measurement file after validation. Inspect the difference, then run `npm run record` to refresh file checksums. The browser suite checks controls, numerical outputs and return links at 320 and 1,280 pixels. Run `node decisions/browser.cjs --live` to repeat the selection tests on the public site.

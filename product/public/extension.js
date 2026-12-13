// Generated from product/validation/extension/results.json by views.py.
export default {
  "title": "Does course context help on another learning platform?",
  "answer": "On 16,235 held-out XuetangX learners, course context reduced Brier loss in 34 of 39 courses. The weighted absolute class gap fell from 4.93 to 1.70 pp, but grew in 5 courses.",
  "metric": "Reduction in Brier loss per 1,000 learners",
  "unit": "",
  "digits": 3,
  "method": "Keep the first active course per learner and use only days 0–27. Refit the Open University rule on a public XuetangX split. Shrink course-specific rates toward the overall active-day rates. The preset weight is 25. Resample entire courses for the intervals.",
  "boundary": "The outcome is later inactivity, not a failing grade. Classes are shared between folds, learners are separate. This retrospective split cannot test a live intervention.",
  "source": "XuetangX · KDD Cup 2015 public training extract",
  "sourceUrl": "https://github.com/noonlay/MOOCdata/tree/fe4644fa2d592970ad319a0fd59d81ca7278a999",
  "key": "education",
  "tag": "39 courses",
  "teaser": "Course context improved predictions in 34 courses. In five, the class estimate moved further from the observed rate.",
  "action": "Compare courses",
  "filter": "Measure",
  "code": "https://github.com/limingrui679-design/business-reasoning-studio/tree/main/product/validation/extension",
  "views": [
    {
      "name": "Individual loss",
      "note": "A positive gain means a lower Brier loss than the pooled estimate. The whiskers resample whole courses. Prior weight 25 was set before testing.",
      "rows": [
        [
          "Pooled",
          0,
          "One probability per active-day band"
        ],
        [
          "Prior weight 5",
          2.82,
          "32 of 39 courses improved. Absolute course gap 1.68 pp.",
          [
            1.581,
            4.458
          ]
        ],
        [
          "Prior weight 25",
          2.872,
          "34 of 39 courses improved. Absolute course gap 1.70 pp.",
          [
            1.631,
            4.506
          ]
        ],
        [
          "Prior weight 100",
          2.833,
          "34 of 39 courses improved. Absolute course gap 1.76 pp.",
          [
            1.628,
            4.432
          ]
        ]
      ],
      "metric": "Reduction in Brier loss per 1,000 learners",
      "unit": "",
      "digits": 3
    },
    {
      "name": "Class calibration",
      "note": "Weight the absolute gap between predicted and observed class rates by class size. A smaller gap is better.",
      "rows": [
        [
          "Pooled",
          4.9343751,
          "Each activity band shares a rate across courses."
        ],
        [
          "Prior weight 5",
          1.6817062,
          "9 of 39 courses had a larger absolute gap."
        ],
        [
          "Prior weight 25",
          1.6993586,
          "5 of 39 courses had a larger absolute gap."
        ],
        [
          "Prior weight 100",
          1.7558411,
          "6 of 39 courses had a larger absolute gap."
        ]
      ],
      "metric": "Absolute class gap (percentage points)",
      "unit": " pp",
      "digits": 2
    },
    {
      "name": "Change in gap",
      "note": "Compare each setting with the same pooled baseline. Negative values mean the class estimate moved closer to the observed rate.",
      "rows": [
        [
          "Prior weight 5",
          -3.2526689,
          "Brier loss fell in 32 courses.",
          [
            -4.501226,
            -1.995467
          ]
        ],
        [
          "Prior weight 25",
          -3.2350165,
          "Brier loss fell in 34 courses.",
          [
            -4.459043,
            -2.001688
          ]
        ],
        [
          "Prior weight 100",
          -3.1785339,
          "Brier loss fell in 34 courses.",
          [
            -4.346794,
            -2.001451
          ]
        ]
      ],
      "metric": "Change in absolute gap (percentage points)",
      "unit": " pp",
      "digits": 2
    },
    {
      "name": "Across courses",
      "note": "The same courses can improve on one measure and deteriorate on another. Each course counts once here.",
      "rows": [
        [
          "Prior weight 5",
          32,
          "Individual loss fell but the class gap grew in 2 courses."
        ],
        [
          "Prior weight 25",
          34,
          "Individual loss fell but the class gap grew in 0 courses."
        ],
        [
          "Prior weight 100",
          34,
          "Individual loss fell but the class gap grew in 1 courses."
        ]
      ],
      "metric": "Courses with lower Brier loss out of 39",
      "unit": "",
      "digits": 0
    }
  ]
};

// Generated from product/validation/extension/results.json by views.py.
export default {
  "title": "Does course context help on another learning platform?",
  "answer": "On 16,235 held-out XuetangX learners, course context reduced Brier loss in 34 of 39 courses. The weighted absolute class gap fell from 4.93 to 1.70 pp. On 10,376 Open University learners, loss fell in 5 of nine groups. The interval for the UK average includes zero.",
  "metric": "Reduction in Brier loss per 1,000 learners",
  "unit": "",
  "digits": 3,
  "method": "On each platform, take one course per learner, count activity on days 0–27 and predict no activity on days 30–39. Shrink course estimates toward each activity band’s rate with weight 25. Refit locally. Compare the XuetangX split with a 2013 to 2014 Open University replay.",
  "boundary": "Inactivity refers to each platform’s recorded events. We compare people within each platform. The nine Open University groups span two intakes. These data cannot establish effects on grades or on participants in this studio.",
  "source": "XuetangX (KDD Cup 2015) and Open University (OULAD)",
  "sourceUrl": "https://github.com/noonlay/MOOCdata/tree/fe4644fa2d592970ad319a0fd59d81ca7278a999",
  "key": "education",
  "tag": "Two platforms",
  "teaser": "With the same ten-day outcome, course context helped in 34 of 39 XuetangX courses and five of nine Open University groups.",
  "action": "Compare platforms",
  "filter": "Measure",
  "code": "https://github.com/limingrui679-design/business-reasoning-studio/tree/main/product/validation/extension",
  "views": [
    {
      "name": "XuetangX · Individual loss",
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
      "name": "XuetangX · Class calibration",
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
      "name": "XuetangX · Change in gap",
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
      "name": "XuetangX · Across courses",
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
    },
    {
      "name": "Same 10 days · loss",
      "note": "Fit within each platform. Both count days 0–27 and measure inactivity on days 30–39. Intervals resample courses. The nine British groups give wide intervals that include zero. The displayed difference is descriptive.",
      "rows": [
        [
          "XuetangX",
          2.8717097,
          "16,235 held out. Loss fell in 34 of 39 groups.",
          [
            1.63127,
            4.505718
          ]
        ],
        [
          "Open University",
          1.0184886,
          "10,376 held out. Loss fell in 5 of 9 groups.",
          [
            -0.314916,
            2.936848
          ]
        ]
      ],
      "metric": "Brier improvement × 1,000 at weight 25",
      "unit": "",
      "digits": 3,
      "filings": [
        [
          "Open University clicks · UCI",
          "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset"
        ]
      ]
    },
    {
      "name": "Same 10 days · class gap",
      "note": "A negative change means closer agreement between the predicted and recorded inactivity rates. Both platforms improve on average. The smaller study remains uncertain.",
      "rows": [
        [
          "XuetangX",
          -3.2350165,
          "Absolute gap 4.93 → 1.70 pp. Larger gaps in 5 groups.",
          [
            -4.459043,
            -2.001688
          ]
        ],
        [
          "Open University",
          -1.1769064,
          "Absolute gap 3.15 → 1.97 pp. Larger gaps in 3 groups.",
          [
            -2.685297,
            0.085615
          ]
        ]
      ],
      "metric": "Change in class gap at weight 25",
      "unit": " pp",
      "digits": 2,
      "filings": [
        [
          "Open University clicks · UCI",
          "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset"
        ]
      ]
    },
    {
      "name": "Open University · weights",
      "note": "Keep the same people and outcome at each weight. The pooled comparator uses activity bands alone. Course information receives less weight as the prior grows.",
      "rows": [
        [
          "Prior weight 5",
          0.9269311,
          "Absolute gap 2.04 pp. Loss improved in 5 groups.",
          [
            -0.410617,
            2.760223
          ]
        ],
        [
          "Prior weight 25",
          1.0184886,
          "Absolute gap 1.97 pp. Loss improved in 5 groups.",
          [
            -0.314916,
            2.936848
          ]
        ],
        [
          "Prior weight 100",
          1.1333023,
          "Absolute gap 1.94 pp. Loss improved in 5 groups.",
          [
            -0.158398,
            3.156992
          ]
        ]
      ],
      "metric": "Brier improvement × 1,000",
      "unit": "",
      "digits": 3,
      "filings": [
        [
          "Open University clicks · UCI",
          "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset"
        ]
      ]
    },
    {
      "name": "Open University · modules",
      "note": "Fit the 2013 module and intake, then score different learners in 2014. B denotes February and J October. Values above zero favor the course estimate.",
      "rows": [
        [
          "AAA-J",
          -1.976005,
          "44 of 318 inactive. Signed gap +0.15 → -2.21 pp."
        ],
        [
          "BBB-B",
          -1.272883,
          "225 of 1180 inactive. Signed gap +5.68 → +6.44 pp."
        ],
        [
          "BBB-J",
          0.54795,
          "467 of 1768 inactive. Signed gap +2.43 → +0.80 pp."
        ],
        [
          "DDD-B",
          2.541066,
          "188 of 981 inactive. Signed gap -3.99 → -0.61 pp."
        ],
        [
          "DDD-J",
          0.126478,
          "186 of 1396 inactive. Signed gap +2.22 → +1.75 pp."
        ],
        [
          "EEE-J",
          8.338772,
          "97 of 1014 inactive. Signed gap +7.46 → -0.87 pp."
        ],
        [
          "FFF-B",
          -0.255655,
          "182 of 1232 inactive. Signed gap -0.96 → +0.91 pp."
        ],
        [
          "FFF-J",
          0.772497,
          "284 of 1862 inactive. Signed gap -2.76 → -2.04 pp."
        ],
        [
          "GGG-J",
          -0.830164,
          "208 of 625 inactive. Signed gap -1.15 → +3.03 pp."
        ]
      ],
      "metric": "Brier improvement × 1,000 at weight 25",
      "unit": "",
      "digits": 3,
      "filings": [
        [
          "Open University clicks · UCI",
          "https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset"
        ]
      ]
    }
  ]
};

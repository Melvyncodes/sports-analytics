# Sports and experiment analytics

Three independent, reproducible case studies and the original interactive shooting calculator.

| Case study | What to review |
| --- | --- |
| [D’Tigress at Paris 2024](https://melvyncodes.github.io/sports-analytics/case-studies/d-tigress/) | Compare quarter-end margins from all four games using identical scales and audited box-score tables. |
| [Warri Wolves, home and away](https://melvyncodes.github.io/sports-analytics/case-studies/warri-wolves/) | Five-slide, print-ready insight deck, two SQLite queries and a league-adjustment reconciliation. |
| [Hillstrom email A/B/n experiment](https://melvyncodes.github.io/sports-analytics/case-studies/email-experiment/) | Reproducible incrementality analysis with two adjusted email-vs-holdout comparisons. |

Run `python -m http.server 8000 --bind 127.0.0.1` and open `http://127.0.0.1:8000/`
to use the pages offline. The pages use local HTML/CSS only; Python generates
them from the public aggregates. No API keys, accounts, trackers, or raw customer
records are included.

```sh
python -m unittest discover -s case-studies -p 'test_*.py'
python case-studies/build_pages.py --check
node --test
```

## Two-Point Shot Lab

Explore two-point shooting against a fixed 50% reference. The Wilson interval describes sampling uncertainty under independent shots with the same success chance. Real shots vary by player and defense.

Run `python -m http.server 8000` in this directory and open http://localhost:8000/.
Enter 6 for shots made and 10 for shots attempted, then select **Analyze shots**.
Expect 60% made, 1.20 points per shot and an interval from 31.3% to 83.2%.
Select **60 / 100** to see how a larger sample narrows that interval at the same shooting rate.

The form in index.html feeds app.mjs, which calls summarize in model.mjs.
All calculations run in browser memory. Refreshing restores the defaults.
No account, API key or database is needed.

Run `node --test` with Node 22 or later to check the example, boundaries and invalid inputs.


## Design reference

[NBA Shot Profile Dashboard](https://github.com/fengmang/nba-shot-dashboard) informed the separate shooting metrics and comparison chart. This lab uses shot counts, so the chart shows a Wilson interval and a reference line.

# Two-Point Shot Lab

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

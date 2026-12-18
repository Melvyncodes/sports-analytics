# Why Warri Wolves earned 20 points but the table showed 17

**2026/27 NPFL · 17 completed matches through December 13, 2026 (WAT)**

Warri Wolves earned **17 of their 20 on-field points at home (85%)**. The league table also showed 17 points, but for a different reason: **17 home points + 3 away points − 3 deducted points = 17 official points**.

| Designation | Played | W–D–L | Goals for | Goals against | Points | Points per game |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Home | 9 | 5–2–2 | 12 | 8 | 17 | 1.89 |
| Away | 8 | 0–3–5 | 3 | 10 | 3 | 0.38 |
| On the pitch | 17 | 5–5–7 | 15 | 18 | 20 | |
| Official table | 17 | 5–5–7 | 12 | 18 | 17 | |

The league also deducted three goals for, taking the club from 15 on-field goals to 12 in the table. That moved goal difference from −3 to −6. Neither deduction belongs to a match or a venue. Using official points as the denominator would incorrectly put the share earned at home at 100%.

## How the numbers were checked

1. Read each completed score in the [NPFL fixture grid](https://npfl.com.ng/fixtures-results/) from Warri Wolves’ perspective. A kickoff time in the score column is not a 0–0 draw.
2. Use the date played for the cutoff, not the round number. The match listed as round two was played after rounds three through six.
3. Aggregate the match stats in SQLite. Apply the [league’s reported deduction](https://npfl.com.ng/2026/10/29/big-stakes-as-euromatchnpfl-enters-11th-round/) to the club totals once, then reconcile against the [NPFL table](https://npfl.com.ng/npfl-table/).

“Home” means designated home team, not crowd attendance. The split describes this snapshot. It does not establish why home results differed or predict future fixtures. The table link updates as the season progresses.

## Run the checks

Run `python reconcile.py` in this directory with Python 3.10+. The included test uses **invented schedules and scores** to check date ordering, an unplayed fixture, a completed fixture beyond the cutoff, venue splits, a deduction applied only once and duplicate fixture IDs. The public repo contains only aggregates from the analysis, not the league’s fixture export.

For an independently obtained private CSV, use columns `match_id,played_on,venue,goals_for,goals_against`. Use ISO dates, H/A venue codes, and blank scores for unplayed fixtures. Then run:

```sh
python reconcile.py YOUR_FILE.csv --as-of 2026-12-13 \
  --reported-on 2026-10-29 --points-delta -3 --goals-for-delta -3
```

October 29 is the date of the cited league report, not an assertion about the exact effective time of the ruling.

## Reproduce the full benchmark and insight deck

The [five-slide deck](https://melvyncodes.github.io/sports-analytics/case-studies/warri-wolves/) distinguishes the club’s absolute home/away split from its league benchmark. Use browser Print → Save as PDF for one slide per page. This presentation compares other clubs on **pooled points per match**, not the mean of club means.

Save the official 2026/27 fixture grid as HTML, then run:

```sh
python benchmark.py YOUR_FIXTURE_GRID.html --as-of 2026-12-13
```

The parser expects the site’s SportsPress result table (WAT dates and score cells). SQLite expands each completed match into two venue appearances, computes peer totals, and reconciles the club against separately dated adjustments. The source table is mutable; a later re-download can contain corrected results. `aggregate.json` preserves the verified December 13 aggregates. No fixture rows are bundled. Records are descriptive and do not isolate travel, venue, or opponent effects.

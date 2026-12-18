# D’Tigress, quarter by quarter

[Read the case study](https://melvyncodes.github.io/sports-analytics/case-studies/d-tigress/).

Scope: all four of Nigeria’s 2024 Olympic women’s basketball games (three group games and one quarterfinal). Values come from the official FIBA box scores linked beside each chart. `games.json` contains a short factual transcription of points by quarter. Each row’s quarter scores are summed independently and checked against the published final.

Quarter margin = Nigeria points minus opponent points in that quarter. The plotted quantity is the cumulative margin since tipoff, not the isolated quarter margin. All charts use the same −30 to +20 vertical domain, with an exact zero reference. Full tabular values are available on the page. This four-game description is not opponent- or possession-adjusted.

To rebuild the HTML, run `python case-studies/build_pages.py` at repository root.

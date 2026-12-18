# Hillstrom email experiment · An intent-to-treat analysis

[Open the portfolio case study](https://melvyncodes.github.io/sports-analytics/case-studies/email-experiment/).

In the 2008 MineThatData challenge, 64,000 customers were assigned to men’s merchandise email, women’s merchandise email, or no email. The primary outcome here is a purchase within two weeks, with one observation per CSV row and every assigned record counted. The creative labels do not identify customer gender. This is a retrospective reanalysis, not a new experiment or multi-touch attribution study.

## Reproduce

1. Read [Kevin Hillstrom’s brief](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) and obtain the CSV separately. The original file endpoint returned HTTP 503 on the verification date. The analysis used this [pinned public mirror](https://github.com/W-Tran/uplift-modelling/blob/0b9b1787a33a0f67bd66dda6910b08fa67c1564d/data/hillstrom/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv), SHA-256 `27bab8c5d3669f26ec08ebb50a0a78317542f29501156f2e2af6781fab4cd7e2`.
2. Run `python analyze.py /path/to/hillstrom.csv` (Python 3.11+, standard library only). The script uses only assignment and binary conversion, rejects missing/invalid rows, and does not assume identical feature vectors belong to a duplicate customer. No stable customer identifier exists in this file.
3. Verify cohort sizes and rates rounded to two decimal percentage points against [Radcliffe, tables 1–2](https://stochasticsolutions.com/pdf/HillstromChallenge.pdf#page=3): no email 21,306 / 0.57%, women’s 21,387 / 0.88%, men’s 21,307 / 1.25%.

The repository publishes only the derived counts/estimates and the software, not the customer-level CSV. No rights to redistribute the source data are asserted.

## Inference

The sample-ratio check uses Pearson’s chi-square statistic with a 1:1:1 allocation hypothesis. For each of the two campaign-vs-control contrasts, compute a risk difference, two-sided pooled score z-test, and Newcombe’s unpaired Wilson score interval. The p-values are Bonferroni-adjusted over two tests. Individual intervals are 97.5% approximate intervals (approximately 95% joint coverage by Bonferroni), not the spread of repeated samples. Reusing the same control creates dependence, which does not invalidate the Bonferroni bound. The method assumes independent observations across the randomized customers and takes the source’s assignment description as given.

A larger purchase lift is not necessarily a larger margin or ROI. The recommendation is to test the higher-lift creative in a new pilot, subject to unit economics, not to replay the historical effect as a forecast.

"""Reproduce Hillstrom's purchase results from a locally supplied source CSV."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import NormalDist

CONTROL, WOMEN, MEN = "No E-Mail", "Womens E-Mail", "Mens E-Mail"
ARMS = (CONTROL, WOMEN, MEN)

def wilson(x, n, confidence):
    z = NormalDist().inv_cdf((1 + confidence) / 2)
    p = x / n
    d = 1 + z*z/n
    m = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return max(0, m-h), min(1, m+h)

def compare(x, n, y, m, confidence=.975):
    p, q = x/n, y/m
    pl, pu = wilson(x, n, confidence)
    ql, qu = wilson(y, m, confidence)
    delta = p-q
    lo = delta - math.hypot(p-pl, qu-q)
    hi = delta + math.hypot(pu-p, q-ql)
    pool = (x+y)/(n+m)
    se = math.sqrt(pool*(1-pool)*(1/n+1/m))
    p_value = math.erfc(abs(delta/se)/math.sqrt(2)) if se else 1.0
    return dict(purchases_per_1000=delta*1000, ci_per_1000=[lo*1000,hi*1000],
                p_value=p_value, bonferroni_p=min(1.0,2*p_value))

def summarize(n, x):
    if any(n[a] < 1 or not 0 <= x[a] <= n[a] for a in ARMS):
        raise ValueError("Three populated arms and valid purchase counts required")
    total = sum(n[a] for a in ARMS)
    expected = total / 3
    chi2 = sum((n[a]-expected)**2 / expected for a in ARMS)
    return {"assignments": total, "allocation_chi2": chi2, "allocation_df": 2,
            "allocation_p": math.exp(-chi2/2),
            "arms": {a: {"n": n[a], "purchases": x[a], "rate": x[a]/n[a]} for a in ARMS},
            "comparisons": {a: compare(x[a], n[a], x[CONTROL], n[CONTROL])
                            for a in (WOMEN, MEN)}}

def analyze(rows):
    n, x = Counter(), Counter()
    for idx, row in enumerate(rows, 2):
        a, y = row.get("segment"), row.get("conversion")
        if a not in ARMS or y not in {"0","1"}:
            raise ValueError(f"Unknown assignment or non-binary outcome on row {idx}")
        n[a] += 1
        x[a] += int(y)
    return summarize(n, x)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    args = ap.parse_args()
    with args.csv.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        if not {"segment","conversion"}.issubset(rows.fieldnames or []):
            ap.error("CSV must have segment and conversion columns")
        result = analyze(rows)
    with args.csv.open("rb") as f:
        result["input_sha256"] = hashlib.file_digest(f, "sha256").hexdigest()
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

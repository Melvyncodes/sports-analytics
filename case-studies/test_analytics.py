import importlib
import json
from pathlib import Path
import sys
import unittest

from build_pages import load, render_all

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT/"email-experiment"), str(ROOT/"warri-wolves")]
ab = importlib.import_module("analyze")
warri = importlib.import_module("benchmark")

def match(k, d, home, away, score):
    return f'<tr class="sp-row"><td class="data-date" content="{d}T16:00+01:00"><a href="/event/{k}/">Day</a></td><td class="data-event">{home} vs {away}</td><td class="data-time">{score}</td></tr>'

class AnalyticsTests(unittest.TestCase):
    def test_experiment_matches_primary_report_and_recomputes(self):
        a=load("email-experiment")
        expected={ab.CONTROL:(21306,0.57),ab.WOMEN:(21387,0.88),ab.MEN:(21307,1.25)}
        for k,(n, rate_percent) in expected.items():
            self.assertEqual(a['arms'][k]['n'],n)
            self.assertEqual(round(a['arms'][k]['rate']*100,2),rate_percent)
        result=ab.summarize({k:v['n'] for k,v in a["arms"].items()},
                            {k:v['purchases'] for k,v in a["arms"].items()})
        self.assertEqual({k:v for k,v in a.items() if k!='input_sha256'},result)
        self.assertEqual(result['assignments'],64000)
        self.assertAlmostEqual(result['allocation_p'],0.9036929576)
        for diff in result["comparisons"].values():
            lo,hi=diff['ci_per_1000']
            self.assertLess(lo,diff["purchases_per_1000"])
            self.assertLess(diff["purchases_per_1000"],hi)
            self.assertGreater(lo,0)
            self.assertAlmostEqual(diff['bonferroni_p'],2*diff["p_value"])

    def test_rejects_bad_conversion(self):
        with self.assertRaisesRegex(ValueError, "non-binary"):
            ab.analyze([{'segment':ab.CONTROL,'conversion':''}])

    def test_warri_snapshot_accounting(self):
        a=load("warri-wolves")
        self.assertEqual(sum(a['results'].values()),a['fixtures'])
        self.assertEqual(sum(r["matches"] for r in a["segments"]),2*a["fixtures"])
        r=a['results']
        self.assertEqual(sum(s["points"] for s in a["segments"]),3*(r['home_wins']+r['away_wins'])+2*r['draws'])
        raw, official=(a['reconciliation'][k] for k in ('On pitch','Official'))
        self.assertEqual((raw[-1],official[-1],raw[4],official[4]),(20,17,15,12))

    def test_parser_cutoff_and_score_gate(self):
        rows=[match("m1","2026-12-04","Warri Wolves","B","2 - 1"),
              match("m2","2026-12-05","C","Warri Wolves","0 - 0"),
              match("m3","2026-12-06","B","C","4:00 pm"),
              match("m4","2026-12-14","Warri Wolves","C","1 - 0")]
        snapshot=warri.analyze("".join(rows),"2026-12-13",adjustment=False)
        self.assertEqual(snapshot["fixtures"],2)
        self.assertEqual(snapshot["reconciliation"]["On pitch"][-1],4)
        self.assertEqual(snapshot["results"],{"home_wins":1,"draws":1,"away_wins":0})
        with self.assertRaises(warri.sqlite3.IntegrityError):
            warri.analyze("".join(rows+[rows[0]]),"2026-12-13")

    def test_generated_pages_are_current_and_quarters_reconcile(self):
        render_all(check=True)
        for g in load("d-tigress","games.json"):
            self.assertEqual([sum(g["nigeria"]),sum(g["other"])],g["final"])

if __name__ == '__main__':
    unittest.main()

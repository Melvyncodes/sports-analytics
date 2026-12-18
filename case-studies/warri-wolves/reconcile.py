"""Run with no arguments for an offline test using invented fixture rows."""
import argparse
import csv
from datetime import date
from pathlib import Path
import sqlite3

SCHEMA = """
CREATE TABLE matches (
    match_id TEXT PRIMARY KEY NOT NULL,
    played_on TEXT NOT NULL,
    venue TEXT NOT NULL CHECK (venue IN ('H','A')),
    goals_for INTEGER CHECK (goals_for >= 0),
    goals_against INTEGER CHECK (goals_against >= 0),
    CHECK ((goals_for IS NULL) = (goals_against IS NULL))
);
CREATE TABLE adjustments (
    decision_id TEXT PRIMARY KEY NOT NULL,
    reported_on TEXT NOT NULL,
    points_delta INTEGER NOT NULL,
    goals_for_delta INTEGER NOT NULL
);
"""
QUERY = """
WITH completed AS (
    SELECT venue, goals_for AS gf, goals_against AS ga,
           CASE WHEN goals_for > goals_against THEN 3
                WHEN goals_for = goals_against THEN 1 ELSE 0 END AS pts
    FROM matches
    WHERE played_on <= :as_of AND goals_for IS NOT NULL
),
venue_totals AS (
    SELECT venue, COUNT(*) AS played, SUM(pts = 3) AS wins,
           SUM(pts = 1) AS draws, SUM(pts = 0) AS losses,
           SUM(gf) AS gf, SUM(ga) AS ga, SUM(pts) AS pts
    FROM completed GROUP BY venue
),
pitch AS (
    SELECT COUNT(*) AS played, COALESCE(SUM(pts = 3), 0) AS wins,
           COALESCE(SUM(pts = 1), 0) AS draws, COALESCE(SUM(pts = 0), 0) AS losses,
           COALESCE(SUM(gf), 0) AS gf, COALESCE(SUM(ga), 0) AS ga,
           COALESCE(SUM(pts), 0) AS pts
    FROM completed
),
sanctions AS (
    SELECT COALESCE(SUM(points_delta), 0) AS points,
           COALESCE(SUM(goals_for_delta), 0) AS goals
    FROM adjustments WHERE reported_on <= :as_of
)
SELECT * FROM venue_totals
UNION ALL
SELECT 'On pitch', played, wins, draws, losses, gf, ga, pts FROM pitch
UNION ALL
SELECT 'Official', played, wins, draws, losses, gf + goals, ga, pts + points
FROM pitch CROSS JOIN sanctions;
"""

def setup():
    db = sqlite3.connect(":memory:")
    db.executescript(SCHEMA)
    return db

def summarize(db, as_of):
    return {row[0]: tuple(row[1:]) for row in db.execute(QUERY, {"as_of": as_of})}

def self_test():
    with setup() as db:
        db.executemany("INSERT INTO matches VALUES (?,?,?,?,?)", [
            ("round2","2027-02-24","H",2,0), ("round3","2027-02-12","A",1,1),
            ("round4","2027-02-27","A",0,1), ("scheduled","2027-02-16","H",None,None),
            ("after-cut","2027-03-06","H",4,0),
        ])
        db.execute("INSERT INTO adjustments VALUES ('D1','2027-02-23',-2,-1)")
        early = summarize(db, "2027-02-22")
        assert early["On pitch"] == early["Official"] == (1,0,1,0,1,1,1)
        totals = summarize(db, "2027-02-28")
        assert totals["H"] == (1,1,0,0,2,0,3)
        assert totals["A"] == (2,0,1,1,1,2,1)
        assert totals["On pitch"] == (3,1,1,1,3,2,4)
        assert totals["Official"] == (3,1,1,1,2,2,2)
        try:
            db.execute("INSERT INTO matches VALUES ('round2','2027-02-26','H',2,0)")
        except sqlite3.IntegrityError:
            pass
        else:
            raise AssertionError("Duplicate rescheduled fixture was accepted")
    print("6 checks passed: chronological cutoff, venue splits, raw/adjusted totals, duplicate fixture")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("file", type=Path, nargs="?")
    p.add_argument("--as-of", type=date.fromisoformat)
    p.add_argument("--reported-on", type=date.fromisoformat)
    p.add_argument("--points-delta", type=int, default=0)
    p.add_argument("--goals-for-delta", type=int, default=0)
    args = p.parse_args()
    if not args.file:
        self_test()
        return
    if not args.as_of or ((args.points_delta or args.goals_for_delta) and not args.reported_on):
        p.error("use --as-of for a CSV and --reported-on for any adjustment")
    with setup() as db, args.file.open(newline="",encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if not r["match_id"].strip():
                p.error("match_id cannot be blank")
            db.execute("INSERT INTO matches VALUES (?,?,?,?,?)", (
                r["match_id"], date.fromisoformat(r["played_on"]).isoformat(), r["venue"],
                int(r["goals_for"]) if r["goals_for"].strip() else None,
                int(r["goals_against"]) if r["goals_against"].strip() else None,
            ))
        if args.reported_on:
            db.execute("INSERT INTO adjustments VALUES (?,?,?,?)",
                       ("adjustment",args.reported_on.isoformat(),args.points_delta,args.goals_for_delta))
        print("Group: played, wins, draws, losses, goals for, goals against, points")
        for key, values in summarize(db,args.as_of.isoformat()).items():
            print(f"{key}: {', '.join(map(str, values))}")

if __name__ == "__main__":
    main()

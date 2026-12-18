"""Parse a saved official NPFL grid; emit dated aggregate metrics, not fixture rows."""
import argparse
from datetime import date
from html.parser import HTMLParser
import json
import re
import sqlite3
from pathlib import Path
from reconcile import setup, summarize

class FixtureGrid(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = self.cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get("class", "").split()
        if tag == "tr":
            self.row = {} if "sp-row" in classes else None
        if tag == "td" and self.row is not None:
            self.cell = next((k for k in ("data-date", "data-event", "data-time")
                              if k in classes), None)
            if self.cell:
                self.row[self.cell] = a.get("content", "")[:10] if self.cell == "data-date" else ""
        if tag == "a" and self.cell == "data-date":
            self.row["id"] = a.get("href", "").rstrip("/").rsplit("/", 1)[-1]

    def handle_data(self, data):
        if self.cell in ("data-event", "data-time"):
            self.row[self.cell] += data

    def handle_endtag(self, tag):
        if tag == "td":
            self.cell = None
        elif tag == "tr":
            if self.row is not None:
                self.rows.append(self.row)
            self.row = self.cell = None

QUERY = """
WITH club_appearances AS (
    SELECT home AS club, 'Home' AS venue,
           CASE WHEN hg>ag THEN 3 WHEN hg=ag THEN 1 ELSE 0 END AS pts
    FROM fixtures WHERE day<=:cutoff
    UNION ALL
    SELECT away, 'Away', CASE WHEN ag>hg THEN 3 WHEN ag=hg THEN 1 ELSE 0 END
    FROM fixtures WHERE day<=:cutoff
)
SELECT CASE WHEN club=:club THEN :club ELSE 'Other clubs' END AS club_group,
       venue, COUNT(*) AS matches, SUM(pts) AS points
FROM club_appearances GROUP BY club_group, venue ORDER BY club_group, venue DESC
"""

def analyze(html, cutoff, club="Warri Wolves", adjustment=True):
    parser = FixtureGrid()
    parser.feed(html)
    if not parser.rows:
        raise ValueError("The expected fixture grid was not found")
    data = []
    for row in parser.rows:
        score = re.fullmatch(r"\s*(\d+)\s*[-–]\s*(\d+)\s*", row.get("data-time", ""))
        if not score:
            continue  # times and placeholders are not completed scores
        home, away = (" ".join(name.split()) for name in row["data-event"].split(" vs "))
        key = row["id"]
        if not key or not home or not away or home == away:
            raise ValueError("Invalid match identity or team")
        data.append((key, date.fromisoformat(row["data-date"]).isoformat(),
                     home, away, int(score[1]), int(score[2])))
    with sqlite3.connect(":memory:") as db, setup() as club_db:
        db.execute("""CREATE TABLE fixtures (
           id TEXT NOT NULL PRIMARY KEY, day TEXT NOT NULL, home TEXT NOT NULL,
           away TEXT NOT NULL, hg INTEGER NOT NULL, ag INTEGER NOT NULL)""")
        db.executemany("INSERT INTO fixtures VALUES (?,?,?,?,?,?)", data)
        for key, day, home, away, hg, ag in data:
            if club in (home, away):
                h = home == club
                club_db.execute("INSERT INTO matches VALUES (?,?,?,?,?)",
                                (key, day, "H" if h else "A", hg if h else ag, ag if h else hg))
        if adjustment and club == "Warri Wolves":
            club_db.execute("INSERT INTO adjustments VALUES ('NPFL-2026-10-29','2026-10-29',-3,-3)")
        counts = db.execute("""SELECT COUNT(*), SUM(hg>ag), SUM(hg=ag), SUM(hg<ag)
                            FROM fixtures WHERE day<=?""", (cutoff,)).fetchone()
        if not counts[0]:
            raise ValueError("No completed fixtures for cutoff")
        segments = [dict(zip(("club_group","venue","matches","points"), r))
                    for r in db.execute(QUERY, {"cutoff": cutoff, "club": club})]
        return {"cutoff": cutoff, "fixtures": counts[0], "results": dict(
            zip(("home_wins", "draws", "away_wins"), counts[1:])), "segments": segments,
            "reconciliation": summarize(club_db, cutoff)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("html", type=Path)
    p.add_argument("--as-of", type=date.fromisoformat, default=date(2026, 12, 13))
    a = p.parse_args()
    print(json.dumps(analyze(a.html.read_text(encoding="utf-8"), a.as_of.isoformat()),
                     indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()

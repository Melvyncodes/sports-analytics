"""Render three static case studies from checked-in aggregate data."""
from datetime import date
from html import escape
from itertools import accumulate
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
NPFL = "https://npfl.com.ng/fixtures-results/"
TABLE = "https://npfl.com.ng/npfl-table/"
DECISION = "https://npfl.com.ng/2026/10/29/big-stakes-as-euromatchnpfl-enters-11th-round/"
FIBA = "https://www.fiba.basketball/en/events/womens-olympic-basketball-tournament-paris-2024/games/"
HILLSTROM = "https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html"
REPORT = "https://stochasticsolutions.com/pdf/HillstromChallenge.pdf#page=3"
ARMS = {"No E-Mail": "No email", "Womens E-Mail": "Women’s merchandise", "Mens E-Mail": "Men’s merchandise"}

def load(slug, file="aggregate.json"):
    return json.loads((ROOT/slug/file).read_text())

def link(href, label):
    return f'<a href="{escape(href, quote=True)}">{escape(label)}</a>'

def shell(kicker, title, deck, body):
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} · Analytics portfolio</title><link rel="stylesheet" href="../studies.css">
<header class="hero"><a class="no-print" href="../../">← Analytics portfolio</a>
<p class="label">{escape(kicker)}</p><h1>{escape(title)}</h1><p>{escape(deck)}</p></header>
<main>{body}</main></html>
"""

def table(caption, headers, rows):
    return f'<div class="table-wrap"><table><caption>{escape(caption)}</caption><thead><tr>'+''.join(
        f'<th scope="col">{escape(str(h))}</th>' for h in headers)+'</tr></thead><tbody>'+''.join(
        '<tr><th scope="row">'+escape(str(row[0]))+'</th>'+''.join(
        f'<td>{escape(str(val))}</td>' for val in row[1:])+'</tr>' for row in rows)+'</tbody></table></div>'

def card(label, value, detail):
    return f'<div class="card"><p class="label">{label}</p><p class="stat">{value}</p><p>{detail}</p></div>'

def section(label, title, body, anchor="", deck=False):
    id_attr=f' id="{anchor}"' if anchor else ""
    return f'<section class="{"slide" if deck else "panel"}"{id_attr}><p class="label">{label}</p><h2>{title}</h2>{body}</section>'

def signed(n):
    return f'{n:+d}'.replace('-', '−') if n else '0'

def warri():
    a = load("warri-wolves")
    s = {(r['club_group'],r['venue']):(r['matches'],r['points']) for r in a['segments']}
    w, p = 'Warri Wolves','Other clubs'
    def ppm(club, venue):
        games, pts=s[(club,venue)]
        return pts/games
    def share(club):
        h=s[(club,"Home")][1]; v=s[(club,"Away")][1]
        return h/(h+v)
    def gap(venue):
        return ppm(p,venue)-ppm(w,venue)
    official, pitch = (a['reconciliation'][k] for k in ['Official','On pitch'])
    won=a['results']
    points=sum(r["points"] for r in a["segments"])
    size=a["fixtures"]
    cutoff=date.fromisoformat(a["cutoff"]).strftime("%B %d, %Y")
    bars='<ul class="bars" aria-label="Points per match on a 0 to 3 scale">'
    for venue in ("Home","Away"):
        for club in (w,p):
            per=ppm(club,venue)
            bars+=f'<li><span>{club} · {venue.lower()}</span><span class="track" aria-hidden="true"><span class="fill {"peer" if club==p else ""}" style="width:{100*per/3:.2f}%"></span></span><strong>{per:.2f}</strong></li>'
    bars+='</ul>'
    rows=[]
    for club in (w,p):
        for venue in ("Home","Away"):
            n,pts=s[(club,venue)]
            rows.append((f'{club} · {venue.lower()}',n,pts,f'{pts/n:.2f}'))
    split=table("Points per match by venue (before deductions)",["Group","Played","Points","Pts/match"],rows)
    rec=table("Reconciliation",["Ledger","Played","W–D–L","Goals for","Goals against","Points"],
              [(label,r[0],f'{r[1]}–{r[2]}–{r[3]}',r[4],r[5],r[6]) for key,label in
               [('H','Designated home'),('A','Designated away'),('On pitch','On-field total'),('Official','Adjusted total')]
               for r in [a["reconciliation"][key]]])
    links=[("finding","Finding"),("comparison","Benchmark"),("ledger","Reconciliation"),("pipeline","SQL"),("next","Next check")]
    nav='<nav class="deck-index" aria-label="Slide navigation">'+''.join(
        f'<a href="#{slug}">{i}. {title}</a>' for i,(slug,title) in enumerate(links,1))+'</nav>'
    def slide(i,title,body):
        return section(f'{i:02} / 05',title,body,links[i-1][0],True)
    body=nav+slide(1,"The bigger deficit was away from home",
        f'<p>Through {cutoff} (WAT), Warri Wolves earned {share(w):.0%} of their on-field points at home. The team was almost level with other clubs on home points per match; it trailed the benchmark by much more away.</p><div class="cards">'
        +card("Home gap",f'−{gap("Home"):.2f}',"Points per match below other clubs")
        +card("Away gap",f'−{gap("Away"):.2f}',"Points per match below other clubs")+'</div>')
    body+=slide(2,"Match counts belong in the denominator",
        f'<p>Compare home with home and away with away. Pool the other clubs’ match appearances; do not give clubs with fewer played matches equal weight. Other clubs earned {share(p):.1%} of their points at home.</p>{bars}{split}')
    pd=official[-1]-pitch[-1]; gd=official[4]-pitch[4]
    body+=slide(3,"The official 17 was not the home total",
        f'<p>{pitch[-1]} earned points plus a {signed(pd)} adjustment gives {official[-1]} official points. The same league decision adjusted goals for by {signed(gd)}. Neither change belongs to a venue; dividing home points by official points would misstate their share.</p>{rec}')
    body+=slide(4,"Two ledgers, one cutoff",
        f'<ol><li>Read {link(NPFL,"the official fixtures grid")}. Use local dates, retain completed scores and reject duplicate fixture IDs.</li><li>In SQLite, expand each completed match into home and away appearances; group points by venue and club group.</li><li>Reconcile the club total with {link(DECISION,"the league decision")} as a separate adjustment. Compare with {link(TABLE,"the official table")}, which continues to update.</li></ol>'
        f'<p>Sanity check: {size} matches = {won["home_wins"]} home wins + {won["draws"]} draws + {won["away_wins"]} away wins, yielding {points} on-field points.</p><p>{link("aggregate.json","Download the dated aggregate")}. The fixture export is not rebundled. The repository contains the parser, SQLite queries, and local test fixtures.</p>')
    body+=slide(5,"Investigate away performance, don’t assume its cause",
        '<p>This cut does not control for strength of schedule, travel, lineups, attendance, or ground changes. Home means designated home team. For a next analysis, match fixtures by opponent strength, repeat over a larger sample, and test whether the away gap persists.</p><p class="small">Use the browser’s Print → Save as PDF for a slide-per-page copy. The comparison is a fixed snapshot, not a live standings feed.</p>')
    return shell("NPFL · SQL insight deck","Warri Wolves, home and away",
                 "A five-slide reconciliation of results, league adjustments, and the peer benchmark.",body)

def dtigress():
    games=load("d-tigress","games.json")
    panels=[]
    quarter_rows=[]
    for g in games:
        if [sum(g["nigeria"]),sum(g["other"])]!=g["final"] or len(g["nigeria"])!=4 or len(g["other"])!=4:
            raise ValueError("Quarter scores don't reconcile")
        margins=[a-b for a,b in zip(g["nigeria"],g["other"])]
        cumulative=list(accumulate(margins))
        # All panels use the same −30 to +20 scale for comparison.
        def y(v): return 20+2*(20-v)
        coords=[(62+i*65, y(v)) for i,v in enumerate([0]+cumulative)]
        svg='<svg class="plot" viewBox="0 0 350 150" aria-hidden="true" focusable="false">'
        for v in [20,0,-20,-30]:
            yy=y(v)
            svg+=f'<line class="{"zero" if v==0 else "axis"}" x1="45" y1="{yy}" x2="331" y2="{yy}"/><text x="9" y="{yy+4}">{signed(v)}</text>'
        svg+='<polyline points="'+' '.join(f'{x},{y}' for x,y in coords)+'"/>'
        for i,(x,yy) in enumerate(coords):
            svg+=f'<circle cx="{x}" cy="{yy}" r="4"/><text x="{x}" y="142" text-anchor="middle">{f"Q{i}" if i else "Start"}</text>'
        svg+='</svg>'
        result="Win" if margins and cumulative[-1]>0 else "Loss"
        recap=f'{result} {g["final"][0]}–{g["final"][1]} · halftime {signed(cumulative[1])} · Q3 {signed(margins[2])}'
        panels.append(f'<article class="card"><p class="label">{g["stage"]} · {g["date"]}</p><h3>{g["opponent"]}</h3><p>{recap}</p>{svg}<p class="small">Quarter-end margin: {", ".join(map(signed,cumulative))}. {link(FIBA+g["id"],"FIBA box score")}</p></article>')
        for i,(a,b) in enumerate(zip(g["nigeria"],g["other"])):
            quarter_rows.append((f'{g["opponent"]} · Q{i+1}',a,b,signed(margins[i]),signed(cumulative[i])))
    body=section("Quarter progression","Two wins, two different routes",
        '<p>Nigeria built a +13 halftime lead against Australia, lost nine points of it in Q3, and finished +13. Against Canada, Nigeria went from −4 at halftime to +14 after a +18 third quarter, then finished +9.</p><div class="cards">'+''.join(panels)+'</div>')
    body+=section("Score audit","Every quarter reconciles",
        table("Nigeria’s points, opponent points, and both margins",["Game","NGR","Opponent","Quarter margin","Game margin"],quarter_rows))
    body+=section("Interpretation","A strong quarter is not a game result",
        '<p>Nigeria won Q4 against the USA by 14, its biggest fourth-quarter margin of the tournament. It entered that quarter down 28 and finished down 14. France won every quarter. The timing of the swings matters more than a pooled plus/minus across these four games.</p><p class="small">Four official games, no overtime, scores transcribed from FIBA. This describes scoring progression only: no possessions, shot quality, lineup effects, opponent adjustment, or predictions. '+link("games.json","View the transcribed scores")+'.</p>')
    return shell("Paris 2024 · Sports analytics","D’Tigress, quarter by quarter","Four games, shared chart scales, and a checked record of where Nigeria gained or lost its margin.",body)

def ab():
    a=load("email-experiment")
    rows=[(ARMS[k],f'{v["n"]:,}',f'{v["purchases"]:,}',f'{v["rate"]:.2%}') for k,v in a["arms"].items()]
    out=[]; outsvg=[]
    for k,c in a["comparisons"].items():
        lo,hi=c["ci_per_1000"]; pt=c["purchases_per_1000"]
        out.append((ARMS[k],f'+{pt:.2f}',f'{lo:.2f} to {hi:.2f}',f'{c["bonferroni_p"]:.3g}'))
        outsvg.append(f'<li><span>{ARMS[k]}</span><span class="track" aria-hidden="true"><span class="fill" style="position:absolute;left:{lo*10:.2f}%;width:{(hi-lo)*10:.2f}%;height:.26rem;top:.35rem"></span><span style="position:absolute;left:{pt*10:.2f}%;height:.66rem;width:.66rem;top:.17rem;border-radius:50%;background:var(--ink);transform:translateX(-50%);"></span></span><strong>+{pt:.2f}</strong></li>')
    arm_table=table("Observed two-week purchases",["Randomized arm","Assigned","Purchased","Rate"],rows)
    contrasts=table("Incremental purchasers per 1,000 assigned vs. no email",["Email creative","Lift / 1,000","97.5% interval","Adjusted p"],out)
    body=section("Design & sample","Measure assignment, not opens",
        f'<p>In this 2008 retail experiment, {a["assignments"]:,} past customers were randomly assigned to one of two email offers or no email. Purchase is any purchase within the two-week window. The creative names describe the merchandise, not the customer’s gender. The denominator includes everyone assigned to the arm.</p>{arm_table}<p class="small">Equal-allocation check: χ² = {a["allocation_chi2"]:.3f} (2 df), p = {a["allocation_p"]:.3f}. No detected sample-ratio mismatch; this test cannot establish that the assignment process worked correctly.</p>')
    body+=section("Two comparisons","Both emails improved purchase rates over no email",
        '<p>Dots are point estimates; lines are approximate intervals on a 0–10 purchasers-per-1,000 scale. The check covers the two email-vs-control contrasts, not a direct comparison between creatives.</p><ul class="bars" aria-label="Purchase lift and adjusted intervals">'+''.join(outsvg)+'</ul>'+contrasts+'<p class="small">Two-sided pooled proportion tests with Bonferroni-adjusted p-values; 97.5% Newcombe score intervals per contrast (about 95% family-wise across the two). This is a retrospective benchmark, not a preregistered analysis.</p>')
    body+=section("Recommendation","Use this to design a fresh pilot",
        f'<p>The men’s-merchandise email had the larger observed lift against the holdout. If margins and campaign costs support it, pilot that creative with a new randomized holdout. The old uplift is not a profit estimate or a promise that the result transfers.</p><p>{link(HILLSTROM,"Original experiment brief")} · {link(REPORT,"Published analysis, tables 1–2")} · {link("aggregate.json","Checked-in results")}</p><p class="small">Aggregates reproduced from a public mirror and cross-checked against cohort sizes and rounded rates in the winning analysis. No customer rows are hosted here.</p>')
    return shell("MineThatData · A/B/n study","Did email drive more purchases?","An intent-to-treat reanalysis of a 64,000-customer randomized retail experiment.",body)

def render_all(check=False):
    for slug,func in (("warri-wolves",warri),("d-tigress",dtigress),("email-experiment",ab)):
        path=ROOT/slug/"index.html"
        value=func()
        if check:
            if path.read_text()!=value:
                raise SystemExit(f"{path} is stale")
        else:
            path.write_text(value, encoding="utf-8")

if __name__=="__main__":
    render_all(check="--check" in sys.argv)

#!/usr/bin/env python3
"""Build the static demo page (index.html) + machine-readable report.

Design v4 — direction B, "premium minimal", chosen by Mill 2026-12-13
from three rendered directions. Apple/Oura language: an editorial
serif conclusion sentence as the focal point of every screen, generous
whitespace, a light-weight large number set against a hairline fact
table, an extremely thin trend line labelled only at the ends, typeface
hierarchy (serif conclusions, sans body, mono meta — Mill rejected
pale grey text 2026-12-13, so every text colour stays dark and
hierarchy comes from family, weight and size). Density 3 / Variance 4 / Motion 2 (design_craft dials).

Colour is nearly absent: ink #1D1D1F on a warm near-white canvas
#FBFBF9, dark slate text tiers #2E3440 / #333A45 / #3D4654 (all
clearly readable, never pale), hairlines #E8E8EC.
Deep navy #24344E appears only in the italic accent word of each
conclusion and in the trend line; a muted red #B3261E encodes a
negative change and nothing else; slate #5B7FA6 encodes progressing.
No purple, no green, no gradients, no shadows, no badges, no cards.

The same render() serves the live app (src/app.py) for real Hevy data.
"""
import html
import json
import re
from datetime import date
from pathlib import Path

from adapter import MockAdapter
from analysis import analyze

ROOT = Path(__file__).resolve().parent.parent

VERDICT_LABEL = {
    "plateau": "Plateau",
    "not_enough_data": "Not enough data",
    "progressing": "Progressing",
}
VERDICT_COLOR = {
    "plateau": "#24344E",
    "progressing": "#5B7FA6",
    "not_enough_data": "#3D4654",
}

CSS = """
:root{
  --canvas:#FBFBF9; --ink:#1D1D1F; --secondary:#2E3440;
  --muted:#333A45; --faint:#3D4654; --hairline:#E8E8EC;
  --navy:#24344E; --slate:#5B7FA6; --neg:#B3261E;
  --serif:"Noto Serif",Georgia,"Songti SC","STSong",serif;
  --sans:-apple-system,BlinkMacSystemFont,"Helvetica Neue","Noto Sans",
    "PingFang SC","Microsoft YaHei",sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,"Noto Sans Mono",monospace;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--canvas);color:var(--ink);
  font-family:var(--sans);font-size:16px;line-height:1.6;
  font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
a{color:var(--navy);text-decoration:none}
a:hover{text-decoration:underline;text-underline-offset:3px}
a:focus-visible,.btn:focus-visible{outline:2px solid var(--slate);
  outline-offset:3px;border-radius:4px}
.wrap{max-width:1060px;margin:0 auto;padding:0 32px 72px}

/* top bar */
.bar-in{max-width:1280px;margin:0 auto;padding:26px 40px 0;
  display:flex;align-items:center;gap:28px;font-size:14px}
.wordmark{color:var(--ink);font-weight:600;letter-spacing:-.01em}
.wordmark:hover{text-decoration:none}
.bar-right{margin-left:auto;display:flex;align-items:center;gap:26px}
.status{color:var(--muted);font-family:var(--mono);font-size:13px}
.bar-right>a{color:var(--muted);font-family:var(--mono);font-size:13px}
.bar-right>a:hover{color:var(--ink);text-decoration:none}
.bar-right>a.btn-primary{color:#fff;font-family:var(--sans);font-size:14px}
.btn{display:inline-block;border-radius:999px;padding:8px 20px;
  font-size:14px;font-weight:500;line-height:1.4;cursor:pointer;
  border:1px solid transparent;transition:transform 150ms ease-out,
  background 150ms ease-out}
.btn:active{transform:scale(.96)}
.btn-primary{background:var(--ink);color:#fff}
.btn-primary:hover{background:var(--navy);text-decoration:none}
.btn-plain{background:transparent;color:var(--ink);
  border-color:#D9D9DE}
.btn-plain:hover{border-color:var(--faint);text-decoration:none}

/* conclusion opening */
.opening{text-align:center;padding:76px 0 0}
.meta-line{font-family:var(--mono);font-size:13.5px;font-weight:500;color:var(--muted);margin:0 0 20px}
h1.conclusion{font-family:var(--serif);font-weight:300;
  font-size:clamp(42px,6vw,68px);line-height:1.12;
  letter-spacing:-.01em;margin:0;text-wrap:balance}
h1.conclusion em{font-style:italic;color:var(--navy)}
.lead{margin:24px auto 0;max-width:640px;font-size:20px;
  line-height:1.6;color:var(--secondary);font-weight:400;
  text-wrap:pretty}
.demo-line{margin:22px 0 0;font-family:var(--mono);font-size:13.5px;color:var(--muted)}
.notice{margin:28px auto 0;max-width:640px;text-align:center;
  font-size:14.5px;color:var(--secondary)}

/* summary list */
.summary{max-width:880px;margin:72px auto 0}
.summary-row{display:grid;grid-template-columns:1fr auto auto auto;
  align-items:baseline;gap:40px;padding:22px 4px;
  border-bottom:1px solid var(--hairline);color:var(--ink)}
.summary-row:first-child{border-top:1px solid var(--hairline)}
.summary-row:hover{text-decoration:none}
.summary-row:hover .s-name{color:var(--navy)}
.s-name{font-family:var(--serif);font-size:24px;font-weight:400;
  letter-spacing:-.01em;transition:color 150ms ease-out}
.s-verdict{font-family:var(--mono);font-size:13.5px;font-weight:500;color:var(--muted);min-width:118px;
  text-align:right}
.s-num{font-size:24px;font-weight:200;letter-spacing:-.02em;
  min-width:104px;text-align:right}
.s-num small{font-family:var(--mono);font-size:13.5px;font-weight:500;color:var(--muted)}
.s-chg{font-size:15px;font-weight:600;min-width:64px;text-align:right}
.chg-neg{color:var(--neg)} .chg-pos{color:#2F5D8A}
.chg-flat{color:var(--muted)}

/* lift detail */
.lift{padding:110px 0 0;text-align:center;scroll-margin-top:24px}
.lift .meta-line{margin-bottom:18px}
h2.conclusion{font-family:var(--serif);font-weight:300;
  font-size:clamp(38px,5.2vw,60px);line-height:1.14;
  letter-spacing:-.01em;margin:0;text-wrap:balance}
h2.conclusion em{font-style:italic;color:var(--navy)}
.lift .lead{font-size:19px}
.focus{margin-top:52px;display:flex;align-items:flex-end;
  justify-content:center;gap:64px}
.big-num{text-align:right}
.big-num .v{font-size:clamp(84px,11vw,128px);font-weight:200;
  line-height:.95;letter-spacing:-.03em}
.big-num .v small{font-family:var(--mono);font-size:.24em;font-weight:500;color:var(--muted);
  letter-spacing:0}
.big-num .l{margin-top:14px;font-family:var(--mono);font-size:13px;font-weight:500;color:var(--muted)}
.divider{width:1px;height:150px;background:#D9D9DE;margin-bottom:8px}
.facts{text-align:left;padding-bottom:12px;min-width:300px}
.facts div{display:flex;justify-content:space-between;gap:56px;
  padding:11px 0;border-bottom:1px solid var(--hairline);font-size:16px}
.facts div:last-child{border-bottom:none}
.facts span{font-family:var(--mono);font-size:14px;font-weight:500;color:var(--muted)}
.facts b{font-weight:600}
.chart{max-width:880px;margin:44px auto 0;text-align:left}
.chart-lab{display:flex;justify-content:space-between;gap:16px;
  font-family:var(--mono);font-size:12.5px;font-weight:500;color:var(--faint);margin-bottom:6px}
.chart svg{width:100%;height:auto;display:block}
.volume{max-width:880px;margin:30px auto 0;text-align:left}
.bottom{max-width:880px;margin:52px auto 0;display:grid;
  grid-template-columns:1fr 1fr;gap:72px;text-align:left}
.bottom h3{font-family:var(--mono);font-size:12.5px;color:var(--faint);font-weight:600;letter-spacing:.04em;
  margin:0 0 14px}
.bottom .t{font-family:var(--serif);font-size:27px;font-weight:400;
  line-height:1.3;margin:0 0 10px;text-wrap:balance}
.bottom p{font-size:16px;line-height:1.65;color:var(--secondary);
  font-weight:400;margin:0 0 14px;text-wrap:pretty}
.bottom p:last-child{margin-bottom:0}
.cause-block{margin-bottom:30px}
.cause-block:last-child{margin-bottom:0}
.cause-block .conf{font-family:var(--mono);font-size:12.5px;font-weight:500;color:var(--muted);margin:-4px 0 8px}

/* limits / empty / prose / footer */
.limits{text-align:center;padding:120px 0 0}
.limits h2{font-family:var(--serif);font-weight:300;
  font-size:clamp(34px,4.4vw,48px);line-height:1.16;margin:0;
  text-wrap:balance}
.limits h2 em{font-style:italic;color:var(--navy)}
.limits p{margin:24px auto 0;max-width:620px;font-size:18px;
  line-height:1.65;color:var(--secondary);font-weight:400}
.empty{text-align:center;padding:76px 0 0}
.empty ol{max-width:560px;margin:48px auto 0;padding:0;
  list-style:none;text-align:left;counter-reset:step}
.empty li{counter-increment:step;display:flex;gap:22px;
  padding:20px 2px;border-bottom:1px solid var(--hairline);
  font-size:16px;line-height:1.65;color:var(--secondary);
  font-weight:400}
.empty li:first-child{border-top:1px solid var(--hairline)}
.empty li::before{content:counter(step);font-family:var(--serif);
  font-size:22px;color:var(--faint);line-height:1.35;flex:none}
.empty .row{margin-top:44px;display:flex;gap:18px;align-items:center;
  justify-content:center;flex-wrap:wrap}
.empty .row span{font-family:var(--mono);font-size:13px;color:var(--muted)}
.prose{max-width:680px;margin:0 auto;padding:76px 0 0}
.prose h1{font-family:var(--serif);font-weight:300;
  font-size:clamp(38px,5vw,54px);line-height:1.14;margin:0 0 28px;
  text-wrap:balance}
.prose h2{font-size:15px;font-weight:600;margin:40px 0 8px}
.prose p{color:var(--secondary);font-weight:400;font-size:17px;
  line-height:1.7;margin:0 0 14px;text-wrap:pretty}
.prose .actions{margin-top:36px;display:flex;gap:12px;flex-wrap:wrap}
.foot{margin:110px 0 0;padding-top:22px;
  border-top:1px solid var(--hairline);font-family:var(--mono);
  font-size:12.5px;color:var(--faint);line-height:1.75;text-align:center}
.foot p{margin:0 auto 6px;max-width:720px}
.foot a{color:var(--muted)}

@media (max-width:760px){
  .wrap{padding:0 22px 56px}
  .bar-in{padding:20px 22px 0;gap:18px}
  .status{display:none}
  .bar-right{gap:18px}
  .opening{padding-top:52px}
  .lead{font-size:18px}
  .summary{margin-top:52px}
  .summary-row{grid-template-columns:1fr auto;gap:6px 20px;
    padding:18px 2px}
  .s-name{font-size:21px}
  .s-verdict{grid-column:1;text-align:left;min-width:0}
  .s-num{grid-row:1;grid-column:2;font-size:21px;min-width:0}
  .s-chg{grid-row:2;grid-column:2}
  .lift{padding-top:84px}
  .focus{flex-direction:column;align-items:center;gap:36px;
    margin-top:40px}
  .big-num{text-align:center}
  .divider{display:none}
  .facts{min-width:0;width:100%;max-width:420px}
  .bottom{grid-template-columns:1fr;gap:44px;margin-top:44px}
  .limits{padding-top:88px}
  .empty,.prose{padding-top:52px}
}
"""


def esc(x) -> str:
    return html.escape(str(x))


def _fmt_date(iso: str, with_year: bool = False) -> str:
    try:
        d = date.fromisoformat(iso)
        return d.strftime("%d %b %Y" if with_year else "%b %d")
    except ValueError:
        return iso


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


_SHORT = {
    "Barbell Bench Press": "bench",
    "Incline Dumbbell Press": "incline press",
    "Overhead Press": "overhead press",
    "Lat Pulldown": "lat pulldown",
    "Barbell Squat": "squat",
    "Deadlift": "deadlift",
}


def _short(name: str) -> str:
    if name in _SHORT:
        return _SHORT[name]
    cleaned = re.sub(r"^(barbell|dumbbell|machine|cable)\s+", "",
                     name, flags=re.I)
    return cleaned.lower()


def _weeks_word(span: float) -> str:
    n = round(span)
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
             6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
             11: "eleven", 12: "twelve"}
    return words.get(n, str(n))


def _chg_class(pct: float) -> str:
    if pct <= -0.05:
        return "chg-neg"
    if pct >= 0.05:
        return "chg-pos"
    return "chg-flat"


def e1rm_chart(d: dict, width=880, height=168) -> str:
    """Extremely thin straight-segment line, labelled only at the ends."""
    sessions = d["sessions"]
    color = VERDICT_COLOR[d["verdict"]]
    pad_x, pad_t, pad_b = 34, 26, 30
    ys = [s["best_e1rm_kg"] for s in sessions]
    lo, hi = min(ys), max(ys)
    span = max(hi - lo, 2.0)
    lo -= span * 0.22
    hi += span * 0.22
    n = len(sessions)

    def x(i):
        return pad_x + (width - 2 * pad_x) * (i / max(n - 1, 1))

    def y(v):
        return pad_t + (height - pad_t - pad_b) * (1 - (v - lo) / (hi - lo))

    pts = [(x(i), y(v)) for i, v in enumerate(ys)]
    line = " ".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    base = height - pad_b
    first_anchor = "middle" if pts[0][0] > 60 else "start"
    last_anchor = "middle" if pts[-1][0] < width - 60 else "end"
    return f'''<div class="chart">
    <div class="chart-lab"><span>Estimated 1RM, best set each
    session</span><span>{esc(_fmt_date(sessions[0]["date"]))} —
    {esc(_fmt_date(sessions[-1]["date"], with_year=True))}</span></div>
    <svg viewBox="0 0 {width} {height}" role="img"
      aria-label="Estimated one-rep max per session, kilograms">
      <line x1="0" y1="{base}" x2="{width}" y2="{base}"
        stroke="#E8E8EC"/>
      <polyline points="{line}" fill="none" stroke="{color}"
        stroke-width="2" stroke-linejoin="round"
        stroke-linecap="round"/>
      <circle cx="{pts[0][0]:.1f}" cy="{pts[0][1]:.1f}" r="4"
        fill="{color}"/>
      <circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="5"
        fill="#FBFBF9" stroke="{color}" stroke-width="2"/>
      <text x="{pts[0][0]:.1f}" y="{pts[0][1] - 14:.1f}"
        font-size="13" fill="#2E3440" font-family="ui-monospace,Menlo,Consolas,monospace" font-weight="500"
        text-anchor="{first_anchor}">{ys[0]:.1f}</text>
      <text x="{pts[-1][0]:.1f}" y="{min(pts[-1][1] + 26, height - 8):.1f}"
        font-size="13" fill="#2E3440" font-family="ui-monospace,Menlo,Consolas,monospace" font-weight="500"
        text-anchor="{last_anchor}">{ys[-1]:.1f} kg</text>
    </svg>
  </div>'''


def volume_strip(d: dict, width=880, height=64) -> str:
    """Quiet weekly volume bars under the trend line."""
    weekly = d["weekly"]
    if not weekly:
        return ""
    vals = [w["volume_load_kg"] for w in weekly]
    hi = max(vals) or 1
    n = len(weekly)
    slot = width / max(n, 1)
    bar_w = min(slot * 0.5, 40)
    base = height - 4
    bars = ""
    for i, w in enumerate(weekly):
        h = max((height - 14) * w["volume_load_kg"] / hi, 2)
        bx = slot * i + (slot - bar_w) / 2
        bars += (f'<rect x="{bx:.1f}" y="{base - h:.1f}" '
                 f'width="{bar_w:.1f}" height="{h:.1f}" '
                 f'fill="#7E97B5"/>')
    change = d.get("volume_load_change_pct")
    note = (f"{change:+g}% across the window"
            if change is not None else "")
    return f'''<div class="volume">
    <div class="chart-lab"><span>Weekly volume load</span>
    <span>{esc(note)}</span></div>
    <svg viewBox="0 0 {width} {height}" role="img"
      aria-label="Weekly volume load, kilograms">
      <line x1="0" y1="{base}" x2="{width}" y2="{base}"
        stroke="#E8E8EC"/>{bars}
    </svg>
  </div>'''


def summary_list(diagnoses) -> str:
    rows = ""
    for d in diagnoses:
        rows += f'''
    <a class="summary-row" href="#{_slug(d["exercise"])}">
      <span class="s-name">{esc(d["exercise"])}</span>
      <span class="s-verdict">{esc(VERDICT_LABEL[d["verdict"]])}</span>
      <span class="s-num">{d["e1rm_last_kg"]:g}<small> kg</small></span>
      <span class="s-chg {_chg_class(d["e1rm_gain_pct"])}">
        {d["e1rm_gain_pct"]:+g}%</span>
    </a>'''
    return f'<nav class="summary" aria-label="All lifts">{rows}\n  </nav>'


def _conclusion(d: dict) -> str:
    short = esc(_short(d["exercise"]))
    if d["verdict"] == "plateau":
        return f"Your {short} has<br>stopped <em>moving.</em>"
    if d["verdict"] == "progressing":
        return f"Your {short} is<br>still <em>climbing.</em>"
    return f"Too early to call<br>your <em>{short}.</em>"


def _lift_lead(d: dict) -> str:
    n = d["session_count"]
    weeks = _weeks_word(d["span_weeks"])
    if d["verdict"] == "plateau":
        return (f"{n} sessions over {weeks} weeks, and the estimated "
                "max keeps returning to the same place. "
                "The reason is in the log.")
    if d["verdict"] == "progressing":
        return (f"{n} sessions over {weeks} weeks, and the estimated "
                f"max is up {d['e1rm_gain_pct']:g}%. "
                "Whatever you are doing, keep doing it.")
    return (f"Only {n} sessions over {weeks} weeks. A plateau call "
            "needs at least four sessions across four weeks, so this "
            "one stays unjudged for now.")


def lift_section(d: dict) -> str:
    verdict = d["verdict"]
    best = max(s["best_e1rm_kg"] for s in d["sessions"])
    causes = "".join(f'''
        <div class="cause-block">
          <div class="t">{esc(c["cause"])}.</div>
          <div class="conf">{esc(c["confidence"])} confidence</div>
          <p>{esc(c["evidence"])}</p>
        </div>''' for c in d["causes"])
    if not causes:
        causes = '''
        <div class="cause-block">
          <div class="t">Nothing to fix.</div>
          <p>No stall pattern in the log. The current dose is
          working.</p>
        </div>'''
    rec = d["recommendation"]
    headline = rec["headline"].rstrip(".") + "."
    return f'''
  <section class="lift" id="{_slug(d["exercise"])}">
    <p class="meta-line">{esc(d["exercise"])} ·
    {esc(VERDICT_LABEL[verdict])}</p>
    <h2 class="conclusion">{_conclusion(d)}</h2>
    <p class="lead">{esc(_lift_lead(d))}</p>
    <div class="focus">
      <div class="big-num">
        <div class="v">{d["e1rm_last_kg"]:g}<small> kg</small></div>
        <div class="l">Estimated 1RM, recent average</div>
      </div>
      <div class="divider" aria-hidden="true"></div>
      <div class="facts">
        <div><span>Change, {_weeks_word(d["span_weeks"])} weeks</span>
          <b class="{_chg_class(d["e1rm_gain_pct"])}">
          {d["e1rm_gain_pct"]:+g}%</b></div>
        <div><span>Best session</span><b>{best:g} kg</b></div>
        <div><span>Frequency</span>
          <b>{d["sessions_per_week"]:g} / week</b></div>
        <div><span>Work sets</span>
          <b>{d["sets_per_week"]:g} / week</b></div>
      </div>
    </div>
    {e1rm_chart(d)}
    {volume_strip(d)}
    <div class="bottom">
      <div>
        <h3>Why</h3>
        {causes}
      </div>
      <div>
        <h3>Next session</h3>
        <div class="t">{esc(headline)}</div>
        <p>{esc(rec["detail"])}</p>
      </div>
    </div>
  </section>'''


def _bar(demo: bool) -> str:
    if demo:
        status = '<span class="status">Demo data</span>'
        action = ('<a class="btn btn-primary" href="/auth/login">'
                  'Connect Hevy</a>')
    else:
        status = '<span class="status">Connected to Hevy</span>'
        action = ('<a class="btn btn-plain" href="/auth/logout">'
                  'Disconnect</a>')
    return f'''<header><div class="bar-in">
  <a class="wordmark" href="/">Plateau Detective</a>
  <nav class="bar-right">{status}
  <a href="/privacy">Privacy</a>{action}</nav>
</div></header>'''


def _empty_state(report: dict, demo: bool) -> str:
    """State for a connected account with no usable workouts yet.

    Expected first-run experience for a brand-new Hevy account
    (verified 2026-12-13: a fresh account returns zero workouts),
    so it reads as guidance, never as an error.
    """
    if demo:
        heading = "No workouts to<br>analyse <em>yet.</em>"
        body = ("The demo dataset could not be loaded. Connect Hevy to "
                "run the analysis on your own history.")
    else:
        heading = "Connected. No<br>workouts <em>yet.</em>"
        body = (f"Your Hevy account ({esc(report['athlete'])}) is "
                "connected, but it has no logged workouts with weighted "
                "sets yet, so there is nothing to analyse. That is "
                "expected for a new account, not an error.")
    return f'''
  <section class="empty">
    <p class="meta-line">{esc(report["athlete"])}</p>
    <h1 class="conclusion">{heading}</h1>
    <p class="lead">{body}</p>
    <ol>
      <li>Log workouts in Hevy with weight and reps for each set.</li>
      <li>A plateau verdict needs at least 4 sessions of one lift
      spanning 4 or more weeks. With less history the app says
      “not enough data” instead of guessing.</li>
      <li>Come back after a few weeks and refresh. The analysis
      re-runs on your latest history each visit.</li>
    </ol>
    <div class="row">
      <a class="btn btn-primary" href="/?demo=1">Preview with demo data</a>
      <span>Simulated 8-week log, same analysis.</span>
    </div>
  </section>'''


def _opening(report: dict, demo: bool) -> str:
    diagnoses = report["diagnoses"]
    plateau = [d for d in diagnoses if d["verdict"] == "plateau"]
    progressing = [d for d in diagnoses if d["verdict"] == "progressing"]
    weeks = max((d["span_weeks"] for d in diagnoses), default=0)
    workouts = report.get("workout_count", 0)
    meta = (f'{esc(report["athlete"])} · {workouts} workouts · '
            f'last {_weeks_word(weeks)} weeks')
    count_words = {0: "No lifts have", 1: "One lift has",
                   2: "Two lifts have", 3: "Three lifts have",
                   4: "Four lifts have", 5: "Five lifts have"}
    lead_in = count_words.get(len(plateau), f"{len(plateau)} lifts have")
    if plateau:
        headline = f"{lead_in} stopped<br><em>moving.</em>"
    else:
        headline = "Nothing has<br><em>stalled.</em>"
    names = ", ".join(_short(d["exercise"]) for d in plateau)
    prog = ", ".join(_short(d["exercise"]) for d in progressing)
    if plateau and progressing:
        lead = (f"Your {names} "
                f"{'is' if len(plateau) == 1 else 'are'} flat. "
                f"Your {prog} "
                f"{'is' if len(progressing) == 1 else 'are'} still "
                "climbing. Here is the evidence, lift by lift.")
    elif plateau:
        lead = (f"Your {names} "
                f"{'is' if len(plateau) == 1 else 'are'} flat. "
                "Here is the evidence, lift by lift.")
    else:
        lead = ("Every lift with enough history is still moving. "
                "Here is the evidence, lift by lift.")
    demo_line = ""
    if demo:
        demo_line = ('<p class="demo-line">Demo data — a simulated '
                     '8-week log. <a href="/auth/login">Connect '
                     'Hevy</a> to run this on your own history.</p>')
    return f'''
  <section class="opening">
    <p class="meta-line">{meta}</p>
    <h1 class="conclusion">{headline}</h1>
    <p class="lead">{esc(lead)}</p>
    {demo_line}
  </section>'''


def render(report: dict, demo: bool = True, notice: str = "") -> str:
    diagnoses = report["diagnoses"]
    notice_html = (f'\n    <p class="notice">{esc(notice)}</p>'
                   if notice else "")
    if diagnoses:
        body = (_opening(report, demo) + notice_html
                + summary_list(diagnoses)
                + "\n".join(lift_section(d) for d in diagnoses))
    else:
        body = notice_html + _empty_state(report, demo)
    unmeasured = ", ".join(report["unmeasured_factors"])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Plateau Detective — lift analysis</title>
<meta name="description" content="Reads your Hevy training history,
flags the lifts that have plateaued, ranks the likely causes with
stated confidence, and gives one change for the next session.">
<style>{CSS}</style>
</head>
<body>
{_bar(demo)}
<main class="wrap">
{body}

  <section class="limits" id="limits">
    <h2>What the log<br>cannot <em>show.</em></h2>
    <p>A training log does not contain {esc(unmeasured)}. Any of those
    can stall a lift. Causes above are ranked from the log alone, each
    with its evidence and confidence, and “not enough data” is a
    first-class answer.</p>
  </section>

  <footer class="foot">
    <p>{esc(report["method_note"])}</p>
    <p><a href="/privacy">Privacy</a> · <a href="/?demo=1">Demo data</a> ·
    Built for Hevy Labs, Best Insight. Not affiliated with Hevy.</p>
  </footer>
</main>
</body>
</html>
'''


def _page(title: str, body: str) -> str:
    """Standalone page sharing the main design system."""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} — Plateau Detective</title>
<style>{CSS}</style>
</head>
<body>
{_bar(demo=True)}
<main class="wrap">
  <section class="prose">
{body}
  </section>
  <footer class="foot">
    <p><a href="/">Back to the analysis</a> ·
    <a href="/privacy">Privacy</a> · Built for Hevy Labs, Best Insight.
    Not affiliated with Hevy.</p>
  </footer>
</main>
</body>
</html>
'''


def render_privacy() -> str:
    """Privacy page. Every claim here must match the actual code:

    - workout data is fetched per request and analysed in memory;
      the app writes no workout data to disk or a database;
    - OAuth tokens live only in an encrypted HttpOnly cookie in the
      user's own browser (Fernet, key derived from the client
      secret); the server stores nothing and cannot be read by the
      browser; cleared on disconnect;
    - the current version only reads workouts. The registered app
      also holds routine/exercise/profile scopes, which this version
      does not call;
    - the hosting platform may keep its own access logs (IP address,
      timestamps) under its own policy — we do not control those.
    """
    body = '''
    <h1>Privacy, plainly.</h1>
    <p>Plateau Detective analyses your Hevy training history to find
    plateaued lifts. This page describes exactly what the current
    version does with your data.</p>

    <h2>What we read</h2>
    <p>When you connect Hevy and open the analysis page, the server
    fetches your workout history from the Hevy API (exercise names,
    dates, weights, reps) and analyses it in memory to build the page
    you see. The current version only reads workouts. It never creates,
    edits or deletes anything in your Hevy account.</p>

    <h2>What we store</h2>
    <p>Your workout data is not written to a database or disk by this
    app, and it is not kept after the page is generated. Nothing about
    your session is stored on the server either: your Hevy access and
    refresh tokens are kept only in an encrypted cookie in your own
    browser (HttpOnly, so page scripts cannot read it; encrypted with
    a key derived from the app's client secret, so the cookie value
    itself is unreadable ciphertext). The server decrypts it per
    request to call Hevy on your behalf. Clicking Disconnect clears
    the cookie; tokens also stop working when they expire or when you
    revoke access in Hevy.</p>

    <h2>What we never do</h2>
    <p>Your data is not sold, not shared with third parties, and not
    used to train AI models. There are no analytics trackers or
    advertising cookies in this app; the only cookie is the session
    cookie described above.</p>

    <h2>Caveats</h2>
    <p>The hosting platform that runs this server may keep its own
    access logs (such as IP addresses and timestamps) under its own
    privacy policy; that is outside this app's control. Hevy itself
    processes your account data under Hevy's privacy policy.</p>

    <h2>Revoking access</h2>
    <p>You can disconnect here at any time with the Disconnect link on
    the analysis page, and you can revoke this app's access entirely
    from your Hevy account settings. After revocation the app can no
    longer read your data.</p>
'''
    return _page("Privacy", body)


def render_error(heading: str, message: str) -> str:
    body = f'''
    <h1>{esc(heading)}.</h1>
    <p>{esc(message)}</p>
    <p class="actions">
      <a class="btn btn-primary" href="/">Back to Plateau Detective</a>
      <a class="btn btn-plain" href="/auth/login">Connect Hevy</a></p>
'''
    return _page(heading, body)


def main() -> None:
    data = MockAdapter(ROOT / "data" / "mock_workouts.json").fetch_workouts()
    report = analyze(data)
    (ROOT / "index.html").write_text(render(report), encoding="utf-8")
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    (out / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    for d in report["diagnoses"]:
        print(f'{d["exercise"]:26s} {d["verdict"]:16s} '
              f'e1RM {d["e1rm_first_kg"]:6.1f} -> {d["e1rm_last_kg"]:6.1f} kg '
              f'({d["e1rm_gain_pct"]:+.1f}%)  causes={len(d["causes"])}')
    print(f'Wrote {ROOT / "index.html"} and {out / "report.json"}')


if __name__ == "__main__":
    main()

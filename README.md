# Plateau Detective for Hevy

**Why your lift stopped moving — and what to change next session.**

Hevy records every set. Plateau Detective reads that history, finds
the lifts that have stalled, separates the likely causes with stated
evidence and confidence, and turns the verdict into one concrete
change for your next workout. Built for **Hevy Labs — Best Insight**.

![Demo analysis overview](assets/screenshots/01-demo-overview.png)

![Bench press plateau detail](assets/screenshots/02-bench-plateau-detail.png)

![New account empty state](assets/screenshots/03-empty-state-new-account.png)

*Screenshots are real headless-Chromium renders of the current
premium-minimal interface (direction B, approved 2026-12-13) on the
simulated dataset, clearly labelled in the UI. The empty-state shot
shows the developer's own new account; regenerate it with a generic
test account before public submission if preferred.*

## What it does

- **Finds stalled lifts.** Estimated 1RM (Epley formula, best set per
  session) and weekly volume load per exercise. A plateau is called
  only with enough evidence — at least 4 sessions spanning 4+ weeks
  with under 1.5% e1RM gain. With less data, the answer is
  "not enough data", not a guess.
- **Separates likely causes.** Training frequency too low, weekly
  volume too low, or accumulated load masking progress. Every cause
  carries its evidence from the log and a confidence level.
- **One actionable next session.** Add sets before weight, add a
  second lighter session, or deload and retest — concrete weights,
  reps and sets derived from your own top set.
- **Honest about limits.** Sleep, nutrition, stress, technique and
  pain are not in a training log. The page says so, and "no clear
  cause in the log" is a first-class answer.

## Quick start (demo mode, no account needed)

Python 3.11+. The demo needs nothing installed; Hevy login uses
`cryptography` for the encrypted session cookie
(`pip install -r requirements.txt`).

```bash
python3 src/app.py          # http://localhost:3000
```

Without connecting Hevy, the page shows a clearly labelled demo
analysis from a simulated 8-week log (`data/mock_workouts.json`) with
four planted cases — low volume, accumulated fatigue, low frequency,
not enough data — plus two progressing lifts as controls. A static
copy of the demo page is in `index.html` and opens without a server.

## Connect a real Hevy account

1. Create an OAuth app in the
   [Hevy Developer Portal](https://developers.hevy.com) and register
   your redirect URI (for local development:
   `https://localhost:3000/auth/callback`).
2. Provide credentials through the environment — never in code:

   ```bash
   export HEVY_CLIENT_ID=your_client_id
   export HEVY_CLIENT_SECRET=your_client_secret   # server-side only
   export HEVY_REDIRECT_URI=https://localhost:3000/auth/callback
   python3 src/app.py
   ```

   See `.env.example` for the variable names. The client secret is
   read only from `HEVY_CLIENT_SECRET`; it is never committed, logged,
   or sent to the browser.
3. Open the app and click **Connect Hevy**. The OAuth flow follows the
   [official Hevy authentication docs](https://developers.hevy.com/authentication):
   authorize redirect with random `state`, single-use code exchanged
   server-side, 1-hour access tokens, rotating refresh tokens.

Registered scopes: `read-workout`, `read-routine`, `modify-routine`,
`read-exercise`, `read-profile`. The current version only reads
workouts (`read-workout`) and never modifies anything in the user's
account; trimming the unused scopes before integration review is on
the checklist (docs/SUBMISSION_CHECKLIST.md).

## Project layout

| Path | Purpose |
|---|---|
| `src/app.py` | Web app core (`handle()`) + local stdlib HTTP entry: `/`, `/privacy`, `/auth/login`, `/auth/callback`, `/auth/logout`, `/healthz` |
| `api/index.py` + `vercel.json` | Vercel serverless entry (WSGI wrapper; all paths rewritten to it) |
| `requirements.txt` | `cryptography` (encrypted session cookie) |
| `src/adapter.py` | Data layer: `MockAdapter` + `HevyOAuthAdapter` (OAuth, token refresh, workout mapping) |
| `src/analysis.py` | Analysis engine: e1RM, volume, plateau verdicts, causes, recommendations |
| `src/build_demo.py` | Page rendering (SVG evidence charts) + static demo builder |
| `src/make_mock_data.py` | Deterministic simulated dataset generator |
| `src/test_analysis.py`, `src/test_adapter.py`, `src/test_pages.py` | Self-checks (no network, no real secret) |
| `src/make_screenshots.py` | Headless-Chromium screenshots of the real demo pages |
| `src/make_video.py` | Assembles the 30s captioned demo video from rendered scenes |
| `DESIGN.md` | Design system (Google DESIGN.md format): tokens + rationale |
| `assets/` | Screenshots + silent demo-video draft (demo data only) |
| `data/mock_workouts.json` | Simulated 8-week training log |
| `docs/` | Rules/dates, plan, deploy, integration review, submission draft/checklist, demo script |

## Method notes

- Estimated 1RM uses the Epley formula `w × (1 + reps/30)` on the best
  set of each session; it is a trend signal, less reliable above
  ~10 reps.
- Causes are documented heuristics with confidence labels, not
  medical or coaching diagnoses. Thresholds are named constants at
  the top of `src/analysis.py`.
- Exercise matching is by name; real-world naming variants may need
  normalisation (known limitation).

## Privacy

Workout data is fetched per request and analysed in memory; the app
writes no workout data to disk or a database and keeps none after the
page is generated. Nothing is stored server-side: OAuth tokens live
only in an encrypted HttpOnly cookie in the user's own browser
(Fernet, key derived from the client secret), cleared on disconnect.
Data is not sold, not shared, and not used to train AI models. The
hosting platform may keep its own access logs under its own policy.
See the app's `/privacy` page for the full text, and
`docs/DEPLOY.md` for the deployment/secret-handling plan.

## Competition status

Hevy Labs (first edition), Best Insight category. Official rules:
entries close **23:59 PST on 16 January 2027**
(2027-01-17 15:59 Beijing time). See `docs/RULES_AND_DATES.md` for
the verification notes.

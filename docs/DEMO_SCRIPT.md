# Demo video script (under 3 minutes)

Format: screen recording with voiceover (or captions). Record at the
deployed URL once it exists; until then, record against local demo
mode and re-record the connect step after deployment. Do not show the
client secret, tokens, or Mill's email on screen.

| Time | Screen | Voiceover |
|---|---|---|
| 0:00–0:15 | Overview: "Three lifts have stopped moving." + demo-data line | "Hevy records every set. But when a lift stops moving, it doesn't tell you why — or what to change next. Plateau Detective does." |
| 0:15–0:40 | Scroll to Bench Press section: big e1RM number, fact table, trend + volume | "This is demo data: eight weeks, six lifts. Bench press is flat — and the log shows why. Two work sets a week is probably below the dose needed to force progress. Note the confidence label: the app shows its evidence, not just a verdict." |
| 0:40–1:05 | Deadlift section | "Deadlift is the opposite problem. Volume load up 38 percent, estimated 1RM down. More work, same performance — the classic fatigue pattern. The recommendation is not 'try harder', it's deload one week and retest." |
| 1:05–1:25 | Overhead Press + Lat Pulldown sections | "Overhead press is trained once every eleven days — too rare to build on. And lat pulldown? Only three sessions. The app says 'not enough data' instead of inventing a conclusion." |
| 1:25–1:45 | Next-session recommendations | "Every verdict ends in one concrete change: exact weight, reps and sets for your next workout, derived from your own top set." |
| 1:45–2:05 | "What the log cannot show." section | "And it's honest about its limits. Sleep, food, stress, technique — none of that is in a training log, and Plateau Detective won't pretend otherwise." |
| 2:05–2:35 | Click Connect Hevy → consent → own-data analysis | "Connect your Hevy account and the same analysis runs on your real history. The app only reads your workouts and never modifies anything; tokens stay on the server." |
| 2:35–2:50 | Back to top / logo | "Plateau Detective: why your lift stopped moving, and what to change next session. Built for Hevy Labs, Best Insight." |

Assets already generated locally (demo data only, 2026-12-13):
- `assets/screenshots/01-demo-overview.png` — overview conclusion + lift list (1600x1100)
- `assets/screenshots/02-bench-plateau-detail.png` — bench verdict, evidence, Why / Next session (1600x1420)
- `assets/screenshots/03-empty-state-new-account.png` — new-account guidance (1600x1000)
- `assets/demo-video-b-minimal.mp4` — 30s silent captioned draft of the
  current interface (1920x1080). It is a timing/caption draft,
  not the final video: final cut is a screen recording at the public
  URL following the script table, with voiceover or burned captions.

Recording checklist:
- [ ] Use demo data or a test account, never private personal data.
- [ ] Browser window clean: no email, no secret, no tokens visible.
- [ ] Captions burned in or uploaded; keep total under 3:00.
- [ ] TODO(deploy): re-record the connect step at the public URL.

# Integration review application — pre-filled (2026-12-13)

Prepared so the Hevy Developer Portal review form can be filled in
minutes once the app is deployed. Exact portal field labels may
differ; the content below maps to the usual questions. Nothing has
been submitted. **Never paste the client secret, tokens, or
credentials into the review form.**

Legend: **[Mill]** = only Mill can do/fill (identity, account,
privacy). Everything else is ready to paste.

## App identity

| Field | Pre-filled value |
|---|---|
| App name | Plateau-Detective-for-Hevy (display: Plateau Detective) |
| Developer / account owner | **[Mill]** — his Hevy account (mill0910) |
| Contact email | **[Mill]** — email on his Hevy account |
| Website / app URL | TODO(deploy): `https://<service>.onrender.com/` |
| Privacy policy URL | TODO(deploy): `https://<service>.onrender.com/privacy` |
| Logo URL | Optional; none yet (text wordmark in UI). Add only if the portal requires one. |
| Category | Health & fitness analytics |
| Include my app in Hevy Labs | **Yes — tick this** **[Mill]** (account action in portal) |

## What the app does (paste-ready)

Plateau Detective reads a user's Hevy workout history and finds the
lifts that have stopped progressing. For each exercise it computes
estimated 1RM (Epley, best set per session) and weekly volume load,
flags a plateau only with enough evidence (at least 4 sessions
spanning 4+ weeks with under 1.5% e1RM gain), separates the likely
causes (frequency too low, weekly volume too low, accumulated load)
with stated evidence and confidence, and gives one concrete change
for the next session. It is explicit about what a training log
cannot show (sleep, nutrition, stress, technique, pain). Built for
Hevy Labs, Best Insight category. AI-assisted development tools were
used, as the competition rules allow.

## Scopes — requested vs actually used

| Scope | Registered | Used by current version | Justification |
|---|---|---|---|
| read-workout | yes | **yes — the only data read** | Workout history is the entire input to the analysis |
| read-routine | yes | no | Reserved; not called |
| modify-routine | yes | no | Reserved for a possible "save next session as routine" feature; **never called, nothing is ever modified** |
| read-exercise | yes | no | Reserved for exercise-name normalisation; not called |
| read-profile | yes | no | Not called; username shown comes from the OAuth session |

Recommendation before applying: trim the registered scopes to
`read-workout` only, so the consent screen matches actual use
exactly. **[Mill]** to approve/execute in the portal (account
change); if a future feature needs another scope, re-apply then.
If trimming is not possible without recreating the app, state the
table above honestly in the review form instead.

## Data handling (paste-ready)

- Workout data is fetched per request via
  `GET https://api.hevyapp.com/v1/workouts` and analysed in memory.
  Nothing is written to disk or a database; nothing is retained
  after the page is generated.
- OAuth 2.0 authorization-code flow per the official Hevy docs:
  random `state`, single-use code exchanged server-side, 1-hour
  access tokens, rotating refresh tokens. The client secret lives
  only in the server environment.
- Tokens are kept only in a server-side in-memory session behind a
  random HttpOnly cookie (Secure in production); tokens never reach
  the browser. Disconnect, expiry, or server restart discards them.
- Data is not sold, not shared, not used for advertising, and not
  used to train AI models. The hosting platform may keep its own
  access logs under its own policy (stated on the /privacy page).
- The app never creates, modifies, or deletes anything in the
  user's Hevy account.

## How reviewers can test (paste-ready)

1. Open the app URL. Without connecting, a clearly labelled demo
   analysis (simulated 8-week log: 3 plateaus, 1 not-enough-data,
   2 progressing lifts) shows the full experience.
2. Click "Connect Hevy", approve, and the same analysis runs on
   your own workout history.
3. A brand-new account with no logged workouts sees a guidance
   page ("Connected. No workouts yet."), not an error.
4. "Privacy" in the header shows the full data-handling text;
   "Disconnect" discards the session tokens immediately.

## Supporting materials

- Screenshots: `assets/screenshots/01-demo-overview.png`,
  `02-bench-plateau-detail.png`, `03-empty-state-new-account.png`
  (real renders of the current interface on labelled demo data;
  regenerate 03 without a personal username if preferred).
- Demo video: 30s silent captioned draft
  `assets/demo-video-b-minimal.mp4`; final under-3-minute cut
  recorded at the public URL before submission.
- Repository: TODO — public GitHub repo **[Mill]** account.

## Submission form (Hevy Labs) — field map

Full pre-filled table is in `docs/SUBMISSION_CHECKLIST.md`; copy in
`docs/SUBMISSION.md`. Fields only Mill can complete: entrant
identity/contact details, eligibility declarations, final submit
action, and — if we win — prize payout bank details and tax
information. **[Mill]**

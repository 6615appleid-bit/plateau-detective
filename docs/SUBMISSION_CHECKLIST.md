# Hevy Labs submission checklist — pre-filled (2026-12-13)

Deadline: **2027-01-17 15:59 Beijing time** (23:59 PST, 16 Jan 2027).
Category: **Best Insight** (€1,000). Community Choice (€1,500) and
Staff Favorite (€2,500) are automatic. Never paste the client
secret, tokens, or credentials into any form.

## Submission form fields — pre-filled content

| Field (per official rules §05) | Value to enter |
|---|---|
| Project name | Plateau Detective for Hevy |
| Main award category | Best Insight |
| One-line summary | Plateau Detective reads your Hevy training history, finds the lifts that have stopped moving, separates the likely causes with stated evidence and confidence, and turns the verdict into one concrete change for your next session. |
| Working link | TODO(deploy): `https://<project>.vercel.app/` — fill after Vercel deploy (docs/DEPLOY.md; paused 2026-12-15 at Vercel phone verification per Mill) |
| Installation instructions | None needed: open the working link in a browser. Demo analysis is visible without connecting; click "Connect Hevy" to analyse your own history. |
| Testing instructions | 1) Open the link — labelled demo data (simulated 8-week log, 3 plateaus, 1 not-enough-data, 2 progressing). 2) Click Connect Hevy, approve, and the same analysis runs on your account. 3) A brand-new account with no workouts sees a guidance page, not an error. 4) Privacy page is linked in the footer; Disconnect discards tokens. |
| Description | Use "What it does" + "Why Best Insight" from docs/SUBMISSION.md verbatim. |
| Supporting materials | Screenshots `assets/screenshots/01–03` (real Chromium renders, current B interface), demo video (final cut after deploy; 30s silent draft `assets/demo-video-b-minimal.mp4`), public repo https://github.com/6615appleid-bit/plateau-detective. |
| Repository | https://github.com/6615appleid-bit/plateau-detective (public, pushed 2026-12-15; developer portal intake explicitly asks for a repo + three screenshots, rechecked 2026-12-16) |

## Pre-submission gates

- [x] Analysis engine + demo page verified (CHECK.md v1–v3)
- [x] Real API auth verified: HTTP 200, empty account handled
- [x] Empty-state, error-state and privacy pages implemented
- [x] Deployment package ready (Vercel: vercel.json + api/index.py + docs/DEPLOY.md; Render abandoned 2026-12-15, card check declined)
- [x] Interface direction B (premium minimal) approved by Mill 2026-12-13
- [x] Screenshots are real Chromium renders of the B interface, visually checked
- [x] Silent demo-video draft of the B interface (30s, captioned)
- [x] Submission/integration-review materials pre-filled (docs/INTEGRATION_REVIEW.md)
- [x] Timeline to deadline written (docs/PLAN.md)
- [ ] Deploy to Vercel under Mill's account; secret via env var (PAUSED 2026-12-15 at phone SMS verification — resume only when Mill says so)
- [ ] Add production redirect URI to Hevy OAuth app (3rd of max 5)
- [ ] Smoke test at public URL incl. connect/disconnect/privacy
- [ ] Verify inner workout field mapping with a real logged workout
      (needs Mill to log training in Hevy, or a judge-style test
      account with data — privacy/account item)
- [ ] Confirm consent-screen scopes; consider trimming registered
      scopes to read-workout only (current version reads workouts
      only; routine/exercise/profile scopes are unused) — account
      change, Mill to approve
- [ ] Apply for integration review in Hevy Developer Portal and
      tick "Include my app in Hevy Labs" (account action)
- [x] Public GitHub repo created and pushed 2026-12-15
      (6615appleid-bit/plateau-detective; regenerate the
      empty-state shot without the mill0910 username if preferred)
- [ ] Final demo video recorded at public URL (<3 min, captions)
- [ ] Submission form filled from the table above and submitted
      by Mill (identity/prize account) before the deadline
- [ ] Prize payout check: EUR international bank transfer to a
      mainland China bank account (Mill's bank details — privacy)

## Fields only Mill can fill (privacy / identity)

- Vercel account ownership/login (phone verification paused) and
  client secret pasted into Vercel env vars (only Mill holds it).
- Hevy Developer Portal actions under his account: production
  redirect URI, scope trimming approval, integration-review
  application, "Include my app in Hevy Labs" tick.
- Real training logged in his Hevy account for field verification.
- Submission form identity fields and final submit action.
- Prize payout bank details (EUR international transfer) and tax.
- Any paid hosting upgrade approval.

Everything else is prepared and can be executed without him.

## Known risks / honest notes

- Vercel serverless cold start (~1s first hit) during judging.
- Stateless encrypted-cookie sessions (Fernet key derived from
  client secret); rotating the secret disconnects users.
- Exercise matching is by name; naming variants may split one lift
  into two until normalisation is added.
- e1RM (Epley) is a trend signal, less reliable above ~10 reps.

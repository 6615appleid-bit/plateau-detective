# Plan to submission — 2026-12-13 → 2027-01-17 15:59 Beijing

Official anchors (docs/RULES_AND_DATES.md): competition opens
**2026-12-16**; entries close **2027-01-17 15:59 Beijing time**
(23:59 PST, 16 Jan 2027); Community Choice counts connected
accounts at **2027-01-20 15:59 Beijing** (23:59 PST, 19 Jan);
winners announced **2027-01-20**; prizes paid by EUR international
bank transfer within 30 days of eligibility/payment details.
Internal target: **submittable by late December**, submitted by
**2027-01-14** at the latest, leaving a 3-day buffer. Legend:
**[Mill]** = privacy/account action only he can do; everything else
is autonomous.

## Now → 2026-12-16 (before opening)

- [x] Analysis engine, B-interface web app, demo data, empty/error/
      privacy states — done and tested (CHECK.md v7–v8).
- [x] Real API auth verified against Mill's account (HTTP 200,
      empty account handled).
- [x] README, submission copy, checklist, integration-review
      pre-fill, deploy package (render.yaml + docs/DEPLOY.md).
- [ ] Decide scope trimming to `read-workout` only. **[Mill]**
      approves; execution is a portal account action.

## 2026-12-16 → 2026-12-27 (deploy window)

- [ ] Public GitHub repo created. **[Mill]** account; repo content
      is ready to push as-is.
- [ ] Deploy to Render from the repo Blueprint. **[Mill]** owns the
      Render account and pastes the client secret into env vars;
      steps are scripted in docs/DEPLOY.md.
- [ ] Add production redirect URI to the Hevy OAuth app (3rd of
      max 5). **[Mill]** portal action, exact value prepared.
- [ ] Public-URL smoke test: demo page, privacy, health check,
      connect → empty state, disconnect, reconnect. Autonomous
      once deployed.
- [ ] Record final public URL into SUBMISSION.md / checklist /
      INTEGRATION_REVIEW.md; re-record demo-video connect step at
      the public URL; regenerate empty-state screenshot without a
      personal username. Autonomous.

## 2026-12-28 → 2027-01-03 (real-data verification)

- [ ] Mill logs a few real workouts in Hevy (any weighted sets).
      **[Mill]** — his training, his account.
- [ ] Re-run structure-only API check; confirm inner workout field
      mapping (`start_time`, exercise titles, set weight/reps/type)
      against a non-empty response; fix adapter TODOs if needed.
      Autonomous via the connected Hevy connector.
- [ ] Judge-style test with a second account if available (up to
      10 accounts connect without review); confirm consent-screen
      scopes match the trimmed registration.

## 2027-01-04 → 2027-01-10 (integration review)

- [ ] Apply for integration review in the Developer Portal using
      docs/INTEGRATION_REVIEW.md; tick "Include my app in Hevy
      Labs". **[Mill]** submits under his account; all content
      pre-filled. Apply early — review timing is outside our
      control, and public connections beyond 10 accounts depend on
      approval.
- [ ] While waiting: final demo video (<3 min, captions, public
      URL), final copy pass, cold-start decision (accept Render
      free-tier wake-up vs paid always-on for judging — **[Mill]**
      approves any payment).

## 2027-01-11 → 2027-01-14 (submit, with buffer)

- [ ] Fill the Hevy Labs submission form from
      docs/SUBMISSION_CHECKLIST.md (Best Insight; working link,
      testing instructions, screenshots, video, repo).
- [ ] Final submit. **[Mill]** — identity/eligibility fields and
      the submit action are his. Target 2027-01-14, hard deadline
      2027-01-17 15:59 Beijing.
- [ ] Verify submission confirmation received; screenshot/record
      it in CHECK.md.

## 2027-01-15 → 2027-01-20 (Community Choice window)

- Community Choice (€1,500) is automatic and counts connected
  accounts at 2027-01-20 15:59 Beijing. Promotion is encouraged by
  the rules (trailer/social posts), not mandatory.
- [ ] Share the public link with a short honest post (what it does,
      demo visible without connecting). No fake accounts, no
      incentivised connections, no spam — connected accounts must
      be real users who chose to connect. **[Mill]** approves any
      post under his name/accounts before it goes out.
- [ ] Keep the service up through judging; monitor health check;
      fix breakage only, no feature changes after submission
      unless the rules clearly allow updates.

## After 2027-01-20 (results)

- Winners announced 2027-01-20. If we place: eligibility/payment
  details within the organiser's window; prize by EUR
  international bank transfer within 30 days. **[Mill]** provides
  bank details and handles tax — privacy items, prepared
  questions only, nothing pre-filled with real banking data.
- Regardless of result: keep or retire the deployment per Mill's
  call; rotate/revoke the OAuth secret if the app is retired.

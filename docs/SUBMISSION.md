# Hevy Labs submission draft — Best Insight

> Draft only. Do not submit until the app is deployed, tested with a
> real Hevy account, and Mill has confirmed. Never paste the client
> secret, tokens, or credentials into the submission form.

**Project name:** Plateau Detective for Hevy
**Main category:** Best Insight
**Working link:** TODO(deploy) — public HTTPS URL after deployment
**Repository:** TODO(Mill confirms GitHub account) — public repo link
**Screenshots:** `assets/screenshots/01–03` (real Chromium renders of
the current interface on labelled demo data)
**Demo video:** `assets/demo-video-b-minimal.mp4` (30s silent captioned
draft; final cut recorded at the public URL, under 3 minutes)

## One-line summary

Plateau Detective reads your Hevy training history, finds the lifts
that have stopped moving, separates the likely causes with stated
evidence and confidence, and turns the verdict into one concrete
change for your next session.

## What it does

Every serious lifter hits a lift that has not moved in weeks. Hevy
records every set, but it does not tell you *why* a lift stalled or
*what to change next*. Plateau Detective fills that gap:

1. **Finds stalled lifts.** For each exercise it computes estimated
   1RM (Epley, best set per session) and weekly volume load, then
   flags a plateau only with enough evidence: at least 4 sessions
   spanning 4+ weeks with under 1.5% e1RM gain. With less data it
   says "not enough data" instead of guessing.
2. **Separates likely causes.** Frequency too low, weekly volume too
   low, or accumulated load masking progress — each cause carries its
   evidence from the log and a confidence level.
3. **Gives one actionable next session.** Add sets before weight, add
   a second lighter session, or deload and retest — with concrete
   weights, reps and sets derived from the lifter's own top set.
4. **Is honest about its limits.** Sleep, nutrition, stress,
   technique and pain are not in a training log. The page says so
   explicitly, and "no clear cause in the log" is a first-class
   answer.

## Why Best Insight

The category asks for sound reasoning that is honest about what the
data can and cannot say, leading to an actionable decision. That is
the whole design: every verdict shows its evidence chart, every cause
shows its confidence, and every recommendation is a single measurable
change for the next workout — not a dashboard of numbers the lifter
already knew. The interface follows the same discipline: one serif
conclusion sentence per screen ("Three lifts have stopped moving."),
the evidence underneath, and nothing decorative competing with the
verdict.

## How judges can test it

1. Open the working link. Without connecting, you see a clearly
   labelled demo analysis built from a simulated 8-week log with four
   planted cases (low volume, accumulated fatigue, low frequency,
   not enough data) plus two progressing lifts.
2. Click "Connect Hevy", approve access, and the same analysis
   runs on your own workout history. A brand-new account with no
   logged workouts sees a guidance page, not an error.
3. TODO(verify): confirm the exact scopes shown on the consent
   screen before submission. The registered app holds read-workout,
   read-routine, modify-routine, read-exercise and read-profile;
   the current version only ever reads workouts and never modifies
   anything in the user's account. Trimming the unused scopes
   before integration review is on the checklist.

## Technical notes

- Python standard library only — no framework, no build step; the
  analysis engine, OAuth adapter and web server are each one readable
  file.
- OAuth 2.0 authorization-code flow per the official Hevy docs;
  client secret lives only in the server environment, tokens stay
  server-side, refresh-token rotation is handled.
- Thresholds are documented constants at the top of the analysis
  engine, so the reasoning can be inspected and tuned.

## Privacy

Workout data is fetched per request and analysed in memory; the app
writes no workout data to disk or a database and keeps none after the
page is generated. OAuth tokens live only in the server-side
in-memory session (random HttpOnly cookie; tokens never reach the
browser) and are discarded on disconnect, expiry, or server restart.
Data is not sold, not shared, and not used to train models. The
hosting platform may keep its own access logs under its own policy.
Full text is on the app's /privacy page.

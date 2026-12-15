# Deployment plan — Render (prepared 2026-12-13, not yet deployed)

Nothing has been deployed and no hosting account has been created.
This document is the ready-to-execute package; deployment itself
needs Mill's own account (see the last section).

## Platform choice

The app is zero-dependency Python (standard library only), one
process, in-memory sessions, no database, no disk writes. It needs
exactly three things from a host: a public HTTPS URL, environment
variables for secrets, and a `PORT` to listen on.

| Platform | Free option (checked 2026-12-13) | Fit |
|---|---|---|
| **Render** | Free web service, no card to start, HTTPS on `*.onrender.com`, Blueprint config in-repo (`render.yaml`), secret env vars with `sync: false` | **Chosen.** Native Python runtime, no Docker needed, config is versioned with the code |
| Railway | Free plan with small monthly usage credit, no card; services sleep when idle | Workable, but credit-based metering makes cost less predictable for a judging window |
| Fly.io | Small monthly credit only after adding a card; container/CLI workflow | Overkill: needs a Dockerfile and a payment card for a stdlib app |

Known Render free-tier trade-off: the service spins down after
~15 minutes without traffic, so the first judge visit may take
~30–60 seconds to wake. Sessions live in server memory, so a
spin-down/restart disconnects connected users (they just reconnect;
no data is lost because nothing is stored). Mitigation before
submission: either accept the cold start (demo page still loads,
just slowly) or upgrade to the cheapest always-on instance for the
judging window (January 2027). Decide with Mill; do not pay without
his confirmation.

## Files prepared

- `render.yaml` — Blueprint: free web service, Singapore region,
  build = byte-compile check (no dependencies to install),
  start = `python3 src/app.py`, health check `/healthz`.
- `.python-version` — pins Python 3.12.
- Env vars declared in `render.yaml`: `HEVY_CLIENT_ID` (public,
  inlined), `HEVY_CLIENT_SECRET` (`sync: false` — value entered
  only in the Render dashboard), `HEVY_REDIRECT_URI` (`sync: false`),
  `COOKIE_SECURE=1` (session cookie HTTPS-only in production).

## Secret handling (non-negotiable)

- The client secret is typed once into Render's dashboard
  environment-variable field (or pasted from Mill's password
  manager). It never goes into git, `render.yaml`, chat, logs, or
  the submission form.
- `HEVY_REDIRECT_URI` must be set to the exact production callback,
  e.g. `https://plateau-detective.onrender.com/auth/callback`, and
  the same URI must be added to the Hevy OAuth app's Redirect URIs
  in the Hevy Developer Portal (max 5; currently 2 are registered:
  localhost + the Muse connector callback, so there is room).
- If the secret ever leaks, rotate it in the Hevy Developer Portal
  and update the Render env var; old secret stops working.

## Deploy steps (once Mill approves + provides the account)

1. Push this project to a GitHub repository (public repo also
   serves as supporting material; confirm repo name/visibility
   with Mill first).
2. Render dashboard → New → Blueprint → connect the repo.
   Render reads `render.yaml` and creates the free web service.
3. When prompted for `sync: false` values, enter
   `HEVY_CLIENT_SECRET` (from password manager) and
   `HEVY_REDIRECT_URI=https://<service>.onrender.com/auth/callback`.
4. Add that same redirect URI in the Hevy Developer Portal
   (app `Plateau-Detective-for-Hevy` → Redirect URIs → save).
5. Smoke test: open `/` (demo analysis + Demo data banner),
   `/privacy`, `/healthz`; click Connect Hevy, approve, land back
   on the analysis (empty-state page for a fresh account),
   Disconnect, reconnect.
6. Record the final public URL into `docs/SUBMISSION.md` and
   `docs/SUBMISSION_CHECKLIST.md`, re-record the demo-video
   connect step at the public URL.

## Local verification (2026-12-13, B interface)

`render.yaml` parses as valid YAML; build command byte-compiles the
four runtime modules; the app reads `PORT` (Render injects it),
`COOKIE_SECURE=1` enables the Secure session cookie, and
`/healthz` is the health check. Local smoke test of the exact
start command (`python3 src/app.py`) passed all routes — see
CHECK.md v8. No code change was needed for the B redesign: it is
rendering-only (`src/build_demo.py`), same routes and env vars.

## What only Mill can do here

- Create/own the Render account (his identity, his login) and
  connect it to GitHub.
- Paste the client secret into Render's env-var field (privacy:
  only he holds it).
- Approve any paid upgrade if we want no cold starts during
  judging; free tier needs no card and no payment decision.

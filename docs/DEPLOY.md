# Deployment plan — Vercel (updated 2026-12-15)

Render was the original choice, but on 2026-12-15 Render forced a
credit-card identity check ($1 temporary authorization) before any
service could be created, and Mill declined to add a card. The app
was therefore moved to **Vercel** (Hobby plan, no card), which also
fits the stateless design below.

Nothing has been deployed yet; deployment needs Mill's own Vercel
account (Google sign-in) and his pasting the client secret into the
Vercel dashboard.

## Architecture on Vercel

- `api/index.py` — WSGI entry point for Vercel's Python runtime,
  delegating to the host-agnostic `handle()` core in `src/app.py`.
- `vercel.json` — rewrites every path to `api/index.py` (the app
  keeps its own routes) and includes `src/**` + `data/**` in the
  function bundle (demo dataset).
- `requirements.txt` — `cryptography`, the only dependency.
- Local development is unchanged: `python3 src/app.py`.

Serverless functions are stateless, so there is **no server-side
session store**. The session (OAuth state, access/refresh tokens,
username) is JSON-encrypted with Fernet using a key derived via
SHA-256 from `HEVY_CLIENT_SECRET`, and carried in an HttpOnly,
SameSite=Lax cookie (`Secure` when `COOKIE_SECURE=1`). Only the
server can decrypt it; the browser holds ciphertext only. Rotating
the client secret invalidates all existing session cookies (users
simply reconnect). Without `HEVY_CLIENT_SECRET` the demo still
runs and `/auth/login` explains login is not configured.

Trade-offs: cold starts on first hit after idle (Python function,
typically ~1s), and the Hobby plan is for personal/non-commercial
use — fine for a competition entry; revisit if it ever charges.

## Environment variables (Vercel dashboard → Settings → Env Vars)

| Name | Value |
|---|---|
| `HEVY_CLIENT_SECRET` | Mill pastes from his password manager; never in git/chat |
| `HEVY_REDIRECT_URI` | `https://<project>.vercel.app/auth/callback` (exact) |
| `COOKIE_SECURE` | `1` |
| `HEVY_CLIENT_ID` | optional; defaults to the registered app ID in code |

The same redirect URI must be added to the Hevy OAuth app's
Redirect URIs in the Hevy Developer Portal (max 5; currently 2).

## Deploy steps

1. Push to GitHub (`6615appleid-bit/plateau-detective`, done
   2026-12-15).
2. Vercel dashboard → Add New Project → import that repo
   (framework preset: Other; no build command needed).
3. Add the env vars above before/with the first deploy; redeploy
   after changing them.
4. Add `https://<project>.vercel.app/auth/callback` to the Hevy
   Developer Portal redirect URIs.
5. Smoke test: `/` (demo + banner), `/privacy`, `/healthz`;
   Connect Hevy → approve → land back connected; Disconnect;
   reconnect.
6. Record the final public URL into `docs/SUBMISSION.md` and
   `docs/SUBMISSION_CHECKLIST.md`.

## Secret handling (non-negotiable)

- The client secret is typed once into Vercel's env-var field. It
  never goes into git, `vercel.json`, chat, logs, or the submission
  form. It also keys the session-cookie encryption, so leaking it
  would expose session cookies — rotate in the Hevy portal and
  update Vercel if that ever happens.

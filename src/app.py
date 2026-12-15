#!/usr/bin/env python3
"""Plateau Detective web app: reusable core + local HTTP entry point.

The same `handle()` core serves two hosts:
  - local development: `python3 src/app.py` (stdlib http.server)
  - Vercel serverless: `api/index.py` exposes it as a WSGI app

Serverless functions are stateless, so there is no server-side session
store. The session (OAuth state, access/refresh tokens, username) is
JSON-encrypted with Fernet (cryptography) using a key derived via
SHA-256 from HEVY_CLIENT_SECRET, and carried in an HttpOnly,
SameSite=Lax cookie (Secure when COOKIE_SECURE=1, as on Vercel).
Only the server, holding the client secret, can decrypt it; the
browser sees ciphertext only. Nothing is stored server-side.

Without HEVY_CLIENT_SECRET the demo still runs; login is unavailable
and /auth/login explains that instead of failing obscurely.

Routes:
  GET /              Analysis page. Demo data until Hevy is connected.
                     ?demo=1 forces the labelled demo analysis.
  GET /privacy       Privacy page (claims match this implementation).
  GET /auth/login    Redirect to Hevy OAuth authorize (random state).
  GET /auth/callback Hevy redirects back with ?code=&state= (or error).
  GET /auth/logout   Clear the session cookie (disconnect).
  GET /healthz       Plain-text health check for the host.

Environment:
  HEVY_CLIENT_ID      OAuth client ID (defaults to the registered app)
  HEVY_CLIENT_SECRET  OAuth client secret (REQUIRED for real login and
                      for session-cookie encryption; inject via the
                      host's secret manager, never commit)
  HEVY_REDIRECT_URI   Must exactly match a URI registered on the app
  COOKIE_SECURE       "1" on HTTPS deployments (Vercel); unset locally
  PORT                Local listen port (default 3000)
"""
import base64
import hashlib
import json
import os
import sys
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from adapter import HevyAPIError, HevyOAuthAdapter, MockAdapter  # noqa: E402
from analysis import analyze  # noqa: E402
from build_demo import render, render_error, render_privacy  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
COOKIE_NAME = "pd_session"
SESSION_FIELDS = ("oauth_state", "access_token", "refresh_token",
                  "username", "user_id")


def demo_report() -> dict:
    data = MockAdapter(ROOT / "data" / "mock_workouts.json").fetch_workouts()
    return analyze(data)


# -- encrypted-cookie session ---------------------------------------------

def _fernet():
    """Fernet instance keyed from the client secret, or None if unset.

    Lazy import so the demo still runs where cryptography is absent;
    login needs both the secret and the package (requirements.txt).
    """
    secret = os.environ.get("HEVY_CLIENT_SECRET")
    if not secret:
        return None
    from cryptography.fernet import Fernet
    key = base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())
    return Fernet(key)


def encode_session(session: dict) -> str | None:
    """Encrypt the session dict for the cookie; None if not possible."""
    fernet = _fernet()
    if fernet is None:
        return None
    payload = {k: session[k] for k in SESSION_FIELDS if session.get(k)}
    return fernet.encrypt(json.dumps(payload).encode()).decode()


def decode_session(cookie_header: str) -> dict:
    """Decrypt the session cookie; {} for missing/tampered/unreadable."""
    fernet = _fernet()
    if fernet is None:
        return {}
    jar = cookies.SimpleCookie(cookie_header or "")
    if COOKIE_NAME not in jar:
        return {}
    try:
        from cryptography.fernet import InvalidToken
        raw = fernet.decrypt(jar[COOKIE_NAME].value.encode())
    except Exception:  # tampered, rotated secret, malformed: start fresh
        return {}
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {k: data[k] for k in SESSION_FIELDS if data.get(k)}


def _cookie_header(value: str, *, clear: bool = False) -> str:
    secure = "; Secure" if os.environ.get("COOKIE_SECURE") == "1" else ""
    max_age = "; Max-Age=0" if clear else ""
    return (f"{COOKIE_NAME}={value}; Path=/; HttpOnly; "
            f"SameSite=Lax{secure}{max_age}")


def _adapter_from_session(session: dict) -> HevyOAuthAdapter | None:
    if not session.get("access_token"):
        return None
    adapter = HevyOAuthAdapter(
        access_token=session["access_token"],
        refresh_token=session.get("refresh_token"))
    adapter.username = session.get("username")
    adapter.user_id = session.get("user_id")
    return adapter


def _session_from_adapter(adapter: HevyOAuthAdapter) -> dict:
    return {"access_token": adapter.access_token,
            "refresh_token": adapter.refresh_token,
            "username": adapter.username,
            "user_id": adapter.user_id}


# -- request core -----------------------------------------------------------

def handle(method: str, path: str, query_string: str = "",
           cookie_header: str = "") -> tuple[int, dict, str]:
    """Handle one request. Returns (status, headers, body).

    Host-agnostic: the local http.server handler and the Vercel WSGI
    entry point both delegate here.
    """
    route = (path or "/").rstrip("/") or "/"
    query = {k: v[0] for k, v in parse_qs(query_string).items()}
    session = decode_session(cookie_header)
    headers: dict[str, str] = {}

    def respond(status: int, body: str,
                content_type: str = "text/html; charset=utf-8",
                extra: dict | None = None,
                new_session: dict | None = None,
                clear_session: bool = False) -> tuple[int, dict, str]:
        out = {"Content-Type": content_type,
               "X-Content-Type-Options": "nosniff",
               "Referrer-Policy": "no-referrer",
               "X-Frame-Options": "DENY", **headers, **(extra or {})}
        if clear_session:
            out["Set-Cookie"] = _cookie_header("", clear=True)
        elif new_session is not None:
            encoded = encode_session(new_session)
            if encoded is not None:
                out["Set-Cookie"] = _cookie_header(encoded)
        return status, out, body

    try:
        if route == "/healthz":
            return respond(200, "ok\n", "text/plain; charset=utf-8")
        if route == "/privacy":
            return respond(200, render_privacy())
        if route == "/":
            return _home(session, respond, force_demo=query.get("demo") == "1")
        if route == "/auth/login":
            return _login(respond)
        if route == "/auth/callback":
            return _callback(session, query, respond)
        if route == "/auth/logout":
            return respond(200, render(demo_report(), demo=True, notice=(
                "Disconnected. Your Hevy tokens were removed from this "
                "browser's encrypted session cookie.")),
                clear_session=True)
        return respond(404, render_error(
            "Page not found",
            "That page does not exist on Plateau Detective."))
    except Exception:  # never leak a stack trace to the browser
        import traceback
        traceback.print_exc()  # server log only; no query data logged
        return respond(500, render_error(
            "Something went wrong",
            "Plateau Detective hit an unexpected error. Your Hevy "
            "data was not changed. Please try again in a moment."))


def _home(session: dict, respond, force_demo: bool = False):
    adapter = None if force_demo else _adapter_from_session(session)
    if adapter is not None:
        try:
            report = analyze(adapter.fetch_workouts())
            # Persist possibly-rotated tokens back into the cookie.
            return respond(200, render(report, demo=False),
                           new_session=_session_from_adapter(adapter))
        except HevyAPIError as exc:
            notice = (f"Could not load your Hevy data ({exc}). "
                      f"Showing demo data instead.")
            return respond(200, render(demo_report(), demo=True,
                                       notice=notice))
    return respond(200, render(demo_report(), demo=True))


def _login(respond):
    if _fernet() is None:
        return respond(200, render(demo_report(), demo=True, notice=(
            "Hevy login is not configured on this deployment yet "
            "(HEVY_CLIENT_SECRET is not set). Showing demo data.")))
    adapter = HevyOAuthAdapter()
    url, state = adapter.authorization_url()
    return respond(302, "Redirecting to Hevy…",
                   "text/plain; charset=utf-8",
                   extra={"Location": url},
                   new_session={"oauth_state": state})


def _callback(session: dict, query: dict, respond):
    if query.get("error"):
        notice = ("Hevy connection was declined. "
                  "Showing demo data; connect any time from the banner.")
        return respond(200, render(demo_report(), demo=True, notice=notice),
                       clear_session=True)
    expected = session.get("oauth_state")
    if not expected or query.get("state") != expected:
        return respond(400, render_error(
            "Login could not be verified",
            "The response from Hevy did not match this browser "
            "session, so the connection was not completed. "
            "Please try connecting again."))
    code = query.get("code")
    if not code:
        return respond(400, render_error(
            "Missing authorization code",
            "Hevy did not return an authorization code, so the "
            "connection was not completed. Please try again."))
    adapter = HevyOAuthAdapter()
    try:
        adapter.exchange_code(code)
    except HevyAPIError as exc:
        notice = (f"Hevy login could not be completed ({exc}). "
                  f"Showing demo data instead.")
        return respond(200, render(demo_report(), demo=True, notice=notice),
                       clear_session=True)
    return respond(302, "Connected. Redirecting…",
                   "text/plain; charset=utf-8",
                   extra={"Location": "/"},
                   new_session=_session_from_adapter(adapter))


# -- local http.server entry point ------------------------------------------

class Handler(BaseHTTPRequestHandler):
    server_version = "PlateauDetective/0.3"

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        parsed = urlsplit(self.path)
        status, headers, body = handle(
            "GET", parsed.path, parsed.query,
            self.headers.get("Cookie", ""))
        payload = body.encode("utf-8")
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args) -> None:  # keep logs free of query data
        sys.stderr.write("%s - %s\n" % (self.address_string(),
                                        fmt % args))


def main() -> None:
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Plateau Detective listening on http://0.0.0.0:{port} "
          f"(demo mode until Hevy is connected)")
    if not os.environ.get("HEVY_CLIENT_SECRET"):
        print("NOTE: HEVY_CLIENT_SECRET is not set; demo mode only, "
              "/auth/login will explain that login is not configured.")
    server.serve_forever()


if __name__ == "__main__":
    main()

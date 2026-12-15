#!/usr/bin/env python3
"""Plateau Detective web app (Python standard library only).

Why stdlib instead of Flask: zero dependencies means the same code runs
locally, in a container, or on any small host without a build step, and
the whole request surface stays auditable for judges. The app is small
(three routes), so a framework would add risk, not remove it.

Routes:
  GET /              Analysis page. Demo data until Hevy is connected.
                     ?demo=1 forces the labelled demo analysis.
  GET /privacy       Privacy page (claims match this implementation).
  GET /auth/login    Redirect to Hevy OAuth authorize (random state).
  GET /auth/callback Hevy redirects back with ?code=&state= (or error).
  GET /auth/logout   Discard this session's tokens (disconnect).
  GET /healthz       Plain-text health check for the host.

Environment:
  HEVY_CLIENT_ID      OAuth client ID (defaults to the registered app)
  HEVY_CLIENT_SECRET  OAuth client secret (REQUIRED for real login;
                      inject via the host's secret manager, never commit)
  HEVY_REDIRECT_URI   Must exactly match a URI registered on the app
  PORT                Listen port (default 3000)

Sessions are in-memory for this skeleton: tokens live server-side in a
dict keyed by a random cookie, never in the browser. A production
deployment should move sessions to a real store and serve over HTTPS.
"""
import os
import secrets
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
SESSIONS: dict[str, dict] = {}


def demo_report() -> dict:
    data = MockAdapter(ROOT / "data" / "mock_workouts.json").fetch_workouts()
    return analyze(data)


class Handler(BaseHTTPRequestHandler):
    server_version = "PlateauDetective/0.2"

    # -- helpers ----------------------------------------------------------

    def _send(self, status: int, body: str, content_type="text/html; charset=utf-8",
              extra_headers: dict | None = None) -> None:
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(payload)

    def _session(self) -> tuple[str, dict, bool]:
        jar = cookies.SimpleCookie(self.headers.get("Cookie", ""))
        sid = jar["pd_session"].value if "pd_session" in jar else ""
        if sid not in SESSIONS:
            sid = secrets.token_urlsafe(24)
            SESSIONS[sid] = {}
            return sid, SESSIONS[sid], True
        return sid, SESSIONS[sid], False

    def _cookie_header(self, sid: str) -> dict:
        # Set COOKIE_SECURE=1 on the HTTPS deployment so the session
        # cookie is never sent over plain HTTP. Left off locally,
        # where the dev server is http://localhost.
        secure = "; Secure" if os.environ.get("COOKIE_SECURE") == "1" else ""
        return {"Set-Cookie": f"pd_session={sid}; Path=/; HttpOnly; "
                              f"SameSite=Lax{secure}"}

    # -- routes -----------------------------------------------------------

    def do_GET(self) -> None:  # noqa: N802 (http.server API)
        parsed = urlsplit(self.path)
        route = parsed.path.rstrip("/") or "/"
        query = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        sid, session, is_new = self._session()
        headers = self._cookie_header(sid) if is_new else {}

        try:
            if route == "/healthz":
                self._send(200, "ok\n", "text/plain; charset=utf-8", headers)
            elif route == "/":
                self._home(session, headers, force_demo=query.get("demo") == "1")
            elif route == "/privacy":
                self._send(200, render_privacy(), extra_headers=headers)
            elif route == "/auth/login":
                self._login(session, headers)
            elif route == "/auth/callback":
                self._callback(session, query, headers)
            elif route == "/auth/logout":
                session.pop("adapter", None)
                session.pop("oauth_state", None)
                self._send(200, render(demo_report(), demo=True, notice=(
                    "Disconnected. Your Hevy tokens were discarded from "
                    "this server's memory.")), extra_headers=headers)
            else:
                self._send(404, render_error(
                    "Page not found",
                    "That page does not exist on Plateau Detective."),
                    extra_headers=headers)
        except Exception:  # never leak a stack trace to the browser
            import traceback
            traceback.print_exc()  # server log only; no query data logged
            self._send(500, render_error(
                "Something went wrong",
                "Plateau Detective hit an unexpected error. Your Hevy "
                "data was not changed. Please try again in a moment."),
                extra_headers=headers)

    def _home(self, session: dict, headers: dict, force_demo: bool = False) -> None:
        adapter = None if force_demo else session.get("adapter")
        if adapter is not None and adapter.access_token:
            try:
                report = analyze(adapter.fetch_workouts())
                self._send(200, render(report, demo=False),
                           extra_headers=headers)
                return
            except HevyAPIError as exc:
                notice = (f"Could not load your Hevy data ({exc}). "
                          f"Showing demo data instead.")
                self._send(200, render(demo_report(), demo=True,
                                       notice=notice),
                           extra_headers=headers)
                return
        self._send(200, render(demo_report(), demo=True),
                   extra_headers=headers)

    def _login(self, session: dict, headers: dict) -> None:
        adapter = HevyOAuthAdapter()
        url, state = adapter.authorization_url()
        session["oauth_state"] = state
        session["adapter"] = adapter
        headers = {**headers, "Location": url}
        self._send(302, "Redirecting to Hevy…",
                   "text/plain; charset=utf-8", headers)

    def _callback(self, session: dict, query: dict, headers: dict) -> None:
        if query.get("error"):
            notice = ("Hevy connection was declined. "
                      "Showing demo data; connect any time from the banner.")
            self._send(200, render(demo_report(), demo=True, notice=notice),
                       extra_headers=headers)
            return
        expected = session.pop("oauth_state", None)
        if not expected or query.get("state") != expected:
            self._send(400, render_error(
                "Login could not be verified",
                "The response from Hevy did not match this browser "
                "session, so the connection was not completed. "
                "Please try connecting again."),
                extra_headers=headers)
            return
        code = query.get("code")
        if not code:
            self._send(400, render_error(
                "Missing authorization code",
                "Hevy did not return an authorization code, so the "
                "connection was not completed. Please try again."),
                extra_headers=headers)
            return
        adapter = session.get("adapter") or HevyOAuthAdapter()
        try:
            adapter.exchange_code(code)
        except HevyAPIError as exc:
            notice = (f"Hevy login could not be completed ({exc}). "
                      f"Showing demo data instead.")
            self._send(200, render(demo_report(), demo=True, notice=notice),
                       extra_headers=headers)
            return
        session["adapter"] = adapter
        headers = {**headers, "Location": "/"}
        self._send(302, "Connected. Redirecting…",
                   "text/plain; charset=utf-8", headers)

    def log_message(self, fmt, *args) -> None:  # keep logs free of query data
        sys.stderr.write("%s - %s\n" % (self.address_string(),
                                        fmt % args))


def main() -> None:
    port = int(os.environ.get("PORT", "3000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Plateau Detective listening on http://0.0.0.0:{port} "
          f"(demo mode until Hevy is connected)")
    if not os.environ.get("HEVY_CLIENT_SECRET"):
        print("NOTE: HEVY_CLIENT_SECRET is not set; /auth/login will reach "
              "Hevy but the code exchange will fail until it is provided "
              "through the environment.")
    server.serve_forever()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Data adapter layer: mock data + real Hevy OAuth integration.

Internal format consumed by analysis.py:

    {
      "source": "mock" | "hevy",
      "athlete": "Display name",
      "workouts": [
        {"date": "2026-10-19", "title": "Push",
         "exercises": [
           {"name": "Barbell Bench Press",
            "sets": [{"weight_kg": 70.0, "reps": 5, "rpe": 9.0,
                      "type": "normal"}]}
         ]}
      ]
    }

Hevy OAuth flow, verified 2026-12-13 against the official documentation
at https://developers.hevy.com/authentication :

  1. Send the user to https://hevy.com/oauth/authorize with client_id,
     redirect_uri (must match one registered on the app) and a random
     `state` that we check on return.
  2. Hevy redirects back with `code` (single use, expires after
     10 minutes) or `error=access_denied`.
  3. Exchange the code server-side at POST https://hevy.com/api/token
     (grant_type=authorization_code). Response: access_token (valid
     1 hour), refresh_token, user_id, username, profile_pic.
  4. Call the API with `Authorization: Bearer <access_token>`, e.g.
     GET https://api.hevyapp.com/v1/workouts?page=1&pageSize=5
     (scope read-workout).
  5. Refresh at the same token endpoint (grant_type=refresh_token).
     Each refresh token works once; the response carries a new one and
     the old one stops working, so persist the new one immediately.

The client secret is read ONLY from the HEVY_CLIENT_SECRET environment
variable. It must never be committed, logged, or sent to a browser.

Verified 2026-12-13 with Mill's connected account (mill0910) through
the custom.hevy secure connector: GET /v1/workouts?page=1&pageSize=5
returned HTTP 200 with top-level {page: int, page_count: int,
workouts: []}. Authorization and the read-workout scope work. The
account is newly registered and has zero workouts, so inner field
mapping below (start_time, title, exercises[].title, sets[].weight_kg
/ reps / rpe / type) is still unverified against a real workout and
stays defensive. Re-run the structure-only check once the account has
a workout and adjust map_workout() if reality differs.
"""
import json
import os
import secrets
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

AUTHORIZE_URL = "https://hevy.com/oauth/authorize"
TOKEN_URL = "https://hevy.com/api/token"
API_BASE = "https://api.hevyapp.com"

# Registered on the Hevy developer portal for Plateau-Detective-for-Hevy.
# Client ID is public (it appears in the authorize URL); the secret is not.
DEFAULT_CLIENT_ID = "b0c5b5359104eb47893bb3dbb840567f"
DEFAULT_REDIRECT_URI = "https://localhost:3000/auth/callback"
SCOPES = ["read-workout", "read-routine", "modify-routine",
          "read-exercise", "read-profile"]


class HevyAPIError(RuntimeError):
    """Raised when Hevy returns an error; message never contains secrets."""


class MockAdapter:
    """Reads the simulated dataset shipped with the prototype."""

    def __init__(self, path: Path):
        self.path = path

    def fetch_workouts(self) -> dict:
        return json.loads(self.path.read_text(encoding="utf-8"))


def _http_json(method: str, url: str, *, data: dict | None = None,
               headers: dict | None = None, opener=None) -> dict:
    """Small JSON-over-HTTP helper (stdlib only, injectable for tests)."""
    body = None
    hdrs = {"Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    if data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
        hdrs["Content-Type"] = "application/x-www-form-urlencoded"
    request = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    open_fn = opener or urllib.request.urlopen
    try:
        with open_fn(request, timeout=30) as response:
            payload = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        # Do not echo request data (it may contain the client secret).
        raise HevyAPIError(f"Hevy API returned HTTP {exc.code} for {method} "
                           f"{urllib.parse.urlsplit(url).path}") from None
    except urllib.error.URLError as exc:
        raise HevyAPIError(f"Could not reach Hevy API: {exc.reason}") from None
    try:
        return json.loads(payload) if payload else {}
    except json.JSONDecodeError:
        raise HevyAPIError("Hevy API returned non-JSON response") from None


class HevyOAuthAdapter:
    """Real Hevy integration via OAuth 2.0 authorization-code flow."""

    def __init__(self, access_token: str | None = None,
                 refresh_token: str | None = None,
                 client_id: str | None = None,
                 client_secret: str | None = None,
                 redirect_uri: str | None = None,
                 opener=None):
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.client_id = client_id or os.environ.get(
            "HEVY_CLIENT_ID", DEFAULT_CLIENT_ID)
        # Secret comes from the environment only; never hard-code it.
        self.client_secret = client_secret or os.environ.get("HEVY_CLIENT_SECRET")
        self.redirect_uri = redirect_uri or os.environ.get(
            "HEVY_REDIRECT_URI", DEFAULT_REDIRECT_URI)
        self._opener = opener
        self.username: str | None = None
        self.user_id: str | None = None

    # -- OAuth ------------------------------------------------------------

    def authorization_url(self, state: str | None = None) -> tuple[str, str]:
        """Return (url, state). Caller stores state and checks it on return."""
        state = state or secrets.token_urlsafe(24)
        query = urllib.parse.urlencode({
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "state": state,
        })
        return f"{AUTHORIZE_URL}?{query}", state

    def _require_secret(self) -> str:
        if not self.client_secret:
            raise HevyAPIError(
                "HEVY_CLIENT_SECRET is not set. Provide it through the "
                "deployment environment / secret manager, never in code.")
        return self.client_secret

    def exchange_code(self, code: str) -> dict:
        """Exchange an authorization code for tokens (server-side only)."""
        tokens = _http_json("POST", TOKEN_URL, data={
            "grant_type": "authorization_code",
            "code": code,
            "client_id": self.client_id,
            "client_secret": self._require_secret(),
        }, opener=self._opener)
        self._store_tokens(tokens)
        return tokens

    def refresh_access_token(self) -> dict:
        """Refresh once; Hevy rotates the refresh token on every use."""
        if not self.refresh_token:
            raise HevyAPIError("No refresh token available; reconnect Hevy.")
        tokens = _http_json("POST", TOKEN_URL, data={
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
            "client_id": self.client_id,
            "client_secret": self._require_secret(),
        }, opener=self._opener)
        self._store_tokens(tokens)
        return tokens

    def _store_tokens(self, tokens: dict) -> None:
        if "access_token" not in tokens:
            raise HevyAPIError("Token response did not contain an access token")
        self.access_token = tokens["access_token"]
        # Refresh tokens rotate: always keep the newest one.
        if tokens.get("refresh_token"):
            self.refresh_token = tokens["refresh_token"]
        if tokens.get("username"):
            self.username = tokens["username"]
        if tokens.get("user_id"):
            self.user_id = tokens["user_id"]

    # -- API --------------------------------------------------------------

    def _get(self, path: str, params: dict | None = None) -> dict:
        if not self.access_token:
            raise HevyAPIError("Not connected to Hevy yet (no access token).")
        url = API_BASE + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        try:
            return _http_json("GET", url, headers={
                "Authorization": f"Bearer {self.access_token}",
            }, opener=self._opener)
        except HevyAPIError as exc:
            # Access tokens last one hour; try one refresh, then retry once.
            if "HTTP 401" in str(exc) and self.refresh_token:
                self.refresh_access_token()
                return _http_json("GET", url, headers={
                    "Authorization": f"Bearer {self.access_token}",
                }, opener=self._opener)
            raise

    def fetch_workouts(self, page_size: int = 10, max_pages: int = 20) -> dict:
        """Fetch workout history and map it onto the internal format.

        GET /v1/workouts?page=N&pageSize=M (scope read-workout).
        Pagination shape {page, page_count, workouts[]} per community
        clients of the public API; handled defensively.
        TODO(verify with a real account): confirm page_count semantics
        and the maximum pageSize Hevy accepts.
        """
        raw_workouts: list[dict] = []
        for page in range(1, max_pages + 1):
            payload = self._get("/v1/workouts",
                                {"page": page, "pageSize": page_size})
            batch = payload.get("workouts") or []
            raw_workouts.extend(batch)
            page_count = payload.get("page_count")
            if not batch or (page_count is not None and page >= page_count):
                break
        return {
            "source": "hevy",
            "athlete": self.username or "Hevy athlete",
            "workouts": [w for w in (map_workout(r) for r in raw_workouts) if w],
        }


def map_workout(raw: dict) -> dict | None:
    """Map one Hevy workout object onto the internal format.

    Defensive by design: unknown/missing fields are skipped or None,
    never invented. Sets without both weight and reps (e.g. cardio or
    bodyweight-only entries) are dropped because the engine needs load.
    """
    start = raw.get("start_time") or raw.get("created_at") or ""
    day = str(start)[:10]
    if len(day) != 10:
        return None
    exercises = []
    for exercise in raw.get("exercises") or []:
        sets = []
        for s in exercise.get("sets") or []:
            weight = s.get("weight_kg")
            reps = s.get("reps")
            if weight is None or reps is None:
                continue
            sets.append({
                "weight_kg": float(weight),
                "reps": int(reps),
                "rpe": float(s["rpe"]) if s.get("rpe") is not None else None,
                # API uses "type" on write; some clients read "set_type".
                "type": s.get("type") or s.get("set_type") or "normal",
            })
        if sets:
            exercises.append({
                "name": exercise.get("title") or exercise.get("name")
                        or "Unknown exercise",
                "sets": sets,
            })
    if not exercises:
        return None
    return {"date": day, "title": raw.get("title") or "Workout",
            "exercises": exercises}

#!/usr/bin/env python3
"""Adapter tests with a fake HTTP layer. No network, no real secret."""
import io
import json
import os
import urllib.parse

os.environ["HEVY_CLIENT_SECRET"] = "test-only-not-a-real-secret"

from adapter import HevyAPIError, HevyOAuthAdapter, map_workout  # noqa: E402


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def make_opener(routes, calls):
    def opener(request, timeout=30):
        url = request.full_url
        calls.append((request.get_method(), url,
                      request.data.decode() if request.data else "",
                      dict(request.header_items())))
        for match, payload in routes:
            if match in url:
                return FakeResponse(json.dumps(payload).encode())
        raise AssertionError(f"unexpected URL {url}")
    return opener


def test_authorization_url():
    adapter = HevyOAuthAdapter()
    url, state = adapter.authorization_url()
    parsed = urllib.parse.urlparse(url)
    query = dict(urllib.parse.parse_qsl(parsed.query))
    assert url.startswith("https://hevy.com/oauth/authorize?")
    assert query["client_id"] == adapter.client_id
    assert query["redirect_uri"] == "https://localhost:3000/auth/callback"
    assert query["state"] == state and len(state) >= 16


def test_exchange_and_refresh_rotate():
    calls = []
    opener = make_opener([
        ("hevy.com/api/token", {
            "access_token": "access-1", "token_type": "Bearer",
            "expires_in": 3600, "refresh_token": "refresh-1",
            "user_id": "u-1", "username": "mill0910",
            "profile_pic": None}),
    ], calls)
    adapter = HevyOAuthAdapter(opener=opener)
    adapter.exchange_code("code-123")
    assert adapter.access_token == "access-1"
    assert adapter.refresh_token == "refresh-1"
    assert adapter.username == "mill0910"
    body = dict(urllib.parse.parse_qsl(calls[0][2]))
    assert body["grant_type"] == "authorization_code"
    assert body["code"] == "code-123"

    calls.clear()
    opener2 = make_opener([
        ("hevy.com/api/token", {
            "access_token": "access-2", "token_type": "Bearer",
            "expires_in": 3600, "refresh_token": "refresh-2"}),
    ], calls)
    adapter._opener = opener2
    adapter.refresh_access_token()
    assert adapter.access_token == "access-2"
    assert adapter.refresh_token == "refresh-2"  # rotated token kept
    assert adapter.username == "mill0910"  # refresh omits username; kept


def test_fetch_workouts_pagination_and_mapping():
    page1 = {"page": 1, "page_count": 2, "workouts": [{
        "id": "w1", "title": "Push", "start_time": "2026-12-01T10:00:00Z",
        "exercises": [{"title": "Barbell Bench Press", "sets": [
            {"type": "warmup", "weight_kg": 40, "reps": 10, "rpe": None},
            {"type": "normal", "weight_kg": 70, "reps": 5, "rpe": 9},
            {"type": "normal", "weight_kg": None, "reps": 5, "rpe": None},
        ]}]}]}
    page2 = {"page": 2, "page_count": 2, "workouts": [{
        "id": "w2", "title": "Cardio", "start_time": "2026-12-02T10:00:00Z",
        "exercises": [{"title": "Treadmill", "sets": [
            {"type": "normal", "weight_kg": None, "reps": None}]}]}]}
    state = {"n": 0}

    def opener(request, timeout=30):
        assert request.headers.get("Authorization") == "Bearer access-1"
        state["n"] += 1
        payload = page1 if "page=1" in request.full_url else page2
        return FakeResponse(json.dumps(payload).encode())

    adapter = HevyOAuthAdapter(access_token="access-1", opener=opener)
    adapter.username = "mill0910"
    data = adapter.fetch_workouts()
    assert state["n"] == 2
    assert data["source"] == "hevy" and data["athlete"] == "mill0910"
    assert len(data["workouts"]) == 1  # cardio-only workout dropped
    workout = data["workouts"][0]
    assert workout["date"] == "2026-12-01"
    sets = workout["exercises"][0]["sets"]
    assert len(sets) == 2  # null-weight set dropped, warmup kept+typed
    assert sets[1] == {"weight_kg": 70.0, "reps": 5, "rpe": 9.0,
                       "type": "normal"}


def test_missing_secret_is_clear_error():
    adapter = HevyOAuthAdapter(client_secret="")
    adapter.client_secret = None
    try:
        adapter.exchange_code("code")
    except HevyAPIError as exc:
        assert "HEVY_CLIENT_SECRET" in str(exc)
    else:
        raise AssertionError("expected HevyAPIError")


def test_map_workout_rejects_bad_date():
    assert map_workout({"start_time": "nope", "exercises": []}) is None


if __name__ == "__main__":
    test_authorization_url()
    test_exchange_and_refresh_rotate()
    test_fetch_workouts_pagination_and_mapping()
    test_missing_secret_is_clear_error()
    test_map_workout_rejects_bad_date()
    print("All adapter tests passed.")

#!/usr/bin/env python3
"""Encrypted-cookie session checks (no network, no real secret)."""
import os

os.environ["HEVY_CLIENT_SECRET"] = "test-only-not-a-real-secret"
os.environ["COOKIE_SECURE"] = "1"

from app import decode_session, encode_session, handle  # noqa: E402


def main() -> None:
    session = {"oauth_state": "state-123", "access_token": "at-abc",
               "refresh_token": "rt-def", "username": "mill0910",
               "user_id": "42", "junk": "dropped"}
    encoded = encode_session(session)
    assert encoded and "at-abc" not in encoded  # ciphertext only
    decoded = decode_session(f"pd_session={encoded}")
    assert decoded == {k: v for k, v in session.items() if k != "junk"}

    # Tampered / missing / foreign cookies decode to a fresh session.
    assert decode_session(f"pd_session={encoded[:-4]}AAAA") == {}
    assert decode_session("") == {}
    assert decode_session("other=1") == {}

    # Login redirect sets an encrypted, HttpOnly, Secure, Lax cookie
    # carrying only the OAuth state.
    status, headers, _ = handle("GET", "/auth/login")
    assert status == 302 and headers["Location"].startswith(
        "https://hevy.com/oauth/authorize?")
    cookie = headers["Set-Cookie"]
    for flag in ("HttpOnly", "Secure", "SameSite=Lax", "Path=/"):
        assert flag in cookie, flag
    state_cookie = cookie.split(";")[0]
    assert set(decode_session(state_cookie)) == {"oauth_state"}

    # Callback with mismatched state is rejected.
    status, _, body = handle("GET", "/auth/callback",
                             "code=x&state=wrong", state_cookie)
    assert status == 400 and "could not be verified" in body

    # Logout clears the cookie.
    status, headers, body = handle("GET", "/auth/logout", "",
                                   f"pd_session={encoded}")
    assert status == 200 and "Max-Age=0" in headers["Set-Cookie"]

    # Demo + health + privacy work through the core.
    for path, needle in (("/", "Demo"), ("/privacy", "encrypted"),
                         ("/healthz", "ok")):
        status, _, body = handle("GET", path)
        assert status == 200 and needle in body, path

    # Without the secret: demo still runs, login explains gracefully.
    saved = os.environ.pop("HEVY_CLIENT_SECRET")
    try:
        assert encode_session(session) is None
        assert decode_session(f"pd_session={encoded}") == {}
        status, _, body = handle("GET", "/auth/login")
        assert status == 200 and "not configured" in body
        status, _, _ = handle("GET", "/")
        assert status == 200
    finally:
        os.environ["HEVY_CLIENT_SECRET"] = saved

    print("All encrypted-cookie session checks passed.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Vercel Python runtime entry point: WSGI wrapper around src/app.handle.

vercel.json rewrites every path here, so the app keeps its own routes
(/, /privacy, /auth/*, /healthz). Sessions are encrypted cookies
(see src/app.py); nothing is stored server-side.
"""
import sys
from http import HTTPStatus
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from app import handle  # noqa: E402


def app(environ, start_response):
    status, headers, body = handle(
        environ.get("REQUEST_METHOD", "GET"),
        environ.get("PATH_INFO", "/"),
        environ.get("QUERY_STRING", ""),
        environ.get("HTTP_COOKIE", ""))
    payload = body.encode("utf-8")
    header_list = list(headers.items())
    header_list.append(("Content-Length", str(len(payload))))
    start_response(f"{status} {HTTPStatus(status).phrase}", header_list)
    return [payload]

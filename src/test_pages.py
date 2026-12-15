#!/usr/bin/env python3
"""Page-state checks: empty account, privacy, error pages (no network)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from analysis import analyze  # noqa: E402
from build_demo import render, render_error, render_privacy  # noqa: E402


def main() -> None:
    # Brand-new Hevy account: zero workouts must be guidance, not an error.
    empty = analyze({"source": "hevy", "athlete": "mill0910", "workouts": []})
    assert empty["diagnoses"] == [] and empty["workout_count"] == 0
    page = render(empty, demo=False)
    assert "Connected. No" in page and "workouts <em>yet.</em>" in page
    assert "not an error" in page
    assert "4 sessions" in page and "/?demo=1" in page
    assert "Disconnect" in page and "/privacy" in page

    # Workouts present but no weighted sets -> same friendly state.
    cardio = analyze({"source": "hevy", "athlete": "x", "workouts": [
        {"date": "2026-12-13", "title": "Run", "exercises": []}]})
    assert cardio["diagnoses"] == [] and cardio["workout_count"] == 1
    assert "no logged workouts with weighted sets" in render(cardio, demo=False)

    privacy = " ".join(render_privacy().split())
    for phrase in ["only reads workouts", "not written to a database",
                   "never reach your browser", "not sold",
                   "not used to train AI models", "access logs",
                   "revoke"]:
        assert phrase in privacy, phrase

    error = render_error("Page not found", "That page does not exist.")
    assert "Page not found" in error and "Back to Plateau Detective" in error

    print("All page-state checks passed.")


if __name__ == "__main__":
    main()

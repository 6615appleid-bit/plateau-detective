#!/usr/bin/env python3
"""Sanity checks for the analysis engine. Run: python3 src/test_analysis.py"""
from pathlib import Path

from adapter import MockAdapter
from analysis import analyze, epley_1rm

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    # Epley: 100 kg x 1 rep = 103.3 by formula; 60 kg x 10 = 80.0
    assert abs(epley_1rm(60, 10) - 80.0) < 1e-9
    assert abs(epley_1rm(100, 1) - 103.33) < 0.01

    report = analyze(MockAdapter(ROOT / "data" / "mock_workouts.json").fetch_workouts())
    by_name = {d["exercise"]: d for d in report["diagnoses"]}

    assert by_name["Barbell Bench Press"]["verdict"] == "plateau"
    assert "volume" in by_name["Barbell Bench Press"]["causes"][0]["cause"]
    assert by_name["Deadlift"]["verdict"] == "plateau"
    assert "Accumulated" in by_name["Deadlift"]["causes"][0]["cause"]
    assert by_name["Overhead Press"]["verdict"] == "plateau"
    assert "frequency" in by_name["Overhead Press"]["causes"][0]["cause"]
    assert by_name["Lat Pulldown"]["verdict"] == "not_enough_data"
    assert by_name["Barbell Squat"]["verdict"] == "progressing"
    assert by_name["Incline Dumbbell Press"]["verdict"] == "progressing"

    # Every cause must carry evidence + confidence; every lift a recommendation.
    for d in report["diagnoses"]:
        assert d["recommendation"]["headline"] and d["recommendation"]["detail"]
        for c in d["causes"]:
            assert c["evidence"] and c["confidence"]
    assert "sleep" in report["unmeasured_factors"]
    print("All analysis sanity checks passed.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate deterministic mock Hevy-style workout data.

模拟数据说明：这是虚构的演示数据，不来自任何真实账号。
The shape intentionally resembles a workout-log export (workouts ->
exercises -> sets) so the adapter layer can later map real Hevy API
responses onto the same internal format. See adapter.py.
"""
import json
from datetime import date, timedelta
from pathlib import Path

START = date(2026, 10, 19)  # a Monday; 8 weeks of training


def d(week: int, weekday: int) -> str:
    """week 0..7, weekday 0=Mon .. 6=Sun -> ISO date string."""
    return (START + timedelta(days=week * 7 + weekday)).isoformat()


def sets(*specs):
    """specs: (weight_kg, reps, rpe) tuples -> list of set dicts."""
    return [
        {"weight_kg": w, "reps": r, "rpe": rpe, "type": "normal"}
        for (w, r, rpe) in specs
    ]


def workout(day: str, title: str, exercises: list) -> dict:
    return {"date": day, "title": title, "exercises": exercises}


def ex(name: str, set_list: list) -> dict:
    return {"name": name, "sets": set_list}


def build() -> dict:
    workouts = []

    # --- Barbell Bench Press: plateau, low weekly volume (2 sets/week) ---
    bench_top_reps = [5, 5, 4, 5, 4, 5, 5, 4]
    for week in range(8):
        workouts.append(workout(d(week, 0), "Push", [
            ex("Barbell Bench Press", sets(
                (70.0, bench_top_reps[week], 9.0),
                (62.5, 8, 8.0),
            )),
        ]))

    # --- Barbell Squat: steady progress (control case, not a plateau) ---
    for week in range(8):
        top = 100.0 + 2.5 * week
        workouts.append(workout(d(week, 2), "Legs", [
            ex("Barbell Squat", sets(
                (top, 5, 8.0), (top, 5, 8.5),
                (top - 10, 6, 8.0), (top - 10, 6, 8.5),
            )),
        ]))

    # --- Deadlift: plateau with rising accumulated load (fatigue pattern) ---
    # Twice a week, set count climbs 5 -> 7 per session, top set stuck.
    dead_top_reps = [3, 3, 3, 2, 3, 2, 2, 2]
    for week in range(8):
        n_sets = 5 + (1 if week >= 3 else 0) + (1 if week >= 6 else 0)
        for weekday in (1, 4):  # Tue + Fri
            session_sets = [(160.0, dead_top_reps[week], 9.5)]
            session_sets += [(140.0, 5, 9.0)] * (n_sets - 1)
            workouts.append(workout(d(week, weekday), "Pull", [
                ex("Deadlift", sets(*session_sets)),
            ]))

    # --- Overhead Press: plateau, trained too rarely (~every 11 days) ---
    for i, offset in enumerate([2, 13, 24, 35, 46]):
        day = (START + timedelta(days=offset)).isoformat()
        workouts.append(workout(day, "Push", [
            ex("Overhead Press", sets(
                (42.5, 5 if i % 2 == 0 else 4, 9.0),
                (37.5, 7, 8.5),
                (37.5, 6, 8.5),
            )),
        ]))

    # --- Incline Dumbbell Press: progressing, twice a week ---
    for week in range(8):
        w = 26.0 + 1.0 * week  # per-dumbbell weight, kg
        for weekday in (1, 5):  # Tue + Sat
            workouts.append(workout(d(week, weekday), "Push", [
                ex("Incline Dumbbell Press", sets(
                    (w, 9, 8.0), (w, 8, 8.5), (w - 2, 10, 8.0),
                )),
            ]))

    # --- Lat Pulldown: only 3 recent sessions -> not enough data ---
    for offset, w in [(44, 55.0), (49, 57.5), (54, 57.5)]:
        day = (START + timedelta(days=offset)).isoformat()
        workouts.append(workout(day, "Pull", [
            ex("Lat Pulldown", sets((w, 10, 8.0), (w, 9, 8.5), (w - 5, 11, 8.0))),
        ]))

    workouts.sort(key=lambda x: x["date"])
    return {
        "source": "mock",
        "athlete": "Demo Athlete (fictional)",
        "generated_note": "Simulated Hevy-style data for prototype demonstration only. "
                          "No real account data.",
        "workouts": workouts,
    }


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "data" / "mock_workouts.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = build()
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({len(data['workouts'])} workouts)")

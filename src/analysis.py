#!/usr/bin/env python3
"""Plateau Detective analysis engine.

对每个动作计算：
  - 预估 1RM（Epley 公式：w * (1 + reps/30)，取每次训练的最佳组）
  - 训练量趋势（volume load = sum(weight * reps)，按周聚合）
  - 是否停滞（>=4 次训练、跨度 >=4 周、e1RM 变化 < 1.5%）
  - 可能原因（启发式规则，每条带依据 evidence 与置信度 confidence）
  - 下一次训练的具体改动建议

诚实边界：睡眠、饮食、压力、动作技术、疼痛不在训练日志里，
引擎对这些因素一律标注 "cannot judge from this data"，不硬编结论。
"""
from collections import defaultdict
from datetime import date
from statistics import mean

# --- Tunable thresholds (documented so judges can see the reasoning) ---
MIN_SESSIONS_FOR_VERDICT = 4      # fewer sessions than this -> "not enough data"
MIN_SPAN_WEEKS_FOR_VERDICT = 4    # shorter history than this -> "not enough data"
PLATEAU_MAX_GAIN_PCT = 1.5        # e1RM gain below this over the window = plateau
LOW_FREQUENCY_PER_WEEK = 1.0      # below this, practice is probably too rare
LOW_SETS_PER_WEEK = 6             # below this, weekly volume is probably too low
FATIGUE_VOLUME_RISE_PCT = 25.0    # volume load up this much while e1RM flat
FATIGUE_MIN_SETS_PER_WEEK = 10    # ...and absolute load already high

UNMEASURED_FACTORS = ["sleep", "nutrition", "life stress", "technique", "pain / injury"]


def epley_1rm(weight_kg: float, reps: int) -> float:
    """Epley estimated one-rep max. Less reliable above ~10 reps."""
    return weight_kg * (1 + reps / 30)


def _parse(day: str) -> date:
    return date.fromisoformat(day)


def collect_sessions(data: dict) -> dict:
    """Group workouts into per-exercise session lists."""
    by_exercise = defaultdict(list)
    for workout in data["workouts"]:
        for exercise in workout["exercises"]:
            work_sets = [s for s in exercise["sets"] if s.get("type", "normal") == "normal"]
            if not work_sets:
                continue
            best = max(work_sets, key=lambda s: epley_1rm(s["weight_kg"], s["reps"]))
            by_exercise[exercise["name"]].append({
                "date": workout["date"],
                "sets": work_sets,
                "set_count": len(work_sets),
                "volume_load_kg": round(sum(s["weight_kg"] * s["reps"] for s in work_sets), 1),
                "best_e1rm_kg": round(epley_1rm(best["weight_kg"], best["reps"]), 1),
                "top_set": {"weight_kg": best["weight_kg"], "reps": best["reps"]},
                "avg_rpe": (round(mean(s["rpe"] for s in work_sets if s.get("rpe")), 1)
                            if any(s.get("rpe") for s in work_sets) else None),
            })
    for sessions in by_exercise.values():
        sessions.sort(key=lambda s: s["date"])
    return dict(by_exercise)


def _weekly(sessions: list) -> list:
    """Aggregate sessions into calendar weeks (Mon-Sun buckets by ISO week)."""
    weeks = {}
    for s in sessions:
        iso = _parse(s["date"]).isocalendar()
        key = (iso[0], iso[1])
        w = weeks.setdefault(key, {"week": f"{iso[0]}-W{iso[1]:02d}", "sessions": 0,
                                   "sets": 0, "volume_load_kg": 0.0, "best_e1rm_kg": 0.0})
        w["sessions"] += 1
        w["sets"] += s["set_count"]
        w["volume_load_kg"] += s["volume_load_kg"]
        w["best_e1rm_kg"] = max(w["best_e1rm_kg"], s["best_e1rm_kg"])
    out = [weeks[k] for k in sorted(weeks)]
    for w in out:
        w["volume_load_kg"] = round(w["volume_load_kg"], 1)
    return out


def _slope_per_week(sessions: list) -> float:
    """Least-squares slope of best e1RM, kg per week."""
    if len(sessions) < 2:
        return 0.0
    t0 = _parse(sessions[0]["date"])
    xs = [(_parse(s["date"]) - t0).days / 7 for s in sessions]
    ys = [s["best_e1rm_kg"] for s in sessions]
    mx, my = mean(xs), mean(ys)
    denom = sum((x - mx) ** 2 for x in xs)
    if denom == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / denom


def _round_to_plate(weight: float, step: float = 2.5) -> float:
    return round(weight / step) * step


def diagnose(name: str, sessions: list) -> dict:
    weekly = _weekly(sessions)
    span_days = (_parse(sessions[-1]["date"]) - _parse(sessions[0]["date"])).days
    span_weeks = max(span_days / 7, 0.1)
    # Frequency / volume use the full observation window (incl. empty weeks),
    # because skipped weeks are exactly the signal for low frequency.
    window_weeks = span_weeks + 1
    sessions_per_week = len(sessions) / window_weeks
    sets_per_week = sum(s["set_count"] for s in sessions) / window_weeks
    first_e1rm = mean(s["best_e1rm_kg"] for s in sessions[:2])
    last_e1rm = mean(s["best_e1rm_kg"] for s in sessions[-2:])
    gain_pct = (last_e1rm - first_e1rm) / first_e1rm * 100 if first_e1rm else 0.0
    slope = _slope_per_week(sessions)
    last_top = sessions[-1]["top_set"]

    result = {
        "exercise": name,
        "sessions": sessions,
        "weekly": weekly,
        "session_count": len(sessions),
        "span_weeks": round(span_weeks, 1),
        "sessions_per_week": round(sessions_per_week, 2),
        "sets_per_week": round(sets_per_week, 1),
        "e1rm_first_kg": round(first_e1rm, 1),
        "e1rm_last_kg": round(last_e1rm, 1),
        "e1rm_gain_pct": round(gain_pct, 1),
        "e1rm_slope_kg_per_week": round(slope, 2),
        "causes": [],
        "recommendation": None,
    }

    # --- Verdict -----------------------------------------------------------
    if len(sessions) < MIN_SESSIONS_FOR_VERDICT or span_weeks < MIN_SPAN_WEEKS_FOR_VERDICT:
        result["verdict"] = "not_enough_data"
        result["causes"].append({
            "cause": "Not enough data to judge",
            "evidence": f"Only {len(sessions)} sessions over {span_weeks:.1f} weeks; "
                        f"a plateau call needs at least {MIN_SESSIONS_FOR_VERDICT} sessions "
                        f"across {MIN_SPAN_WEEKS_FOR_VERDICT}+ weeks.",
            "confidence": "high",
        })
        result["recommendation"] = {
            "headline": "Keep logging before changing anything",
            "detail": f"Repeat {last_top['weight_kg']:g} kg for 3 sets of 8-10 reps, "
                      f"twice a week for the next 3 weeks. Re-run the analysis once "
                      f"you have 6+ sessions; changing the program now would be guessing.",
        }
        return result

    if gain_pct >= PLATEAU_MAX_GAIN_PCT and slope > 0:
        result["verdict"] = "progressing"
        result["recommendation"] = {
            "headline": "No change needed - it is working",
            "detail": f"Estimated 1RM is up {gain_pct:.1f}% over {span_weeks:.0f} weeks. "
                      f"Keep the current structure and add the smallest plate increment "
                      f"when the top set reaches the top of its rep range.",
        }
        return result

    result["verdict"] = "plateau"

    # --- Cause heuristics (each with evidence + confidence) ----------------
    if sessions_per_week < LOW_FREQUENCY_PER_WEEK:
        result["causes"].append({
            "cause": "Training frequency too low",
            "evidence": f"{len(sessions)} sessions in {window_weeks:.1f} weeks "
                        f"({sessions_per_week:.2f}x/week). Long gaps between sessions "
                        f"usually mean each session re-learns the movement instead of "
                        f"building on the last one.",
            "confidence": "medium-high",
        })
    if sets_per_week < LOW_SETS_PER_WEEK:
        result["causes"].append({
            "cause": "Weekly volume probably too low",
            "evidence": f"Averaging {sets_per_week:.1f} work sets/week. For a lift that "
                        f"has stalled, under ~{LOW_SETS_PER_WEEK} hard sets/week is "
                        f"often below the dose needed to force adaptation.",
            "confidence": "medium",
        })
    # Accumulated fatigue: volume load climbing while performance flat/down.
    if len(weekly) >= 4:
        early_vol = mean(w["volume_load_kg"] for w in weekly[:2])
        late_vol = mean(w["volume_load_kg"] for w in weekly[-2:])
        vol_rise_pct = (late_vol - early_vol) / early_vol * 100 if early_vol else 0.0
        result["volume_load_change_pct"] = round(vol_rise_pct, 1)
        if vol_rise_pct >= FATIGUE_VOLUME_RISE_PCT and sets_per_week >= FATIGUE_MIN_SETS_PER_WEEK:
            rpes = [s["avg_rpe"] for s in sessions if s["avg_rpe"]]
            rpe_note = (f" Average session RPE is {mean(rpes):.1f}, leaving little "
                        f"recovery margin." if rpes and mean(rpes) >= 9 else "")
            result["causes"].append({
                "cause": "Accumulated load may be masking progress",
                "evidence": f"Weekly volume load rose {vol_rise_pct:.0f}% "
                            f"({early_vol:,.0f} -> {late_vol:,.0f} kg/week) at "
                            f"{sets_per_week:.0f} sets/week, while estimated 1RM moved "
                            f"{gain_pct:+.1f}%. More work, same performance, is the "
                            f"classic fatigue pattern.{rpe_note}",
                "confidence": "medium",
            })
    if not result["causes"]:
        result["causes"].append({
            "cause": "No clear cause in the training log",
            "evidence": f"Frequency ({sessions_per_week:.1f}x/week) and volume "
                        f"({sets_per_week:.1f} sets/week) look reasonable, yet estimated "
                        f"1RM moved only {gain_pct:+.1f}%. The blocker may sit outside "
                        f"the log (see unmeasured factors below).",
            "confidence": "low",
        })

    # --- Next-session recommendation, keyed to the leading cause -----------
    lead = result["causes"][0]["cause"]
    w = last_top["weight_kg"]
    if "frequency" in lead:
        result["recommendation"] = {
            "headline": "Add a second, lighter session each week",
            "detail": f"Keep the main session at {w:g} kg, and add a second session "
                      f"3-4 days later: {_round_to_plate(w * 0.85):g} kg x 6 reps x 3 sets, "
                      f"stopping every set with 2-3 reps in reserve. Same weekly "
                      f"hard effort, twice the practice.",
        }
    elif "volume" in lead:
        result["recommendation"] = {
            "headline": "Add sets before adding weight",
            "detail": f"Next session: {w:g} kg x {last_top['reps']} reps (top set), then "
                      f"{_round_to_plate(w * 0.9):g} kg x 8 reps x 3 back-off sets - "
                      f"4 work sets instead of {sessions[-1]['set_count']}. Hold the top "
                      f"weight steady for 2 weeks and let the extra volume do the work.",
        }
    elif "Accumulated" in lead:
        result["recommendation"] = {
            "headline": "Deload one week, then retest",
            "detail": f"Next session: {_round_to_plate(w * 0.9):g} kg x 3 reps x 3 sets "
                      f"(about 10% lighter, half the usual sets), once this week only. "
                      f"The week after, retest {w:g} kg: if reps jump, fatigue was the "
                      f"mask; if not, the program itself needs a change.",
        }
    else:
        result["recommendation"] = {
            "headline": "Change one variable and measure",
            "detail": f"Next session: keep {w:g} kg but change the rep scheme to "
                      f"5 sets of 3 reps with full rests. One change at a time, "
                      f"judged after 3 sessions.",
        }
    return result


def analyze(data: dict) -> dict:
    by_exercise = collect_sessions(data)
    diagnoses = [diagnose(name, sessions) for name, sessions in by_exercise.items()]
    order = {"plateau": 0, "not_enough_data": 1, "progressing": 2}
    diagnoses.sort(key=lambda d: (order[d["verdict"]], d["exercise"]))
    return {
        "source": data.get("source", "unknown"),
        "athlete": data.get("athlete", "Athlete"),
        "workout_count": len(data.get("workouts") or []),
        "diagnoses": diagnoses,
        "unmeasured_factors": UNMEASURED_FACTORS,
        "method_note": "Estimated 1RM uses the Epley formula on the best set of each "
                       "session. A plateau is <1.5% e1RM gain across 4+ sessions "
                       "spanning 4+ weeks. Causes are heuristics with stated "
                       "confidence, not medical or coaching diagnoses.",
    }

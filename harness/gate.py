#!/usr/bin/env python3
"""Inkling Pilot — per-generation acceptance gate (Phase 2).

Pure local logic over graded gate-set records; no API surface. The rule
shape is the one adopted 2026-11-28 from the RSI transfer note, scaled
to this pilot's 64-problem gate set:

  ACCEPT a candidate generation only if ALL hold:
  1. Strict total gain in correct answers — OR a tie in correct with at
     least TIE_COMPLETION_DELTA more completions than the incumbent
     (RSI used >=4 per 192 evals; scaled to 64 gate problems -> 2).
  2. Zero-drop per split: no answer-form split (int/frac/other) may
     fall below the incumbent's correct count in that split. This is
     the regression guard: an aggregate gain bought with a per-split
     collapse is rejected, by design.
  3. Repetition may not jump: candidate repetition count must be
     <= max(REP_FLOOR, incumbent count + REP_SLACK) — RSI's cap shape
     (max(3.12%, current + 1.6pp)) expressed in 64-problem counts
     (floor 2, slack 1).

Records are dicts with keys: split, correct (bool), completed (bool),
repetition (bool) — exactly what grader.grade_output produces per
problem, plus the set row's split tag.
"""

from __future__ import annotations

from typing import Dict, List, Sequence

TIE_COMPLETION_DELTA = 2
REP_FLOOR = 2
REP_SLACK = 1
SPLITS = ("int", "frac", "other")


def _tally(recs: Sequence[dict]) -> Dict[str, object]:
    per_split = {s: 0 for s in SPLITS}
    correct = completed = repetition = 0
    for r in recs:
        if r["correct"]:
            correct += 1
            per_split[r["split"]] += 1
        if r["completed"]:
            completed += 1
        if r["repetition"]:
            repetition += 1
    return {"correct": correct, "completed": completed,
            "repetition": repetition, "per_split": per_split}


def accept_generation(incumbent: Sequence[dict],
                      candidate: Sequence[dict]) -> Dict[str, object]:
    """Return {accept, reasons, incumbent, candidate} for one gate check."""
    if len(incumbent) != len(candidate):
        raise ValueError("gate sets must be the same size")
    inc, cand = _tally(incumbent), _tally(candidate)
    reasons: List[str] = []

    gain = cand["correct"] - inc["correct"]
    comp_gain = cand["completed"] - inc["completed"]
    if gain > 0:
        pass
    elif gain == 0 and comp_gain >= TIE_COMPLETION_DELTA:
        reasons.append("tie on correct, completions +%d (accepted shape)"
                       % comp_gain)
    else:
        reasons.append("no strict gain: correct %+d, completions %+d"
                       % (gain, comp_gain))

    for s in SPLITS:
        drop = inc["per_split"][s] - cand["per_split"][s]
        if drop > 0:
            reasons.append("guard: split %s dropped %d (%d -> %d)"
                           % (s, drop, inc["per_split"][s],
                              cand["per_split"][s]))

    rep_cap = max(REP_FLOOR, inc["repetition"] + REP_SLACK)
    if cand["repetition"] > rep_cap:
        reasons.append("repetition jump: %d > cap %d (incumbent %d)"
                       % (cand["repetition"], rep_cap, inc["repetition"]))

    blocking = [r for r in reasons if not r.endswith("(accepted shape)")]
    return {"accept": not blocking, "reasons": reasons,
            "incumbent": inc, "candidate": cand}


def frontier_groups(group_rewards: Sequence[Sequence[float]]) -> List[int]:
    """Indices of mixed-outcome groups (0 < mean reward < 1).

    All-solved and none-solved groups carry no group-relative signal;
    RSI's loop drops both, and so does this pilot's.
    """
    keep = []
    for i, rewards in enumerate(group_rewards):
        if not rewards:
            continue
        mean = sum(rewards) / len(rewards)
        if 0.0 < mean < 1.0:
            keep.append(i)
    return keep

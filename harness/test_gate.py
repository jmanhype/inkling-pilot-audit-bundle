#!/usr/bin/env python3
"""Unit tests for the Phase 2 acceptance gate. Run: python3 test_gate.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from gate import accept_generation, frontier_groups

passed = failed = 0


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print("PASS", name)
    else:
        failed += 1
        print("FAIL", name, detail)


def recs(n_correct, per_split, completed=None, repetition=0, n=64):
    """Build a synthetic graded gate set with the given tallies."""
    if completed is None:
        completed = 60  # most generations complete; correctness is scarce
    out = []
    reps_left = repetition
    for split in ("int", "frac", "other"):
        c = per_split.get(split, 0)
        total_in_split = {"int": 40, "frac": 15, "other": 9}[split]
        for j in range(total_in_split):
            rep = reps_left > 0 and j == 0
            if rep:
                reps_left -= 1
            out.append({"split": split, "correct": j < c,
                        "completed": True, "repetition": rep})
    # adjust completions: mark the tail incomplete as needed
    done = sum(1 for r in out if r["completed"])
    for r in reversed(out):
        if done <= completed:
            break
        if r["completed"] and not r["correct"]:
            r["completed"] = False
            done -= 1
    assert sum(r["correct"] for r in out) == n_correct, "fixture tally"
    return out


inc = recs(30, {"int": 20, "frac": 6, "other": 4})

v = accept_generation(inc, recs(33, {"int": 22, "frac": 7, "other": 4}))
check("clean gain accepts", v["accept"], str(v["reasons"]))

v = accept_generation(inc, recs(35, {"int": 29, "frac": 6, "other": 0}))
check("masked collapse rejected (other 4->0)", not v["accept"]
      and any("guard" in r for r in v["reasons"]), str(v["reasons"]))

v = accept_generation(inc, recs(30, {"int": 20, "frac": 6, "other": 4},
                                completed=62))
check("tie + completions accepts", v["accept"], str(v["reasons"]))

v = accept_generation(inc, recs(30, {"int": 20, "frac": 6, "other": 4},
                                completed=61))
check("tie + only 1 completion rejects", not v["accept"], str(v["reasons"]))

v = accept_generation(inc, recs(28, {"int": 19, "frac": 5, "other": 4}))
check("aggregate loss rejects", not v["accept"], str(v["reasons"]))

v = accept_generation(inc, recs(33, {"int": 22, "frac": 7, "other": 4},
                                repetition=5))
check("repetition jump rejects", not v["accept"]
      and any("repetition" in r for r in v["reasons"]), str(v["reasons"]))

v = accept_generation(inc, recs(33, {"int": 22, "frac": 7, "other": 4},
                                repetition=2))
check("repetition within cap accepts", v["accept"], str(v["reasons"]))

check("frontier keeps mixed only",
      frontier_groups([[1, 1], [0, 0], [1, 0], []]) == [2])

print("\n%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

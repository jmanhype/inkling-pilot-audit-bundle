#!/usr/bin/env python3
"""Unit tests for the Phase 3 eval runner's verdict + registry logic.

Synthetic records only; no API calls. Run:
    .venv/bin/python harness/test_phase3_eval.py
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phase3_eval as p3  # noqa: E402

SPLITS = [("int", 75), ("frac", 33), ("other", 20)]
BASE_CORRECT = {"int": 31, "frac": 8, "other": 3}  # the locked 42/128


def make_recs(correct_by_split):
    recs = []
    i = 0
    for split, n in SPLITS:
        for j in range(n):
            recs.append({"id": "eval128-%04d" % i, "split": split,
                         "correct": j < correct_by_split[split],
                         "completed": True, "repetition": False,
                         "reward": 1.0 if j < correct_by_split[split]
                         else 0.0})
            i += 1
    return recs


def flip(recs, split, want_correct, count):
    """Flip `count` records in a split toward want_correct."""
    out = []
    left = count
    for r in recs:
        r = dict(r)
        if r["split"] == split and r["correct"] != want_correct \
                and left > 0:
            r["correct"] = want_correct
            r["reward"] = 1.0 if want_correct else 0.0
            left -= 1
        out.append(r)
    assert left == 0
    return out


passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print("PASS %s" % name)
    else:
        failed += 1
        print("FAIL %s" % name)


base = make_recs(BASE_CORRECT)

# 1. clean PASS: one-way gains in every split, margin +21
cand = flip(base, "int", True, 14)
cand = flip(cand, "frac", True, 4)
cand = flip(cand, "other", True, 3)
v = p3.compute_verdict(base, cand)
check("clean gain is PASS", v["verdict"] == "PASS"
      and v["adapter_correct"] == 63 and not v["splits_dropped"])

# 2. guard PARTIAL: total up (+8) but frac drops 8 -> 5
cand = flip(base, "int", True, 11)
cand = flip(cand, "frac", False, 3)
v = p3.compute_verdict(base, cand)
check("split drop is PARTIAL (guard)", v["verdict"] == "PARTIAL"
      and v["splits_dropped"] == ["frac"]
      and v["adapter_correct"] == 50)

# 3. CI PARTIAL: net +2 via 6 gains / 4 losses, guard holds
cand = flip(base, "int", True, 6)
cand = flip(cand, "int", False, 4)
v = p3.compute_verdict(base, cand)
check("weak mixed gain is PARTIAL (CI)", v["verdict"] == "PARTIAL"
      and v["adapter_correct"] == 44
      and v["bootstrap_ci_95"][0] <= 0)

# 4. FAIL: tie and below
v = p3.compute_verdict(base, make_recs(BASE_CORRECT))
check("tie is FAIL", v["verdict"] == "FAIL")
cand = flip(base, "int", False, 2)
v = p3.compute_verdict(base, cand)
check("below base is FAIL", v["verdict"] == "FAIL"
      and v["adapter_correct"] == 40)

# 5. bootstrap determinism
cand = flip(base, "int", True, 10)
ci1 = p3.paired_bootstrap_ci(base, cand)
ci2 = p3.paired_bootstrap_ci(base, cand)
check("bootstrap is deterministic", ci1 == ci2)

# 6. registry: new -> resume -> completed refusal; mismatch refusal
with tempfile.TemporaryDirectory() as td:
    reg = Path(td) / "evaluated.json"
    out = Path(td) / "phase3-g1s1.0"
    check("registry new",
          p3.register_eval("g1s1.0", "tinker://x", out, reg) == "new")
    check("registry resume",
          p3.register_eval("g1s1.0", "tinker://x", out, reg) == "resume")
    try:
        p3.register_eval("g1s1.0", "tinker://OTHER", out, reg)
        check("registry path mismatch refuses", False)
    except SystemExit:
        check("registry path mismatch refuses", True)
    p3.mark_complete("g1s1.0", reg)
    try:
        p3.register_eval("g1s1.0", "tinker://x", out, reg)
        check("registry completed refuses", False)
    except SystemExit:
        check("registry completed refuses", True)
    # orphan summary without registry entry refuses too
    out2 = Path(td) / "phase3-g2s1.0"
    out2.mkdir()
    (out2 / "summary.json").write_text("{}")
    try:
        p3.register_eval("g2s1.0", "tinker://y", out2, reg)
        check("orphan summary refuses", False)
    except SystemExit:
        check("orphan summary refuses", True)
    json.loads(reg.read_text())  # registry stayed valid JSON

print("---\n%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

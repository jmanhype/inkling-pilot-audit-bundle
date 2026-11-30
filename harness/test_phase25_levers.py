#!/usr/bin/env python3
"""Phase 2.5 lever tests: training_reward (L3) + Phase 2 defaults.

Run: .venv/bin/python harness/test_phase25_levers.py
(The env-override path is verified separately in a subprocess with
the lever env vars set, since CONFIG is read at import time.)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train_loop as tl  # noqa: E402

passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print("PASS %s" % name)
    else:
        failed += 1
        print("FAIL %s" % name)


G_CORRECT_REP = {"reward": 1.0, "repetition": True}
G_CORRECT = {"reward": 1.0, "repetition": False}
G_WRONG_REP = {"reward": 0.0, "repetition": True}
G_WRONG = {"reward": 0.0, "repetition": False}

check("penalty: correct+repetitive 1.0 -> 0.5",
      tl.training_reward(G_CORRECT_REP, 0.5) == 0.5)
check("penalty: wrong+repetitive 0.0 -> -0.5",
      tl.training_reward(G_WRONG_REP, 0.5) == -0.5)
check("penalty: clean correct untouched",
      tl.training_reward(G_CORRECT, 0.5) == 1.0)
check("penalty: clean wrong untouched",
      tl.training_reward(G_WRONG, 0.5) == 0.0)
check("penalty 0.0 is the identity (Phase 2 behavior)",
      tl.training_reward(G_CORRECT_REP, 0.0) == 1.0
      and tl.training_reward(G_WRONG_REP, 0.0) == 0.0)
check("defaults are Phase 2 values",
      tl.CONFIG["group_size"] == 6
      and tl.CONFIG["groups_per_batch"] == 32
      and tl.CONFIG["rep_penalty"] == 0.0
      and tl.SEED_PREFIX == "inkling-p2"
      and tl.RUN_DIR.name == "phase2")

print("---\n%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

#!/usr/bin/env python3
"""Unit tests for the Inkling Pilot grader. Run: python3 test_grader.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from grader import (answers_match, detect_repetition, extract_boxed,
                    grade_output, paired_bootstrap_ci)

passed = failed = 0


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print("PASS", name)
    else:
        failed += 1
        print("FAIL", name, detail)


check("boxed simple", extract_boxed(r"the answer is \boxed{42}") == "42")
check("boxed nested", extract_boxed(r"\boxed{\frac{1}{2}}") == r"\frac{1}{2}")
check("boxed last wins",
      extract_boxed(r"\boxed{1} then \boxed{2}") == "2")
check("boxed unbalanced", extract_boxed(r"\boxed{1") is None)
check("match int", answers_match("42", "42"))
check("match frac latex vs plain", answers_match(r"\frac{1}{2}", "1/2"))
check("match frac vs decimal", answers_match(r"\dfrac{2}{3}", "0.6666667"))
check("match negative frac", answers_match(r"-\frac{2}{3}", "-2/3"))
check("no match", not answers_match("41", "42"))
check("no match empty pred", not answers_match(None, "42"))
check("repetition flagged",
      detect_repetition(" ".join(["a b c d e f g h"] * 6)))
check("repetition clean",
      not detect_repetition("one two three four five six seven eight nine"))

g = grade_output(r"work... final \boxed{7}", "7")
check("grade correct boxed", g["correct"] and g["reward"] == 1.0
      and g["extraction"] == "boxed", str(g))
g = grade_output("the result is 9", "9")
check("grade fallback number", g["correct"] and g["extraction"] == "fallback",
      str(g))
g = grade_output("no answer here", "9")
check("grade incomplete", not g["completed"] and g["reward"] == 0.0, str(g))
g = grade_output(" ".join([r"\boxed{5}"] * 1) + " " +
                 " ".join(["x y z w v u t s"] * 6), "5")
check("grade repetition voids reward", g["repetition"] and g["reward"] == 0.0,
      str(g))

ci = paired_bootstrap_ci([0, 1, 0, 1], [1, 1, 1, 1])
check("bootstrap positive diff", ci["mean_diff"] == 0.5 and ci["ci_lo"] >= 0.0,
      str(ci))
ci = paired_bootstrap_ci([1, 1, 1, 1], [1, 1, 1, 1])
check("bootstrap zero diff", ci["mean_diff"] == 0.0, str(ci))

print("\n%d passed, %d failed" % (passed, failed))
sys.exit(1 if failed else 0)

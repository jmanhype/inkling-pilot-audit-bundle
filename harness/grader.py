#!/usr/bin/env python3
"""Inkling Pilot grader — deterministic math-answer grading + paired stats.

Stdlib only, so the frozen artifact runs anywhere. Grading pattern:
extract the last \\boxed{...} from the raw generation (fallback: the last
number in the text), normalize, and compare against the gold answer with
exact match plus fraction/float equivalence. A repetition detector flags
degenerate loops. A generation earns reward 1.0 only when it is correct,
completed (an answer was extracted), and non-repeating.

This file is hash-locked by the Phase 0 manifest; any change to it after
the freeze invalidates the pilot's measurements until re-frozen.
"""

from __future__ import annotations

import math
import random
import re
from typing import Dict, List, Optional, Sequence


def extract_boxed(text: str) -> Optional[str]:
    """Extract the last balanced \\boxed{...} expression from text."""
    idx = text.rfind("\\boxed{")
    if idx == -1:
        return None
    i = idx + len("\\boxed{")
    depth = 1
    out = []
    while i < len(text) and depth > 0:
        ch = text[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                break
        out.append(ch)
        i += 1
    return "".join(out).strip() if depth == 0 else None


def normalize_math_answer(ans: Optional[str]) -> str:
    """Canonicalize LaTeX/numeric strings for deterministic comparison."""
    if ans is None:
        return ""
    s = str(ans).strip()
    s = s.replace("$", "").replace("\\(", "").replace("\\)", "")
    s = s.replace("\\[", "").replace("\\]", "")
    s = s.replace("\\left", "").replace("\\right", "")
    s = s.replace("\\!", "").replace("\\,", "")
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    s = s.replace(" ", "")
    s = s.rstrip(".")
    return s


def _to_float(x: str) -> Optional[float]:
    sign = 1.0
    if x.startswith("-"):
        sign, x = -1.0, x[1:]
    elif x.startswith("+"):
        x = x[1:]
    m = re.fullmatch(r"\\frac\{(-?\d+(?:\.\d+)?)\}\{(-?\d+(?:\.\d+)?)\}", x)
    if m:
        den = float(m.group(2))
        return sign * float(m.group(1)) / den if abs(den) > 1e-12 else None
    if re.fullmatch(r"\d+/\d+", x):
        num, den = x.split("/")
        return sign * float(num) / float(den) if float(den) != 0 else None
    try:
        return sign * float(x)
    except ValueError:
        return None


def answers_match(pred: Optional[str], gold: str) -> bool:
    """Exact string + numeric equivalence between prediction and gold."""
    p = normalize_math_answer(pred)
    g = normalize_math_answer(gold)
    if not p or not g:
        return False
    if p == g:
        return True
    pf, gf = _to_float(p), _to_float(g)
    if pf is not None and gf is not None:
        return math.isclose(pf, gf, rel_tol=1e-6, abs_tol=1e-6)
    return False


def detect_repetition(text: str, ngram: int = 8, min_repeats: int = 5) -> bool:
    """True when any word-level 8-gram repeats >= min_repeats times."""
    toks = text.split()
    if len(toks) < ngram * min_repeats:
        return False
    counts: Dict[tuple, int] = {}
    for i in range(len(toks) - ngram + 1):
        g = tuple(toks[i:i + ngram])
        counts[g] = counts.get(g, 0) + 1
        if counts[g] >= min_repeats:
            return True
    return False


def grade_output(raw_text: str, gold_answer: str) -> Dict[str, object]:
    """Grade one raw generation deterministically."""
    pred = extract_boxed(raw_text)
    extraction = "boxed" if pred is not None else "none"
    if pred is None:
        nums = re.findall(r"-?\d+(?:/\d+|\.\d+)?", raw_text)
        if nums:
            pred = nums[-1]
            extraction = "fallback"
    correct = answers_match(pred, gold_answer)
    rep = detect_repetition(raw_text)
    completed = extraction != "none"
    return {
        "completed": bool(completed),
        "correct": bool(correct),
        "pred": pred,
        "extraction": extraction,
        "repetition": bool(rep),
        "reward": 1.0 if (correct and completed and not rep) else 0.0,
    }


def paired_bootstrap_ci(a: Sequence[float], b: Sequence[float],
                        n_boot: int = 10000, seed: int = 42) -> Dict[str, float]:
    """Paired bootstrap 95% CI for mean(b - a), stdlib implementation."""
    if len(a) != len(b) or not a:
        raise ValueError("paired arrays must be non-empty and equal length")
    diffs = [float(y) - float(x) for x, y in zip(a, b)]
    n = len(diffs)
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        means.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    lo = means[int(0.025 * n_boot)]
    hi = means[min(n_boot - 1, int(0.975 * n_boot))]
    return {"mean_diff": sum(diffs) / n, "ci_lo": lo, "ci_hi": hi}

#!/usr/bin/env python3
"""Freeze the Inkling Pilot sets from DeepScaleR-Preview (train split).

Deterministic, seeded, and disjoint by construction:
  1. shuffle all 40,315 rows with the recorded seed;
  2. carve eval128 (first 128) and gate64 (next 64) OUT of the pool;
  3. the train pool is the remainder — eval/gate problems can never be
     trained on, and the manifest check in verify_freeze.py proves the
     intersection is empty.
Each row keeps problem + gold answer and gains a deterministic split tag
from the gold answer's form (int / frac / other) — the dataset carries
no category field, and answer form is the guard split the pilot uses.
Outputs: sets/{eval128,gate64,train_pool}.jsonl + sets/MANIFEST.json.
"""

import hashlib
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEED = "inkling-pilot-freeze-2026-11-28"
EVAL_N, GATE_N = 128, 64


def split_tag(answer: str) -> str:
    a = answer.strip()
    if re.fullmatch(r"-?\d+", a):
        return "int"
    if "\\frac" in a or re.fullmatch(r"-?\d+/\d+", a):
        return "frac"
    return "other"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    import pyarrow.parquet as pq
    src = ROOT / "data" / "deepscaler_train.parquet"
    raw = pq.read_table(src).to_pylist()
    # The source contains duplicate problem texts (40,315 rows, 39,387
    # unique). Dedupe BEFORE the carve, or a duplicate of an eval problem
    # would sit in the train pool and void the freeze. Problems whose
    # duplicates disagree on the gold answer are dropped entirely.
    answers_by_problem = {}
    for r in raw:
        answers_by_problem.setdefault(r["problem"], set()).add(r["answer"])
    conflicted = {p for p, a in answers_by_problem.items() if len(a) > 1}
    seen, rows = set(), []
    for r in raw:
        if r["problem"] in conflicted or r["problem"] in seen:
            continue
        seen.add(r["problem"])
        rows.append(r)
    rng = random.Random(SEED)
    order = list(range(len(rows)))
    rng.shuffle(order)

    def emit(idxs, name):
        out = ROOT / "sets" / name
        counts = {}
        with out.open("w") as f:
            for j, i in enumerate(idxs):
                tag = split_tag(rows[i]["answer"])
                counts[tag] = counts.get(tag, 0) + 1
                f.write(json.dumps({
                    "id": "%s-%04d" % (name.replace(".jsonl", ""), j),
                    "problem": rows[i]["problem"],
                    "answer": rows[i]["answer"],
                    "split": tag,
                }) + "\n")
        return {"file": name, "n": len(idxs), "splits": counts,
                "sha256": sha256_file(out)}

    eval_idx = order[:EVAL_N]
    gate_idx = order[EVAL_N:EVAL_N + GATE_N]
    pool_idx = order[EVAL_N + GATE_N:]
    manifest = {
        "seed": SEED,
        "source_dataset": "agentica-org/DeepScaleR-Preview-Dataset (train)",
        "source_parquet_sha256": sha256_file(src),
        "source_rows": len(raw),
        "unique_problems_after_dedupe": len(rows),
        "conflicted_gold_problems_dropped": len(conflicted),
        "split_rule": "answer form: int | frac | other (dataset has no "
                      "category field; deterministic from the gold answer)",
        "sets": {
            "eval": emit(eval_idx, "eval128.jsonl"),
            "gate": emit(gate_idx, "gate64.jsonl"),
            "train_pool": emit(pool_idx, "train_pool.jsonl"),
        },
        "grader_sha256": sha256_file(ROOT / "harness" / "grader.py"),
    }
    (ROOT / "sets" / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=1) + "\n")
    print(json.dumps(manifest["sets"], indent=1))


if __name__ == "__main__":
    main()

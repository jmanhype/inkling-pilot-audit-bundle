#!/usr/bin/env python3
"""Inkling Pilot — Phase 1 baseline runner (also reused for Phase 3 eval).

Greedy-samples the BASE Inkling 2 Mini on a frozen set via Tinker's
sampling API, grades every generation with the frozen grader, and writes
an incremental, resumable record. Pre-flight verifies the set file and
the grader against sets/MANIFEST.json and aborts on any mismatch
(fail-closed: a drifted instrument voids the measurement).

Conditions locked by the proposal: zero-shot, single user message =
problem + the cookbook MathEnv boxed suffix, temperature 0.0,
num_samples 1, max_tokens 4096. Prompts are built by the cookbook's
official Inkling renderer ("tml_v0" via tinker_cookbook.tokenizer_utils
.get_tokenizer — the HF tokenizer ships no chat template, and the TML
renderer requires the TML tokenizer adapter). The renderer's default
system message sets thinking effort 0.9; that default is part of the
recorded baseline conditions. Phase 1 procedure: --limit 3 smoke
first (eyeball raw output + format), then the full run.

The API key is read from $TINKER_API_KEY or ~/.tinker_api_key (0600).
It is never printed. This script was written and dry-validated in
Phase 1 staging; it makes no API call in --dry-run mode.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# VM egress quirk (documented in the workspace AGENTS.md): the stock
# no_proxy list carries bracketed IPv6 entries that crash httpx's proxy
# parsing ("Invalid port: ':1]'") at client construction. Sanitize it
# in-process; the proxy itself stays in place.
for _v in ("no_proxy", "NO_PROXY"):
    if "[" in os.environ.get(_v, ""):
        os.environ[_v] = "127.0.0.1,localhost"

sys.path.insert(0, str(ROOT / "harness"))
from grader import grade_output  # noqa: E402

MODEL = "thinkingmachines/Inkling-2-Mini:peft:65536:free"
RENDERER = "tml_v0"
SUFFIX = " Write your answer in \\boxed{} format."
MAX_TOKENS = 4096
SAMPLE_TIMEOUT_S = 900  # a sample future that never returns must not
# stall the run (observed 2026-11-28: ~51 min of silence on problem 10)


def result_with_timeout(fut, timeout_s):
    """fut.result() with a local bound, via a daemon worker thread."""
    box = {}

    def _call():
        try:
            box["value"] = fut.result()
        except Exception as e:  # surfaced to the caller's retry logic
            box["error"] = e

    t = threading.Thread(target=_call, daemon=True)
    t.start()
    t.join(timeout_s)
    if t.is_alive():
        raise TimeoutError("sample future exceeded %ds" % timeout_s)
    if "error" in box:
        raise box["error"]
    return box["value"]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def preflight(set_name: str) -> dict:
    manifest = json.loads((ROOT / "sets" / "MANIFEST.json").read_text())
    key = {"eval128.jsonl": "eval", "gate64.jsonl": "gate",
           "train_pool.jsonl": "train_pool"}[set_name]
    want = manifest["sets"][key]["sha256"]
    got = sha256_file(ROOT / "sets" / set_name)
    if got != want:
        raise SystemExit("ABORT: set file hash mismatch vs MANIFEST")
    if sha256_file(ROOT / "harness" / "grader.py") != manifest["grader_sha256"]:
        raise SystemExit("ABORT: grader hash mismatch vs MANIFEST")
    return manifest


def load_renderer():
    from tinker_cookbook import renderers
    from tinker_cookbook.tokenizer_utils import get_tokenizer
    tok = get_tokenizer(MODEL)
    return renderers.get_renderer(RENDERER, tok), tok


def build_prompt(renderer, problem: str):
    msgs = [{"role": "user", "content": problem + SUFFIX}]
    return renderer.build_generation_prompt(msgs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="eval128.jsonl")
    ap.add_argument("--out", default=str(ROOT / "runs" / "phase1-baseline"))
    ap.add_argument("--limit", type=int, default=0, help="0 = full set")
    ap.add_argument("--dry-run", action="store_true",
                    help="validate hashes + render prompts, no API call")
    args = ap.parse_args()

    manifest = preflight(args.set)
    rows = [json.loads(l) for l in (ROOT / "sets" / args.set).open()]
    if args.limit:
        rows = rows[:args.limit]
    renderer, tok = load_renderer()
    print("preflight OK: %d problems, model %s" % (len(rows), MODEL))
    if args.dry_run:
        prompt = build_prompt(renderer, rows[0]["problem"])
        ints = prompt.to_ints()
        print("dry-run prompt[0]: %d tokens" % len(ints))
        print(tok.decode(ints)[:400])
        return

    key = os.environ.get("TINKER_API_KEY", "").strip()
    if not key and Path("~/.tinker_api_key").expanduser().exists():
        key = Path("~/.tinker_api_key").expanduser().read_text().strip()
    if not key:
        raise SystemExit("ABORT: no Tinker API key (env or ~/.tinker_api_key)")

    import tinker
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.jsonl"
    done = set()
    if results_path.exists():
        for line in results_path.open():
            done.add(json.loads(line)["id"])
    service = tinker.ServiceClient(api_key=key)
    sampler = service.create_sampling_client(base_model=MODEL)
    params = tinker.types.SamplingParams(
        temperature=0.0, max_tokens=MAX_TOKENS,
        stop=renderer.get_stop_sequences())
    t0 = time.time()
    n_new = 0
    with results_path.open("a") as rf:
        for row in rows:
            if row["id"] in done:
                continue
            prompt = build_prompt(renderer, row["problem"])
            rec = {"id": row["id"], "split": row["split"]}
            for attempt in range(5):
                try:
                    fut = sampler.sample(
                        prompt=prompt,
                        num_samples=1, sampling_params=params)
                    resp = result_with_timeout(fut, SAMPLE_TIMEOUT_S)
                    seq = resp.sequences[0]
                    text = tok.decode(list(seq.tokens_np))
                    text = text.split("<|end_message|>")[0]
                    g = grade_output(text, row["answer"])
                    rec.update({"raw": text, "stop_reason": str(seq.stop_reason),
                                "latency_s": None, **g})
                    break
                except Exception as e:  # rate limit / transient: back off
                    rec["error"] = "%s: %s" % (type(e).__name__, str(e)[:200])
                    if type(e).__name__ in ("BillingError",
                                             "AuthenticationError") \
                            or "402" in str(e) or "401" in str(e):
                        raise SystemExit(
                            "ABORT: non-transient account error — %s"
                            % rec["error"])
                    time.sleep(min(60, 5 * 2 ** attempt))
            rf.write(json.dumps(rec) + "\n")
            rf.flush()
            n_new += 1
            print("done %s (%s) new=%d" % (row["id"], rec.get("extraction"),
                                           n_new), flush=True)
    wall = time.time() - t0
    recs = [json.loads(l) for l in results_path.open()]
    ok = [r for r in recs if "error" not in r or r.get("correct") is not None]
    graded = [r for r in recs if "reward" in r]
    summary = {
        "model": MODEL, "renderer": RENDERER, "set": args.set,
        "temperature": 0.0,
        "max_tokens": MAX_TOKENS, "zero_shot": True,
        "n_results": len(recs), "n_graded": len(graded),
        "n_errors": len(recs) - len(graded),
        "accuracy": (sum(r["reward"] for r in graded) / len(graded)
                     if graded else None),
        "per_split": {},
        "completion_rate": (sum(1 for r in graded if r["completed"])
                            / len(graded) if graded else None),
        "repetition_rate": (sum(1 for r in graded if r["repetition"])
                            / len(graded) if graded else None),
        "wall_s_this_run": wall, "new_this_run": n_new,
        "manifest_grader_sha256": manifest["grader_sha256"],
    }
    for split in ("int", "frac", "other"):
        sub = [r for r in graded if r["split"] == split]
        if sub:
            summary["per_split"][split] = {
                "n": len(sub),
                "accuracy": sum(r["reward"] for r in sub) / len(sub)}
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

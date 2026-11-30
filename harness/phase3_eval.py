#!/usr/bin/env python3
"""Inkling Pilot — Phase 3 final-evaluation runner (pre-built).

Evaluates ONE trained adapter on the frozen eval128, exactly once,
under the pilot's pre-registered rules, under conditions identical
to the Phase 1 baseline (greedy, zero-shot, tml_v0 renderer, same
prompt builder, max_tokens 4096, frozen grader, hash pre-flight).

Discipline enforced in code:
- Live runs require env INKLING_PHASE3_TAP (non-empty). --dry-run
  validates hashes, registry state, and prompt rendering only.
- One eval per adapter EVER: a registry (runs/phase3/evaluated.json)
  records the tag + sampler path BEFORE sampling starts. A tag with
  a completed summary is refused. A tag registered but unfinished
  may RESUME into its original out dir (greedy sampling is
  deterministic; resuming completes the same single measurement,
  it does not create a second one). A sampler-path mismatch against
  the registry aborts.
- The adapter is resolved from a states file (default Phase 2's
  runs/phase2/states.json; --states points at a later phase's).
  "base" is refused — Phase 3 evaluates trained adapters only.

Verdict (pre-registered in the pilot proposal):
- FAIL: adapter total correct <= base total (42/128).
- PARTIAL: total above base but the per-split guard tripped (any
  answer-form split below its base count), OR the paired bootstrap
  95% CI of the per-problem difference includes zero.
- PASS: total strictly above base, guard holds, CI excludes zero.

The API key is read from $TINKER_API_KEY or ~/.tinker_api_key (0600)
and never printed. Written 2026-11-28 as a pre-build: no live run
has been made with this file.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))

import baseline_eval as be  # noqa: E402  (preflight, renderer, prompt)
from grader import grade_output  # noqa: E402

REGISTRY = ROOT / "runs" / "phase3" / "evaluated.json"
BASE_RESULTS = ROOT / "runs" / "phase1-baseline" / "results.jsonl"
BOOTSTRAP_N = 10000
BOOTSTRAP_SEED = "inkling-p3-bootstrap-2026-11-28"


# ---------- one-eval registry ----------

def load_registry(path=REGISTRY) -> dict:
    if Path(path).exists():
        return json.loads(Path(path).read_text())
    return {}


def register_eval(tag: str, sampler_path: str, out_dir: Path,
                  path=REGISTRY) -> str:
    """Returns 'new' or 'resume'; raises SystemExit on any refusal."""
    reg = load_registry(path)
    if tag in reg:
        entry = reg[tag]
        if entry["sampler_path"] != sampler_path:
            raise SystemExit(
                "ABORT: registry sampler path mismatch for %s" % tag)
        if entry.get("completed"):
            raise SystemExit(
                "ABORT: %s already evaluated (one eval per adapter ever)"
                % tag)
        if Path(entry["out_dir"]) != Path(out_dir):
            raise SystemExit(
                "ABORT: %s must resume into its original out dir %s"
                % (tag, entry["out_dir"]))
        return "resume"
    if (Path(out_dir) / "summary.json").exists():
        raise SystemExit(
            "ABORT: %s has a completed summary but no registry entry"
            % tag)
    reg[tag] = {"sampler_path": sampler_path,
                "out_dir": str(out_dir), "completed": False}
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(reg, indent=1) + "\n")
    return "new"


def mark_complete(tag: str, path=REGISTRY) -> None:
    reg = load_registry(path)
    reg[tag]["completed"] = True
    Path(path).write_text(json.dumps(reg, indent=1) + "\n")


# ---------- verdict ----------

def _tally(recs):
    per = {}
    total = 0
    for r in recs:
        c = 1 if r["correct"] else 0
        total += c
        per[r["split"]] = per.get(r["split"], 0) + c
    return total, per


def paired_bootstrap_ci(base_recs, cand_recs, n=BOOTSTRAP_N,
                        seed=BOOTSTRAP_SEED):
    """95% percentile CI of the summed per-problem reward difference."""
    base = {r["id"]: (1 if r["correct"] else 0) for r in base_recs}
    diffs = [(1 if r["correct"] else 0) - base[r["id"]]
             for r in cand_recs]
    rng = random.Random(seed)
    m = len(diffs)
    sums = []
    for _ in range(n):
        sums.append(sum(diffs[rng.randrange(m)] for _ in range(m)))
    sums.sort()
    return sums[int(0.025 * n)], sums[int(0.975 * n)]


def compute_verdict(base_recs, cand_recs) -> dict:
    b_total, b_per = _tally(base_recs)
    c_total, c_per = _tally(cand_recs)
    dropped = [s for s in b_per if c_per.get(s, 0) < b_per[s]]
    lo, hi = paired_bootstrap_ci(base_recs, cand_recs)
    out = {"base_correct": b_total, "adapter_correct": c_total,
           "base_per_split": b_per, "adapter_per_split": c_per,
           "splits_dropped": dropped,
           "bootstrap_ci_95": [lo, hi]}
    if c_total <= b_total:
        out["verdict"] = "FAIL"
        out["reason"] = "adapter at or below base (%d <= %d)" \
            % (c_total, b_total)
    elif dropped:
        out["verdict"] = "PARTIAL"
        out["reason"] = "aggregate gain but guard tripped: splits " \
            "dropped %s" % ", ".join(sorted(dropped))
    elif lo <= 0:
        out["verdict"] = "PARTIAL"
        out["reason"] = "aggregate gain and guard holds, but paired " \
            "bootstrap CI includes zero [%d, %d]" % (lo, hi)
    else:
        out["verdict"] = "PASS"
        out["reason"] = "strictly above base, guard holds, CI " \
            "excludes zero [%d, %d]" % (lo, hi)
    return out


# ---------- live run ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True,
                    help="adapter tag from the states file (not 'base')")
    ap.add_argument("--states", default=str(ROOT / "runs" / "phase2"
                                            / "states.json"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.tag == "base":
        raise SystemExit("ABORT: Phase 3 evaluates trained adapters, "
                         "not the base model")
    manifest = be.preflight("eval128.jsonl")
    states = json.loads(Path(args.states).read_text())
    if args.tag not in states:
        raise SystemExit("ABORT: tag %s not in %s"
                         % (args.tag, args.states))
    sampler_path = states[args.tag]["sampler_path"]
    out_dir = ROOT / "runs" / ("phase3-%s" % args.tag)
    reg = load_registry()
    reg_state = ("completed" if reg.get(args.tag, {}).get("completed")
                 else "registered" if args.tag in reg else "new")
    print("preflight OK: tag %s, sampler %s, registry: %s"
          % (args.tag, sampler_path, reg_state))

    renderer, tok = be.load_renderer()
    rows = [json.loads(l) for l in (ROOT / "sets" / "eval128.jsonl").open()]
    if args.dry_run:
        prompt = be.build_prompt(renderer, rows[0]["problem"])
        print("dry-run prompt[0]: %d tokens" % len(prompt.to_ints()))
        return
    if not os.environ.get("INKLING_PHASE3_TAP"):
        raise SystemExit("ABORT: live Phase 3 run requires "
                         "INKLING_PHASE3_TAP (Jay's tap)")

    mode = register_eval(args.tag, sampler_path, out_dir)
    print("registry: %s" % mode)

    key = os.environ.get("TINKER_API_KEY", "").strip()
    if not key and Path("~/.tinker_api_key").expanduser().exists():
        key = Path("~/.tinker_api_key").expanduser().read_text().strip()
    if not key:
        raise SystemExit("ABORT: no Tinker API key (env or "
                         "~/.tinker_api_key)")

    import tinker
    out_dir.mkdir(parents=True, exist_ok=True)
    results_path = out_dir / "results.jsonl"
    done = set()
    if results_path.exists():
        for line in results_path.open():
            done.add(json.loads(line)["id"])
    service = tinker.ServiceClient(api_key=key)
    sampler = service.create_sampling_client(model_path=sampler_path)
    params = tinker.types.SamplingParams(
        temperature=0.0, max_tokens=be.MAX_TOKENS,
        stop=renderer.get_stop_sequences())
    t0 = time.time()
    with results_path.open("a") as rf:
        for row in rows:
            if row["id"] in done:
                continue
            prompt = be.build_prompt(renderer, row["problem"])
            rec = {"id": row["id"], "split": row["split"]}
            for attempt in range(5):
                try:
                    fut = sampler.sample(
                        prompt=prompt, num_samples=1,
                        sampling_params=params)
                    resp = be.result_with_timeout(fut, be.SAMPLE_TIMEOUT_S)
                    seq = resp.sequences[0]
                    text = tok.decode(list(seq.tokens_np))
                    text = text.split("<|end_message|>")[0]
                    g = grade_output(text, row["answer"])
                    rec.update({"raw": text,
                                "stop_reason": str(seq.stop_reason), **g})
                    break
                except Exception as e:
                    rec["error"] = "%s: %s" % (type(e).__name__,
                                               str(e)[:200])
                    if type(e).__name__ in ("BillingError",
                                            "AuthenticationError") \
                            or "402" in str(e) or "401" in str(e):
                        raise SystemExit(
                            "ABORT: non-transient account error — %s"
                            % rec["error"])
                    time.sleep(min(60, 5 * 2 ** attempt))
            rf.write(json.dumps(rec) + "\n")
            rf.flush()
            print("done %s" % row["id"], flush=True)
    recs = [json.loads(l) for l in results_path.open()]
    graded = [r for r in recs if "reward" in r]
    if len(graded) != 128:
        raise SystemExit("ABORT: eval incomplete (%d/128 graded); "
                         "registry left uncompleted for resume"
                         % len(graded))
    base_recs = [json.loads(l) for l in BASE_RESULTS.open()]
    verdict = compute_verdict(base_recs, graded)
    summary = {
        "phase": 3, "tag": args.tag, "sampler_path": sampler_path,
        "model": be.MODEL, "renderer": be.RENDERER,
        "set": "eval128.jsonl", "temperature": 0.0,
        "max_tokens": be.MAX_TOKENS, "zero_shot": True,
        "n_graded": len(graded),
        "accuracy": sum(r["reward"] for r in graded) / len(graded),
        "completion_rate": sum(1 for r in graded if r["completed"])
        / len(graded),
        "repetition_rate": sum(1 for r in graded if r["repetition"])
        / len(graded),
        "wall_s_this_run": time.time() - t0,
        "manifest_grader_sha256": manifest["grader_sha256"],
        "eval_set_sha256": manifest["sets"]["eval"]["sha256"],
        **verdict,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, indent=1) + "\n")
    mark_complete(args.tag)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()

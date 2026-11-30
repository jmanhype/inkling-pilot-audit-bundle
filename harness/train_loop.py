#!/usr/bin/env python3
"""Inkling Pilot — Phase 2 training loop (finalized 2026-11-28).

Per-generation RLVR on Tinker's free tier under the proposal's gates:
sample groups from the incumbent, grade with the frozen grader, keep
only frontier groups (mixed rewards), train two LoRA candidates at LR
scales [1.0, 0.6] on the SAME sampled batch, gate each candidate on the
frozen gate64 (strict gain, zero-drop per answer-form split, repetition
may not jump), best accepted candidate becomes the incumbent. Two
consecutive all-rejected generations stop the run (patience).

Datum assembly mirrors the cookbook's rl/data_processing.py exactly:
advantages are group-centered rewards (reward - group mean); each
datum is prompt+completion right-shifted, with target_tokens, sampled
logprobs, per-token advantages in loss_fn_inputs; the loss is
"importance_sampling" (the cookbook sync path's loss; the recipe's
stable_reinforce variant additionally demands provenance spans, which
single-turn sampling here does not carry).

Live path guards (unchanged from the skeleton):
  * refuses to run unless env INKLING_PHASE2_TAP is set (Jay's tap);
  * requires the LOCKED Phase 1 baseline (128 graded, 0 errors).

State is persisted under runs/phase2/ at sub-generation granularity
(hardened 2026-11-28 after three silent process kills in one day):
the sampled batch per generation (batch_gen<N>.json, keyed to the
incumbent it was sampled from), each candidate's trained state the
moment it saves (states.json — train() skips tags already present),
each gate result per tag, and progress per completed generation. A
dead process resumes mid-generation: same batch, finished candidates
skipped, only the interrupted step redone.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from pathlib import Path

# Same httpx no_proxy fix as the baseline runner (bracketed IPv6
# entries in the stock no_proxy crash httpx's proxy-mount parser).
for _v in ("no_proxy", "NO_PROXY"):
    os.environ[_v] = "127.0.0.1,localhost"

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))
from gate import accept_generation  # noqa: E402
import grader as grader_mod  # noqa: E402

MODEL = "thinkingmachines/Inkling-2-Mini:peft:65536:free"
CONFIG = {
    "lora_rank": 32,
    "base_lr": 4e-5,
    "candidate_scales": [1.0, 0.6],
    "group_size": 6,
    "groups_per_batch": 32,
    "max_steps_per_generation": 20,
    "minibatch_datums": 16,
    "max_generations": 4,
    "patience": 2,
    "max_tokens": 4096,
    "train_temperature": 1.0,
    "gate_temperature": 0.0,
    "rep_penalty": 0.0,
}
# Phase 2.5 (pre-registered 2026-11-28, PHASE-2.5-PREREGISTRATION.md)
# runs this same code with lever overrides from the environment;
# unset, every value is exactly Phase 2's. L1 groups_per_batch 64,
# L2 group_size 8, L3 rep_penalty 0.5 (training reward only).
for _k, _env, _cast in (("group_size", "INKLING_GROUP_SIZE", int),
                        ("groups_per_batch", "INKLING_GROUPS_PER_BATCH",
                         int),
                        ("rep_penalty", "INKLING_REP_PENALTY", float)):
    if os.environ.get(_env):
        CONFIG[_k] = _cast(os.environ[_env])
SEED_PREFIX = os.environ.get("INKLING_SEED_PREFIX", "inkling-p2")
RUN_DIR = Path(os.environ.get("INKLING_RUN_DIR",
                              str(ROOT / "runs" / "phase2")))


def require_locked_baseline() -> dict:
    p = ROOT / "runs" / "phase1-baseline" / "summary.json"
    if not p.exists():
        raise SystemExit("ABORT: no Phase 1 baseline summary — "
                         "the baseline must be measured and locked first")
    s = json.loads(p.read_text())
    if s.get("n_errors") != 0 or s.get("n_graded") != 128:
        raise SystemExit("ABORT: baseline is partial (errors or missing "
                         "problems) — it does not lock, so Phase 2 cannot "
                         "start")
    return s


def load_jsonl(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines()
            if l.strip()]


# ---- datum assembly (cookbook rl/data_processing.py pattern) ----

def build_datums(sampled_groups):
    """Assemble importance-sampling Datums from graded sampled groups.

    sampled_groups: list of groups; each group is a list of samples
    sharing one prompt:
      {"prompt_tokens": [int, ...],
       "samples": [{"tokens": [...], "logprobs": [...],
                    "reward": float}, ...]}
    Groups whose rewards are all equal are frontier-filtered out
    (zero advantage everywhere = no signal). Returns (datums, stats).
    """
    import tinker
    import torch
    from tinker import TensorData

    datums = []
    stats = {"groups_in": len(sampled_groups), "groups_frontier": 0,
             "samples_in": 0, "samples_used": 0, "skipped_bad": 0}
    for group in sampled_groups:
        samples = group["samples"]
        stats["samples_in"] += len(samples)
        rewards = [s["reward"] for s in samples]
        if len(set(rewards)) <= 1:
            continue  # frontier filter: constant-reward group
        stats["groups_frontier"] += 1
        mean_r = sum(rewards) / len(rewards)
        prompt = group["prompt_tokens"]
        for s in samples:
            toks, lps = s["tokens"], s["logprobs"]
            if not toks or len(lps) != len(toks):
                stats["skipped_bad"] += 1
                continue
            adv = s["reward"] - mean_r
            full = prompt + toks
            lp_full = [0.0] * len(prompt) + [float(x) for x in lps]
            adv_full = [0.0] * len(prompt) + [adv] * len(toks)
            # Server contract (verified live 2026-11-28): the
            # importance_sampling loss takes EXACTLY {advantages,
            # logprobs, target_tokens} — a 'mask' key is rejected.
            # Prompt positions carry advantage 0.0, so no mask is needed.
            datums.append(tinker.Datum(
                model_input=tinker.ModelInput(chunks=[
                    tinker.EncodedTextChunk(tokens=full[:-1])]),
                loss_fn_inputs={
                    "target_tokens": TensorData.from_torch(
                        torch.tensor(full[1:])),
                    "logprobs": TensorData.from_torch(
                        torch.tensor(lp_full[1:], dtype=torch.float32)),
                    "advantages": TensorData.from_torch(
                        torch.tensor(adv_full[1:], dtype=torch.float32)),
                }))
            stats["samples_used"] += 1
    return datums, stats


# ---- batch persistence (hardened 2026-11-28, Jay's ruling) ----

def datums_from_groups(groups, gen):
    """Deterministic datum build: build_datums + the step cap. The
    cap shuffle uses its own gen-seeded RNG (not the sampling RNG),
    so rebuilding from persisted groups reproduces the identical
    datum list in any process."""
    datums, stats = build_datums(groups)
    cap = (CONFIG["max_steps_per_generation"]
           * CONFIG["minibatch_datums"])
    if len(datums) > cap:
        random.Random("%s-gen%d-cap" % (SEED_PREFIX, gen)).shuffle(datums)
        datums = datums[:cap]
        stats["datums_capped_to"] = cap
    stats["datums"] = len(datums)
    return datums, stats


def save_batch(path, incumbent_tag, groups, stats):
    Path(path).write_text(json.dumps({
        "incumbent_tag": incumbent_tag, "groups": groups,
        "stats": stats}))


def load_batch(path, incumbent_tag):
    """Returns (groups, stats), or None when no batch is persisted or
    the persisted batch was sampled from a different incumbent (stale
    batches are never reused: both candidate scales must train on the
    batch drawn from the CURRENT incumbent)."""
    if not Path(path).exists():
        return None
    data = json.loads(Path(path).read_text())
    if data.get("incumbent_tag") != incumbent_tag:
        return None
    return data["groups"], data["stats"]


def training_reward(grade, rep_penalty):
    """Phase 2.5 lever L3: the TRAINING reward subtracts rep_penalty
    when the grader's repetition detector fires, for every sample
    (correct or not). Gate and evaluation grading never pass through
    here — they use the frozen binary grader directly."""
    r = grade["reward"]
    if rep_penalty and grade["repetition"]:
        r -= rep_penalty
    return r


# ---- generation bookkeeping (exercised by --dry-run) ----

def run_generations(gate_eval_fn, train_fn, log, start=None,
                    on_entry=None) -> dict:
    """gate_eval_fn(tag) -> graded gate64 records for the named weights.
    train_fn(gen, scale) -> tag of the candidate trained at that scale.
    start: optional resume state {"gen": int, "incumbent_tag": str,
    "rejections": int}. on_entry(entry) fires after each log append.
    Returns the run outcome."""
    def emit(entry):
        log.append(entry)
        if on_entry:
            on_entry(entry)

    if start:
        incumbent_tag = start["incumbent_tag"]
        first_gen = start["gen"] + 1
        rejections = start["rejections"]
    else:
        incumbent_tag = "base"
        first_gen = 1
        rejections = 0
    incumbent = gate_eval_fn(incumbent_tag)
    for gen in range(first_gen, CONFIG["max_generations"] + 1):
        verdicts = []
        for scale in CONFIG["candidate_scales"]:
            tag = train_fn(gen, scale)
            cand = gate_eval_fn(tag)
            v = accept_generation(incumbent, cand)
            v["scale"] = scale
            v["tag"] = tag
            verdicts.append(v)
            emit({"generation": gen, **v})
        accepted = [v for v in verdicts if v["accept"]]
        if not accepted:
            rejections += 1
            emit({"generation": gen, "outcome": "all_rejected",
                  "consecutive_rejections": rejections})
            if rejections >= CONFIG["patience"]:
                return {"outcome": "stopped_patience",
                        "final_tag": incumbent_tag}
            continue
        best = max(accepted, key=lambda v: v["candidate"]["correct"])
        incumbent = gate_eval_fn(best["tag"])
        incumbent_tag = best["tag"]
        rejections = 0
        emit({"generation": gen, "outcome": "accepted",
              "tag": incumbent_tag, "scale": best["scale"]})
    return {"outcome": "completed", "final_tag": incumbent_tag}


# ---- live Tinker wiring ----

class LiveRun:
    """Stateful live driver: incumbent state path, gate cache, and the
    per-generation sampled batch shared by both candidate scales."""

    def __init__(self):
        import tinker
        from tinker_cookbook import tokenizer_utils
        from tinker_cookbook.renderers import get_renderer
        key = os.environ.get("TINKER_API_KEY")
        if not key:
            kf = Path.home() / ".tinker_api_key"
            if kf.exists():
                key = kf.read_text().strip()
        if not key:
            raise SystemExit("ABORT: no Tinker API key available")
        self.service = tinker.ServiceClient(api_key=key)
        self.tok = tokenizer_utils.get_tokenizer(MODEL)
        self.renderer = get_renderer("tml_v0", self.tok)
        self.gate_rows = load_jsonl(ROOT / "sets" / "gate64.jsonl")
        self.train_rows = load_jsonl(ROOT / "sets" / "train_pool.jsonl")
        RUN_DIR.mkdir(parents=True, exist_ok=True)
        self.states = self._load_json(RUN_DIR / "states.json", {})
        self.progress = self._load_json(RUN_DIR / "progress.json", None)
        self._batch = None  # (gen, datums, stats) sampled-batch cache
        self._base_sampler = None

    @staticmethod
    def _load_json(path, default):
        if Path(path).exists():
            return json.loads(Path(path).read_text())
        return default

    @staticmethod
    def _save_json(path, obj):
        Path(path).write_text(json.dumps(obj, indent=1))

    def log_line(self, msg):
        print("[%s] %s" % (time.strftime("%H:%M:%S"), msg), flush=True)

    # -- sampling helpers --

    def base_sampler(self):
        if self._base_sampler is None:
            self._base_sampler = self.service.create_sampling_client(
                base_model=MODEL)
        return self._base_sampler

    def sampler_for_tag(self, tag):
        if tag == "base":
            return self.base_sampler()
        path = self.states[tag]["sampler_path"]
        return self.service.create_sampling_client(model_path=path)

    def _sample(self, sampler, rows, num_samples, temperature):
        """Sample every row; returns per-row lists of sequence dicts."""
        import tinker
        from baseline_eval import build_prompt, result_with_timeout
        params = tinker.SamplingParams(
            temperature=temperature, max_tokens=CONFIG["max_tokens"],
            stop=self.renderer.get_stop_sequences())
        out = []
        for row in rows:
            prompt = build_prompt(self.renderer, row["problem"])
            fut = sampler.sample(prompt=prompt, num_samples=num_samples,
                                 sampling_params=params)
            resp = result_with_timeout(fut, 1200)
            seqs = []
            for seq in resp.sequences:
                toks = [int(t) for t in seq.tokens]
                seqs.append({
                    "tokens": toks,
                    "logprobs": [float(x) for x in seq.logprobs],
                    "text": self.tok.decode(toks),
                    "stop_reason": str(seq.stop_reason),
                })
            out.append(seqs)
        return out

    # -- gate evaluation (cached on disk per tag) --

    def gate_eval(self, tag):
        cache = RUN_DIR / ("gate_%s.json" % tag.replace("/", "_"))
        if cache.exists():
            return json.loads(cache.read_text())
        sampler = self.sampler_for_tag(tag)
        sampled = self._sample(sampler, self.gate_rows, 1,
                               CONFIG["gate_temperature"])
        records = []
        for row, seqs in zip(self.gate_rows, sampled):
            g = grader_mod.grade_output(seqs[0]["text"], row["answer"])
            records.append({"split": row["split"],
                            "correct": bool(g["correct"]),
                            "completed": bool(g["completed"]),
                            "repetition": bool(g["repetition"])})
        self._save_json(cache, records)
        self.log_line("gate eval %s: %d/64 correct" %
                      (tag, sum(r["correct"] for r in records)))
        return records

    # -- training --

    def _incumbent_state_path(self):
        if self.progress and self.progress.get("incumbent_tag") != "base":
            return self.states[self.progress["incumbent_tag"]]["state_path"]
        return None

    def _incumbent_tag(self):
        return (self.progress or {}).get("incumbent_tag") or "base"

    def _sample_training_batch(self, gen):
        """Sample + grade + build datums from the incumbent policy.
        Deterministic per-generation problem draw (seeded by gen).
        The graded groups are persisted to batch_gen<gen>.json keyed
        to the incumbent BEFORE any training, so a process death
        resumes the generation on the identical batch — both scales
        always train on the same data."""
        if self._batch and self._batch[0] == gen:
            return self._batch[1], self._batch[2]
        inc_tag = self._incumbent_tag()
        batch_path = RUN_DIR / ("batch_gen%d.json" % gen)
        loaded = load_batch(batch_path, inc_tag)
        if loaded is not None:
            groups, _saved_stats = loaded
            datums, stats = datums_from_groups(groups, gen)
            self._batch = (gen, datums, stats)
            self.log_line("gen %d batch: loaded persisted batch "
                          "(%s)" % (gen, stats))
            return datums, stats
        rng = random.Random("%s-gen%d" % (SEED_PREFIX, gen))
        rows = rng.sample(self.train_rows, CONFIG["groups_per_batch"])
        if inc_tag != "base":
            sampler = self.sampler_for_tag(inc_tag)
        else:
            sampler = self.base_sampler()
        sampled = self._sample(sampler, rows, CONFIG["group_size"],
                               CONFIG["train_temperature"])
        from baseline_eval import build_prompt
        groups = []
        for row, seqs in zip(rows, sampled):
            prompt = build_prompt(self.renderer, row["problem"])
            prompt_tokens = [int(t) for ch in prompt.chunks
                             for t in ch.tokens]
            for s in seqs:
                s["reward"] = training_reward(
                    grader_mod.grade_output(s["text"], row["answer"]),
                    CONFIG["rep_penalty"])
            groups.append({"prompt_tokens": prompt_tokens,
                           "samples": [{"tokens": s["tokens"],
                                        "logprobs": s["logprobs"],
                                        "reward": s["reward"]}
                                       for s in seqs]})
        datums, stats = datums_from_groups(groups, gen)
        save_batch(batch_path, inc_tag, groups, stats)
        self._batch = (gen, datums, stats)
        self.log_line("gen %d batch: %s" % (gen, stats))
        return datums, stats

    def train(self, gen, scale):
        import tinker
        from baseline_eval import result_with_timeout
        tag = "g%ds%s" % (gen, scale)
        if tag in self.states:
            return tag
        datums, _stats = self._sample_training_batch(gen)
        if not datums:
            # No frontier groups this generation: no gradient signal.
            # Register the candidate as the incumbent itself so the
            # gate cleanly rejects it (tie, no completion gain) without
            # burning a training run or a fresh gate eval.
            inc_tag = self._incumbent_tag()
            inc_records = self.gate_eval(inc_tag)
            self._save_json(RUN_DIR / ("gate_%s.json" % tag), inc_records)
            if inc_tag == "base":
                self.states[tag] = {"state_path": None,
                                    "sampler_path": None,
                                    "scale": scale, "generation": gen,
                                    "steps": 0, "no_signal": True}
            else:
                self.states[tag] = dict(self.states[inc_tag])
                self.states[tag]["no_signal"] = True
            self._save_json(RUN_DIR / "states.json", self.states)
            self.log_line("gen %d scale %s: no frontier groups — "
                          "candidate registered as incumbent clone "
                          "for a clean gate rejection" % (gen, scale))
            return tag
        client = self.service.create_lora_training_client(
            base_model=MODEL, rank=CONFIG["lora_rank"])
        inc = self._incumbent_state_path()
        if inc:
            result_with_timeout(client.load_state(inc), 1200)
        lr = CONFIG["base_lr"] * scale
        adam = tinker.AdamParams(learning_rate=lr, beta1=0.9,
                                 beta2=0.95, eps=1e-8)
        mb = CONFIG["minibatch_datums"]
        steps = 0
        for i in range(0, len(datums), mb):
            chunk = datums[i:i + mb]
            out = result_with_timeout(
                client.forward_backward(chunk,
                                        loss_fn="importance_sampling"),
                1800)
            result_with_timeout(client.optim_step(adam), 1200)
            steps += 1
            self.log_line("gen %d scale %s: step %d/%d done" %
                          (gen, scale, steps,
                           (len(datums) + mb - 1) // mb))
        state_resp = result_with_timeout(
            client.save_state(name="%s-%s" % (SEED_PREFIX, tag)), 1200)
        sampler_resp = result_with_timeout(
            client.save_weights_for_sampler(
                name="%s-%s" % (SEED_PREFIX, tag)), 1200)
        self.states[tag] = {
            "state_path": getattr(state_resp, "path", None),
            "sampler_path": getattr(sampler_resp, "path", None),
            "scale": scale, "generation": gen, "steps": steps,
        }
        self._save_json(RUN_DIR / "states.json", self.states)
        self.log_line("gen %d scale %s: trained, state saved (%s)" %
                      (gen, scale, self.states[tag]["state_path"]))
        return tag


def live_main():
    require_locked_baseline()
    run = LiveRun()
    run._save_json(RUN_DIR / "config.json", CONFIG)
    run.log_line("run dir %s, seed prefix %s, config %s" %
                 (RUN_DIR, SEED_PREFIX, CONFIG))
    log_path = RUN_DIR / "run_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else []
    start = None
    if run.progress:
        start = {"gen": run.progress["gen"],
                 "incumbent_tag": run.progress["incumbent_tag"],
                 "rejections": run.progress["rejections"]}
        run.log_line("resuming after generation %d (incumbent %s)" %
                     (start["gen"], start["incumbent_tag"]))
        # Drop entries from the in-progress generation: a
        # mid-generation resume re-emits them (train and gate results
        # are cached on disk, so the re-emitted verdicts are the
        # identical values, computed from the identical records).
        log = [e for e in log if e.get("generation", 0) <= start["gen"]]
        run._save_json(log_path, log)

    # Persist progress after each generation so a dead process
    # resumes at generation granularity.
    cur = {"incumbent_tag": (start or {}).get("incumbent_tag") or "base"}

    def on_entry(entry):
        run._save_json(log_path, log)
        print(json.dumps(entry), flush=True)
        if "outcome" not in entry:
            return
        if entry["outcome"] == "accepted":
            cur["incumbent_tag"] = entry["tag"]
            rej = 0
        else:
            rej = entry.get("consecutive_rejections", 0)
        run.progress = {"gen": entry["generation"],
                        "incumbent_tag": cur["incumbent_tag"],
                        "rejections": rej}
        run._save_json(RUN_DIR / "progress.json", run.progress)
        run._batch = None

    outcome = run_generations(run.gate_eval, run.train, log, start=start,
                              on_entry=on_entry)
    run._save_json(RUN_DIR / "outcome.json", outcome)
    run.log_line("RUN OUTCOME: %s" % outcome)


# ---- dry-run (synthetic; unchanged bookkeeping proof) ----

def _recs(n_correct, per_split):
    out = []
    for split in ("int", "frac", "other"):
        c = per_split.get(split, 0)
        total = {"int": 40, "frac": 15, "other": 9}[split]
        for j in range(total):
            out.append({"split": split, "correct": j < c,
                        "completed": True, "repetition": False})
    assert sum(r["correct"] for r in out) == n_correct
    return out


def dry_run() -> None:
    recs = _recs
    tables = {
        "base": recs(30, {"int": 20, "frac": 6, "other": 4}),
        "g1s1.0": recs(35, {"int": 29, "frac": 6, "other": 0}),
        "g1s0.6": recs(33, {"int": 22, "frac": 7, "other": 4}),
        "g2s1.0": recs(33, {"int": 22, "frac": 7, "other": 4}),
        "g2s0.6": recs(32, {"int": 22, "frac": 6, "other": 4}),
        "g3s1.0": recs(33, {"int": 22, "frac": 7, "other": 4}),
        "g3s0.6": recs(31, {"int": 21, "frac": 6, "other": 4}),
    }
    log: list = []
    outcome = run_generations(lambda tag: tables[tag],
                              lambda gen, scale: "g%ds%s" % (gen, scale),
                              log)
    print(json.dumps({"outcome": outcome, "log": log}, indent=1))
    assert outcome == {"outcome": "stopped_patience",
                       "final_tag": "g1s0.6"}, \
        "dry-run bookkeeping diverged: %s" % outcome
    print("DRY-RUN OK: guard rejected the masked collapse, the clean "
          "candidate was accepted, patience stopped the run at gen 3.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.dry_run:
        dry_run()
        return
    if not (os.environ.get("INKLING_PHASE2_TAP")
            or os.environ.get("INKLING_PHASE25_TAP")):
        raise SystemExit("ABORT: live runs only under Jay's tap "
                         "(INKLING_PHASE2_TAP / INKLING_PHASE25_TAP). "
                         "Use --dry-run for the local bookkeeping proof.")
    live_main()


if __name__ == "__main__":
    main()

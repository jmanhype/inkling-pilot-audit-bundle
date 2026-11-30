# Inkling Pilot — Phase 2 report (FINAL, 2026-11-28)

## Summary

Phase 2 trained Inkling 2 Mini (free tier) with verified-reward RL
under the pilot's registered discipline: per-generation batches
sampled from the incumbent, frontier-only groups, both LR scales
trained on the same batch, and every candidate gated on the frozen
gate64 (strict gain, zero-drop per answer-form split, repetition
cap) before it could become the incumbent.

**Final outcome: stopped_patience — final_tag: base.** Two
generations ran; all four candidates were rejected; the second
consecutive all-rejected generation stopped the run under the
registered patience rule. Generations 3–4 were not run. No adapter
was produced.

Spend: **$0** (free model ID throughout; no billing event).

## Locked references

- Baseline (Phase 1, eval128): **42/128 = 32.81%** — int 31/75,
  frac 8/33, other 3/20; completion 1.0; repetition 19.53%.
- Gate base (gate64): **27/64** — int 19/40, frac 4/15, other 4/9;
  repetition 10. This is the bar every candidate faced.
- Frozen set hashes (sets/MANIFEST.json): eval128
  `863818146f604a4b01b8a0e0d145698834558c9fc47f9ab8e684ab706bcca150`,
  gate64
  `519d5af4c28700ec6001d3a1b85eaa6b46dfe779fc3658303ce02a37e15cabf0`,
  train pool
  `b8ccc062b23f517b4223584bdff43dcbd1dd41600828b13518b309636913dee4`,
  grader
  `c8ea522f9c030d96746f1902e9af1c01bc9a7217cd715f426b50405f681bd410`.

## Generation verdicts

### Generation 1 — all_rejected (rejections: 1)
Batch: 32 groups, 6 frontier, 36 datums; 3 steps per candidate.
- g1s1.0: **25/64** (int 20, frac 2, other 3), repetition 13 —
  REJECTED: no strict gain (−2); frac and other dropped;
  repetition over cap.
- g1s0.6: **22/64** (int 18, frac 1, other 3), repetition 14 —
  REJECTED: no strict gain (−5); all splits dropped; repetition
  over cap.
Diagnosis: `GEN-1-DIAGNOSIS.md` (signal starvation — 6 frontier
problems, 25:11 negative-to-positive advantage mass; repetition
the clearest directional signal; LR hypothesis weakened by the
non-monotonic scale result).

### Generation 2 — all_rejected (rejections: 2 → patience stop)
Batch: 32 groups, 8 frontier, 48 datums; 3 steps per candidate.
- g2s1.0: **24/64** (int 18, frac 3, other 3), repetition 14 —
  REJECTED: no strict gain (−3); all splits dropped; repetition
  over cap.
- g2s0.6: **25/64** (int 18, frac 3, other 4), repetition 10 —
  REJECTED: no strict gain (−2); int and frac dropped. (The only
  candidate of the run whose repetition did not rise above base —
  it still lost on correct answers.)

### Generations 3–4 — not run (patience stop)

## Execution history (for the record)

Six launches; the run's enemies were infrastructure, not the
recipe. Two operator-code defects, each fixed under Jay's Phase 2
approval with no change to training logic, data, or gate rules:
(1) a wrong grader function name in the wiring (launch 1);
(2) a datum key the server loss rejects — `mask` removed to match
the exact importance_sampling contract (launch 3). Four silent
process kills (no traceback; the VM's same-day churn also downed
other services) — after the third, Jay ordered the loop hardened:
per-generation batches persisted to disk before training, with
stale-incumbent rejection, on top of the existing per-candidate
state and gate caches. The hardening proved itself in generation
2: the fourth kill landed after g2s1.0 had trained, and the resume
completed the generation on the same persisted batch with nothing
re-decided. Disclosed at hardening: the pre-hardening g1s1.0 had
trained on an unpersisted batch and was **unregistered** so
generation 1 could restart on a persisted batch (its weights
still exist server-side; nothing was ever gated on it).

## Integrity block

- Winning adapter: none (final_tag = base). All four candidate
  states remain recorded in runs/phase2/states.json with their
  tinker:// paths.
- Training batches: batch_gen1.json, batch_gen2.json — each keyed
  to its incumbent (base).
- Gate caches: gate_base.json, gate_g1s1.0.json, gate_g1s0.6.json,
  gate_g2s1.0.json, gate_g2s0.6.json in runs/phase2/.
- One-eval rule: no adapter has been evaluated on eval128; the
  Phase 3 registry does not exist as of this report.

## What this result does and does not establish

Four independently trained candidates, from two different batches,
all landed a few problems *below* the base on the gate (nets −2,
−5, −3, −2) — a consistent small negative, not scattered noise
around zero. The best-supported reading remains the generation-1
diagnosis: at this scale the update is a handful of optimizer
steps dominated by negative advantage on a few hard problems, and
it reliably costs more than it teaches. The gate's refusals are
measurements, not malfunctions: nothing unproven was promoted,
and the base model is exactly as it was. What this does NOT
establish: that verified-reward RL cannot move this model — only
that this recipe (32 groups × 6 samples, frontier-only, 3 steps,
binary reward) at free-tier scale does not.

## Decision block (Jay's ruling)

Per the pre-registration (PHASE-2.5-PREREGISTRATION.md), the
options are: **activate Phase 2.5 exactly as registered** (batch
32→64 groups, group size 6→8, −0.5 repetition penalty in the
training reward only; LR, gate, sets, and $0 cap unchanged),
**amend** it via a new dated registration, or **kill** it and let
Phase 2's negative stand as the pilot's result.

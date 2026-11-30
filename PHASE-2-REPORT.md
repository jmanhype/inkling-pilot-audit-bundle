# Inkling pilot. Phase 2 report (final, 2026-11-28)

## Summary

Phase 2 trained Inkling 2 Mini (free tier) with verified-reward
RL under the pilot's registered discipline. Each generation
sampled a batch from the incumbent. Only frontier groups
trained. Both LR scales trained on the same batch. Every
candidate faced the frozen gate64 before it could become the
incumbent: strict gain, zero-drop per answer-form split, and a
repetition cap.

Final outcome: stopped on patience. Final tag: base. Two
generations ran. The gate rejected all four candidates. The
second consecutive all-rejected generation stopped the run
under the registered patience rule. The run did not execute
generations 3 and 4. It produced no adapter.

Spend: $0 (free model ID throughout; no billing event).

## Locked references

- Baseline (Phase 1, eval128): 42/128 = 32.81%. Splits: int
  31/75, frac 8/33, other 3/20. Completion 1.0. Repetition
  19.53%.
- Gate base (gate64): 27/64. Splits: int 19/40, frac 4/15,
  other 4/9. Repetition 10. This is the bar every candidate
  faced.
- Frozen set hashes (sets/MANIFEST.json): eval128
  `863818146f604a4b01b8a0e0d145698834558c9fc47f9ab8e684ab706bcca150`,
  gate64
  `519d5af4c28700ec6001d3a1b85eaa6b46dfe779fc3658303ce02a37e15cabf0`,
  train pool
  `b8ccc062b23f517b4223584bdff43dcbd1dd41600828b13518b309636913dee4`,
  grader
  `c8ea522f9c030d96746f1902e9af1c01bc9a7217cd715f426b50405f681bd410`.

## Generation verdicts

### Generation 1. All rejected (rejections: 1)

Batch: 32 groups, 6 frontier, 36 datums; 3 steps per candidate.

- g1s1.0: 25/64 (int 20, frac 2, other 3), repetition 13.
  Rejected: no strict gain (−2); frac and other dropped;
  repetition over cap.
- g1s0.6: 22/64 (int 18, frac 1, other 3), repetition 14.
  Rejected: no strict gain (−5); all splits dropped;
  repetition over cap.

Diagnosis: `GEN-1-DIAGNOSIS.md`. It found signal starvation:
6 frontier problems, and 25:11 negative-to-positive advantage
mass. Repetition was the clearest directional signal. The
non-monotonic scale result weakened the LR hypothesis.

### Generation 2. All rejected (rejections: 2, patience stop)

Batch: 32 groups, 8 frontier, 48 datums; 3 steps per candidate.

- g2s1.0: 24/64 (int 18, frac 3, other 3), repetition 14.
  Rejected: no strict gain (−3); all splits dropped;
  repetition over cap.
- g2s0.6: 25/64 (int 18, frac 3, other 4), repetition 10.
  Rejected: no strict gain (−2); int and frac dropped. This
  was the only candidate of the run whose repetition did not
  rise above base. It still lost on correct answers.

### Generations 3 and 4. Not run (patience stop)

## Execution history (for the record)

Six launches. The run's enemies were infrastructure, not the
recipe. Two operator-code defects surfaced. Jay's Phase 2
approval covered both fixes. Neither fix changed training
logic, data, or gate rules:

1. A wrong grader function name in the wiring (launch 1).
2. A datum key the server loss rejects. We removed `mask` to
   match the exact importance_sampling contract (launch 3).

Four silent process kills followed (no traceback; the VM's
same-day churn also downed other services). After the third,
Jay ordered the loop hardened. The hardening persisted each
generation's batch to disk before training, with
stale-incumbent rejection. It sat on top of the existing
per-candidate state and gate caches. The hardening proved
itself in generation 2. The fourth kill landed after g2s1.0
had trained. The resume completed the generation on the same
persisted batch, and it re-decided nothing.

Disclosed at hardening: the pre-hardening g1s1.0 had trained on
an unpersisted batch. We unregistered it so generation 1 could
restart on a persisted batch. Its weights still exist
server-side. Nothing was ever gated on it.

## Integrity block

- Winning adapter: none (final_tag = base). All four candidate
  states remain recorded in runs/phase2/states.json, with
  their tinker:// paths.
- Training batches: batch_gen1.json and batch_gen2.json, each
  keyed to its incumbent (base).
- Gate caches: gate_base.json, gate_g1s1.0.json,
  gate_g1s0.6.json, gate_g2s1.0.json, and gate_g2s0.6.json in
  runs/phase2/.
- One-eval rule: no adapter has faced evaluation on eval128.
  The Phase 3 registry does not exist as of this report.

## What this result does and does not establish

Four independently trained candidates, from two different
batches, all landed a few problems below the base on the gate
(nets −2, −5, −3, −2). The pattern is a consistent small
negative, not scattered noise around zero. The best-supported
reading remains the generation-1 diagnosis. At this scale the
update is a handful of optimizer steps. Negative advantage on
a few hard problems dominates those steps. The update reliably
costs more than it teaches. The gate's refusals are
measurements, not malfunctions. The gate promoted nothing
unproven, and the base model is exactly as it was.

What this does not establish: that verified-reward RL cannot
move this model. It establishes only that this recipe
(32 groups × 6 samples, frontier-only, 3 steps, binary reward)
at free-tier scale does not.

## Decision block (Jay's ruling)

Under the pre-registration (PHASE-2.5-PREREGISTRATION.md), the
options are: activate Phase 2.5 exactly as registered (batch
32→64 groups, group size 6→8, −0.5 repetition penalty in the
training reward only; LR, gate, sets, and the $0 cap
unchanged), amend it through a new dated registration, or kill
it and let Phase 2's negative stand as the pilot's result.

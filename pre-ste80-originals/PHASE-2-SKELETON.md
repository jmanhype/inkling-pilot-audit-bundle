# Inkling Pilot — Phase 2 Skeleton (built 2026-11-28, Jay's tap)

**Phase 2 is NOT approved.** This skeleton exists so the eventual
Phase 2 ruling reviews working, tested code instead of a design doc.
It is inert: the live path refuses to run without Jay's tap
(`INKLING_PHASE2_TAP`) AND a locked Phase 1 baseline.

## What is real and tested

- **`harness/gate.py`** — the per-generation acceptance gate, pure
  local logic: strict total gain (or tie + ≥2 completions), **zero-drop
  per split** (the adopted regression guard), repetition cap
  (max(2, incumbent + 1) on the 64-problem gate). Plus frontier-group
  filtering (mixed-outcome groups only). **Tests: 8/8 PASS**
  (`harness/test_gate.py`), including the masked-collapse case — an
  aggregate gain bought with a split collapse is rejected.
- **`harness/train_loop.py`** — generation bookkeeping: both candidate
  LR scales [1.0, 0.6] gated every generation, best accepted wins,
  2 consecutive all-rejected generations stop the run (patience),
  ≤4 generations, config per the proposal (group 6, ≤20 steps/gen,
  rank 32, base LR 4e-5). **`--dry-run` PASS**: a scripted 3-generation
  synthetic run exercised guard rejection, clean acceptance, and the
  patience stop with the expected final state. The no-tap invocation
  aborts, verified.
- **Live-path seams use the verified SDK surface** (tinker 0.40.1):
  `create_lora_training_client`, `save_weights_and_get_sampling_client`,
  `forward_backward(loss_fn="importance_sampling")`, `optim_step`
  with `AdamParams`.

## What is deliberately not final

- **`build_datums()`** — the importance-sampling datum assembly
  (prompt+completion ModelInput, target tokens, per-token advantages
  from group-relative rewards) is interface-level, marked
  NotImplementedError. It gets finalized at Phase 2 design approval
  against the cookbook's rl code, then unit-tested before any tap is
  requested. This is the one place the skeleton does not pretend to be
  finished.
- **Gate-eval plumbing** — grading a candidate's gate64 rollouts reuses
  the baseline runner's machinery (same renderer, same grader, greedy);
  the adapter-sampling variant of the runner is a Phase 2 design item,
  not built here.

## What the Phase 2 tap would authorize (when Jay gives it)

Finalize `build_datums` + the adapter gate-eval path with tests, then
the training run itself under the proposal's caps: $0 (free tier only),
≤4 generations, patience stop, gate verdicts logged per generation,
final adapter held for the separately-tapped Phase 3 eval.

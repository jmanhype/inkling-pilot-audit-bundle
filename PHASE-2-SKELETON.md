# Inkling pilot. Phase 2 skeleton (built 2026-11-28, Jay's tap)

Phase 2 is not approved in this document. The skeleton exists
so the Phase 2 ruling reviews working, tested code instead of
a design doc. It is inert. The live path refuses to run
without Jay's tap (`INKLING_PHASE2_TAP`) and a locked Phase 1
baseline.

## What is real and tested

- `harness/gate.py` holds the per-generation acceptance gate.
  The logic is pure and local. A candidate needs a strict total
  gain, or a tie plus at least 2 more completions. The
  regression guard requires zero drop per split. A repetition
  cap applies: max(2, incumbent + 1) on the 64-problem gate.
  The gate also filters frontier groups (mixed-outcome groups
  only). Tests pass 8/8 (`harness/test_gate.py`). One test
  covers the masked-collapse case: the gate rejects an
  aggregate gain that a split collapse paid for.
- `harness/train_loop.py` holds the generation bookkeeping.
  The gate tests both candidate LR scales [1.0, 0.6] every
  generation. The best accepted candidate wins. 2 consecutive
  all-rejected generations stop the run (patience). The cap is
  4 generations. Config follows the proposal: group 6, at most
  20 steps per generation, rank 32, base LR 4e-5. The dry run
  passes. A scripted 3-generation synthetic run exercised guard
  rejection, clean acceptance, and the patience stop, and it
  ended in the expected final state. The no-tap invocation
  aborts. We verified that.
- The live-path seams use the verified SDK surface
  (tinker 0.40.1): `create_lora_training_client`,
  `save_weights_and_get_sampling_client`,
  `forward_backward(loss_fn="importance_sampling")`, and
  `optim_step` with `AdamParams`.

## What is deliberately not final

- `build_datums()` assembles the importance-sampling datums:
  prompt plus completion as a ModelInput, target tokens, and
  per-token advantages from group-relative rewards. In the
  skeleton it stays at interface level and raises
  NotImplementedError. Final work happens at Phase 2 design
  approval, against the cookbook's rl code. Unit tests come
  before any tap request. This is the one place the skeleton
  does not pretend to be finished.
- Gate-eval plumbing. Grading a candidate's gate64 rollouts
  reuses the baseline runner's machinery: same renderer, same
  grader, greedy. The adapter-sampling variant of the runner
  is a Phase 2 design item. The skeleton does not build it.

## What the Phase 2 tap would authorize (when Jay gives it)

Finalize `build_datums` and the adapter gate-eval path, with
tests. Then run the training itself under the proposal's caps:
$0 (free tier only), at most 4 generations, the patience stop,
and gate verdicts logged per generation. The final adapter
waits for the separately tapped Phase 3 eval.

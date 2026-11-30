# Phase 3 eval runner. Pre-built 2026-11-28

`harness/phase3_eval.py` is built, tested, and dry-run verified.
No live run has been made. A live run needs Jay's Phase 3 tap
(env `INKLING_PHASE3_TAP`). It also needs an accepted adapter
from Phase 2 or 2.5. Neither phase produced one.

What it does:

- It evaluates one adapter tag on the frozen eval128. Conditions
  match the baseline: greedy, zero-shot, tml_v0, the frozen
  grader, and a hash pre-flight. It reads the sampler path from
  a states file (`--states`, default Phase 2's). It samples
  through `create_sampling_client(model_path=...)`. The Phase 2
  gate evals proved this path.
- One eval per adapter, enforced in code. The registry at
  `runs/phase3/evaluated.json` records the tag and sampler path
  before sampling starts. The runner refuses a completed tag.
  An unfinished tag may resume only into its original out dir.
  A path mismatch aborts the run.
- The verdict follows the proposal's registered rules. FAIL at
  or below base (42/128). PARTIAL on a per-split guard trip, or
  when the paired bootstrap 95% CI includes zero (10,000
  resamples, fixed seed). PASS only on a strict gain with the
  guard holding and the CI clear. The summary carries the full
  integrity block: tag, sampler path, set and grader hashes,
  per-split tallies, and the CI.

Verification: `harness/test_phase3_eval.py` passes 11/11. The
tests cover verdict shapes, bootstrap determinism, and the
registry rules (new, resume, refusals). A dry run against the
real g1s1.0 tag renders the same 87-token first prompt as the
baseline. The existing battery is unaffected: datum tests,
gate 8/8, grader 18/18.

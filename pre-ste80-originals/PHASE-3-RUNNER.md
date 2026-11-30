# Phase 3 eval runner — pre-built 2026-11-28

`harness/phase3_eval.py` is built, tested, and dry-run verified.
**No live run has been made** — a live run needs Jay's Phase 3 tap
(env `INKLING_PHASE3_TAP`) after Phase 2 (or 2.5) produces an
accepted adapter.

What it does:
- Evaluates one adapter tag on the frozen eval128 under baseline-
  identical conditions (greedy, zero-shot, tml_v0, frozen grader,
  hash pre-flight), resolving the sampler path from a states file
  (`--states`, default Phase 2's) and sampling via
  `create_sampling_client(model_path=...)` — the path proven by the
  Phase 2 gate evals.
- **One eval per adapter, enforced in code:** registry at
  `runs/phase3/evaluated.json` records tag + sampler path before
  sampling; completed tags are refused; unfinished tags may resume
  into their original out dir only; path mismatches abort.
- Verdict per the proposal's registered rules: FAIL at/below base
  (42/128); PARTIAL on a per-split guard trip or a paired bootstrap
  95% CI (10,000 resamples, fixed seed) that includes zero; PASS
  only on a strict gain with the guard holding and the CI clear.
  The summary carries the full integrity block (tag, sampler path,
  set + grader hashes, per-split tallies, CI).

Verification: `harness/test_phase3_eval.py` **11/11 PASS** (verdict
shapes, bootstrap determinism, registry new/resume/refusals);
dry-run against the real g1s1.0 tag renders the same 87-token first
prompt as the baseline's. Existing battery unaffected (datum,
gate 8/8, grader 18/18).

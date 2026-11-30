# Inkling pilot. Phase 0 report (2026-11-28)

Approval: Phase 0 only (Jay's tap, 2026-11-28). Scope: account,
harness, frozen sets. No training, no sampling, and no Tinker
API call has been made. Local deliverables are complete. The
account step is Jay's, and it is the only Phase 0 item
outstanding.

## Deliverables (all under `~/workspace/inkling-pilot/`)

- Grader: `harness/grader.py`, stdlib-only, SHA-256
  `c8ea522f9c030d96…` (full hash in the manifest). It extracts
  the boxed answer. It matches against the normalized gold,
  with fraction and float equivalence. It runs a repetition
  detector. Reward is 1.0 only for correct + completed +
  non-repeating. It also holds a stdlib paired-bootstrap CI
  for the Phase 3 PARTIAL reading. Tests: 18/18 pass
  (`harness/test_grader.py`). The tests caught one real bug
  before the freeze: sign-outside-fraction equivalence
  (`-\frac{2}{3}` vs `-2/3`). We fixed it. The source repo's
  grader has the same latent miss. Ours handles it.
- Frozen sets: `sets/`, carved from
  `agentica-org/DeepScaleR-Preview-Dataset` (train split,
  40,315 rows; parquet SHA in manifest) by
  `harness/freeze_sets.py`, seed
  `inkling-pilot-freeze-2026-11-28`:
  - eval128.jsonl: 128 problems (int 75 / frac 33 / other 20),
    SHA-256 `863818146f604a4b0…`
  - gate64.jsonl: 64 problems (int 40 / frac 15 / other 9),
    SHA-256 `519d5af4c28700ec60…`
  - train_pool.jsonl: 39,024 problems, SHA-256
    `b8ccc062b23f517b4…`
  - MANIFEST.json: all hashes, the seed, the split rule, and
    counts.
- Disjointness, independently re-verified after the freeze:
  eval ∩ gate = 0, eval ∩ train = 0, gate ∩ train = 0 (by
  problem text).

## Two design adaptations (forced by the data, recorded per doctrine)

1. Dedupe before carve. The source dataset contains duplicate
   problem texts (928 exact duplicates). A first freeze carved
   by row. Verification caught eval problems duplicated inside
   the train pool (eval∩train = 5). That overlap would have
   voided the freeze in substance. The freeze now dedupes
   first. It also drops 171 problems whose duplicates disagree
   on the gold answer. Ambiguous gold has no place in a
   verified-reward pool. Unique problems frozen: 39,216. We
   discarded the failed first freeze in full. Only the
   corrected freeze exists in `sets/`.
2. Guard splits are answer-form, not "category." The proposal
   said per-category splits. The dataset's schema is exactly
   problem / answer / solution. No category field exists.
   Splits are therefore the gold answer's form (int / frac /
   other). The freeze computes each split deterministically
   and records it per row. Answer form is a genuine behavioral
   split for boxed grading: integer answers and expression
   answers fail differently. Every split is well-populated in
   both eval (75/33/20) and gate (40/15/9), so the zero-drop
   guard is meaningful on all three.

## Open checks from the proposal (§4)

1. Terms and benchmarking: still open, by design. Tinker
   presents the operative terms at account creation (Jay's
   step). Third-party reporting says the service terms
   restrict benchmarking the service. The pilot's eval is
   model-vs-model and private. Confirm at signup. If the terms
   bar the publication shape, the run proceeds privately and
   the publication plan changes. Nothing in Phase 1 depends on
   the answer.
2. Free-tier rate limits: unmeasured until Phase 1 (not
   approved). The 3-day Phase 1 bound in the proposal stands.
3. Cookbook gating hooks: the official `tinker-cookbook`
   contains a math-RL recipe (`recipes/math_rl` family, with
   downstream tests). The pilot's loop shape exists upstream.
   One Phase 2 design decision remains: gate per generation
   inside that recipe, or hand-roll the loop from primitives.
   That decision is recorded there. It is not a Phase 0
   blocker.

## Outstanding. Jay's step

- Create the Tinker account (thinkingmachines.ai/tinker) and
  an API key. When Phase 1 wins approval, the key goes into
  secure storage through the vault flow (never chat). Phase 0
  needed no key, and none was requested.

## State after Phase 0

Everything Phase 1 needs exists locally and is hash-locked:
grader, eval, gate, train pool, manifest. R1 remains paused,
untouched by all of the above.

## Addendum. Phase 1 staging (2026-11-28, after Jay approved Phase 1)

Phase 1 is approved, conditional on Jay's Tinker account
existing. The runner is built and dry-validated. Only the
account and key gate the first API call.

- Runner: `harness/baseline_eval.py`. Greedy (temperature
  0.0), zero-shot, num_samples 1, max_tokens 4096. It writes
  incrementally and resumes: per-problem append, resume skips
  completed ids, 5× backoff per problem. The summary carries
  overall and per-split accuracy, completion and repetition
  rates, and wall-clock throughput. Pre-flight verifies the
  set file and grader against the manifest. It aborts on a
  mismatch.
- Prompt path (the one real integration finding): the
  Inkling-2-Mini HF tokenizer ships no chat template. Tinker's
  renderer for the family (`tml_v0`) requires the TML
  tokenizer adapter. Prompts therefore come from
  `tinker_cookbook`'s `get_tokenizer(MODEL)` +
  `get_renderer("tml_v0", tok)`, the canonical cookbook path.
  A dry run verified the path: eval problem 1 renders to 87
  tokens in TML format. The system message carries the
  renderer's default "Thinking effort level: 0.9" (recorded as
  a baseline condition). Stop sequence [200006] is wired into
  SamplingParams. No API call was made.
- Environment: the pilot `.venv` carries tinker 0.40.1 and
  tinker-cookbook 0.7.1 (installed `--no-deps` + named light
  deps + CPU torch). The full install dies on this VM because
  pip unpacks into the 512 MB /tmp. TMPDIR=/var/tmp is the
  working route. This report records it here for Phase 2.
- Procedure when the key lands: a `--limit 3` smoke first
  (eyeball raw output + extraction), then the full 128. A
  baseline with any errored problems is partial until a resume
  completes them. It does not lock.
- Key received and smoke attempted 2026-11-28 ~08:20 CT: Jay
  pasted the key in chat (his choice). It sits at
  `~/.tinker_api_key`, 0600, never printed. The key
  authenticates. But the smoke's first sample returned
  BillingError 402: "Access is blocked due to billing status"
  for the organization on the account. Tinker's free Inkling
  tier is gated behind billing setup on the account (their
  billing page), even though the model itself meters $0.00.
  The smoke stopped after the first record. The runner now
  treats billing and auth errors as fatal instead of retrying
  them. Phase 1 is blocked on Jay's billing decision. Adding a
  payment method is his financial action. Whether a
  card-on-file sits inside his zero-spend rule is his ruling.
  No charge has occurred or can occur from anything built
  here: the free model meters $0.00, and nothing else in the
  pilot touches a paid surface.
- Billing resolved 2026-11-28 (voice session, verified in text
  afterward): two fixes, both confirmed against the live
  account and the official docs. (1) Tinker's prepaid terms
  require a positive balance to use the free tier. A card on
  file alone does not clear the 402. Jay added credit.
  (2) The free tier's model ID is the suffixed
  `thinkingmachines/Inkling-2-Mini:peft:65536:free` (the
  pricing table's free entry). Both runners now use it. The
  smoke then ran clean: 3/3 graded, 2 correct, zero errors.
  The full baseline started 08:59 CT. At the 09:50 check it
  held 9/128 graded (4 correct, zero errors) with no new
  record in ~51 minutes despite a live process. It had
  apparently stalled on problem 10: a sample future that never
  returns, and the runner has no local timeout on the future.
  Recovery is a restart. The runner resumes and skips
  completed ids.

## Addendum. Billing gate resolved, smoke clean (2026-11-28, voice call)

Two corrections to the earlier billing read. The call
established both, and the artifacts verify both:

1. The free tier needs a positive prepaid balance, not just a
   card. Tinker's pricing footnote: "Prepaid accounts must
   have a positive balance to use the free tier." Jay added a
   payment method first, and the 402 persisted. He then added
   credit (amount not stated), and the block cleared. The
   card-on-file vs balance distinction is the operative fact.
   The top-up was Jay's own action on his own account.
2. The free tier needs the exact free model ID.
   `thinkingmachines/Inkling-2-Mini:peft:65536:free`. The plain
   model ID selects the paid tier. The runner originally used
   it, a second and independent cause of the 402s. Both runners
   now carry the fix (`harness/baseline_eval.py` and
   `harness/train_loop.py`). The smoke summary's model field
   confirms the run used the free ID.
3. The "100 GB / 100 checkpoints" figure Jay cited is the free
   storage plan (0/100 GB used per his reading). It is separate
   from token-tier access. It was not the thing the 402 gated.

Smoke result (verified from `runs/phase1-smoke/summary.json`):
3/3 graded, 0 errors, accuracy 2/3 (int 2/2, frac 0/1),
completion rate 1.0, repetition rate 0.0, wall 74.5 s. The full
128-problem baseline is running in the background
(`runs/phase1-baseline/results.jsonl` already holds graded
records). It is not locked yet, so this report records no
interim accuracy here. The locked number comes when the run
completes. The free model meters $0.00 throughout.

## Phase 1 result. Baseline locked (2026-11-28)

Verified from `runs/phase1-baseline/summary.json`: n_graded
128, n_errors 0. The baseline is locked.

- Overall accuracy: 0.328125 (32.81%, 42/128)
- Per-split accuracies: int 0.4133 (41.33%, n=75), frac 0.2424
  (24.24%, n=33), other 0.15 (15.00%, n=20)
- Completion rate: 1.0 (100%)
- Repetition rate: 0.1953125 (19.53%)
- Stop conditions: neither hits. Base rate 32.81% is below the
  proposal's ceiling (>=90%) and above its floor (<=5%), so
  neither the ceiling nor the floor stop condition triggers.
- Model: thinkingmachines/Inkling-2-Mini:peft:65536:free,
  renderer tml_v0, set eval128.jsonl, temperature 0.0,
  zero-shot.

## Phase 2 result. Run finished (2026-11-28)

Verified from `runs/phase2/run_log.json` (6 entries) and
`runs/phase2/outcome.json`.

Final outcome: `stopped_patience`. Final tag: `base`
(incumbent unchanged; no candidate accepted).

Generation verdicts (gate = 64 problems; incumbent base = 27
correct, repetition 10):

- Generation 1. All rejected (consecutive_rejections: 1)
  - g1s1.0 (scale 1.0): 25/64 correct. Rejected (no strict
    gain -2; split guards: frac 4→2, other 4→3; repetition
    13 > cap 11)
  - g1s0.6 (scale 0.6): 22/64 correct. Rejected (no strict
    gain -5; split guards: int 19→18, frac 4→1, other 4→3;
    repetition 14 > cap 11)
- Generation 2. All rejected (consecutive_rejections: 2)
  - g2s1.0 (scale 1.0): 24/64 correct. Rejected (no strict
    gain -3; split guards: int 19→18, frac 4→3, other 4→3;
    repetition 14 > cap 11)
  - g2s0.6 (scale 0.6): 25/64 correct. Rejected (no strict
    gain -2; split guards: int 19→18, frac 4→3; repetition 10,
    within cap)

With 2 consecutive all-rejected generations, patience was
exhausted and the run stopped. The incumbent remains the base
model.

## Phase 2.5 result. Run finished (2026-11-29)

Verified from `runs/phase25/run_log.json` (6 entries) and
`runs/phase25/outcome.json`.

Final outcome: `stopped_patience`. Final tag: `base`
(incumbent unchanged; no candidate accepted).

Generation verdicts (gate = 64 problems; incumbent base = 27
correct, repetition 10):

- Generation 1. All rejected (consecutive_rejections: 1)
  - g1s1.0 (scale 1.0): 25/64 correct. Rejected (no strict
    gain: correct -2, completions +0; guard: split frac
    dropped 2 (4 -> 2); repetition 11)
  - g1s0.6 (scale 0.6): 25/64 correct. Rejected (no strict
    gain: correct -2, completions +0; guard: split frac
    dropped 2 (4 -> 2); repetition jump: 14 > cap 11
    (incumbent 10))
- Generation 2. All rejected (consecutive_rejections: 2)
  - g2s1.0 (scale 1.0): 25/64 correct. Rejected (no strict
    gain: correct -2, completions +0; guard: split frac
    dropped 2 (4 -> 2), split other dropped 1 (4 -> 3);
    repetition 11)
  - g2s0.6 (scale 0.6): 26/64 correct. Rejected (no strict
    gain: correct -1, completions +0; guard: split frac
    dropped 2 (4 -> 2); repetition 9)

With 2 consecutive all-rejected generations, patience was
exhausted and the run stopped. The incumbent remains the base
model.

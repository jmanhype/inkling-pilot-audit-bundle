# Inkling Pilot — Phase 0 Report (2026-11-28)

**Approval:** Phase 0 only (Jay's tap, 2026-11-28). Scope: account,
harness, frozen sets. **No training, no sampling, no Tinker API call has
been made.** Local deliverables are complete; the account step is Jay's
and is the only Phase 0 item outstanding.

## Deliverables (all under `~/workspace/inkling-pilot/`)

- **Grader** — `harness/grader.py`, stdlib-only, SHA-256
  `c8ea522f9c030d96…` (full hash in the manifest). Boxed-answer extraction,
  normalized gold match with fraction/float equivalence, repetition
  detector, reward 1.0 only for correct + completed + non-repeating, plus
  a stdlib paired-bootstrap CI for the Phase 3 PARTIAL reading.
  **Tests: 18/18 PASS** (`harness/test_grader.py`). One real bug was caught
  by the tests and fixed before the freeze: sign-outside-fraction
  equivalence (`-\frac{2}{3}` vs `-2/3`) — the source repo's grader has
  the same latent miss; ours handles it.
- **Frozen sets** — `sets/`, carved from
  `agentica-org/DeepScaleR-Preview-Dataset` (train split, 40,315 rows;
  parquet SHA in manifest) by `harness/freeze_sets.py`, seed
  `inkling-pilot-freeze-2026-11-28`:
  - **eval128.jsonl** — 128 problems (int 75 / frac 33 / other 20),
    SHA-256 `863818146f604a4b0…`
  - **gate64.jsonl** — 64 problems (int 40 / frac 15 / other 9),
    SHA-256 `519d5af4c28700ec60…`
  - **train_pool.jsonl** — 39,024 problems, SHA-256 `b8ccc062b23f517b4…`
  - **MANIFEST.json** — all hashes, the seed, the split rule, counts.
- **Disjointness, independently re-verified after the freeze:**
  eval ∩ gate = 0, eval ∩ train = 0, gate ∩ train = 0 (by problem text).

## Two design adaptations (forced by the data, recorded per doctrine)

1. **Dedupe before carve.** The source dataset contains duplicate problem
   texts (928 exact duplicates). A first freeze carved by row and the
   verification caught eval problems duplicated inside the train pool
   (eval∩train = 5) — which would have voided the freeze in substance.
   The freeze now dedupes first, and additionally drops **171 problems
   whose duplicates disagree on the gold answer** (ambiguous gold has no
   place in a verified-reward pool). Unique problems frozen: 39,216.
   The failed first freeze was discarded in full; only the corrected
   freeze exists in `sets/`.
2. **Guard splits are answer-form, not "category."** The proposal said
   per-category splits; the dataset's schema is exactly
   problem / answer / solution — no category field exists. Splits are
   therefore the gold answer's form (**int / frac / other**), computed
   deterministically and recorded per row. Answer form is a genuine
   behavioral split for boxed grading (integer answers and expression
   answers fail differently), and every split is well-populated in both
   eval (75/33/20) and gate (40/15/9), so the zero-drop guard is
   meaningful on all three.

## Open checks from the proposal (§4)

1. **Terms / benchmarking:** still open, by design — the operative terms
   are presented at account creation (Jay's step). Third-party reporting
   says the service terms restrict benchmarking *the service*; the
   pilot's eval is model-vs-model and private. Confirm at signup; if the
   terms bar the publication shape, the run proceeds privately and the
   publication plan changes. Nothing in Phase 1 depends on the answer.
2. **Free-tier rate limits:** unmeasured until Phase 1 (not approved).
   The 3-day Phase 1 bound in the proposal stands.
3. **Cookbook gating hooks:** the official `tinker-cookbook` contains a
   math-RL recipe (`recipes/math_rl` family, with downstream tests), so
   the pilot's loop shape exists upstream. Whether per-generation gating
   hooks into it cleanly or the loop is hand-rolled from primitives is a
   Phase 2 design decision, recorded there — not a Phase 0 blocker.

## Outstanding — Jay's step

- Create the Tinker account (thinkingmachines.ai/tinker) and an API key.
  When Phase 1 is approved, the key goes into secure storage via the
  vault flow (never chat); Phase 0 needed no key and none was requested.

## State after Phase 0

Everything Phase 1 needs exists locally and is hash-locked: grader, eval,
gate, train pool, manifest. R1 remains PAUSED, untouched by all of the
above.

## Addendum — Phase 1 staging (2026-11-28, after Jay approved Phase 1)

**Phase 1 is APPROVED, conditional on Jay's Tinker account existing.**
The runner is built and dry-validated; only the account + key gate the
first API call.

- **Runner:** `harness/baseline_eval.py` — greedy (temperature 0.0),
  zero-shot, num_samples 1, max_tokens 4096, incremental + resumable
  (per-problem append, resume skips completed ids, 5× backoff per
  problem), summary with overall + per-split accuracy, completion and
  repetition rates, and wall-clock throughput. Pre-flight verifies the
  set file and grader against the manifest and aborts on mismatch.
- **Prompt path (the one real integration finding):** the Inkling-2-Mini
  HF tokenizer ships **no chat template**, and Tinker's renderer for the
  family (`tml_v0`) requires the TML tokenizer adapter — so prompts are
  built by `tinker_cookbook`'s `get_tokenizer(MODEL)` +
  `get_renderer("tml_v0", tok)`, the canonical cookbook path. Verified
  by dry-run: eval problem 1 renders to 87 tokens in TML format
  (system message carries the renderer's default "Thinking effort
  level: 0.9" — recorded as a baseline condition), stop sequence
  [200006] wired into SamplingParams. **No API call was made.**
- **Environment:** pilot `.venv` carries tinker 0.40.1, tinker-cookbook
  0.7.1 (installed `--no-deps` + named light deps + CPU torch; the full
  install dies on this VM because pip unpacks into the 512 MB /tmp —
  TMPDIR=/var/tmp is the working route, recorded here for Phase 2).
- **Procedure when the key lands:** `--limit 3` smoke (eyeball raw
  output + extraction), then the full 128. A baseline with any errored
  problems is partial until a resume completes them — it does not lock.
- **Key received and smoke attempted 2026-11-28 ~08:20 CT:** Jay pasted
  the key in chat (his choice); filed at `~/.tinker_api_key`, 0600,
  never printed. The key **authenticates** — but the smoke's first
  sample returned **BillingError 402: "Access is blocked due to billing
  status"** for the organization on the account. So Tinker's free
  Inkling tier is gated behind billing being set up on the account
  (their billing page), even though the model itself meters $0.00. The
  smoke was stopped after the first record; the runner now treats
  billing/auth errors as fatal instead of retrying them. **Phase 1 is
  blocked on Jay's billing decision** — adding a payment method is his
  financial action, and whether a card-on-file sits inside his
  zero-spend rule is his ruling. No charge has occurred or can occur
  from anything built here: the free model meters $0.00, and nothing
  else in the pilot touches a paid surface.
- **Billing resolved 2026-11-28 (voice session, verified in text
  afterward):** two fixes, both confirmed against the live account and
  the official docs. (1) Tinker's prepaid terms require a **positive
  balance** to use the free tier — a card on file alone does not clear
  the 402; Jay added credit. (2) The free tier's model ID is the
  suffixed **`thinkingmachines/Inkling-2-Mini:peft:65536:free`** (the
  pricing table's free entry); both runners now use it. Smoke then ran
  clean: 3/3 graded, 2 correct, zero errors. The full baseline started
  08:59 CT; at the 09:50 check it held 9/128 graded (4 correct, zero
  errors) with **no new record in ~51 minutes despite a live process**
  — apparently stalled on problem 10 (a sample future that never
  returns; the runner has no local timeout on the future). Recovery is
  a restart: the runner resumes and skips completed ids.

## Addendum — billing gate resolved, smoke clean (2026-11-28, voice call)

Two corrections to the earlier billing read, both established in the
call and verified against the artifacts:

1. **The free tier needs a positive prepaid balance, not just a card.**
   Tinker's pricing footnote: "Prepaid accounts must have a positive
   balance to use the free tier." Jay added a payment method first —
   the 402 persisted. He then added credit (amount not stated); the
   block cleared. The card-on-file vs balance distinction is the
   operative fact; the top-up was Jay's own action on his own account.
2. **The free tier needs the exact free model ID.**
   `thinkingmachines/Inkling-2-Mini:peft:65536:free` — the plain model
   ID selects the paid tier, which is what the runner originally used
   (a second, independent cause of the 402s). Fixed in both runners
   (`harness/baseline_eval.py` and `harness/train_loop.py`).
   The smoke summary's model field confirms the free ID was used.
3. **The "100 GB / 100 checkpoints" figure Jay cited is the free
   storage plan** (0/100 GB used per his reading) — separate from
   token-tier access, not the thing the 402 was gating.

**Smoke result (verified from `runs/phase1-smoke/summary.json`):** 3/3
graded, 0 errors, accuracy 2/3 (int 2/2, frac 0/1), completion rate
1.0, repetition rate 0.0, wall 74.5 s. **The full 128-problem baseline
is running in the background** (`runs/phase1-baseline/results.jsonl`
already holds graded records); it is not locked yet, so no interim
accuracy is recorded here — the locked number comes when the run
completes. The free model meters $0.00 throughout.

## Phase 1 result — baseline LOCKED (2026-11-28)

Verified from `runs/phase1-baseline/summary.json`: n_graded 128, n_errors 0 — the baseline is LOCKED.

- **Overall accuracy:** 0.328125 (32.81%, 42/128)
- **Per-split accuracies:** int 0.4133 (41.33%, n=75), frac 0.2424 (24.24%, n=33), other 0.15 (15.00%, n=20)
- **Completion rate:** 1.0 (100%)
- **Repetition rate:** 0.1953125 (19.53%)
- **Stop conditions:** Neither hits — base rate 32.81% is below the proposal's ceiling (>=90%) and above its floor (<=5%), so neither ceiling nor floor stop condition is triggered.
- Model: thinkingmachines/Inkling-2-Mini:peft:65536:free, renderer tml_v0, set eval128.jsonl, temperature 0.0, zero-shot.

## Phase 2 result — run finished (2026-11-28)

Verified from `runs/phase2/run_log.json` (6 entries) and `runs/phase2/outcome.json`.

**Final outcome:** `stopped_patience` — final_tag: `base` (incumbent unchanged; no candidate accepted).

Generation verdicts (gate = 64 problems; incumbent base = 27 correct, repetition 10):

- **Generation 1 — all_rejected** (consecutive_rejections: 1)
  - g1s1.0 (scale 1.0): 25/64 correct — REJECTED (no strict gain -2, split guards: frac 4→2, other 4→3; repetition 13 > cap 11)
  - g1s0.6 (scale 0.6): 22/64 correct — REJECTED (no strict gain -5, split guards: int 19→18, frac 4→1, other 4→3; repetition 14 > cap 11)
- **Generation 2 — all_rejected** (consecutive_rejections: 2)
  - g2s1.0 (scale 1.0): 24/64 correct — REJECTED (no strict gain -3, split guards: int 19→18, frac 4→3, other 4→3; repetition 14 > cap 11)
  - g2s0.6 (scale 0.6): 25/64 correct — REJECTED (no strict gain -2, split guards: int 19→18, frac 4→3; repetition 10, within cap)

With 2 consecutive all-rejected generations, patience was exhausted and the run stopped. The incumbent remains the base model.

## Phase 2.5 result — run finished (2026-11-29)

Verified from `runs/phase25/run_log.json` (6 entries) and `runs/phase25/outcome.json`.

**Final outcome:** `stopped_patience` — final_tag: `base` (incumbent unchanged; no candidate accepted).

Generation verdicts (gate = 64 problems; incumbent base = 27 correct, repetition 10):

- **Generation 1 — all_rejected** (consecutive_rejections: 1)
  - g1s1.0 (scale 1.0): 25/64 correct — REJECTED (no strict gain: correct -2, completions +0; guard: split frac dropped 2 (4 -> 2); repetition 11)
  - g1s0.6 (scale 0.6): 25/64 correct — REJECTED (no strict gain: correct -2, completions +0; guard: split frac dropped 2 (4 -> 2); repetition jump: 14 > cap 11 (incumbent 10))
- **Generation 2 — all_rejected** (consecutive_rejections: 2)
  - g2s1.0 (scale 1.0): 25/64 correct — REJECTED (no strict gain: correct -2, completions +0; guard: split frac dropped 2 (4 -> 2), split other dropped 1 (4 -> 3); repetition 11)
  - g2s0.6 (scale 0.6): 26/64 correct — REJECTED (no strict gain: correct -1, completions +0; guard: split frac dropped 2 (4 -> 2); repetition 9)

With 2 consecutive all-rejected generations, patience was exhausted and the run stopped. The incumbent remains the base model.

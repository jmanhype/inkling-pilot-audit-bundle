# Phase 2.5 — pre-registration (lever set frozen in advance)

**Status: PRE-REGISTERED 2026-11-28, before Phase 2's outcome is
known** (generation 1 rejected; generations 2–4 still running).
Registration only — **not an authorization**. Activation requires
Jay's tap after the Phase 2 final report. Purpose: the post-run
ruling becomes one tap on a frozen design, instead of levers chosen
after the fact to fit the result.

## Trigger and void conditions

- This registration applies **only if Phase 2 ends with no accepted
  generation** (final_tag = base; stopped on patience or completed
  all-rejected).
- If any Phase 2 generation is accepted, this registration is
  **void** — a follow-on design starts from the accepted-incumbent
  facts instead.
- Any change to the frozen sets or the frozen grader voids it.
- Amending a lever means a new, dated registration written before
  Phase 2.5 launches — never an edit to this file after the fact.

## The lever set (exactly these, no others)

Derived from GEN-1-DIAGNOSIS.md (H1 signal starvation + suppression
dominance; H3 weakest-split fragility). One variable family changes:
**batch size/shape and the training reward**. Everything else is a
held control.

- **L1 — More groups per batch:** `groups_per_batch` 32 → **64**.
- **L2 — Larger groups:** `group_size` 6 → **8**. (L1+L2 = 512
  samples per generation vs 192; at generation 1's ~19% frontier
  rate that projects to roughly 90–100 training datums and ~6
  optimizer steps — a projection, not a promise.)
- **L3 — Repetition penalty in the TRAINING reward only:** training
  reward = frozen-grader reward **− 0.5 when the grader's repetition
  detector fires**, applied to every sample (correct or not),
  assigned at the same point in `_sample_training_batch` where
  rewards are currently attached. Rationale: today a repetitive
  wrong answer and a clean wrong answer both score 0, so training
  cannot see the failure mode the gate keeps punishing. **The gate
  and any evaluation always use the frozen binary grader,
  unchanged** — L3 touches the training signal only.
- **L4 — Step cap unchanged:** `max_steps_per_generation` 20,
  minibatch 16. The step count grows only because the batch does.

## Held constant (controls)

- Same frozen sets, hash-locked: eval128 / gate64 / train_pool,
  unchanged files, unchanged grader for gating and evaluation.
- Same gate: strict total gain (or tie + ≥2 completions), zero-drop
  per answer-form split, repetition cap max(2, incumbent + 1).
- Same candidate scales **[1.0, 0.6]** and **same base LR 4e-5** —
  explicitly NOT a lever this round: generation 1's non-monotonic
  result (gentler scale worse) weakened the LR hypothesis, and
  changing LR alongside the batch would make the comparison
  uninterpretable.
- Same structure: ≤4 generations, patience 2 consecutive
  all-rejected, per-generation acceptance, both scales trained on
  the same batch, batch persistence and all Phase 2 hardening in
  force.
- Same baselines: eval128 32.81% (42/128); gate64 base 27/64.
- Same money: **$0 absolute**, free model ID only; any billing step
  stops the run pending a new ruling.

## Success criteria (registered in advance)

- Phase 2.5 produces a candidate for final evaluation iff at least
  one generation is accepted by the unchanged gate.
- Final evaluation follows the Phase 3 rules already registered for
  this pilot: one eval of the winning adapter on eval128, ever;
  PASS = strictly above the 32.81% base with the per-split guard
  holding; PARTIAL / FAIL as defined there.
- If Phase 2.5 also ends all-rejected, the pilot's result is the
  negative: this recipe family, at free-tier scale, does not move
  Inkling 2 Mini on this pool under this gate. Report and stop;
  any further round needs a new registration built on both rounds'
  evidence.

## Cost and time

$0. Wall time per generation estimated at ~2–2.5× Phase 2's
(sampling dominates: 512 vs 192 samples; gate evals unchanged).
Estimate only — free-tier pace is the swing factor.

## Decision block (Jay's tap, after the Phase 2 final report)

- Activate Phase 2.5 exactly as registered, or
- Amend (new dated registration first), or
- Kill Phase 2.5 — Phase 2's result stands as the pilot's outcome.

## Activation

ACTIVATED 2026-11-28 by Jay's tap ("Activate Phase 2.5 exactly as pre-registered"), after Phase 2 ended stopped_patience with final_tag base. Run directory: runs/phase25/. The base gate records were carried over byte-identical from Phase 2 (same frozen set, model, and greedy conditions — the cached file is the measurement). No lever was amended.

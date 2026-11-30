# Inkling pilot — Phase 2.5 final report

Status: COMPLETE 2026-11-29. Executed exactly as pre-registered
(PHASE-2.5-PREREGISTRATION.md, frozen before Phase 2's outcome
was known; activated by Jay's ruling 2026-11-28).

## Outcome

**stopped_patience — final_tag: base. No adapter produced.**
Two consecutive all-rejected generations exhausted the
registered patience rule. Spend: $0.

## Levers as run (vs Phase 2)

Batch 64 problems × 8 samples (was 32 × 6); repetition penalty
−0.5 in the training reward only; everything else — base LR
4e-5, scales [1.0, 0.6], LoRA rank 32, gate, frozen sets —
unchanged. Effective config snapshot: runs/phase25/config.json.

## Generation verdicts (gate64; base bar 27/64 — int 19, frac 4, other 4, repetition 10)

| Gen | Candidate | Gate | Net | Splits (int/frac/other) | Rep | Verdict |
|-----|-----------|------|-----|--------------------------|-----|---------|
| 1 | g1s1.0 | 25/64 | −2 | 19 / 2 / 4 | 11 | rejected — no strict gain; frac guard |
| 1 | g1s0.6 | 25/64 | −2 | 19 / 2 / 4 | 14 | rejected — no strict gain; frac guard; rep over cap |
| 2 | g2s1.0 | 25/64 | −2 | 20 / 2 / 3 | 11 | rejected — no strict gain; frac + other guard |
| 2 | g2s0.6 | 26/64 | −1 | 20 / 2 / 4 | 9 | rejected — no strict gain; frac guard |

(All splits per the verdict entries in runs/phase25/run_log.json.
Note the gen-1 pair's identical split profiles — same totals by
the same route: int and other held at base, frac halved.)

Batch composition: gen 1 — 64 groups, 24 frontier, 512 samples,
192 datums, 12 steps per candidate. Gen 2 — 64 groups, 19
frontier, 512 samples, 152 datums, 10 steps per candidate.

Notable: g2s0.6 was the pilot's best candidate on every axis —
closest to base (−1) and the only candidate to improve
repetition outright (9 vs base 10). It still failed the strict-
gain rule, and the frac split (4 → 2) tripped the guard in all
four Phase 2.5 candidates: frac was the executioner of this
phase.

## Execution record

Three silent infrastructure kills interrupted the run (during
gen-1 sampling, during g1s1.0's gate evaluation, and during
gen-2 after g2s1.0 trained). Each resume was exact under the
Phase 2 hardening: persisted batches reloaded, finished
candidates skipped, no measurement repeated except the one
interrupted gate evaluation. No verdict was affected.

## Integrity block

- Frozen sets + grader hashes: sets/MANIFEST.json (unchanged
  from Phase 0).
- Base gate records carried byte-identical from Phase 2
  (gate_base.json, md5 91719eefd302a854d061beb016f475e0) — same
  frozen set, model, and greedy conditions.
- Candidate states: runs/phase25/states.json — g1s1.0, g1s0.6,
  g2s1.0, g2s0.6 with tinker:// state and sampler paths.
- Batches: runs/phase25/batch_gen1.json, batch_gen2.json
  (incumbent base, persisted before training).
- Gate caches: runs/phase25/gate_base.json, gate_g1s1.0.json,
  gate_g1s0.6.json, gate_g2s1.0.json, gate_g2s0.6.json.
- Run record: runs/phase25/run_log.json (6 entries),
  outcome.json {stopped_patience, final_tag base}.
- Phase 3 registry: does not exist — no candidate was ever
  accepted, so nothing was evaluated on eval128 in either phase.

## Conclusion

Per the registration, Phase 2.5's all-rejected close makes the
pilot's result the negative, and it is a stronger negative than
Phase 2's alone: eight gated candidates across two recipes and
two batch scales, eight rejections, nets −2, −5, −3, −2, −2,
−2, −2, −1. The 5.3× signal increase reproduced the same small
deficit; the binding constraint was never batch size. The full
analysis is in PILOT-SYNTHESIS.md and
PHASE-2.5-DIAGNOSIS-ADDENDUM.md (the fragile-five finding).
Any further round requires a new pre-registration.

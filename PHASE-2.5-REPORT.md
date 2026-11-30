# Inkling pilot. Phase 2.5 final report

Status: complete 2026-11-29. The run followed the
pre-registration exactly (PHASE-2.5-PREREGISTRATION.md). Jay
froze that document before Phase 2's outcome was known. Jay
activated it by ruling on 2026-11-28.

## Outcome

Stopped on patience. Final tag: base. The run produced no
adapter. Two consecutive all-rejected generations exhausted
the registered patience rule. Spend: $0.

## Levers as run (against Phase 2)

Batch 64 problems × 8 samples (was 32 × 6). Repetition penalty
−0.5 in the training reward only. All else stayed unchanged:
base LR 4e-5, scales [1.0, 0.6], LoRA rank 32, the gate, and
the frozen sets. The effective config snapshot sits at
runs/phase25/config.json.

## Generation verdicts (gate64; base bar 27/64: int 19, frac 4, other 4, repetition 10)

| Gen | Candidate | Gate | Net | Splits (int/frac/other) | Rep | Verdict |
|-----|-----------|------|-----|--------------------------|-----|---------|
| 1 | g1s1.0 | 25/64 | −2 | 19 / 2 / 4 | 11 | rejected: no strict gain; frac guard |
| 1 | g1s0.6 | 25/64 | −2 | 19 / 2 / 4 | 14 | rejected: no strict gain; frac guard; rep over cap |
| 2 | g2s1.0 | 25/64 | −2 | 20 / 2 / 3 | 11 | rejected: no strict gain; frac + other guard |
| 2 | g2s0.6 | 26/64 | −1 | 20 / 2 / 4 | 9 | rejected: no strict gain; frac guard |

All splits come from the verdict entries in
runs/phase25/run_log.json. The gen-1 pair has identical split
profiles. Both reached the same totals by the same route: int
and other held at base, and frac halved.

Batch composition: gen 1 ran 64 groups, 24 frontier, 512
samples, 192 datums, and 12 steps per candidate. Gen 2 ran 64
groups, 19 frontier, 512 samples, 152 datums, and 10 steps per
candidate.

One candidate stood out. g2s0.6 was the pilot's best candidate
on every axis. It came closest to base (−1), and it was the
only candidate that improved repetition outright (9 against
base 10). It still failed the strict-gain rule. The frac split
fell 4 → 2 and tripped the guard in all four Phase 2.5
candidates. Frac was the executioner of this phase.

## Execution record

Three silent infrastructure kills interrupted the run: one
during gen-1 sampling, one during g1s1.0's gate evaluation,
and one during gen-2 after g2s1.0 trained. Each resume was
exact under the Phase 2 hardening. The run reloaded persisted
batches and skipped finished candidates. It repeated no
measurement except the one interrupted gate evaluation. No
verdict changed.

## Integrity block

- Frozen sets and grader hashes: sets/MANIFEST.json
  (unchanged from Phase 0).
- Base gate records came from Phase 2 byte-identical
  (gate_base.json, md5 91719eefd302a854d061beb016f475e0).
  Same frozen set, same model, same greedy conditions.
- Candidate states: runs/phase25/states.json lists g1s1.0,
  g1s0.6, g2s1.0, and g2s0.6, each with its tinker:// state
  and sampler paths.
- Batches: runs/phase25/batch_gen1.json and batch_gen2.json
  (incumbent base, persisted before training).
- Gate caches: runs/phase25/gate_base.json, gate_g1s1.0.json,
  gate_g1s0.6.json, gate_g2s1.0.json, and gate_g2s0.6.json.
- Run record: runs/phase25/run_log.json (6 entries) and
  outcome.json {stopped_patience, final_tag base}.
- Phase 3 registry: it does not exist. No candidate won
  acceptance, so neither phase evaluated anything on eval128.

## Conclusion

Under the registration, Phase 2.5's all-rejected close makes
the pilot's result the negative. The negative is stronger than
Phase 2's alone. Eight gated candidates ran across two recipes
and two batch scales. All eight lost: nets −2, −5, −3, −2,
−2, −2, −2, −1. The 5.3× signal increase reproduced the same
small deficit. Batch size was never the binding constraint.
PILOT-SYNTHESIS.md and PHASE-2.5-DIAGNOSIS-ADDENDUM.md hold
the full analysis, including the fragile-five finding. Any
further round requires a new pre-registration.

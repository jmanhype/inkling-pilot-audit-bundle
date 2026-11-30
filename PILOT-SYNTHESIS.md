# Inkling free-tier pilot. Final synthesis

Status: final. Closed 2026-11-29 on Phase 2.5's outcome.
Spend for the entire pilot: $0.

## 1. What was tested, and why

On 2026-11-26, @Ex0byt publicly claimed that Inkling 2 Mini
improved from 50.0% to 70.3% on blind math in four
self-verified generations. He trained it with verified-reward
RL on local hardware, with no external teachers. This pilot
was a disciplined, independent replication attempt on Tinker's
free tier. It used the same model family and the same skeleton:
sample, verify against gold answers, train on verified signal,
and gate every generation. It ran under this program's
measurement discipline: frozen, hash-locked, disjoint sets; a
pre-registered acceptance gate with a per-split regression
guard; a baseline locked before any training; and a final test
set no training decision ever saw.

## 2. Design as registered

- Model: thinkingmachines/Inkling-2-Mini (free-tier
  checkpoint).
- Grader: own stdlib implementation. Binary reward: 1.0 if and
  only if correct and completed and not repetition-flagged.
  SHA-256
  c8ea522f9c030d96746f1902e9af1c01bc9a7217cd715f426b50405f681bd410.
- Frozen sets (DeepScaleR train split, deduplicated, seed
  inkling-pilot-freeze-2026-11-28): eval128 (SHA-256
  863818146f604a4b01b8a0e0d145698834558c9fc47f9ab8e684ab706bcca150),
  gate64 (519d5af4c28700ec6001d3a1b85eaa6b46dfe779fc3658303ce02a37e15cabf0),
  train pool 39,024 (b8ccc062b23f517b4223584bdff43dcbd1dd41600828b13518b309636913dee4).
  The team verified disjointness by problem text: all pairwise
  overlaps 0.
- Guard splits: answer-form (int / frac / other), zero-drop.
- Gate: strict total gain, or tie with ≥2 more completions;
  zero-drop per split; repetition ≤ max(2, incumbent + 1).
- Training: LoRA rank 32, importance-sampling loss,
  group-relative advantages, frontier groups only. Both
  candidate scales (1.0, 0.6) faced the gate per generation on
  the same batch. At most 4 generations. Patience: 2
  consecutive all-rejected.

## 3. Locked baseline (Phase 1)

- eval128: 32.81% (42/128), n_errors 0, completion 1.0.
  Splits: int 41.33% (31/75), frac 24.24% (8/33), other 15.00%
  (3/20).
- Repetition rate 19.53% (25/128).
- Gate-set base: 27/64 (42.2%). Splits: int 19/40, frac 4/15,
  other 4/9. Repetition 10.
- Neither registered stop condition hit (ceiling ≥90%, floor
  ≤5%).

## 4. Phase 2. Complete

Recipe: 32 problems × 6 samples per generation; binary reward.

| Gen | Candidate | Gate | Net | Verdict |
|-----|-----------|------|-----|---------|
| 1 | g1s1.0 | 25/64 | −2 | rejected (frac/other drop, rep 13 > cap) |
| 1 | g1s0.6 | 22/64 | −5 | rejected (all splits drop, rep 14) |
| 2 | g2s1.0 | 24/64 | −3 | rejected (all splits drop, rep 14) |
| 2 | g2s0.6 | 25/64 | −2 | rejected (int/frac drop) |

Outcome: stopped_patience, final_tag base. No adapter
produced. No candidate ever touched eval128. Diagnosis
(GEN-1-DIAGNOSIS.md): signal starvation plus suppression
dominance (25 negative against 11 positive advantage samples
in gen 1).

## 5. Phase 2.5. Complete

Pre-registered before Phase 2's outcome was known
(PHASE-2.5-PREREGISTRATION.md). Levers: batch 32→64 problems,
group size 6→8, repetition penalty −0.5 in the training reward
only. LR, scales, gate, and sets unchanged. Cost: $0.

| Gen | Candidate | Gate | Net | Verdict |
|-----|-----------|------|-----|---------|
| 1 | g1s1.0 | 25/64 | −2 | rejected (frac drop; rep 11, at cap) |
| 1 | g1s0.6 | 25/64 | −2 | rejected (frac drop; rep 14 > cap) |
| 2 | g2s1.0 | 25/64 | −2 | rejected (frac/other drop) |
| 2 | g2s0.6 | 26/64 | −1 | rejected (frac drop; best candidate of the pilot) |

Outcome: stopped_patience, final_tag base. The frac split fell
4 → 2 in all four Phase 2.5 candidates. Full record:
PHASE-2.5-REPORT.md.

## 6. Cross-phase evidence

- Eight gate verdicts across two recipes: every candidate
  below base. Nets: −2, −5, −3, −2, −2, −2, −2, −1. The last
  candidate (Phase 2.5 g2s0.6, 26/64) came closest. It was
  also the only candidate that improved repetition outright
  (9 against base 10). It still fell short of the strict-gain
  rule, and the frac guard tripped.
- Batch scale is not the binding variable. 5.3× the datums and
  4× the frontier groups reproduced Phase 2's best total
  exactly. The suppression ratio halved (0.44 → 0.81), and
  nothing changed either.
- The fragile five: of base's 27 gate-correct problems, only
  10 were ever lost by any candidate. 5 problems account for
  nearly all losses. Each of the five fell to 4 to 6 of
  the 6 candidates analyzed. Gains scatter inconsistently
  across 8 problems. Base's score contains a marginal stratum
  that any update of this family disturbs. (Full analysis:
  PHASE-2.5-DIAGNOSIS-ADDENDUM.md.)

## 7. Verdict. The pilot closes negative

No generation won acceptance in either phase. Under frozen
sets, a locked baseline, and a pre-registered gate,
verified-reward RL in this recipe family did not improve
Inkling 2 Mini on this pool at free-tier scale. The result
held across 8 gated candidates and two batch scales. The
measured effect is a small, consistent negative (about −2
problems on a 64-problem gate). This does not refute the
public claim it set out to test: different data, different
gate set, different training particulars. It does not
reproduce it either. It identifies the mechanism any
successful variant must overcome: protect the marginal stratum
while you capture scattered gains.

## 8. Scope. What this does and does not establish

It establishes the behavior of one recipe family
(frontier-only, group-relative, LoRA) on one model, one math
pool, and one frozen gate, at $0 scale. It establishes that
batch scaling within the family does not rescue it. It also
establishes that the gate machinery (guard, patience,
persistence) works as designed under repeated infrastructure
failure.

It does not establish anything about other models, pools,
reward shapes, full fine-tuning, or larger compute. It says
nothing about the original public claim's own setup. That
setup's gate and training data were never published.
Frontier-only selection itself never varied. Both phases held
it constant. It remains the open question this pilot leaves
behind.

## 9. Integrity block

- Sets and grader hashes: §2. Baseline:
  runs/phase1-baseline/.
- Phase 2: runs/phase2/states.json (4 candidate states,
  tinker:// paths), batches batch_gen1.json + batch_gen2.json,
  gate caches gate_base/g1s1.0/g1s0.6/g2s1.0/g2s0.6,
  outcome.json (stopped_patience, final_tag base).
- Phase 2.5: runs/phase25/states.json (4 candidate states),
  batches batch_gen1.json + batch_gen2.json, gate caches
  gate_base/g1s1.0/g1s0.6/g2s1.0/g2s0.6, outcome.json
  (stopped_patience, final_tag base).
- Phase 3 registry: it does not exist. No candidate won
  acceptance in either phase. No candidate ever touched
  eval128.
- Reports: PHASE-0-REPORT.md, PHASE-2-REPORT.md,
  PHASE-2.5-REPORT.md, GEN-1-DIAGNOSIS.md,
  PHASE-2.5-DIAGNOSIS-ADDENDUM.md.

## 10. Relation to the rest of the program

The RFT stage (Ornith, Colab) is a separate program. The pilot
left it untouched throughout. R1 remains paused under its own
ruling. The pilot's transferable assets are procedural: the
gate with its regression guard, the batch-persistence
hardening, and the pre-registration discipline. All three are
model-agnostic.

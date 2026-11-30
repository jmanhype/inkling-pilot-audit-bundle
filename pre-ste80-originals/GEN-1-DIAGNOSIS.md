# Generation 1 regression diagnosis — Inkling Pilot Phase 2

Drafted 2026-11-28 while generations 2–4 run. All numbers measured
from the run's own artifacts (gate caches, persisted batch, run log,
states) — nothing here is estimated.

## The verdict, restated with the underlying records

Base (incumbent): 27/64 gate-correct, repetition 10.
- g1s1.0: 25/64, repetition 13 — REJECTED (no strict gain; frac 4→2,
  other 4→3; repetition over cap)
- g1s0.6: 22/64, repetition 14 — REJECTED (no strict gain; int 19→18,
  frac 4→1, other 4→3; repetition over cap)

Per-problem flips against base (gate records are row-aligned):
- s1.0: gained 3 (all int), lost 5 → net −2 on 8 flips
- s0.6: gained 3 (all int, the same gain pattern), lost 8 → net −5
  on 11 flips
- Repetition: 6 (s1.0) / 7 (s0.6) problems newly repetitive, 3 cured
  in both — the most consistent directional signal in the result.

## What the training batch actually was

- 32 groups drawn; correct-per-group histogram: **16 groups solved
  6/6, 10 groups solved 0/6, only 6 groups on the frontier** (four at
  1/6, one at 2/6, one at 5/6). The pool draw is dominated by problems
  the base always or never solves at temperature 1.0.
- The entire update came from **36 samples of 6 problems**, in
  **3 optimizer steps** per candidate.
- Advantage mass is suppression-skewed: **25 samples carried negative
  advantage vs 11 positive** (in a 1/6 group, five samples are pushed
  down for every one pushed up).
- Mean completion length ~2,800–3,000 tokens (rewarded 2,746 vs
  unrewarded 2,985 — no meaningful length split).

## Hypotheses, ranked by support

**H1 — Signal starvation + suppression dominance (best supported).**
Six problems is not a curriculum, and a 25:11 down-to-up advantage
ratio means the update mostly teaches "stop doing things like this"
on the hardest slice of the pool. Suppression generalizes sloppily:
it plausibly explains both the scattered losses and the repetition
rise (long chains destabilized mid-generation fall into loops).

**H2 — The true effect is near zero and the gate is reading noise
(supported, and not a defect).** Net −2 on 8 flips is well inside
paired-sample noise at n=64; net −5 on 11 flips is suggestive, not
conclusive. The strict-gain gate exists precisely to refuse
promotion on this evidence shape. Under H2, generation 1 says
little about the recipe and much about the gate working.

**H3 — Weakest-split fragility (supported as a component).** Losses
concentrated in frac, the base's weakest split (4/15): s1.0 lost 2
of those 4, s0.6 lost 3 of 4. Whatever the update did, it landed
hardest where the model was already marginal.

**H4 — Learning rate too hot (weakened by the data).** The gentler
scale did *worse* (22 vs 25). If step magnitude were the problem,
0.6 should sit between base and 1.0. It doesn't — the failure is in
the update's direction/content, not its size.

## What generations 2–4 will discriminate

Each remaining generation draws a fresh batch from the unchanged
base, so batch composition varies (the crashed pre-hardening run's
draw had 12/32 frontier groups vs this draw's 6/32 — variance is
large). If acceptance tracks frontier count and advantage balance,
H1 strengthens. If every generation rejects with the same small
churn regardless of batch, H2/H3 dominate. An acceptance at any
point reframes the story as intermittency, not regression.

## Levers recorded for a possible Phase 2.5 (NOT authorized)

1. More groups per batch (32 → 64+): more frontier problems,
   suppression diluted across a broader slice.
2. A repetition penalty inside the training reward (our grader's
   reward is binary; repetition only zeroes a would-be-correct
   sample — it never distinguishes a repetitive wrong answer from a
   clean wrong one, while the gate punishes repetition separately).
3. Larger group size (6 → 8): smoother advantage estimates per
   problem.
4. More steps per generation once the batch is bigger (3 steps on
   36 datums is a nudge, not a training run).

No lever is applied mid-run; Phase 2 finishes under its registered
rules either way.

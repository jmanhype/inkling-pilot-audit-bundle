# Phase 2.5 diagnosis addendum. What the bigger batch changed, and what it ruled out

Written 2026-11-28 after Phase 2.5 generation 1, while
generation 2 ran. Companion to GEN-1-DIAGNOSIS.md (Phase 2).
All numbers come from the runs' own artifacts: both phases'
gate caches, both persisted batches, and the run logs.

## The result being explained

Phase 2.5 generation 1, against base 27/64:

- g1s1.0: 25/64 (net −2; gained 5, lost 7; repetition 11)
- g1s0.6: 25/64 (net −2; gained 2, lost 4; repetition 14)

The totals match Phase 2's best candidates. The batch behind
them had 24 frontier groups (against 6), 192 datums (against
36), and 12 optimizer steps (against 3).

## What the levers demonstrably did

- Signal scale: frontier groups 6 → 24, datums 36 → 192,
  steps 3 → 12. The batch lever engaged fully.
- Suppression balance improved. Advantage mass went from
  11 positive / 25 negative samples (Phase 2 gen 1, ratio
  0.44) to 86 / 106 (ratio 0.81). The update still leaned
  toward suppression, but at roughly half the skew.
- The repetition penalty genuinely engaged. 62 of 512 samples
  (12%) carried penalized rewards (−0.5 or 0.5). Its effect on
  gate repetition split by scale: s1.0 held at 11 (Phase 2:
  13), and s0.6 rose to 14 (Phase 2: 14).
- Pool shape at scale: of 64 groups of 8, 31 had zero
  positive-reward samples and 17 were saturated 8/8. The pool
  is bimodal (always or never solved at temperature 1.0) even
  at the larger draw. The frontier is the minority stratum by
  structure, not by sampling bad luck.

## The finding underneath: a fragile five

Across all six candidates trained in this pilot (four in
Phase 2, two in Phase 2.5), the losses are not diffuse. Of the
base's 27 gate-correct problems, only 10 were ever lost by any
candidate. 5 problems account for nearly all of it. Each of
the five fell to 4 to 6 of the 6 candidates, and one problem
fell to all six. Gains scatter by contrast: 8 distinct
problems were ever gained, and none consistently.

Interpretation: the base's gate score contains a small stratum
of marginal corrects, problems the base barely solves. Any
LoRA update of this family and size disturbs exactly that
stratum. Its genuine gains land inconsistently elsewhere. The
net −2 signature is the arithmetic of this: fragile losses are
systematic, and gains are lottery tickets.

## What generation 1 of Phase 2.5 ruled out

As binding constraints on the outcome, within this recipe
family:

- Batch size and frontier count (6 → 24 groups): no change.
- Datum count and steps (36 → 192, 3 → 12): no change.
- Suppression skew (ratio 0.44 → 0.81): no change.

The cross-phase pattern is now the pilot's strongest
statistical statement: six candidates, six negative nets
(−2, −5, −3, −2, −2, −2). Candidates share the pool, the gate,
and the incumbent, so they are not fully independent draws.
But sign consistency across two batch scales and two reward
shapes is not what a zero-effect recipe produces. The effect
is small and real: this recipe family, at free-tier scale,
costs Inkling 2 Mini about 2 problems on this gate.

## What remains standing (not tested by either phase)

- Frontier-only selection itself. Every update in this pilot
  trained only on borderline problems. An update that also
  anchored already-mastered behavior might protect the fragile
  stratum. That is a different recipe family, not a lever in
  either registration.
- Learning rate and LoRA rank. Neither phase varied them
  independently. The scales are relative multipliers on one
  base LR.
- Gate resolution. n=64 cannot certify effects smaller than
  about ±3 problems. The registered design accepts that. The
  gate's job is to refuse promotion, not to measure precisely.

## Consequence for the run

Generation 2 proceeds under the registration. If it also goes
all-rejected, the pilot closes with a two-recipe,
six-candidate negative. That negative is considerably stronger
than Phase 2's alone. The result would not be "the batch was
too small." It would be "the recipe family's effect is a small
consistent negative, insensitive to batch scale." That is the
publishable result either way.

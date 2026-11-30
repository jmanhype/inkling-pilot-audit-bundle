# Phase 2.5 diagnosis addendum — what the bigger batch changed, and what it ruled out

Written 2026-11-28 after Phase 2.5 generation 1, while generation
2 runs. Companion to GEN-1-DIAGNOSIS.md (Phase 2). All numbers
measured from the runs' own artifacts (both phases' gate caches,
both persisted batches, run logs).

## The result being explained

Phase 2.5 generation 1, against base 27/64:
- g1s1.0: **25/64** (net −2; gained 5, lost 7; repetition 11)
- g1s0.6: **25/64** (net −2; gained 2, lost 4; repetition 14)

Identical totals to Phase 2's best candidates, under a batch with
24 frontier groups (vs 6), 192 datums (vs 36), and 12 optimizer
steps (vs 3).

## What the levers demonstrably did

- **Signal scale:** frontier groups 6 → 24, datums 36 → 192,
  steps 3 → 12. The batch lever engaged fully.
- **Suppression balance improved:** advantage mass went from
  11 positive / 25 negative samples (Phase 2 gen 1, ratio 0.44)
  to **86 / 106 (ratio 0.81)**. The update was still
  suppression-leaning, but roughly half as skewed.
- **The repetition penalty genuinely engaged:** 62 of 512 samples
  (12%) carried penalized rewards (−0.5 or 0.5). Its effect on
  gate repetition was split: s1.0 held at 11 (Phase 2: 13),
  s0.6 rose to 14 (Phase 2: 14).
- **Pool shape at scale:** of 64 groups of 8, 31 had zero
  positive-reward samples and 17 were saturated 8/8 — the pool is
  bimodal (always/never solved at temperature 1.0) even at the
  larger draw; the frontier is the minority stratum by structure,
  not by sampling bad luck.

## The finding underneath: a fragile five

Across all **six** candidates trained in this pilot (four in
Phase 2, two in Phase 2.5), the losses are not diffuse. Of the
base's 27 gate-correct problems, only 10 were ever lost by any
candidate — and **5 problems account for nearly all of it, each
lost by 4–6 of the 6 candidates** (one problem was lost by all
six). Gains, by contrast, scatter: 8 distinct problems were ever
gained, none consistently.

Interpretation: the base's gate score contains a small stratum of
*marginal* corrects — problems the base barely solves — and any
LoRA update of this family and size disturbs exactly that stratum,
while its genuine gains land inconsistently elsewhere. The net
−2 signature is the arithmetic of "fragile losses are systematic,
gains are lottery tickets."

## What generation 1 of Phase 2.5 ruled out

As *binding constraints* on the outcome, within this recipe
family:

- **Batch size / frontier count** (6 → 24 groups): no change.
- **Datum count and steps** (36 → 192, 3 → 12): no change.
- **Suppression skew** (ratio 0.44 → 0.81): no change.

And the cross-phase pattern is now the pilot's strongest
statistical statement: six candidates, six negative nets
(−2, −5, −3, −2, −2, −2). Candidates share the pool, gate, and
incumbent, so they are not fully independent draws — but sign
consistency across two batch scales and two reward shapes is not
what a zero-effect recipe produces. The effect is small and real:
**this recipe family, at free-tier scale, costs Inkling 2 Mini
about 2 problems on this gate.**

## What remains standing (not tested by either phase)

- **Frontier-only selection itself.** Every update in this pilot
  trained exclusively on borderline problems. An update that also
  anchored already-mastered behavior might protect the fragile
  stratum — a different recipe family, not a lever in either
  registration.
- **Learning rate / LoRA rank**, never varied independently
  (scales are relative multipliers on one base LR).
- **Gate resolution.** n=64 cannot certify effects smaller than
  ~±3 problems; the registered design accepts that — the gate's
  job is to refuse promotion, not to measure precisely.

## Consequence for the run

Generation 2 proceeds under the registration. If it also goes
all-rejected, the pilot closes with a two-recipe, six-candidate
negative that is considerably stronger than Phase 2's alone:
not "the batch was too small," but "the recipe family's effect
is a small consistent negative, insensitive to batch scale."
That is the publishable result either way.

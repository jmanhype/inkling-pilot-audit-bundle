# Generation 1 regression diagnosis. Inkling pilot Phase 2

Drafted 2026-11-28 while generations 2 to 4 ran. All numbers
come from the run's own artifacts: gate caches, the persisted
batch, the run log, and states. Nothing here is an estimate.

## The verdict, with the underlying records

Base (incumbent): 27/64 gate-correct, repetition 10.

- g1s1.0: 25/64, repetition 13. Rejected: no strict gain;
  frac 4→2, other 4→3; repetition over cap.
- g1s0.6: 22/64, repetition 14. Rejected: no strict gain;
  int 19→18, frac 4→1, other 4→3; repetition over cap.

Per-problem flips against base (gate records are row-aligned):

- s1.0 gained 3 (all int) and lost 5. Net −2 on 8 flips.
- s0.6 gained 3 (all int, the same gain pattern) and lost 8.
  Net −5 on 11 flips.
- Repetition: 6 problems (s1.0) and 7 problems (s0.6) became
  newly repetitive, and 3 were cured in both. This is the most
  consistent directional signal in the result.

## What the training batch actually was

- The run drew 32 groups. The correct-per-group histogram:
  16 groups solved 6/6, 10 groups solved 0/6, and only 6
  groups sat on the frontier (four at 1/6, one at 2/6, one at
  5/6). The draw is dominated by problems the base always or
  never solves at temperature 1.0.
- The entire update came from 36 samples of 6 problems, in
  3 optimizer steps per candidate.
- Advantage mass skews toward suppression: 25 samples carried
  negative advantage against 11 positive. In a 1/6 group, five
  samples move down for every one that moves up.
- Mean completion length ran about 2,800 to 3,000 tokens
  (rewarded 2,746, unrewarded 2,985). The length split means
  little.

## Hypotheses, ranked by support

H1. Signal starvation plus suppression dominance (best
supported). Six problems is not a curriculum. A 25:11
down-to-up advantage ratio means the update mostly teaches
"stop doing things like this" on the hardest slice of the
pool. Suppression generalizes sloppily. It plausibly explains
both the scattered losses and the repetition rise: long chains
that destabilize mid-generation fall into loops.

H2. The true effect is near zero, and the gate is reading
noise (supported, and not a defect). Net −2 on 8 flips sits
well inside paired-sample noise at n=64. Net −5 on 11 flips is
suggestive, not conclusive. The strict-gain gate exists to
refuse promotion on exactly this evidence shape. Under H2,
generation 1 says little about the recipe and much about the
gate working.

H3. Weakest-split fragility (supported as a component). Losses
concentrated in frac, the base's weakest split (4/15). s1.0
lost 2 of those 4. s0.6 lost 3 of 4. Whatever the update did,
it landed hardest where the model was already marginal.

H4. Learning rate too hot (weakened by the data). The gentler
scale did worse (22 against 25). If step magnitude were the
problem, 0.6 should sit between base and 1.0. It does not. The
failure sits in the update's direction and content, not its
size.

## What generations 2 to 4 will discriminate

Each remaining generation draws a fresh batch from the
unchanged base, so batch composition varies. The crashed
pre-hardening run drew 12/32 frontier groups; this draw had
6/32. The variance is large. If acceptance tracks frontier
count and advantage balance, H1 strengthens. If every
generation rejects with the same small churn regardless of
batch, H2 and H3 dominate. An acceptance at any point reframes
the story as intermittency, not regression.

## Levers recorded for a possible Phase 2.5 (not authorized)

1. More groups per batch (32 → 64+): more frontier problems,
   and suppression diluted across a broader slice.
2. A repetition penalty inside the training reward. Our
   grader's reward is binary. Repetition only zeroes a
   would-be-correct sample. It never distinguishes a
   repetitive wrong answer from a clean wrong one, while the
   gate punishes repetition separately.
3. Larger group size (6 → 8): smoother advantage estimates
   per problem.
4. More steps per generation once the batch is bigger. 3 steps
   on 36 datums is a nudge, not a training run.

No lever applies mid-run. Phase 2 finishes under its
registered rules either way.

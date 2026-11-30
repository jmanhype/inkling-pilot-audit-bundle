# Public write-up. Posted 2026-11-29

Status: drafted 2026-11-28. Numbers completed 2026-11-29.
Jay approved the re-cut 17-post thread. It posted on
@StraughterG on 2026-11-29 at 1:30 PM CT:
https://x.com/StraughterG/status/2127123125259079921
Post-posting verification found all 17 posts present, in
order, with exact text. Post 17's artifact line reads
"available on request." The thread itself published no bundle
link. A later reply under post 17 carries the link (see the
checklist below). Tone rules: report, don't dunk;
claim non-reproduction under our discipline, never refutation
of the original setup; every number below is from the pilot's
own artifacts.

## Title options

1. I tried to replicate the Inkling self-improvement result
   under a frozen gate. It didn't move — and the failure has a
   shape.
2. Six candidates, six rejections: what verified-reward RL
   actually did to Inkling 2 Mini at $0.
3. The fragile five: a small negative result about self-training
   small models, with receipts.

## Thread draft

**1.** A few days ago @Ex0byt posted that Inkling 2 Mini
improved itself 50.0% → 70.3% on blind math in four
self-verified generations, no teachers, no labels. I spent
today trying to replicate that — under the strictest
measurement discipline I could build. It did not replicate.
Here's exactly what happened.

**2.** The setup: frozen, hash-locked sets carved from
DeepScaleR before any training — a 64-problem gate, a
128-problem final test no training decision ever saw, disjoint
by construction. Baseline locked first: 32.8% on the test set,
27/64 on the gate. A pre-registered acceptance gate with a
per-split regression guard decided every promotion. Spend: $0.

**3.** Phase 1 of training: four candidates across two
generations. Gate scores: 25, 22, 24, 25 — against a base of
27. All rejected. The obvious suspect was signal starvation:
only 6 of 32 training problems were "frontier" (mixed
success), so the update was mostly learning what *not* to do.

**4.** So I pre-registered a second recipe before knowing the
first one's outcome — 5× the training signal, bigger groups, a
repetition penalty — and ran it. Generation 1: 25 and 25.
Generation 2: 25 and 26 — the 26 the closest any candidate
came, still short, and the run stopped under its own patience
rule. Total: 8 candidates, 8 rejections, zero promotions.

**5.** The interesting part isn't that it failed. It's *how*.
Across all 8 candidates, the losses concentrate in the
same 5 problems — each one dropped by nearly every candidate —
while the gains scatter randomly. The base model's score
contains a thin layer of answers it only *barely* knows, and
any update of this kind disturbs exactly that layer first.

**6.** What this rules out: it wasn't batch size, step count,
or update skew — I varied all three and the result didn't
move. What it doesn't rule out: the original claim on its own
setup (his gate and training data were never published), other
recipes, other models, more compute. One structural lever
neither of my recipes touched: both trained *only* on
borderline problems. Nothing ever reinforced what the model
already does right.

**7.** The machinery worked, for what it's worth: the gate
refused every promotion, the regression guard caught the split
collapses, and the run survived seven silent
infrastructure kills without a single corrupted measurement.
A gate that says no is doing its job.

**8.** Full artifacts — frozen sets, hashes, gate records,
diagnoses — [SLOT: link if published]. Negative results with
receipts are still results.

## Thread — RE-CUT to 280 (2026-11-29, Jay's tap)

17 posts. Each post is at most 280 weighted characters,
numbering included (max 226). The content is the draft above,
re-cut only. Asterisk emphasis is dropped, because X renders
it literally. Post 8's link slot uses "available on request."

1/17 A few days ago @Ex0byt posted that Inkling 2 Mini
improved itself 50.0% → 70.3% on blind math in four
self-verified generations, no teachers, no labels.

2/17 I spent today trying to replicate that — under the
strictest measurement discipline I could build. It did not
replicate. Here's exactly what happened.

3/17 The setup: frozen, hash-locked sets carved from
DeepScaleR before any training — a 64-problem gate, a
128-problem final test no training decision ever saw,
disjoint by construction.

4/17 Baseline locked first: 32.8% on the test set, 27/64 on
the gate. A pre-registered acceptance gate with a per-split
regression guard decided every promotion. Spend: $0.

5/17 First training recipe: four candidates across two
generations. Gate scores: 25, 22, 24, 25 — against a base of
27. All rejected.

6/17 The obvious suspect was signal starvation: only 6 of 32
training problems were "frontier" (mixed success), so the
update was mostly learning what not to do.

7/17 So I pre-registered a second recipe before knowing the
first one's outcome — 5× the training signal, bigger groups,
a repetition penalty — and ran it.

8/17 Generation 1: 25 and 25. Generation 2: 25 and 26 — the
26 the closest any candidate came, still short, and the run
stopped under its own patience rule.

9/17 Total: 8 candidates, 8 rejections, zero promotions.

10/17 The interesting part isn't that it failed. It's how.
Across all 8 candidates, the losses concentrate in the same
5 problems — each one dropped by nearly every candidate —
while the gains scatter randomly.

11/17 The base model's score contains a thin layer of
answers it only barely knows, and any update of this kind
disturbs exactly that layer first.

12/17 What this rules out: it wasn't batch size, step count,
or update skew — I varied all three and the result didn't
move.

13/17 What it doesn't rule out: the original claim on its own
setup (his gate and training data were never published),
other recipes, other models, more compute.

14/17 One structural lever neither of my recipes touched:
both trained only on borderline problems. Nothing ever
reinforced what the model already does right.

15/17 The machinery worked, for what it's worth: the gate
refused every promotion, the regression guard caught the
split collapses, and the run survived seven silent
infrastructure kills without a single corrupted measurement.

16/17 A gate that says no is doing its job.

17/17 Full artifacts — frozen sets, hashes, gate records,
diagnoses — available on request. Negative results with
receipts are still results.

## Request reply. Drafted 2026-11-29 (for when someone asks)

Public reply under the thread, link version (Jay approved a
public link 2026-11-29):

> Here it is — full bundle: frozen sets + hashes, the
> grader, every gate record, run logs, both diagnoses.
> Start with AUDIT-BUNDLE-INDEX.md; it maps everything.
> Zip (49 MB): https://muse.ai/files/564669536739881/1176766814929672/3ongbzhcg3sa73f605ssxcgv/inkling-pilot-audit-bundle-2026-11-29.zip

Link expires 2026-12-01 21:04 UTC (Muse storage). If a
request comes after that, re-upload the zip (seconds) and
swap the link before you reply. The DM version below still
works for direct sends.

DM message that carries the file:

> Here's the audit bundle from the Inkling thread —
> everything behind the numbers: frozen sets and hashes,
> the grader, all 8 gate records, run logs, both
> diagnoses, and the synthesis. Start with
> AUDIT-BUNDLE-INDEX.md at the root; it maps the whole
> thing. Zip SHA-256:
> 970883bc8d6abccbc0a8c8f64384b4934aeaf57e38a1e6f0283be04a6aa2b0b3
> if you want to verify your copy. Happy to answer
> questions on any of it.

## One-paragraph version (for a single post / reply context)

I attempted a disciplined replication of the Inkling 2 Mini
self-improvement claim: frozen hash-locked sets, a locked
baseline (32.8%), a pre-registered gate with a regression
guard, $0 spent. Across two recipes and 8 gated
candidates, none beat the base model; the consistent effect
was a small negative (~−2/64), driven by a fragile stratum of
marginal correct answers that any update disturbs. Batch
scaling 5× changed nothing. Non-reproduction under our
discipline — not a refutation of the original setup.

## Before this can post

- [x] Phase 2.5 generation 2 verdict + final outcome recorded.
- [x] Slots filled from PILOT-SYNTHESIS.md §5–§7.
- [x] GitHub/HF check 2026-11-29: repo untouched since the
      initial commit, data/ still unpublished, model unchanged.
- [x] @Ex0byt X read completed 2026-11-29 through the MacBook
      over Tailscale. The cloud browser was 403-blocked
      site-wide, and the Chrome extension pairing never
      registered. His profile's
      recent timeline shows the 2026-11-26 RSI post as the
      newest item, with the four posts beneath it dated
      Nov 23–25: no follow-up, correction, or data release
      posted since. Replies tab read 2026-11-29 via Jay's
      Chrome: he replied in the RSI thread Nov 26–28 (18
      replies reviewed, Nov 25–28), including a one-line
      held-out defense ("the gains are on locked, held-out
      test slices that were never used for generation or
      gating," Nov 27). But no reply promised or announced
      a data release, and none corrected anything. Most
      recent reply of any kind: Nov 28, 3:38 PM; nothing on
      Nov 29 as of the read. Consistent with GitHub (no new
      commits) and HF (model untouched).
- [x] Jay's exact-text approval of the final version
      (17-post re-cut, approved 2026-11-29).
- [x] Posted on @StraughterG 2026-11-29. Artifact bundle
      NOT publicly linked (post 17: "available on request").
- [x] Audit-bundle index built 2026-11-29:
      `AUDIT-BUNDLE-INDEX.md` at the project root. Full
      artifact map with hashes re-verified against the frozen
      manifest, ready to hand to anyone who asks.
- [x] Bundle zipped 2026-11-29:
      `inkling-pilot-audit-bundle-2026-11-29.zip` (75 files,
      49.3 MB, integrity-tested; SHA-256
      970883bc8d6abccbc0a8c8f64384b4934aeaf57e38a1e6f0283be04a6aa2b0b3).
      Excludes the venv and pycache; credential scan clean.
- [x] STE80 style pass on all bundle docs 2026-11-29
      (Jay's tap): prose only, no fact or number changed
      (token-level check, all matched). Pre-pass originals
      preserved in `pre-ste80-originals/` and disclosed in
      the index. Bundle rebuilt: 87 files, 49.4 MB,
      integrity-tested; SHA-256
      89f21191cbe2832cfbcde26015fb697de41ade1c20901da1238633c4710c1111.
      This rebuilt zip supersedes the first zip above.
- [x] Public link created 2026-11-29 (Jay's tap):
      https://muse.ai/files/564669536739881/1176766814929672/3ongbzhcg3sa73f605ssxcgv/inkling-pilot-audit-bundle-2026-11-29.zip
      Expires 2026-12-01 21:04 UTC. Anyone with the link can
      download it.
- [x] Bundle link posted as a reply under post 17
      (Jay's tap, 2026-11-29 15:07 CT):
      https://x.com/StraughterG/status/2127147340612202762
      Post 17 itself:
      https://x.com/StraughterG/status/2127123163406303714
      Note: the download link inside that reply dies
      2026-12-01 21:04 UTC; the reply text stays. A fresh
      upload + a new reply (or an edit, if available) is the
      refresh path.

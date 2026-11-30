# Inkling pilot. Audit bundle index

This index maps the audit bundle for the Inkling 2 Mini
free-tier pilot. Jay ran the pilot in November 2026. It tested
a public claim: that verified-reward RL improves Inkling 2
Mini on math with gold answers.

Result: negative. The pilot locked a baseline first. It then
ran 8 gated training candidates across two recipes. The gate
rejected all 8. No adapter exists. The pilot spent $0.

Public write-up (17 posts, posted 2026-11-29):
https://x.com/StraughterG/status/2127123125259079921
Post 17 offers these artifacts on request. This bundle answers
that offer.

## Read in this order

1. `PILOT-SYNTHESIS.md`. The whole pilot on a few pages: the
   claim, the design, the locked baseline, both phases, the
   cross-phase evidence, the verdict, and the scope limits.
2. `PUBLIC-WRITEUP-SKELETON.md`. The posted thread text, the
   claim checks behind it, and the posting record.
3. The phase reports, if you want the full record:
   `PHASE-0-REPORT.md` (setup, frozen sets, baseline),
   `PHASE-2-REPORT.md`, and `PHASE-2.5-REPORT.md`.
4. The diagnoses, if you want the mechanism:
   `GEN-1-DIAGNOSIS.md` and
   `PHASE-2.5-DIAGNOSIS-ADDENDUM.md` (the fragile-five
   finding).
5. `PHASE-2.5-PREREGISTRATION.md`. Jay froze the second
   recipe's lever set before Phase 2's outcome was known.

## The baseline record

- `runs/phase1-baseline/summary.json` and `results.jsonl`:
  128 problems, greedy, zero-shot. Accuracy 32.81% (42/128).
  Splits: int 41.33% (31/75), frac 24.24% (8/33), other 15.00%
  (3/20). Completion 1.0. Repetition 19.53%.
- `harness/baseline_eval.py`: the runner. It writes records
  incrementally and resumes after a stop.

## The gate record

- Phase 2: `runs/phase2/run_log.json` (verdicts),
  `outcome.json` (stopped_patience, final_tag base),
  `gate_*.json` (per-candidate gate tallies),
  `batch_gen1.json` and `batch_gen2.json` (the persisted
  training batches), `states.json` (candidate state paths).
- Phase 2.5: the same file set under `runs/phase25/`, plus
  `config.json` (the effective lever config).
- `harness/gate.py`: the acceptance gate. Pure local logic.
- `harness/train_loop.py`: the training loop.
- Phase 3 never ran. No candidate won acceptance, so no
  adapter faced the final eval. The Phase 3 registry file
  does not exist. `harness/phase3_eval.py` and
  `PHASE-3-RUNNER.md` describe the runner that waited.

## The frozen sets and the grader

- `sets/MANIFEST.json`: seed, split rule, and SHA-256 for
  each set.
- `sets/eval128.jsonl` (128), `sets/gate64.jsonl` (64),
  `sets/train_pool.jsonl` (39,024).
- `data/deepscaler_train.parquet`: the source dataset file.
- `harness/grader.py`: the grader. Stdlib only. Binary
  reward.
- `harness/freeze_sets.py`: the freeze script.
- `assets/inkling-2-mini-tokenizer/`: the tokenizer files.
  The baseline used them through the tml_v0 renderer.

## Integrity block

Frozen artifacts (SHA-256, verified 2026-11-29 against
`sets/MANIFEST.json`):

| Artifact | SHA-256 |
|---|---|
| eval128.jsonl | 863818146f604a4b01b8a0e0d145698834558c9fc47f9ab8e684ab706bcca150 |
| gate64.jsonl | 519d5af4c28700ec6001d3a1b85eaa6b46dfe779fc3658303ce02a37e15cabf0 |
| train_pool.jsonl | b8ccc062b23f517b4223584bdff43dcbd1dd41600828b13518b309636913dee4 |
| grader.py | c8ea522f9c030d96746f1902e9af1c01bc9a7217cd715f426b50405f681bd410 |
| deepscaler_train.parquet | d369193579a6474d905fd115cd24fee671b58eab6dbd41fad9540863cb27c67d |
| sets/MANIFEST.json | c5ba43c14d6286560eff84319cebedfa0327245870d92b19705e67e9ff1568a6 |

Documents (SHA-256). These hashes cover the current text,
after the 2026-11-29 style pass. See the disclosure below.

| Document | SHA-256 |
|---|---|
| PILOT-SYNTHESIS.md | b479559eb54b5010a9bed0f07fe0d59b4077bc823c398a7cebd02d3c3df09757 |
| PHASE-0-REPORT.md | de3ea166546d2ede471b52d295693e0d93305f90d8c3c286bf8726721f7324f2 |
| PHASE-2-REPORT.md | 07fb8195e3334e9bfc6c4edc82a68f78a44e77f76539f1c0ce354d6fff5e5063 |
| PHASE-2.5-REPORT.md | 34027483f84184b5351714599da82eaa22d5d890522c9d1b25ffd5e90f0b3473 |
| GEN-1-DIAGNOSIS.md | 4ade50d53fb39d14d9c840771822ab33716b2b83a02f22358d87b2a0a7d1d556 |
| PHASE-2.5-DIAGNOSIS-ADDENDUM.md | 8d6a436acd46157673ba35544d6b4cdf0db3e8318410d6ac1b47c58b2d690989 |
| PHASE-2.5-PREREGISTRATION.md | 318b1b7af50ec00b239ee6b1368fead357aac8f29f6d9371391005f70869bbdf |
| PUBLIC-WRITEUP-SKELETON.md | 239c588e7abf4def2aa4d9f201bcbc1924fd4f3ceda055a85b62898390e2ff76 |
| PHASE-2-SKELETON.md | 494766e9819684fc8613a6428065ef9cb2f40a65b05fe57a5ab4aca4ba1b9773 |
| PHASE-3-RUNNER.md | 78d270214cad2b0f99a36fcf8ca13fbf9b9cc6f2459119a8f12b4b56e8b080ea |

Code (SHA-256):

| File | SHA-256 |
|---|---|
| harness/gate.py | 4af0debdd35d14eccce04f721add92348924c06c5233a7696878be84bd9ef7c3 |
| harness/baseline_eval.py | bb281de04651e3e1e190c8fa81b2598f720cae9b79718cc47de18d9ef0818bb9 |
| harness/train_loop.py | a59fca360c8f74b7a80c48bbe2e9ec2238be7ce4452e5bae4fd32147dcc9bed6 |
| harness/phase3_eval.py | 3a83cf21d21025fd69209fe1ac0cd5c649aeb4d513329bb1a02c6b4ac43a205d |
| harness/freeze_sets.py | ea6c320b245f4671d56cf199063bf6c41c0e75364fa328e47351ce89aacfcc80 |

Tests on disk: grader 18/18, gate 8/8, Phase 3 runner 11/11,
plus the datum and lever test files under `harness/`.

## Style pass disclosure (2026-11-29)

Jay ordered a style pass on these documents after the pilot
closed. The pass used the STE80 humanizer skill (Dodaios,
v4.0.0): it removes AI-writing tells and rebuilds sentences
toward Simplified Technical English. Scope and limits:

- The pass changed prose only. It changed no fact, number,
  date, name, verdict, lever, or term.
- It did not touch the frozen sets, the grader, any code, any
  run record under `runs/`, or the manifest.
- It did not touch quoted text. The posted thread text inside
  `PUBLIC-WRITEUP-SKELETON.md` stands exactly as posted.
- A token-level check compared every number and hash in each
  document before and after the pass. All matched.
- The pre-pass originals sit in `pre-ste80-originals/` inside
  this bundle, with the hashes below. Any reader can diff
  them against the current text.

Pre-pass originals (SHA-256):

| Document | SHA-256 |
|---|---|
| AUDIT-BUNDLE-INDEX.md | 9fb7a1734d9db6b48e9419267dbeaee151c03c834cf9725b45404b1b896cd85d |
| GEN-1-DIAGNOSIS.md | 52de3e95c3e35f2d955bc29a7bcb8392d2d50a6768f273c102c872f6e908a824 |
| PHASE-0-REPORT.md | df2337ee0a8ec4775783bd867a6e96f0a9bf07cc5c326d38561456298e3ad64a |
| PHASE-2-REPORT.md | a7e5f0182fa783fe82ecc2c0f89bd3ca3b7010038f280de7a6bd8e020c23ebee |
| PHASE-2-SKELETON.md | 2329dca3344fce6fa02dbbd72a3c12b3d6a4e054f73605a0a1de9eecfb204c70 |
| PHASE-2.5-DIAGNOSIS-ADDENDUM.md | 3de66d4e88a42ecb8515fc9c06eec05320fedea4abcec17fa539fa31fa0b2871 |
| PHASE-2.5-PREREGISTRATION.md | 49a335717811e64abf40479aeab89ecbb8b998ddcba86698ef5bc3ba8a6afb13 |
| PHASE-2.5-REPORT.md | b1b592647188708316907adf87adc08d412609c5f741169c40590f1f191c688b |
| PHASE-3-RUNNER.md | 968a874de4dbb240f32ce849997424bfa3dddf1c770ac96990c82fd873842ab6 |
| PILOT-SYNTHESIS.md | 445c92c5db5591331cc64a01be894adebd84c4ca8ab49c208b9b1b887eabf889 |
| PUBLIC-WRITEUP-SKELETON.md | db8f82c9db095dfbd72d90c7b7b6390c6cfcc2099f44b9cadd4e227e8c9297b5 |

One note on the pre-registration: its registered text
received the same prose-only pass. Its terms did not change.
The original above proves the registered wording.

## Limits, stated plainly

- The pilot tested one recipe family on one model and one
  pool, at free-tier scale. It does not judge other recipes,
  other models, or larger compute.
- It does not refute the original claim. The original setup's
  gate and training data were never published, so no one can
  check them against this bundle. As of 2026-11-29 they remain
  unpublished.
- No adapter exists to share. The gate rejected every
  candidate, so no trained weights came out of this pilot.

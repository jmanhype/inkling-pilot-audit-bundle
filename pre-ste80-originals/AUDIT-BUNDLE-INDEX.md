# Inkling Pilot — Audit Bundle Index

Everything behind the public write-up, in one map. If you were
sent this bundle, this file is the entry point.

**Public write-up (17-post thread, @StraughterG, 2026-11-29):**
https://x.com/StraughterG/status/2127123125259079921

## What was tested

@Ex0byt's public claim (2026-11-26) that Inkling 2 Mini
(Thinking Machines) recursively self-improved on local GPUs
with no external teachers or labeled data — blind math
50.0% → 70.3% in 4 self-verified generations. This pilot
attempted a disciplined replication on Tinker's free tier:
frozen hash-locked sets, a baseline locked before any
training, a pre-registered acceptance gate with a per-split
regression guard, $0 spent.

## The result

Negative. Two training recipes, 8 gated candidates, 8
rejections, zero promotions. Every candidate scored a few
problems below the base model on the 64-problem gate
(nets −2, −5, −3, −2 in Phase 2; −2, −2, −2, −1 in
Phase 2.5). Both runs stopped under their own pre-registered
patience rule with the base model still incumbent. The losses
concentrate in 5 of the base's 27 gate-correct problems (the
"fragile five"); a 5.3× increase in training signal changed
nothing. This is non-reproduction under this discipline — not
a refutation of the original claim on its own setup, whose
gate and training data were never published.

## Reading order

1. `PILOT-SYNTHESIS.md` — the final synthesis and verdict.
2. `PUBLIC-WRITEUP-SKELETON.md` — the write-up as posted
   (despite the filename, this is the posted version).
3. `PHASE-0-REPORT.md` — setup, freeze, baseline, and the
   phase-result addenda appended during the runs.
4. `PHASE-2-REPORT.md`, `PHASE-2.5-REPORT.md` — per-phase
   results, candidate by candidate.
5. `GEN-1-DIAGNOSIS.md`, `PHASE-2.5-DIAGNOSIS-ADDENDUM.md` —
   why the candidates regressed, from the run artifacts.
6. `PHASE-2.5-PREREGISTRATION.md` — the second recipe's
   levers, frozen before Phase 2's outcome was known.

## Integrity block — frozen artifacts

Frozen 2026-11-28, seed `inkling-pilot-freeze-2026-11-28`.
Hashes below were re-verified against `sets/MANIFEST.json`
on 2026-11-29 and match.

| Artifact | SHA-256 |
|---|---|
| `sets/eval128.jsonl` (128 problems: int 75 / frac 33 / other 20) | `863818146f604a4b01b8a0e0d145698834558c9fc47f9ab8e684ab706bcca150` |
| `sets/gate64.jsonl` (64: int 40 / frac 15 / other 9) | `519d5af4c28700ec6001d3a1b85eaa6b46dfe779fc3658303ce02a37e15cabf0` |
| `sets/train_pool.jsonl` (39,024) | `b8ccc062b23f517b4223584bdff43dcbd1dd41600828b13518b309636913dee4` |
| `harness/grader.py` (frozen grader) | `c8ea522f9c030d96746f1902e9af1c01bc9a7217cd715f426b50405f681bd410` |
| `data/deepscaler_train.parquet` (source) | `d369193579a6474d905fd115cd24fee671b58eab6dbd41fad9540863cb27c67d` |

Source: `agentica-org/DeepScaleR-Preview-Dataset` (train
split), 40,315 rows → 39,216 unique problems after dedupe;
171 problems whose duplicates disagreed on the gold answer
were dropped before the carve. The three sets are pairwise
disjoint by problem text. Splits are by answer form
(int / frac / other) because the dataset has no category
field. Verify any file with `sha256sum <file>` against this
table and `sets/MANIFEST.json`.

## The baseline (locked before training)

`runs/phase1-baseline/` — `summary.json` + per-problem
`results.jsonl`. Model `thinkingmachines/Inkling-2-Mini:peft:65536:free`,
greedy, zero-shot, renderer `tml_v0`, max 4096 tokens.

- Overall: **32.81% (42/128)**, 0 errors, completion 1.0
- int 41.33% (31/75) · frac 24.24% (8/33) · other 15.00% (3/20)
- Repetition rate 19.53% (25/128)
- Gate-set base score: **27/64** (`runs/phase2/gate_base.json`)

## Gate records — every candidate, every verdict

`runs/phase2/` and `runs/phase25/`, one JSON per evaluation:

- `gate_base.json` — the incumbent bar (27/64), byte-identical
  in both run directories.
- `gate_g1s1.0.json`, `gate_g1s0.6.json`, `gate_g2s1.0.json`,
  `gate_g2s0.6.json` — per-candidate tallies and verdicts.
- `run_log.json` — the full generation-by-generation record.
- `outcome.json` — both phases: `stopped_patience`,
  `final_tag: base`.
- `batch_gen1.json`, `batch_gen2.json` — the persisted
  training batches (graded groups) each generation trained on.
- `config.json` (phase25) — the effective lever configuration.

## Code

All under `harness/`:

- `grader.py` — the frozen grader (binary reward: 1.0 iff
  correct + completed + non-repeating). Tests:
  `test_grader.py`, 18/18.
- `freeze_sets.py` — the freeze that produced the sets above.
- `gate.py` — the acceptance gate (strict gain, zero-drop
  per split, repetition cap). Tests: `test_gate.py`, 8/8.
- `baseline_eval.py` — the baseline runner (greedy,
  resumable, hash pre-flight).
- `train_loop.py` — the gated training loop used by both
  phases (Phase 2.5 levers are env-selected; defaults are
  Phase 2 values). Tests: `test_train_loop.py`,
  `test_phase25_levers.py` (6/6).
- `phase3_eval.py` — the final-eval runner. **Never run:**
  no candidate was ever accepted, so no adapter was ever
  evaluated on eval128; its one-eval-per-adapter registry
  file does not exist. See `PHASE-3-RUNNER.md`.

## Document hashes (as of 2026-11-29)

| File | SHA-256 |
|---|---|
| `PILOT-SYNTHESIS.md` | `445c92c5db5591331cc64a01be894adebd84c4ca8ab49c208b9b1b887eabf889` |
| `PHASE-0-REPORT.md` | `df2337ee0a8ec4775783bd867a6e96f0a9bf07cc5c326d38561456298e3ad64a` |
| `PHASE-2-REPORT.md` | `a7e5f0182fa783fe82ecc2c0f89bd3ca3b7010038f280de7a6bd8e020c23ebee` |
| `PHASE-2.5-REPORT.md` | `b1b592647188708316907adf87adc08d412609c5f741169c40590f1f191c688b` |
| `PHASE-2.5-PREREGISTRATION.md` | `49a335717811e64abf40479aeab89ecbb8b998ddcba86698ef5bc3ba8a6afb13` |
| `GEN-1-DIAGNOSIS.md` | `52de3e95c3e35f2d955bc29a7bcb8392d2d50a6768f273c102c872f6e908a824` |
| `PHASE-2.5-DIAGNOSIS-ADDENDUM.md` | `3de66d4e88a42ecb8515fc9c06eec05320fedea4abcec17fa539fa31fa0b2871` |
| `PUBLIC-WRITEUP-SKELETON.md` | `38625f808ab5def7b8df0bde38dd16b098ca1f904b952060e0c5952f5174a955` |
| `harness/gate.py` | `4af0debdd35d14eccce04f721add92348924c06c5233a7696878be84bd9ef7c3` |
| `harness/train_loop.py` | `a59fca360c8f74b7a80c48bbe2e9ec2238be7ce4452e5bae4fd32147dcc9bed6` |
| `harness/baseline_eval.py` | `bb281de04651e3e1e190c8fa81b2598f720cae9b79718cc47de18d9ef0818bb9` |
| `harness/phase3_eval.py` | `3a83cf21d21025fd69209fe1ac0cd5c649aeb4d513329bb1a02c6b4ac43a205d` |
| `harness/freeze_sets.py` | `ea6c320b245f4671d56cf199063bf6c41c0e75364fa328e47351ce89aacfcc80` |

## Notes and limits

- **No adapter exists to share.** No generation was ever
  accepted, so there are no promoted weights. (One early
  candidate's server-side training state was deliberately
  unregistered before the hardened relaunch — see
  `PHASE-2-REPORT.md` — and was never gated or exported.)
- The runs survived 7 silent infrastructure kills via
  incremental persistence; the records above are complete
  despite them.
- The comparison target's own gate/training data
  (`gate_math.jsonl`, `train_math.jsonl`) were still
  unpublished as of 2026-11-29 — checked on GitHub, Hugging
  Face, and the author's X posts and replies.
- Total spend: **$0** (Tinker free tier, free model only).

Index built 2026-11-29. Project home: `~/workspace/inkling-pilot/`.

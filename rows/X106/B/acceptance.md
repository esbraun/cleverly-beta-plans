# X106 B acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`).
Evidence: [`evidence/2026-11-14/`](evidence/2026-11-14/README.md), summary in its `summary.txt`.

```text
Component / public entry point / owner:
  B1 bitwise draw blocks and B2 max_memory_bytes preflight, in cleverly.targeting_curves
  (half_sample_draws, control_values, targeting_fit), reached by
  IdentifiedEffect.targeting_curve and EffectCurveResult.diagnostics.targeting_curve.
  Owner: X106 part B thread ("Batch targeting curves to cut memory").
Baseline revision / candidate revision / evidence directory:
  1e6b8c8d / 755a13e6 (branch claude/project-thread-a6443y) / rows/X106/B/evidence/2026-11-14
Claim: optimization acceptance
Mode: B1 equivalent implementation (bitwise); B2 guard
Scope: external route n = 10k, 100k (paired), 300k and 1m (candidate only; baseline source
  bound 14.4 GB and 48 GB of masks); single paired cells at 100k: compare= (two scores),
  paired=False control, clusters of 10 (U = 10k), a 20-value tied score, the split route;
  10k: the four mutation controls on two scores. LinearRegression / LogisticRegression,
  default folds, 2,000 draws, default grid, groups=5, seed 0. No default changed.
Plan/design review: comparison-plan.md rev 1 -> design-review.md (Opus medium; B1 REVISE,
  B2 REVISE, 16 findings, all adopted in rev 2); implementation-review.md (Opus medium; READY
  after fixes, 10 findings, all fixed); rev 3 records the implementation changes (section 9).
Measurement: fresh subprocess per run, pairs alternating first arm, stages imports / fixture /
  curve / control; whole-process peak = ru_maxrss; stage memory = VmHWM after clear_refs minus
  stage-start RSS (incremental peak); uncertainty = t interval on paired log ratios; pilot of 5
  pairs per size set n = 7 at both sizes by the count rule (s_80 = 0.023 peak, 0.105 wall at
  100k; 0.110 wall, 0.0014 stage memory at 10k).
Acceptance limits: P100 peak baseline/candidate lower bound >= 2; P100 curve wall
  candidate/baseline upper <= 1.15; P10 wall upper <= 1.10 (0.05 s floor); P10 stage memory
  upper <= 1.05 (20 MiB floor); P300/P1m peak <= own fit-only peak + 1 GiB and curve stage
  within 30 / 90 min; byte-identical outputs in every equality cell.
Results (all 64 runs completed, none retried):
  P100 peak: baseline/candidate 12.21 [11.97, 12.45]  (4.86 GiB -> 0.39 GiB)       PASS
  P100 curve wall: candidate/baseline 0.577 [0.562, 0.592]  (about 35 s -> 23 s)    PASS
  P10 wall: 0.779 [0.737, 0.824]                                                   PASS
  P10 stage memory: 0.138 [0.138, 0.139]  (473 MiB -> 65 MiB)                      PASS
  P100 stage memory (reported): 0.030  (4.6 GiB -> 138 MiB)
  P300 candidate: curve 73 s, peak 689 MiB = fit-only 687 MiB                      PASS
  P1m candidate: curve 262 s, peak 1,716 MiB = fit-only 1,716 MiB                  PASS
    (new capacity: the baseline needs 48 GB of masks at 1m; no runtime ratio there)
  Single cells, baseline -> candidate (curve s, peak MiB): compare 61 -> 38, 4,886 -> 498;
    unpaired control 72 -> 43 s, 6,653 -> 372; clusters 23 -> 17, 836 -> 409; tied 20 -> 9,
    4,861 -> 392; split 34 -> 27, 2,659 -> 400; mutation controls at 10k all faster.
  Public-call effect versus kernel: the gain is the whole public call (fit included); the
    half-sample stage no longer raises the process peak above the ATE fit's at 300k and 1m.
Semantics: every reported column, the critical value and every control_values output
  byte-identical (float.hex) between arms in all 30 run pairs (10 pilot, 14 acceptance,
  6 single cells). Fast-suite witnesses: oracle equality over 6 shapes x 6 routes x 4 block
  sizes and at 1k/10k/100k, key ties, stable-sort and restarted-generator mutation controls,
  key-stream pin, half-sample law, byte model within its factor at both block extremes on
  NumPy 2.4.6 and 2.5.4, refusal one byte short / one-draw blocks one byte over, mutation
  controls that drop a draw term and a held term, facade preflight before any fit and its
  dimensions, CI memory guard (5k units, 2,000 draws < 100 MB; baseline 405 MB).
  Study impact: bitwise, so the targeting-curves study (and its oracle and pilot modules)
  moves nothing and is not regenerated; the guard's prediction for its largest call
  (20,000 rows, 1,000 draws) is a few MB.
Library/native decision: NumPy only; argpartition, stable argsort, permutation/choice
  rejected (tie order, RNG consumption); no native code.
Verdict per component: B1 READY; B2 READY.
Rollback / follow-up owner, trigger and next checkpoint: revert the cleverly-tmle PR (the
  change is confined to targeting_curves.py, utils/memory.py and the two facades). After merge
  this thread reruns P100 once on main. Trigger for follow-up: any later NumPy release that
  breaks the byte-model witness (factor or under-prediction) recalibrates the constants.
```

## Post-merge check on main (2026-11-14 21:5x)

cleverly-tmle #682 merged (476c8d8d, 6e64777a). One P100 run on main e973c0a7
(`evidence/2026-11-14/main-rerun/`): exit 0, CSV byte-identical to the candidate's
acceptance runs (`raw/acc100k-0_cand.csv`), whole-process peak 370 MiB, curve stage 21.5 s.
No follow-up needed.

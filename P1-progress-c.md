# P1 PR-c progress log (EP rule learner)

Worktree `/home/user/cleverly-tmle-prc`, local branch `p1-prc` from PR-b's `e176ae0b`. Not pushed.

## Built (core)

- `ep.py`: shared core `nuisance_pieces`, `curve_from_pieces`, `sieve_member`, `size_refusal`,
  public `refit_seed`; EPEstimator uses them (EP tests unchanged and passing).
- `effect_modification.ModifierReader` (modifier columns from covariate rows, categoricals rebuilt).
- `_rule_learners`: `EPRuleRecord`; `FoldRule.reader`/`.ep`; `fit_fold_rule(..., modifiers, sieve,
  alpha)` ep branch; `ep_fold_curve` (fixed/schedule/CV over inner folds, size step refits
  nuisances on each inner training fold via `_size_step_nuisance`).
- `learned.py`: `loss="ep"`, `modifiers=`, `sieve=`, declaration refusals, R6, R10 (d2, j2 texts),
  R12, sieve check before any learner (domain, levels, collinear, size above family), weighted
  final learner refusal; describe texts; freeze keeps modifiers/sieve.
- `study.py` expression text for ep; C3 sentence in `targets/builtin.py`; vocabulary
  `rule_learner_ep`; `_support.py` in-sample family for an ep rule without learner.
- No support rows (precedent of PR-a/PR-b): ep fits read experimental until the study runs.

## Tests

- `tests/unit/test_learned_rule_ep.py` (51): declaration, refusals before learners, W-c1 exact law
  + 5 mutations, W-c2 outer locality + mutation, W-c3 inner locality + mutation, weights at
  every level, final learner, clusters, in-sample, harness L4, control, persistence, study route.

## Study

- Declared `learned-rule-ep` (not registered): `tests/studies/learned_rule_ep.py`,
  `_learned_rule_ep_law.py`, `learned_rule_ep_properties.py`, driver
  `tests/canonical/learned_rule_ep/regenerate.py` (red-cell readings in its docstring, written
  before the pilot summary was read), README with the sizing and cost.
- Pilot (`learned_rule_ep_pilot.py`, PILOT_RECORD seed 20261131, streams se_ratio_pilot[_folds]),
  5.5 CPU-h. Summary `tests/studies/learned_rule_ep_pilot.csv`:
  nonexc 4k (2000) SE 0.970, oracle 0.969, cov 0.9365, bias -0.021; misspec 4k (600) 0.990 /
  0.963; optimal 4k (600) 0.999 / 0.957; primary 2k (300) 0.943 / 0.930; control 2k (60) cov
  0.017.
- Sizing: 0.970 - 0.0169 = 0.953 < 0.96 -> R = 7,200, T49 rows stay experimental (plan 5.5).
  Point pass at pilot values >= 0.97 per cell; assurance over pilot error 0.74 / 0.81 / 0.85
  (below 0.9 target); primary floor 0.99 point, 0.77 assurance; control >= 0.999.
- Seed moved to 20261481 (R = 7,200 made 20261231 collide with another study's sample seeds).
- Cost about 83 CPU-h, 21 h wall on 4 cores; one run (2k replicate about 8 s vs plan 7 s).
- Design test `tests/unit/test_learned_rule_ep_design.py` (15 tests).
- Docs: anchors fixed to `#learned-rules`; roadmap and reference record the pilot reading.
- Commits 3e436472, 954a1dee, e5871cec, 462374e2, 75d67b4c, e488ef7d.

## Rev 2.6 (maintainer chose: pilot larger n, redeclare)

- Size pilot `tests/studies/learned_rule_ep_size_pilot.py` (streams se_ratio_size_pilot_1[_folds],
  resumable, paired limit-rule fit), about 10 CPU-h; CSV committed (9a419a75).
- 16k: nonexc SE 0.997 (cov 0.953), misspec 1.011 (0.942), optimal 1.009 (0.955), 1,400 each;
  8k nonexc 1.018 (600). Excess 0.13 / 0.065 / -0.026 / -0.007 at 2k/4k/8k/16k.
- Redeclared (a8c62c1c): CALIBRATION_N 16,000, R 7,200 (rule gives 4,800; misspec assurance 0.85
  there), T49_ADMITTED True, seed 20261481. Assurance at 7,200 unpaired 0.965/0.917/0.953,
  paired 1.000/0.972/0.996. Cost about 112 CPU-h.
- Plan amended (rev 2.6 section at the end of P1-plan.md); runner brief updated.

## Review fixes (P1-impl-review-c, P1-design-review-c) — 2026-11-06

Commits on p1-prc, pushed to origin claude/p1-prc (new branch, no force, no PR), head d7874b62:
- c8e25b34 Witness the EP size step and read a schedule at each fold size (impl M1, m1, m2, m3
  doc, m6, m7, nits)
- d4439c21 Name the EP limit as the largest default member's span (impl M2)
- d7874b62 Fit the limit rule on each calibration draw and declare its reading (design S1-S5,
  B1 earlier, m4, m5, nits)

Roadmap deviation (impl m8): plan 1.6 says P1 leaves the roadmap at PR-c; it stays, because the
refusals still route to it and the learned-rule-ep run has not happened. P1 leaves when the
studies run; the coordinator reserves the successor ID. Recorded in plan rev 2.7.

Checks with the worktree hash-checked before and after (unchanged): targeted pytest 4267 + 3582
passed, docs runtime -k estimands 2 passed, ruff check/format clean, mypy clean (198 files),
tests.prose 0 undecided (ledger unchanged), sphinx offline 319 warnings, all intersphinx.
Cap-2 property smoke with the paired fit and summarize_properties ran (exceptional reading = smoke
label; limit columns finite on calibration rows).

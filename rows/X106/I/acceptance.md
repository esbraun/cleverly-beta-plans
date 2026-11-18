# X106 I acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`).
Evidence: [`evidence/2026-11-18/`](evidence/2026-11-18/README.md), verdicts in its
`verdicts.json`; witness and bitwise evidence in [`implementation-review.md`](implementation-review.md).

```text
Component / public entry point / owner:
  I1 fit-count preview: IdentifiedEffect.planned_fits and CausalStudy.planned_fits returning
  cleverly.PlannedFits (rows per model and scope, fits, candidate fits, exact/upper, min_fits,
  folds, unpreviewed), with each engine's _planned_fits; private
  cleverly._planned_fits.refit_plan(result) for part G2.
  I2 shared preflight: the checks estimate and the preview both run, factored out of each
  engine (point TMLE, C-TMLE, DR-TMLE, AIPTW, EP, ATMLE and the trial fit, longitudinal,
  survival).
  Owner: X106 part I thread ("Preview fit budget before running").
Baseline revision / candidate revision / evidence directory:
  5d34744c (main after X70 (b2), merged into the branch) / 427833fa (branch
  claude/project-thread-ld3koj) / rows/X106/I/evidence/2026-11-18. Earlier witness and
  bitwise runs: b2cc2573 / e75413af (implementation-review.md).
Claim: information (I1) and equivalent implementation (I2)
Mode: I1 mode I (fits nothing); I2 mode E (bitwise)
Scope: every section-4 route in the route matrix (point, C-TMLE, DR-TMLE, AIPTW, EP, ATMLE,
  trial, longitudinal including the X70 (b2) multi-node hazard routes, survival, continuous
  time); 7.1 at 10k, 100k, 1m (point) and 100k (LTMLE); 7.2 at 10k. No default changed.
Plan/design review: comparison-plan.md rev 5 after design-review.md (3 blockers, 6 majors),
  design-review-2.md (6 majors), design-review-3.md (4 majors), all adopted; READY.
  implementation-review.md: fix then merge (B1, M1, m1-m5 fixed), then merge; n1 (plan text)
  fixed in rev 5's section 4 row on 2026-11-18.
Measurement: fresh subprocess per stage, preview and reference alternating (7.1), baseline and
  candidate alternating (7.2); whole-process peak = ru_maxrss; stage memory = VmHWM after
  clear_refs minus the RSS at reset; 7.2 uncertainty = t interval on paired log ratios and on
  paired differences; pilot of 5 pairs sets n (point TMLE 7 by the ratio rule; LTMLE by the
  0.05 s floor, see deviation).
Acceptance limits: 7.1 worst preview <= 1.1 x median reference + 0.5 s and stage memory
  <= 1.1 x + 32 MiB; 7.2 10k wall upper <= 1.10 (0.05 s floor), stage memory upper <= 1.05
  (20 MiB floor); witnesses of section 6 in the fast suite; bitwise I2.
Results (114 stages, none failed, censored or retried):
  7.1 point_tmle 10k/100k/1m: 0.008/0.107/0.901 s vs limit 0.52/0.58/1.42 s           PASS
  7.1 point_default 10k/100k/1m: 0.018/0.143/1.745 s vs limit 0.53/0.62/1.93 s        PASS
  7.1 long_tmle 100k: 0.090 s vs limit 0.59 s; memory below limit in every cell          PASS
  7.2 point TMLE 10k: wall ratio 0.955, upper 1.059; memory upper 1.016                 PASS
  7.2 LTMLE 10k: wall ratio 1.066, upper 1.193, difference upper 0.020 s (floor 0.05);
      memory upper 1.004                                                                 PASS
  I2 bitwise: 116/116 KINDS and the route-matrix fixtures identical at e75413af
      (unseeded C-TMLE/ATMLE differ between two branch runs too); the four X70 (b2) hazard
      fits identical at 427833fa                                                         PASS
  Witnesses: targeted suite 4023 passed (planned_fits x4, summary contract, docs API,
      sweep coverage, serialization); multi-node hazard modules 162 passed; ruff, mypy,
      nox -s docs, prose ledger clean                                                    PASS
Deviation: the LTMLE 10k ratio count rule asked for more than 30 pairs because the stage lasts
  0.11 s; the plan's 0.05 s floor was applied with the same count formula on differences
  (7 fresh pairs). The 6% point estimate (7 ms) is below the floor and is not resolved.
Shared-test edits: tests/unit/_declaration_support.py (parity replay inside
  assert_refused_before_any_call, derived entries), tests/unit/test_atmle_refusals.py (spy
  target now atmle_result._fit_checked), allow-list entries in test_longitudinal_mixed_node.py,
  test_estimator_contract.py and test_documentation_api.py (EXAMPLE_TARGETS).
Studies: none (preview fits nothing; I2 bitwise).
Verdict: READY to merge.
```

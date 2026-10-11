# X27 plan review (rev 1): cross-fitted longitudinal MSM targeting

Reviewer: Opus, high effort. Read: AGENT-BRIEF, X27-plan rev 1, X25-plan 2.8, F1-plan (R12, 2.11,
Q4), TRACKER; code at `f71548ce` (x27 worktree) and `agent/beta-x25` `b8cc5244`
(`msm.py`, `sequential.py`, `estimator.py`, `validation/longitudinal.py`, `assessment.py`,
`inference/cluster.py`, `_nuisance.py`), the tests the plan names plus every grep hit for the
deleted symbols, the studies `canonical_longitudinal_msm.py`, `longitudinal_msm_properties.py`,
`canonical_ltmle_crossfit.py`, `ltmle_crossfit_properties.py`, and the docs it edits. Source check:
Díaz, Williams, Hoffman and Schenck, arXiv 2006.01366v4 (HTML), the TMLE algorithm.

## Verdict

The construction is right and the right one to ship. It is the shipped per-regimen Section 5.2
construction (`_fit_regimen_crossfit` + `_pooled_targeting`) with the shipped in-sample stacked
p-dimensional fluctuation substituted for the per-cell scalar one. No fold solves a fluctuation
or computes a `beta`, so the "fold-local update" failure mode of the brief is absent. The source
check agrees. The paper's initial nuisances are the untargeted cross-fitted estimates η̂. The
tilting model is fitted "using all the data points in the sample", with the targeted
m̃_{t+1} as pseudo-outcome and the cross-fitted ratio product as weight. That is exactly 2.1. The
beta-free stitched initial follows, so the link round that re-solves only the pooled update is
correct (Q1 decision stands). The IC (`_influence`, unchanged) is the stacked delta-method image,
and `P_n D*_β = 0` holds at the fixed point.

No blocker. Two Medium findings would make a planned test fail or leave a public symbol dead (1, 3).
The deletion inventory is incomplete (2). The study needs a specified overfitting cell and seeds
(4, 5). Approve after the plan changes below.

## Findings

### 1. Medium. T7 asserts an identity that the alternation does not satisfy

Evidence: in `alternate` (`msm.py:776-795`), the last `one_pass(beta)` runs at the *previous*
`beta`. Then `beta = projection.beta` is the new projection, and the loop breaks when the shift is at
most `tol`. `_Pass.design` (`msm.py:550-556`) records exactly this: the stored design "differs from
the one the pass used by up to `tol`". So "the design used at the last pass equals
`model.fluctuation_design_at(beta_reported)` exactly" (T7) is false, and the test fails. Worse, an
implementer who "fixes" T7 by rebuilding `fluctuation_design` from the reported `beta` breaks the
`solver` diagnostic. `_msm_node_contributions` (`validation/longitudinal.py:505-526`) reads
`msm_fit.fluctuation_design` and needs the covariate that the pooled solve used.

Required change: T7 asserts that `fit.fluctuation_design` equals
`model.fluctuation_design_at(beta_in)`, where `beta_in` is the input of the last round. Read it from
the trace or a spy on `fluctuation_design_at`. Separately assert
`max|beta_in - beta_reported| / (1 + max|beta_in|) <= tol`. 2.2 states that
`MSMRegimenFit.fluctuation_design` is the last pass's design on both paths. Its docstring ("stitched
from the folds and cannot be rebuilt from beta") is rewritten.

### 2. Medium. The deletion inventory (2.5, D2) misses readers and newly dead code

Grep on `f71548ce` and `b8cc5244` finds these, which the plan does not list:

| item | where | action |
| --- | --- | --- |
| `warn_on_fold_convergence` | `sequential.py:1759`, its only caller is `_crossfit_msm`; tests `test_pooled_longitudinal_targeting.py:800-830` and the module docstring's T7 line 31 | delete with its tests |
| `prepare_node(fit_rows=, outer_fold=)` | `sequential.py:976-977`. The only caller with values is `alternate` for `_crossfit_msm`. The new fold recursion calls `_fit_node_regression` | delete the two parameters |
| slab tests in truncation replay | `test_longitudinal_truncation_refit.py:445-466` (`test_crossfit_active_replay_rejects_a_fold_slab_mutation`) and `:701-706` (the census witness reads `cumulative_with_unbounded(fold=)`) | rebuild as M7 is rebuilt (refit the fold-0 model in the test) |
| slab longhands | `test_pooled_longitudinal_targeting.py:183-205` (`_longhand_cumulative(fold=)`), `:313-334` (`_fold_slabs_differ_on_training_rows`, the T2 nonzero witness), `:470-495` (`_longhand_recursion(fold_targeted=True)`, the M3 longhand, `test_m3_...` at 628) | rewrite each without slabs; keep each witness nonzero |
| mechanism companion | `fit_mechanism` calls `cross_fit_companion(..., companion_designs=designs)` only for the slabs | switch both calls to `cross_fit_predictions` (same `predict_designs`, so the out-of-fold values are identical; the 3.5 probe confirms). Name this in 2.5 |
| stale docstrings | `dominant_failure` ("longitudinal outer recursion", `fluctuation/iterative.py:205`), `Mechanism` field comment, `_fit_regimen_crossfit` comment "The fold slabs ... serve the engine-level cross-fitted working model alone", `test_longitudinal_msm_submodel.py:287` class docstring, `test_ltmle_msm.py:156` and `:240-246` | rewrite |
| unused import | `FoldFluctuation` in `msm.py` | remove |

Required change: extend 2.5 and D2 with this table. Replace "Grep proves no other reader" with
"grep lists these readers, each rewritten as stated".

### 3. Medium. The `stitching` row machinery becomes dead, and the plan keeps it on a false premise

Evidence: 2.4 says "`STITCHED_SCORE_Z_TOLERANCE` stays for point-treatment fold targeting
(`assessment.py:49`)". `assessment.py:49` only *re-exports* it from `validation/longitudinal.py:87`.
The point-treatment score report uses `row.ratio` (`assessment.py:2799`), not `z`. The only
producer of `kind == "stitching"` in `src/` is `_longitudinal_msm_scores`
(`validation/longitudinal.py:588`). After X27 nothing emits a stitching row. These pieces are then
dead: the public `cleverly.assessment.STITCHED_SCORE_Z_TOLERANCE` (in `__all__`, line 67),
`LongitudinalScoreDiagnostics.z_tolerance`, `LongitudinalScoreRow.z` and its frame column,
`_standardized_score` (sole caller line 538), the `fluctuation.folds` branch of the solver rows
(541-555), and the `stitching` branch of `assessment._score_item` (2801-2802). The test
`tests/e2e/test_ltmle.py:170-185` (`test_clustered_stitching_uses_clusters_as_the_independent_units`)
and the docstrings at `validation/longitudinal.py:63-87, 185-200, 231-234, 615-622` and
`assessment.py:2505-2520` also describe it.

Required change: under the no-compat rule, delete the constant, `z_tolerance`, the `z` field and
column, `_standardized_score`, the dead branches, and that test. Rewrite the docstrings to
"one `solver` row per node, in sample or cross-fitted". T6 asserts the row schema without `z`. If
the implementer keeps `z` for another reason, 2.4 has to name the producer. Grep `docs/` for
`stitching` and `z_tolerance` (`longitudinal-tmle.md:355-357` and the assessment guide).

### 4. Medium. `crossfit_overfitting` is underspecified and, read literally, saturated

Evidence: `ltmle_crossfit_properties._overfit` (lines 293-316) fits two regimens, `never` and
`always`. With terms `(intercept)` and `duration` over two cells, the projection is saturated. The
"overfitting with the MSM" cell would then only re-run the per-regimen evidence. The `early` and
`rule` plans are rarer. With fully grown trees at n=1,000 and 5 folds, `_require_regimen_followers`
or `_check_outcome_varies` can raise in a training fold. The plan has no measurement or handling for
that.

Required change: declare the cell's subject in 3.4. Use the four regimens of `canonical_longitudinal_msm`,
`DURATION` and `PROJECTION_WEIGHT` (unsaturated), and truth from `make_longitudinal`'s `ey_regimen`
values projected by `project_means`. The learners are the `_overfit` trees, at `n_folds=5` against
`n_folds=1`. The smoke measures the per-fold refusal rate. A replicate that raises is counted as
declared in finding 5, not dropped silently.

### 5. Medium. Seeds and replicate-failure handling are not declared

Evidence: 3.4 declares no `SEED` and no seed streams for the property families. It does not say
whether the primary reuses `longitudinal-msm`'s seeds. R2 drops the logit cell if any of 2,000 smoke
draws fails. The full run uses R=4,000 other draws, though, and the plan does not say what a failure
there does ("refused by the harness" is not a verdict rule). Per-fold follower refusals (finding 4)
are a second failure source in every cross-fitted cell.

Required change: in the declaration commit, fix `SEED` (a new constant), the `stream_seed` keys per
property and cell, and whether `in_sample_agreement` reuses the root-n draws (it should, since
it is paired by construction). Declare one failure rule for all cells: a failed replicate counts
against the cell, with the failure count published, or the cell's R is fixed knowing the failure
probability. Never redraw after a result. Keep R2's smoke probe as a pre-declaration gate, and add
this rule for the run itself.

### 6. Low-Medium. The docs inventory (step 9) misses pages that state the old rule

- `docs/architecture-invariants.md:490-506`. The cross-fit paragraph covers per-regimen fits only,
  and the MSM paragraph says "the backward recursion proceeds in lockstep over nodes". Under
  cross-fitting the fold recursions are per cell, and only the pooled update is lockstep. Add the
  MSM sentence: no pooled coefficient and no `beta` returns to a fold regression.
- `method-evidence/ordinary-longitudinal-msm-projection.md:135-136` ("Cross-fitted longitudinal
  coefficient inference remains refused"). Find whether this limit text comes from the registry or
  `descriptions.py`, and regenerate the page with `tests.studies.evidence.document` rather than
  hand-editing.
- `msm-projections.md` "Under a link, one round of the alternation is a whole backward pass" is now
  true only at `n_folds=1`. Scope it there, and add the cross-fitted sentence (2.2 asymmetry).
- `msm-projections.md:140` and `:142`, and `longitudinal-tmle.md:350-357`, are covered. Re-grep for
  `fold-fluctuated working-model` and `stitching` after finding 3.

Required change: add these pages to step 9.

### 7. Low. The theory paragraph (2.1) should state the remainder step, not "Theorem 3 applies per cell"

The stacked solve does not solve each cell's own score. It solves the p projected equations, so no
cell estimate is itself a Section 5.2 TMLE. The argument that holds uses standard steps. Write
β̂ − β = M⁻¹Σ_c h(dm/dη)φ·[stitched second-order remainder of cell c] + P_n D*_β + empirical-process
term. Each cell remainder has Theorem 3's product-rate form. The empirical-process term is
controlled because each fold's initial fit is fixed given its training rows. The targeted fit then
adds a fixed-dimension (ε_t ∈ ℝ^p, β ∈ ℝ^p) parametric index, which generalizes the paper's scalar ε.
That is the "fixed-dimension stack" Eligibility step.

Required change: replace "Theorem 3 applies per cell" with that sentence in 2.1 and in the docs
paragraph. Cite the source as verified: the arXiv v4 algorithm text, "using all the data points in
the sample". Keep the journal page locators from the published version.

### 8. Low. Test details

- T14: "≤ 0.1 SE" is a single-seed pin of an O_p(1/n) difference with an unknown constant (it
  contains products of 1/g over cells). Measure the ratio on 5 seeds first, and pin a bound with
  stated headroom. Do not choose the seed after the fact.
- T3 covers the identity link only. Add the logit case, where `M` carries the curvature term and the
  covariate is at the reported `beta`. Use `_influence`'s own convention, longhand.
- T7 fit count: K × Σ_cells(horizon of cell), not K × cells × nodes, on survival grids. The
  counting wrapper must survive `sklearn.clone` (use a class-level counter).
- T8: "other folds' rows move" holds only for rows whose 1-NN is the perturbed row. Assert "at least
  one row outside fold k moves at the outcome node".
- T13: a grep test that looks for the deleted message inside `tests/` matches itself. Build the
  string at runtime, or exclude the test file.
- D4 claims dynamic (`rule_kind="known"`) and categorical cells, but no T-row fits one. Add a
  dynamic plan and a three-level node to T1 (saturated) and T4 (score).
- T12: also run `n_bootstrap=…` on a cross-fitted MSM fit, and assert that the diagnostic output
  exists with `bootstrap_design_kind is None`. Pinning the kind alone leaves the run path
  unexercised.
- T11: write the SE formula with `ddof=1`, as `inference/cluster.py:158` does.

### 9. Low. The F1 ordering decision (2.9) is sound, but it reverses an orchestrator instruction and omits one carry

F1-plan lines 4-5 and Q4 record the orchestrator's instruction: "X27's contract is extended only for
the cross-fitted MSM remainder". 2.9 moves that remainder into F1. The reasons are valid: R12 loses
its target, and keeping `_crossfit_msm` to host R12 would preserve the forbidden construction. Still,
this is an orchestrator decision, not a plan decision. The listed F1 landing sites also omit one
place. After X27, `untargeted_fold_recursion` carries untargeted per-arm predictions. A policy cell
needs `Σ_j q_t(j)·Q⁰_by_arm_j` there too, in both the per-regimen and batched MSM fold recursions.

Required change: record the orchestrator's sign-off in X27 2.9 and in F1-plan before step 10. Add
the fold-recursion carry to the F1 amendment list. Keep step 1's "if F1 merged, stop and re-plan".

### 10. Low. The `lmtp` pairing is fair if the page states two differences and the upstream caveat

Projecting four `lmtp` regimen fits by the fixed identity-link map is the same estimand, because
the design has no effect modifier. The paired verdict then differs from cleverly's in two
constructions:

1. a training-fold fluctuation against the pooled one;
2. four separate scalar targetings against one stacked p-dimensional targeting.

The existing cross-fitted pages say that upstream commit `9996b04` classifies the 1.5.4
training-fold update as a bug, and that the paired verdicts validate neither fold-local update.

Required change: the new page and the `evidence.md` row state both differences and repeat that
caveat. In the smoke, confirm that `lmtp_ltmle/run_study.R`'s `fit_plan` supports the static
`early` plan (1, 0). `canonical-ltmle-crossfit` runs only `never`, `always` and `rule`. The record's
`modules` lists every imported study module (`canonical_longitudinal_msm.py`,
`longitudinal_msm_properties.py`, `ltmle_crossfit_properties.py`, `canonical_ltmle.py`,
`discrete_law_longitudinal.py`) and both R runners, so that `test_study_provenance` passes.

### 11. Low. Budget and red-cell wording

- The budget list (800 + 8,000 + 4,200 + …) does not map to the families. Double robustness is
  4 configs × 1,000 = 4,000 fits; root-n is 3 × 700 = 2,100, plus 700 in-sample fits at n=8,000.
  It is unclear whether interval-calibration controls reuse the `correctly_specified` fits.
  `crossfit_overfitting` is 2 × 8,000. Cross-fitted fits cost about K times an in-sample fit. Give
  a per-family table (cells, R, n, fits, measured seconds) in the declaration commit.
- Red-cell policy: if no defect is found, switching to `reporting` needs no re-run. Say "publish
  the run under `reporting` with the owner row". The phrase "before any re-run" implies a re-run.

### 12. Low. Q5 wording

"Each reduces exactly (T1, T9, T10, T11) to a per-regimen cross-fitted fit" is true only for a
saturated design. The accepted limit is that unsaturated survival, competing-risk, weighted and
clustered projections have fast-tier exact identities only. The in-sample page has the same limit
(`ordinary-longitudinal-msm-projection.md:142`). State it that way.

## Checked and confirmed (no change)

- Deleting `_crossfit_msm`, `_FoldPass`, `_FoldSolve` and `aggregate_fold_fluctuations` is safe.
  No study, serializer, `CausalStudy` path or public API reads them. `ProjectionFluctuation.folds`
  and `Fluctuation.folds` stay, for point-treatment `_solve_by_fold`. Removing the slabs changes no
  out-of-fold value, because the production predictions come from `predict_designs`.
- "No registered study moves": every registered longitudinal MSM subject passes `n_folds=1`, since
  the refusal made anything else impossible. The per-regimen cross-fit is only re-factored. The
  3.5 bit-identity probe is the right gate.
- Compositions: X25's clusters (whole-cluster folds, grouped inner folds, `cluster=` and
  `reference_df` in `_msm_estimates`); weights in the loss and curve only; bands; bootstrap kind
  `None`; truncation replay through `_fit_recursion` (the stitched initial is bound-free, so the
  replay needs no special case); survival `(regimen, horizon)` cells; per-cause projections;
  `CausalStudy` with the default `CrossFitting(n_folds=10)`. All are as stated.
- The study law, R=800 (MC SD 0.0077), R=4,000 (0.0034), shared verdict constants, gated policy with
  a pre-declared red-cell route, the Python-then-R phases and the run guard are all sound.

p = "C:/Users/erics/Documents/Projects/cleverly-beta-plans/X27-plan.md"
s = open(p, encoding="utf-8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a))
    s = s.replace(a, b)


rep("# X27 plan: cross-fitted longitudinal MSM targeting (rev 1)",
"# X27 plan: cross-fitted longitudinal MSM targeting (rev 2)\n\nRev 2 adopts all 12 findings of `X27-plan-review.md` (none rejected) and records the\norchestrator's sign-off on the 2.9 ordering. \"Review disposition\" at the end maps each finding.")

rep("""is the delta-method image of the stacked per-cell curves. Theorem 3 applies per cell; the stack is
fixed-dimension; the map is smooth. That is the whole argument.""",
"""is the delta-method image of the stacked per-cell curves. The stacked solve does not solve each
cell's own score, so no cell estimate is itself a Section 5.2 TMLE. The argument is
$\\hat\\beta-\\beta = M^{-1}\\sum_c h\\,(dm/d\\eta)\\varphi\\cdot[\\text{stitched second-order remainder of cell } c]
+ P_n D^*_\\beta + \\text{empirical-process term}$. Each cell remainder has Theorem 3's product-rate
form. The empirical-process term is controlled because each fold's initial fit is fixed given its
training rows. The targeted fit adds a fixed-dimension parametric index ($\\epsilon_t\\in\\mathbb R^p$,
$\\beta\\in\\mathbb R^p$), which generalizes the paper's scalar $\\epsilon$: the "fixed-dimension
stack" Eligibility step. Source as verified: arXiv 2006.01366v4, the TMLE algorithm (the tilting
model is fitted "using all the data points in the sample", with cross-fitted initial $\\hat\\eta$);
journal locators (Section 5.2, p. 852; Theorem 3, p. 853) from the published version. The docs
paragraph uses this sentence, not "Theorem 3 applies per cell".""")

rep("""| `fit_regimens_msm` | `folds.is_single` keeps `alternate` exactly""",
"""| last-pass design | `MSMRegimenFit.fluctuation_design` is, on both paths, the design the **last pass** fluctuated along, i.e. `model.fluctuation_design_at(beta_in)` with `beta_in` the input of the last round, which differs from the reported `beta` by at most `tol` (relative). `_msm_node_contributions` needs exactly that covariate, so it is never rebuilt from the reported `beta`. Rewrite its docstring (today: "stitched from the folds and cannot be rebuilt from beta") and `_Pass.design`'s comment (drop "fold-specific") |
| `fit_regimens_msm` | `folds.is_single` keeps `alternate` exactly""")

rep("""| score diagnostics | pooled solve → `fluctuation.folds == ()` → `_longitudinal_msm_scores` emits one `solver` row per node and term, the same as a single-fold MSM fit. Delete the MSM `stitching` branch (`validation/longitudinal.py:560-590`); `STITCHED_SCORE_Z_TOLERANCE` stays for point-treatment fold targeting (`assessment.py:49`) | T6 |""",
"""| score diagnostics | pooled solve → `fluctuation.folds == ()` → `_longitudinal_msm_scores` emits one `solver` row per node and term, in sample or cross-fitted. After X27 nothing emits a `stitching` row (the only producer is `validation/longitudinal.py:588`; `assessment.py:49` only re-exports the constant, and the point-treatment report reads `row.ratio`, not `z`). So the whole stitching machinery is deleted (2.5 table B) | T6 |""")

rep("""`_crossfit_msm`, `_FoldPass`, the `outer_fold`/`fit_rows`/`cumulative_at` parameters of `alternate`
that only it used, `_FoldSolve`, `aggregate_fold_fluctuations`, `Mechanism.treatment_by_fold`,
`censoring_by_fold`, their construction in `fit_mechanism` (`sequential.py:688-785`), and
`cumulative_with_unbounded(fold=)` with its `LongitudinalError`. Grep proves no other reader on
`f71548ce`, `agent/beta-x8`, `agent/beta-x25` and `agent/beta-f1` (only these files and the tests
below). Tests that assert slab facts (`test_longitudinal_nuisance_diagnostics.py:735-740`,
`test_sequential_design.py:276`, `test_pooled_longitudinal_targeting.py:200-201`, M2 at 357) are
rewritten: the M2 mutation ("a fold slab read as the out-of-fold pair") is rebuilt by refitting the
fold-0 treatment model in the test. Removing slab prediction cannot move any number (prediction only,
no RNG); probe 3.5 confirms.""",
"""Grep on `f71548ce` and `b8cc5244` lists these readers; each is deleted or rewritten as stated.
`ProjectionFluctuation.folds` and `Fluctuation.folds` stay (point-treatment `_solve_by_fold`).

Table A, the fold-local path and the slabs:

| item | where | action |
| --- | --- | --- |
| `_crossfit_msm`, `_FoldPass`, the `outer_fold`/`fit_rows`/`cumulative_at` parameters of `alternate` | `msm.py` | delete |
| unused import `FoldFluctuation` | `msm.py` | remove |
| `_FoldSolve`, `aggregate_fold_fluctuations` | `sequential.py:1380-1484` | delete |
| `warn_on_fold_convergence` | `sequential.py:1759` (sole caller `_crossfit_msm`); tests `test_pooled_longitudinal_targeting.py:800-830`, module docstring line 31 | delete with its tests |
| `prepare_node(fit_rows=, outer_fold=)` | `sequential.py:976-977`; the new fold recursion calls `_fit_node_regression` | delete both parameters |
| `Mechanism.treatment_by_fold`, `censoring_by_fold`, `cumulative_with_unbounded(fold=)` and its `LongitudinalError` | `sequential.py:213-235, 290-304` | delete |
| mechanism companion | `fit_mechanism` (`sequential.py:688-785`) calls `cross_fit_companion(..., companion_designs=designs)` only for the slabs | switch both calls to `cross_fit_predictions` with the same `predict_designs`, so the out-of-fold values are identical (3.5 confirms) |
| slab tests | `test_longitudinal_nuisance_diagnostics.py:735-740`; `test_sequential_design.py:276`; `test_pooled_longitudinal_targeting.py:183-205` (`_longhand_cumulative(fold=)`), `:313-334` (`_fold_slabs_differ_on_training_rows`, the T2 nonzero witness), M2 at `:357`, `:470-495` (`_longhand_recursion(fold_targeted=True)`) and `test_m3_...` at `:628`; `test_longitudinal_truncation_refit.py:445-466` (`test_crossfit_active_replay_rejects_a_fold_slab_mutation`) and `:701-706` (census witness via `cumulative_with_unbounded(fold=)`) | rewrite without slabs by refitting the fold-0 model inside the test; every witness stays nonzero and every mutation still fails |
| stale docstrings/comments | `dominant_failure` (`fluctuation/iterative.py:205`, "longitudinal outer recursion"); the `Mechanism` field comment; `_fit_regimen_crossfit`'s "fold slabs ... serve the engine-level cross-fitted working model alone"; `test_longitudinal_msm_submodel.py:287`; `test_ltmle_msm.py:156`, `:240-246` | rewrite |

Table B, the stitching-row machinery (no producer remains):

| item | where | action |
| --- | --- | --- |
| `STITCHED_SCORE_Z_TOLERANCE` | `validation/longitudinal.py:87`; re-export and `__all__` in `assessment.py:49, 67` | delete |
| `LongitudinalScoreDiagnostics.z_tolerance`, `LongitudinalScoreRow.z` and its frame column | `validation/longitudinal.py` | delete |
| `_standardized_score` | `validation/longitudinal.py` (sole caller `:538`) | delete |
| the `fluctuation.folds` branch of the solver rows and the stitching branch | `validation/longitudinal.py:541-555, 560-590` | delete |
| `stitching` branch of `_score_item` | `assessment.py:2801-2802` | delete |
| test | `tests/e2e/test_ltmle.py:170-185` (`test_clustered_stitching_uses_clusters_as_the_independent_units`) | delete |
| docstrings | `validation/longitudinal.py:63-87, 185-200, 231-234, 615-622`; `assessment.py:2505-2520` | rewrite to "one `solver` row per node, in sample or cross-fitted" |
| docs | grep `docs/` for `stitching`, `z_tolerance`, `fold-fluctuated working-model` (`longitudinal-tmle.md:355-357`, the assessment guide) | rewrite (step 9) |

Removing slab prediction cannot move any number: production values come from `predict_designs`
(prediction only, no RNG). Probe 3.5 confirms.""")

rep("""- D2 the fold-local path and its exclusive machinery are deleted (2.5): `_crossfit_msm`, `_FoldPass`,
  `_FoldSolve`, `aggregate_fold_fluctuations`, `Mechanism.treatment_by_fold/censoring_by_fold` and
  `cumulative_with_unbounded(fold=)`, the MSM `stitching` branch of `_longitudinal_msm_scores`.""",
"""- D2 the fold-local path, the fold slabs and the stitching-row machinery are deleted, and every
  reader in 2.5 tables A and B is deleted or rewritten as stated there.""")

rep("""### 2.9 Policy cells and F1 ordering (decision)

Decision: **X27 ships before F1""",
"""### 2.9 Policy cells and F1 ordering (decision, orchestrator sign-off recorded)

This reverses the earlier orchestrator instruction recorded in F1-plan (lines 4-5, Q4: "X27's
contract is extended only for the cross-fitted MSM remainder"). The orchestrator **approved** the
reversal (X27 before F1; F1 takes cross-fitted policy cells) and has amended `F1-plan.md`, including
the policy carry in the fold recursion.

Decision: **X27 ships before F1""")

rep("""F1-plan amendment (orchestrator to apply to `F1-plan.md`): delete R12 and the `_crossfit_msm` bullet
of 2.11; add the carry to `_pooled_msm_targeting`; T19 parametrized over `n_folds in (1, 5)`; T12
drops R12.""",
"""F1-plan amendment (applied by the orchestrator): delete R12 and the `_crossfit_msm` bullet of 2.11;
add the carry to `_pooled_msm_targeting`; add the untargeted per-arm carry
$\\sum_j q_t(j)\\,\\bar Q^0_{\\text{by arm } j}$ to `untargeted_fold_recursion` in both the per-regimen and
the batched MSM fold recursions; T19 parametrized over `n_folds in (1, 5)`; T12 drops R12. Step 1
re-checks that the amendment is in `F1-plan.md`.""")

rep("""Add a survival (regimen × horizon indicators) and a competing-risk (per cause) case at `n_folds=5` |""",
"""Add a survival (regimen × horizon indicators) and a competing-risk (per cause) case at `n_folds=5`, and a case with a dynamic plan (`rule_kind="known"`) and a three-level categorical node |""")

rep("""on an **unsaturated, nonuniform-h** model (the in-sample study's DURATION / PROJECTION_WEIGHT) | exact |""",
"""on an **unsaturated, nonuniform-h** model (the in-sample study's DURATION / PROJECTION_WEIGHT). Second case: `link="logit"`, longhand `M` with its curvature term and the covariate at the reported `beta`, following `_influence`'s own convention | exact |""")

rep("""per term; and $P_n D^*_\\beta$ ≤ 1e-8 relative | exact (solver) |""",
"""per term, with the covariate `fit.fluctuation_design`; and $P_n D^*_\\beta$ ≤ 1e-8 relative. Also on the dynamic-plan and three-level-node fit of T1 | exact (solver) |""")

rep("""one `solver` row per node × term, no `stitching` row, verdict true | exact |""",
"""one `solver` row per node × term, no `stitching` row, verdict true; the row schema and frame columns have no `z`; `cleverly.assessment` has no `STITCHED_SCORE_Z_TOLERANCE` | exact |""")

rep("""≥ 2 rounds on the unsaturated model), the design used at the last pass equals `model.fluctuation_design_at(beta_reported)` exactly, and **no learner is refit after round 1** (a counting learner wrapper: fit calls equal K × cells × nodes) | exact + witness |""",
"""≥ 2 rounds on the unsaturated model). `fit.fluctuation_design` equals `model.fluctuation_design_at(beta_in)` exactly, with `beta_in` the last round's input (from a spy on `fluctuation_design_at`), and separately `max|beta_in - beta_reported| / (1 + max|beta_in|) <= tol`. **No learner is refit after round 1**: a counting learner with a class-level counter (survives `sklearn.clone`) sees K × Σ_cells(horizon of cell) fits, on an end-of-study and a survival grid | exact + witness |""")

rep("""at every node, while other folds' rows move | nonzero + exact |""",
"""at every node, and at least one row outside fold k moves at the outcome node | nonzero + exact |""")

rep("""of the coefficient curve exactly;""",
"""of the coefficient curve exactly, with `ddof=1` as `inference/cluster.py:158`;""")

rep("""`bootstrap_design_kind(...) is None`;""",
"""`bootstrap_design_kind(...) is None`, and a cross-fitted MSM fit with `n_bootstrap=20` runs and returns its diagnostic percentile output;""")

rep("""the `msm= with n_folds > 1` string appears nowhere in `src/`, `docs/`, `tests/` (grep test) | exact |""",
"""the deleted message appears nowhere in `src/`, `docs/`, `tests/` (a grep test that builds the string at runtime from fragments, so it cannot match itself) | exact |""")

rep("""n = 20,000, seed fixed: $\\lvert\\hat\\beta_{cf}-\\hat\\beta_{in}\\rvert \\le 0.1\\,\\widehat{SE}$ per term (expected O(1/n), about 0.01 SE).""",
"""n = 20,000. First measure $\\lvert\\hat\\beta_{cf}-\\hat\\beta_{in}\\rvert/\\widehat{SE}$ on 5 pre-listed seeds (0-4), then pin one bound for all five with at least 3× headroom over the largest measured ratio, recorded in the test. The seed is not chosen after the fact.""")

rep("""This amends the X25 sentence "the study is unpaired": a pinned comparator gives a paired projected
reference, and the docs say it is a projection of separately targeted regimen fits.""",
"""This amends the X25 sentence "the study is unpaired". The projection of four `lmtp` regimen fits by
the fixed identity-link map is the same estimand, because the design has no effect modifier. The
new page and the `evidence.md` row state the two construction differences: (1) a training-fold
fluctuation against the pooled one; (2) four separate scalar targetings against one stacked
p-dimensional targeting. They repeat the existing caveat: upstream commit `9996b04` classifies the
1.5.4 training-fold update as a bug, and the paired verdicts validate neither fold-local update. The
smoke confirms that `lmtp_ltmle/run_study.R`'s `fit_plan` runs the static `early` plan (1, 0);
`canonical-ltmle-crossfit` runs only `never`, `always` and the rule.""")

rep("""fully grown trees on the continuous-history law, as `ltmle_crossfit_properties._overfit`, with the MSM, R=8,000, n=1,000, `crossfit_overfitting_verdicts`.""",
"""R=8,000, n=1,000, `crossfit_overfitting_verdicts`. Subject: the four regimens of `canonical_longitudinal_msm` with `DURATION` and `PROJECTION_WEIGHT` (unsaturated; `_overfit`'s two regimens would make it saturated), the `_overfit` trees (`DecisionTreeClassifier/Regressor(min_samples_leaf=1)`, `learner_folds=5`), `KnownLongitudinalMechanism`, `n_folds=5` against `n_folds=1`, on `make_longitudinal`'s continuous-history law; truth = `project_means` (`canonical_longitudinal_msm.py:161`) of `make_longitudinal`'s `ey_regimen` values. The smoke measures the per-fold refusal rate (`_require_regimen_followers`, `_check_outcome_varies`); failures follow the rule below.""")

rep("""| reported quantity | `in_sample_agreement`: at n=8,000 on the `root_n` fits, the mean of $\\sqrt n\\lvert\\hat\\beta_{cf}-\\hat\\beta_{in}\\rvert/\\widehat{SE}$ (one extra in-sample fit per replicate), quoted through `claims.py` |""",
"""| reported quantity | `in_sample_agreement`: at n=8,000, on the **same draws** as the `root_n` cell (paired by construction), the mean of $\\lvert\\hat\\beta_{cf}-\\hat\\beta_{in}\\rvert/\\widehat{SE}$ (700 extra in-sample fits), quoted through `claims.py` |
| seeds | a new `SEED` constant, fixed in the declaration commit and checked unused by any registered study. Primary draws use `draw_replicate(STUDY, ...)` under the new `SEED` (not `longitudinal-msm`'s seeds). Property draws use `stream_seed(STUDY, "property_sample", <family>, <cell label>, r)`, labels disjoint across cells except declared pairs: `crossfit_overfitting` uses one `paired` label for both arms (as `ltmle_crossfit_properties`); `targeting_necessity`, `projection_necessity` and the calibration controls reuse their positive cell's draws, as the in-sample study does; `in_sample_agreement` reuses `root_n_and_efficiency/n_8000`. `declared_cells()` exposes every cell for the collision and truth-binding gates |
| failure rule (all cells) | a replicate that raises (a per-fold follower or outcome-variation refusal, an alternation that does not converge) is **not** redrawn. Before declaration a failure-only probe (2,000 draws per cell, no estimates) measures the failure probability. A cell with any probe failure is dropped before declaration and its gap stated as a page limit (this includes R2's logit cell). For the run itself the harness refuses a study with a failed replicate (`properties.py:505-510`); a failure in a declared cell in the full run is treated as red: the red-cell policy below applies and the failure count is published. Never redraw or reseed after a result |""")

rep("""| budget (estimate; smoke replaces it) | Python ≈ 40,000 fits (800 + 8,000 + 4,200 + 2,100 + 4,000 + 1,600 + 4,000 + 16,000 + 4,000 + band) at 0.2-0.6 s ≈ 3-6 CPU-hours; R `lmtp` 800 × 4 plan fits at 2-4 s ≈ 2-3.5 CPU-hours. Python phase then R phase, never concurrent; about 45-60 min wall on 16 cores |""",
"""| budget | the per-family table below; the declaration commit replaces it with a measured table (cells, R, n, fits, seconds per fit). A cross-fitted fit costs about K = 5 times an in-sample fit. R `lmtp`: 800 × 4 plan fits at 2-4 s ≈ 2-3.5 CPU-hours. Python phase then R phase, never concurrent |""")

rep("""If none is found, re-declare `publication_policy="reporting"` **before** any re-run, with an owner row declared now as""",
"""If none is found, there is no re-run: publish that run under `publication_policy="reporting"` with an owner row declared now as""")

rep("""### 3.5 Studies that must not move""",
"""Budget sketch (fits per family; a control that reuses its positive cell's fit adds no fits):

| family | cells × R | n | fits |
| --- | --- | --- | --- |
| primary | 1 × 800 | 2,500 | 800 (+ R `lmtp` 3,200) |
| double_robustness | 4 configs × 1,000 (terms share fits) | 2,000 | 4,000 |
| root_n_and_efficiency + `in_sample_agreement` | 3 × 700 + 700 in-sample | 500-8,000 | 2,800 |
| interval_calibration | 1 × 4,000 (controls reuse) | 2,000 | 4,000 |
| type_i_error, power | 2 × 800 | 4,000 | 1,600 |
| targeting_necessity, projection_necessity | positive reuses DR fits; + 1,000 untargeted, + 1,000 uniform | 2,000 | 2,000 |
| crossfit_overfitting | 2 × 8,000 | 1,000 | 16,000 |
| link_calibration | 1 × 4,000 (control reuses) | 2,000 | 4,000 |
| simultaneous_coverage | 2,400-9,600 (control reuses) | 2,500 | 2,400-9,600 |

Total about 38,000-45,000 Python fits; at 0.2-0.6 s each, 3-8 CPU-hours; about 1 hour wall on 16
cores including the R phase.

### 3.5 Studies that must not move""")

rep("""| record | name "cross-fitted longitudinal MSM projection",""",
"""| modules | every imported study module (`canonical_crossfit_longitudinal_msm.py`, `crossfit_longitudinal_msm_properties.py`, `canonical_longitudinal_msm.py`, `longitudinal_msm_properties.py`, `ltmle_crossfit_properties.py`, `canonical_ltmle.py`, `discrete_law_longitudinal.py`, and whatever else the import walk reaches, e.g. `fractional_glm.py`), the evidence files the sibling records list, both R runners (`lmtp_ltmle/run_study.R`, `lmtp_ltmle_msm/run_study.R`), `lmtp_crossfit/Dockerfile`, `lmtp_crossfit/audit.py`, `lmtp_crossfit_adapter.R`, so `test_study_provenance` passes |
| record | name "cross-fitted longitudinal MSM projection",""")

rep("""   lists X25-born rows; the validation grid row; the new method-evidence page""",
"""   lists X25-born rows; the validation grid row; `docs/architecture-invariants.md:490-506` (add:
   under cross-fitting the fold recursions run per cell and untargeted, only the pooled update is
   lockstep, and no pooled coefficient and no `beta` returns to a fold regression);
   `method-evidence/ordinary-longitudinal-msm-projection.md:135-136` ("Cross-fitted ... remains
   refused"): find whether the text comes from the registry or `descriptions.py`, edit that source,
   and regenerate the page with `tests.studies.evidence.document`, never by hand;
   `msm-projections.md` "Under a link, one round of the alternation is a whole backward pass":
   scope it to `n_folds=1` and add the cross-fitted sentence (a round re-solves the pooled update
   only); re-grep `docs/` for `fold-fluctuated working-model`, `stitching`, `z_tolerance`,
   `STITCHED_SCORE`; the new method-evidence page""")

rep("""exact identities only, no repeated-sampling cell; the `lmtp` pairing compares two constructions).""",
"""exact identities only, no repeated-sampling cell; the `lmtp` pairing compares two constructions and
carries the `9996b04` caveat). The theory sentence is 2.1's remainder statement.""")

rep("""| Q5 | Survival / competing / weighted / clustered MSMs get no repeated-sampling cell | Accepted limit: each reduces exactly (T1, T9, T10, T11) to a per-regimen cross-fitted fit that a registered study covers, and the projection is a fixed map. Page states it. Not a roadmap item |""",
"""| Q5 | Survival / competing / weighted / clustered MSMs get no repeated-sampling cell | Accepted limit: unsaturated survival, competing-risk, weighted and clustered projections have fast-tier exact identities only (T3, T4, T9, T10, T11). Only a saturated design reduces exactly (T1) to a per-regimen cross-fitted fit that a registered study covers. The in-sample page has the same limit (`ordinary-longitudinal-msm-projection.md:142`). Page states it. Not a roadmap item |""")

rep("""| Q4 | Policy cells | 2.9: X27 first, policy-cell cross-fit moves to F1; orchestrator amends F1-plan |""",
"""| Q4 | Policy cells | 2.9: X27 first, policy-cell cross-fit moves to F1. Orchestrator approved; F1-plan amended (including the fold-recursion carry) |""")

rep("""| R2 | logit `link_calibration` alternation fails to converge on a replicate (a failed replicate is refused by the harness) | failure-only probe of 2,000 draws in the smoke; if any failure, drop the link cell before declaration and state it as a limit (decided now; no law/learner change) |""",
"""| R2 | logit `link_calibration` alternation fails to converge on a replicate | the 3.4 failure rule: failure-only probe of 2,000 draws before declaration; any failure drops the cell (stated as a limit); a failure in the full run is red under the red-cell policy (decided now; no law/learner change, no redraw) |""")

rep("""   `msm=` message names X27; confirm F1 has not merged (if it has, stop and re-plan 2.9).""",
"""   `msm=` message names X27; confirm F1 has not merged (if it has, stop and re-plan 2.9); confirm
   `F1-plan.md` carries the 2.9 amendment (R12 gone; both pooled functions and the fold recursion
   carry the policy).""")

rep("""5. `sequential.py`: delete `_FoldSolve`, `aggregate_fold_fluctuations`, fold slabs and
   `cumulative_with_unbounded(fold=)` (2.5). `validation/longitudinal.py`: delete the MSM stitching
   branch.""",
"""5. Apply 2.5 tables A and B in full (fold-local path, slabs, `cross_fit_companion` to
   `cross_fit_predictions`, `warn_on_fold_convergence`, the `prepare_node` parameters, the stitching
   machinery in `validation/longitudinal.py` and `assessment.py`, stale docstrings).""")

s += """
---

## Review disposition (`X27-plan-review.md`, rev 1 to rev 2)

| finding | disposition | where |
| --- | --- | --- |
| 1 T7 design identity | adopted; confirmed in code (`_Pass.design` comment: it differs from the reported `beta` by up to `tol`). T7 checks against the last round's input `beta`; the recorded design is the last pass's on both paths | 2.2 "last-pass design", T7 |
| 2 deletion inventory | adopted in full | 2.5 table A, D2, step 5 |
| 3 stitching machinery | adopted: delete the constant, `z_tolerance`, `z`, `_standardized_score`, the dead branches and the e2e test | 2.4, 2.5 table B, T6, step 9 |
| 4 overfitting cell | adopted: four regimens, unsaturated, `project_means` truth (exists at `canonical_longitudinal_msm.py:161`), refusal rate measured | 3.4 |
| 5 seeds and failures | adopted: new `SEED`, stream keys, paired reuse, one failure rule | 3.4, R2 |
| 6 docs inventory | adopted | step 9, 2.8 |
| 7 remainder step | adopted, with the arXiv v4 verification and published locators | 2.1, 2.8 |
| 8 test details | adopted (T14 five-seed bound, T3 logit, T7 count and class counter, T8 wording, T13 runtime string, dynamic and three-level cells, T12 bootstrap run, T11 `ddof=1`) | 3.1 |
| 9 F1 sign-off and fold carry | adopted; orchestrator sign-off recorded; F1-plan amended by the orchestrator | 2.9, step 1, Q4 |
| 10 `lmtp` pairing caveats and modules | adopted | 3.3, 3.4 modules |
| 11 budget and red-cell wording | adopted: per-family table; no re-run when no defect | 3.4 |
| 12 Q5 wording | adopted | Q5 |

No finding rejected.
"""
open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")

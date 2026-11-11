# X97 part B: review of plan rev 1

**Verdict: amend then implement.**

Counts: 0 blockers, 4 majors, 6 minors, 4 nits.

Reviewer: adversarial statistician and code reviewer, 2026-11-11. Code read at cleverly-tmle
`f22208d8` (`git log -1` gives `f22208d834f0faf3519816ffea76be6e0265ee61`). Every `file:line`
below was opened. Section 9 (part C) is a placeholder, as it should be. I did not review it.

The theory holds. One pooled fluctuation solves every score equation the reported estimates
need, the log-ratio alternation has the right fixed point, the `-Var_n(tau*)` bound is exact,
the linear-remainder verdict passes, and every design number I recomputed matches. The four
majors concern the evidence. One unit mutation cannot fail on the witness law, the few-cluster
status in the plan is wrong, the targeted rerun of `conditional-projection` rests on a false
premise, and the plan has no fresh declaration for that rerun.

## Scratch checks

The scripts are in `/tmp/claude-0/-home-user/53f32b06-63c0-5b6a-b81d-a015bb144e18/scratchpad/x97review/`
(`witness.py`, `rank.py`, `design.py`, `repeats.py`). Each ran in one process for under a minute.
`repeats.py` ran in a scratch venv with `cleverly[dev]` at `f22208d8`, which reported numpy
2.5.4, pandas 3.1.1, scipy 1.18.1 and scikit-learn 1.9.1 on Python 3.13.18.

- `python witness.py`:
  `E[S^2-SB^2] -0.639 E[(S-SB)tau] -0.131 psi12 -0.377`, `psiL12 -0.02794`,
  `resid SB on (1,S) 0.2143`, `2|psi12| 0.754`.
- `python rank.py` (the span of the fluctuation on the 3-cell law `tests/discrete_law.py`):
  `single (6, 5) rank 5`, `paired (6, 8) rank 6`, `diff paired rank 3`.
- `python design.py` (Gauss-Legendre, 48 nodes per axis):
  `paired_2k: psi12=0.00217 unpaired(rd)=3.025`;
  `paired_cont_2k: psi12=-0.03000 unpaired(rd)=4.399`;
  `equal_cont_2k: psi12=0.00000 no_resid=0.246`;
  `power c=0.13: exact power n=2000: 0.9038` (0.854 at c = 0.12, 0.940 at c = 0.14);
  `paired_crr psiL12 0.001852`;
  `paired_dr_4k ... displacement own-SD (n=4000) -7.17`;
  `paired_crr_dr_4k ... displacement own-SD -4.08`;
  `paired_2k scores on noweight law: displacement -0.70` (own SD) and `-0.092` (TMLE-IC SD).
- In the scratch venv, from the cleverly-tmle root, with `Margins()` from
  `tests/studies/evidence/registry.py`: `rs.calibration_pass(Margins(), R, [1.0])` gives
  `2400 0.9767`, `3600 0.99923`, `4000 0.99977`, `4800 0.99998`, and the 32-row products
  `0.4703`, `0.9756`, `0.9927`, `0.9994`. `calibration_control_probability(m, 4000, r)` gives
  `1.0` at 0.246 and `0.0` at 3.03 and 4.40, because it is one-sided (below the band).
- `python repeats.py` (shipped `assess_score`, linear outcome, logistic g, n = 400):
  `repeats 1 -0.27137 0.03142`, `repeats 3 -0.26925 0.03123`, so no refusal. With 20 clusters:
  `status influence_curve df None`, `ci_lower -0.34276 ci_upper -0.20545`, `std_err 0.035030`.
  The half-width is 0.0687 = 1.96 x 0.03503, a normal reference.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `score_assessment` is a one-step at `effect_curves.py:757-866`. The log-ratio Newton step uses a `Q_t + Q_r` Jacobian (`:845-853`) | verified |
| estimates carry `UNCLASSIFIED` support (`_support.py:115-118`, `influence.py:1362`), and the limitation is stated at `conditional-projection.md:216` | verified. The scratch fit's `to_dict()` reads `support: experimental`, "built outside a classified fit" |
| `targeting_curve(compare=)` branch at `study.py:5337-5341`. Same-column `DataError` at `:5340` | verified |
| `_external_score` at `study.py:5090-5124`. R13 refusal constants at `:4122-4151` | verified |
| `_target` at `targeting_curves.py:952-1038`: numerators `(basis, -basis)` at `:978-980`, solve at `:991-999`, two `DataError`s at `:1000-1013`. `_span_basis` at `:907-919`. `TARGETING_SPAN_RTOL` at `:113` | verified. `_span_basis` returns `(basis, residual)` |
| `effect_modification_submodel(msm=)` at `submodel.py:1214-1291` takes per-arm numerators `(n, arms, p)` | verified (the targeting curves already pass that shape) |
| the log-CRR alternation at `targeting.py:737-827` restarts from `Qbar^0` each round, with `DEFAULT_MAX_OUTER` at `:195` and the stall factor at `:152` | verified. At exit it reports the `beta` the covariate used, and the failure is `"max_iter_reached"` when the last shift is above 1e-6 (`:843-847`) |
| one fluctuation along span{1, s1, s2} with numerators (B, -B) solves `P_n w f (Dtilde* - tau*) = 0` for every f in the span. That covers the ATE (1), each risk (s_k), each calibration ((1, s_k)) and the paired row (s1 - s2) | verified (algebra) |
| log-ratio numerators `(1,0)`, `(0,1)`, `(l_t(s_k), l_r(s_k))` and `(phi_k(e_k - 1), phi_k e_k)` give every equation of the arm means, the constant (`(l_t(c), l_r(c))` is a combination of the first two), the risks, the paired row and the calibration (the EIF of `E[phi((Q_t+Q_r)e - Q_t)]`). At the alternation's fixed point the calibration equation holds at the reported `beta` | verified (algebra). Convergence is not guaranteed in finite samples. See finding 5 |
| single-score TMLE risk difference `= P_n w (s - tau*)^2 - Var_{n,w}(tau*) >= -Var_{n,w}(tau*)` | verified (algebra, with mean-normalized w and the substitution ATE `P_n w tau*`) |
| KL reading of `R_L(s) - R_L(theta*)`, and the envelope argument for c | verified (algebra) |
| paired IC: the comparator terms cancel. The IC is identically 0 at s1 = s2 | verified |
| linear-remainder verdict "not of the form" | verified by the audit's test. No reduced regression is fitted on an estimated index. `s_k` are fixed. `beta_k` is finite-dimensional and the score equation holds at the reported value |
| witness numbers (section 4) | verified (`witness.py`) |
| design numbers: unpaired 3.03 and 4.40, no-residual 0.246, power 0.904 at c = 0.13, `psi_12` values, untargeted -7.2 and -4.1 | verified (`design.py`). "unpaired" uses the single risk-difference curves, comparator term included |
| per-row `calibration_pass` 0.9767, 0.9992 and 0.9998 at 2,400, 3,600 and 4,000, and the 32-row count | verified. The 32-row product at 4,000 is 0.9927, not 0.994 (nit) |
| controls detectable. The below-band control has probability 1.0 at 0.246. The above-band mirror is about 1 (the interval's low end is about 2.94 > 1.07 at ratio 3.03 and R = 4,000) | verified. The framework has an above-band rule (`property_verdicts.py:1158-1171`) |
| defect 1: `repeats > 1` reads draw 0 (`study.py:5212-5223`, `base.py:615-625`) | verified (code, and `repeats.py` accepts `repeats=3`) |
| defect 2: no cluster status or t reference (`effect_curves.py:858-865`) | real, but described wrongly. See finding 2 |
| sources: Theorem 1, Sec 3.1, Sec 3.2 (one-step CRR loss nonconvex, negative weights), Sec 4 Ex 1, Lemma 16 (`P1-sources.md` at 329f5d8, lines 25-80) | verified. P1-sources gives Lemma 16 as the "sufficient pointwise condition" for strong convexity, which "holds for CATE and CRR". Algorithm 2's arm-specific features `(H_1, H_2) phi` also support the arm-specific numerators |
| Yadlowsky Sec 2 p.5 "fixed and deterministic" and "conditional on S". Sec 7 and Sec 8 paired comparison (`X92-sources.md` lines 32, 38, 151-153) | verified |
| study and law lines (`conditional_projection.py:109-121, 199-256, 124-126, 177-191, 889-890, 914-915`; `targeting_curves.py:98-182`) | verified |
| doc lines (`conditional-effects.md:17, 108, 205, 358, 394, 422, 440`; user guide `:192`; `references.md:2652`; `evidence.md:552`; `validation-grid.md:82`; `index.md:35`; `conditional-projection.md:89-91`) | verified |
| `targeting_curve` reads no `targeting_scheme` or `cv_evaluation`, and no registered `targeting-curves` cell uses them (open question 5) | verified (grep of `tests/studies/targeting_curves.py`: no hit) |

## Findings

### 1. major: T7 mutation (c) cannot fail on the paired log-ratio fit of the 3-cell witness law

Evidence. `tests/discrete_law.py` has three W cells, so the space of numerator pairs
`(c_t, c_r)` has dimension 6. `rank.py` finds that the eight log-ratio columns of the paired fit
have rank 6 (`paired (6, 8) rank 6`, smallest singular value 0.021). The fluctuation therefore
saturates every pair equation. Whatever `beta` the calibration columns read, the targeted
`Q*` solves all six cell-arm equations, and with the oracle g on the exact law it equals the
truth. Freezing `beta` at its initial value (mutation (c)) then moves nothing. The difference
scale saturates too (`diff paired rank 3`), so every paired T7 check passes for any numerator
error that keeps full rank. The plan says "the variant law is chosen so all three do". A choice
of `q` cannot fix a rank argument. The single-score log-ratio span has rank 5 of 6
(`single (6, 5) rank 5`, smallest singular value 1.5e-3), so (c) can fail there, but only weakly.

Remediation. Run T7 on a witness law with at least five W cells (for example a
`cell_counts(p_w=...)` variant with five levels). Assert in the test that the span rank is below
`2 x cells` on the log-ratio scale and below `cells` on the difference scale before reading any
mutation. Keep each mutation's miss floor of at least 1e-3, recomputed on the new law. T2 and
T8 have the same weakness on a saturated span, so move them to the same law.

### 2. major: the few-cluster rule in defect 2 and T12 is wrong

Evidence. `cluster_inference_status` (`src/cleverly/inference/cluster.py:568-636`) returns
`"no_cluster_variance_plugin"` below `MINIMUM_T_REFERENCE_CLUSTERS = 3`, `"few_cluster_plugin"`
from 3 to `MINIMUM_INTERVAL_CLUSTERS - 1 = 9`, and `"influence_curve"` from 10 up. Its own
doctest says `cluster_inference_status(np.repeat(np.arange(10), 3))` gives `'influence_curve'`.
`cluster_reference_df` (`:639-697`) gives `J - 2` degrees of freedom below
`FEW_CLUSTER_THRESHOLD = 40` and raises `ValueError` below 3 (`_inference_status.py:85-98`).
Plan section 1 says a fit with 3 to 39 clusters lacks a `few_cluster_plugin` status, and T12
expects 20 clusters to stamp `few_cluster_plugin`. The correct reading at 20 clusters is
`influence_curve` with a t reference on 18 degrees of freedom. The real defect, confirmed by
`repeats.py`, is a normal-reference interval at 20 clusters (half-width 1.96 SE), plus no
status for 3 to 9 clusters and no withholding below 3. An implementation built to the plan
would stamp the wrong status, or T12 would fail.

Remediation. Restate defect 2 as three cases. Below 40 clusters the interval takes a t
reference on `J - 2` degrees of freedom. From 3 to 9 clusters the status is
`few_cluster_plugin`. Below 3 the status is `no_cluster_variance_plugin`, with no interval and
no call to `cluster_reference_df`. Rewrite T12 to check 20 clusters (`influence_curve`, df 18,
t half-width), 5 clusters (`few_cluster_plugin`, df 3) and 2 clusters (withheld). Have each case
compare the half-width with the normal one, so that a dropped reference fails.

### 3. major: the targeted rerun of `assess_score_2k` rests on conditions that do not hold

Evidence. Section 5.2 says the "unchanged path" and "runtime" conditions of the targeted rerun
(`docs/development/testing-strategy.md:82-122`) hold. Three facts contradict this.

- **Stale path.** The `conditional-projection` artifacts were written at `00a9c839`
  (`manifest.json` `cleverly_commit`). `git log --oneline 00a9c839..f22208d8 | wc -l` gives
  543 commits. `git diff --stat` over the projection's path (`effect_curves.py`,
  `effect_modification.py`, `estimators/targeting.py`, `estimators/tmle.py`, `fluctuation/`,
  `inference/`, `learners/`) gives 969 insertions and 392 deletions. That includes
  `super_learner.py` (+218/-), which the 43.8 CPU-hour `weighted_sl_2k` group uses. The plan's
  argument covers only this PR's diff (`_pseudo_outcomes` byte-identical). It never audits
  whether the inherited groups' code is unchanged since the run.
- **Stack.** The recorded stack is numpy 2.5.3 and pandas 3.0.5. A fresh
  `uv pip install -e .[dev]` resolves numpy 2.5.4 and pandas 3.1.1, so the stack holds only if
  the runner brief pins it.
- **Tooling.** No harness path exists for a targeted rerun. `declared_run.py` accepts only
  `--output`, `--jobs` and `--fresh` (`:9-12, 159-161`). Its cache key hashes the tree, so it
  cannot inherit phases after a source change. No committed manifest carries a
  baseline or inherited record (a key search over `tests/canonical/*/manifest.json` finds
  none). The 0.5 CPU-hour estimate leaves out the selection, merge and manifest code and their
  review.

Remediation. Make the full declared run of `conditional-projection` (about 51 CPU-hours, a
local-queue item) the planned route. It is the best option under Eric's rule and also refreshes
groups computed 543 commits ago. Keep the targeted rerun only if the plan adds three things: a
written audit of `00a9c839..HEAD` showing the inherited groups' result-determining code
unchanged, a pinned stack in the brief, and the targeted-rerun tooling with its tests and the
independent review. Update open question 2 to match.

### 4. major: no fresh declaration is planned for the `conditional-projection` rerun

Evidence. Section 5.2 says "the declared red-cell reading ... applies unchanged" and the study
module does not change. The estimator of three gated cells changes from the one-step to the
TMLE, which is a result-determining change (`method-benchmarking.md:579-600`, "What makes a
study stale"). The study's design test sizes `R_GLM = 4,800`
(`conditional_projection.py:452`) from `tests/studies/conditional_projection_pilot.csv`, whose
`assess_score_2k` rows (lines 32-34) are one-step ratios. `guide/studies.md` step 1 and the
red-cell route (`method-benchmarking.md`, "Red cells") need a declaration commit that states
what changed and why before a rerun. The plan instead borrows the TMLE ratio from the
`score-assessment` pilot's `paired_2k` single rows. Those come from a different fluctuation:
span {1, S, S_B} against {1, S} for the no-compare fit the cells measure.

Remediation. Add a declaration commit for `conditional-projection` before the run. Pilot the
no-compare `assess_score` TMLE on the `assess` law (800 fits), replace the three pilot rows,
let `test_conditional_projection_design.py` recompute the pass probability at R = 4,800, and
record the estimator change and its reason in `regenerate.py`'s docstring. Then run the design
review of `guide/studies.md` step 2 on it.

### 5. minor: the log-ratio alternation has no failure path

Evidence. Section 2.4 gives the loop, `DEFAULT_MAX_OUTER` and the stall rule, but not what the
assessment does on a `"max_iter_reached"` exit. `solve_with_projection` reports that exit and
does not raise (`targeting.py:843-847`). `solve_pooled` raises `DataError` only for the inner
solve (plan 3.1).

Remediation. Raise a `DataError` worded as the targeting-curve one when the last relative
`beta` shift exceeds `_UNSOLVED`. Report the `beta` the covariate used, as the shipped loop
does, and add a unit test that forces the cap.

### 6. minor: T15 cannot show a result-neutral refactor as written

Evidence. "`targeting_fit` outputs equal the pre-refactor arrays" needs arrays from before the
refactor, and the plan commits none. "The existing tests stay green" is a weaker check,
because the exact-law tests use oracle nuisances, where epsilon = 0 and the fluctuation is
idle. The `targeting-curves` artifacts stay valid either way. `study_module_sha256` lists only
`tests/` modules (manifest keys checked), `test_study_provenance.py` walks only `tests/`
imports, and no `targeting-curves` module changes. Their validity still rests on the refactor
being bit-neutral.

Remediation. Before the refactor, run a script at `f22208d8` that fits `targeting_fit` on a
non-oracle fixture (a wrong outcome regression, so epsilon is nonzero) and on one
`targeting-curves` cell-H replicate at its seed. Save `tau`, `targeted`, `one_step`, `span` and
the half-sample draws. Re-run at the branch head, require `np.array_equal`, and record both
commands and results in `rows/X97/progress.md`.

### 7. minor: the docs and test list is incomplete

Evidence. `grep -rln "assess_score\|score_assessment\|ScoreAssessment"` over `docs`, `tests`,
`src` and `README.md` finds files the plan's table omits.

- `docs/api/results-assessment.md:41, 57`
- `docs/technical-reference/method-evidence/index.md:90`, the toctree. A new
  `score-assessment.md` outside it fails `nox -s docs -W`.
- `tests/unit/summary_fixtures/conditional.py:127-252`, whose `read_score_assessment` fidelity
  reader sees the new METHOD line and columns.
- `tests/studies/evidence/descriptions.py:1184, 7469`, where the new study's cells need
  descriptions.
- `tests/studies/evidence/registry.py:727`, which registers studies.
- `tests/unit/test_estimator_contract.py:537`, where `"ScoreAssessment": "field"` meets the new
  fields.

`ep-assessment.md:154` and `ep-cate.md:306` stay true.

Remediation. Add these files to sections 5.1 and 6. Document the new frozen-dataclass fields
under `Parameters` (CLAUDE.md, "Docstrings").

### 8. minor: the sizing of the conditional-projection rerun reads the wrong pilot

This is the sizing half of finding 4, kept separate so it is not lost if the full-run route is
taken. Even a full rerun keeps `R_GLM = 4,800`, which was sized on the one-step ratio. The
TMLE ratio for the no-compare fit must be piloted on its own (finding 4's remediation covers it).

### 9. minor: the `-0.09` SD justification in 5.1 mixes units

Evidence. With `paired_2k`'s scores on the `noweight_law`, the plug-in displacement is -0.70 of
its own SD and -0.092 of the TMLE's IC SD at n = 4,000 (`design.py`). The DR controls' -7.2 and
-4.1 are in own-SD units, the unit the control rule reads (`conditional-projection.md:51`,
"outside ±0.25 of its own spread"). In those units the plan's rejected scores would have cleared
the 0.33 threshold. The reason given ("independent of the declared error") is also false on the
probability scale: `tau_w - tau` depends on W3 through the `0.4 sin(pi W3)` blip. The decision
is harmless, since the chosen scores give -7.2 and -4.1.

Remediation. State the rejected scores' displacement in own-SD units (-0.70), or drop the
sentence.

### 10. minor: refusals point at a roadmap item that will not list them

Evidence. The `n_bootstrap`, `target_weights`, stopping and `targeting_scheme` refusals name
`roadmap="X97"`. The planned roadmap section lists part B as "shipped" and part C only.

Remediation. List these gaps under the X97 roadmap section as open, or drop `roadmap=` from
them.

### 11. nit: "identically 0 with a known mechanism" needs the truncation not to bind

Section 2.6 says the remainder is identically 0 with a known treatment mechanism. The clever
covariate reads the fit's truncated g (`targeting_curves.py:922-924`), so the remainder is 0
only where `g_bounds` does not bind. Add that condition.

### 12. nit: the 32-row bound at 4,000 is 0.9927

Section 5.1 gives 0.994. The computed product is 0.9927, from 0.99977^32.

### 13. nit: seed 20261112 is already used

The planned study seed `20261112` is `SOBOL_CHECK_SEED` in
`tests/studies/targeting_curves_pilot.py:254`. It is not a study stream, but a fresh seed avoids
confusion.

### 14. nit: the single-score estimates depend on whether `compare=` is passed

With `compare=`, the span grows, so `risk_difference` and the calibration of `column` differ in
finite samples from a call without it. Both are valid. Say so in the user guide and the
docstring. Section 0 also cites EconML 0.16.0 for `RScorer` beside `DRTester` v0.17.0 from X92.
Name both versions where the docs cite them.

## Check-by-check

1. Code claims: all cited lines opened and correct, except the few-cluster description
   (finding 2).
2. Theory: estimand, identification, IC and remainder correct. Linear-remainder verdict passes.
   The intervals ship where Theorem 1 plus the product remainder hold. No finding beyond nit 11.
3. Sources: locators match P1-sources and X92-sources. No finding.
4. Scope: standard steps (linearity, a fixed-dimension stack, the shipped alternation).
   Refusals are explicit. Study time is traded for quality only in the targeted rerun
   (finding 3).
5. Tests: witnesses exist for the residual term, the comparator terms, `1/Pi`, truncation,
   weights and sign. T7(c) and the paired T7 checks are blind on the 3-cell law (finding 1). T12
   checks the wrong status (finding 2).
6. Studies: every control is computed and powered (verified). Cell sizes are computed, not
   copied. The red-cell reading is declared for the new study but not refreshed for
   `conditional-projection` (finding 4).
7. Docs: list incomplete (finding 7).
8. Open questions:
   1. Agree. Refuse three or more scores in B.
   2. Full declared run, not the targeted rerun (finding 3).
   3. Agree. Keep the one-step private.
   4. Agree, with nit 14.
   5. Agree. Refuse in this PR. No registered `targeting-curves` cell sets either option, so no
      study moves.
   6. Agree. Two-sided.
   7. Eric decides. No technical objection.
9. Fluctuation: verified. Every equation is in the span on both scales. The log-ratio fixed point
   solves all equations at the reported `beta`. The `-Var_n(tau*)` bound is exact. Failure path:
   finding 5.
10. Refactor: the artifacts stay valid (no src hashes are gated or listed). "Result-neutral" is
    testable only with the before/after arrays of finding 6.
11. Provenance: regeneration is required and allowed. The targeted route fails its conditions
    (finding 3). No fresh declaration is planned (finding 4).
12. Defects: both real. The cluster defect is mis-stated (finding 2).

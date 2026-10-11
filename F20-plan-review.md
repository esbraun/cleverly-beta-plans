# F20 plan review (Opus, high effort, 2026-10-02)

Reviewed: `F20-plan.md` revision 1 with its "Orchestrator decisions" section; `_f20_design.py`;
the worktree `cleverly-tmle-beta-f20` at `6a55f038` (read only). Policy: `AGENT-BRIEF.md`
(generous natural extensions). The previous reviewer's partial note ("D7 is confirmed real and
the seeds collide with an existing study") is verified below as findings 1 and 2.

Review probes (plans dir, never commit): `_f20_review_d7.py` (previous reviewer),
`_f20_review_parents.py` (what each parent admits in sample today), `_f20_review_band.py`
(exact EIF covariance on L1 and the band-control design numbers). Each probe ran with the
worktree venv and `PYTHONPATH=<wt>/src;<wt>`.

Verdict: **adopt with changes.** The mathematics of the plan is right: the separately targeted
stack is a valid fixed-dimension stack, D3 is a natural extension, D5 moves no shipped number,
D6 is right, and D7 is a real defect. The plan needs one hard fix (seeds), several study-wiring
corrections, and two decisions (Q1 and the weights/cluster refusals).

---

## Findings

### 1. D7 is a real, shipped defect. The plan's description of the post-F20 effect is slightly wrong (Medium)

Evidence. `_f20_review_d7.py`: an in-sample `delta=` fit with `estimands="all"`,
`n_bootstrap=3`, oracle learners, raises
`RuntimeError: all 3 bootstrap replicates failed; the fit is too unstable to bootstrap. Check
res.diagnostics.support() and consider tighter g_bounds.` Cause:
`TMLE._bootstrap_point_estimates` (`tmle.py:4154`) calls the raw
`resolve_estimands(self.estimands, ...)`, so every replicate requests `ey_obs`, `par`, `paf`, which
`_preflight_fit_configuration` (`tmle.py:1338-1346`) and `_resolve_natural_course_contract`
(`tmle.py:1919-1925`) dropped for the point fit. Each replicate then raises the F20 refusal at
`targets/base.py:433`. `run_bootstrap` (`inference/bootstrap.py:305-323`) swallows every replicate
exception, so the user reads a false "unstable" message. The same re-resolution affects
`intermediate=` with `estimands="all"` (the same drop, line 1340). No registered study sets
`n_bootstrap` (grep of `tests/studies/*.py`), so the fix moves no study.

Correction. After F20 *without* the fix, the replicates would not fail. They would run the joint
route (natural-course plus mean fluctuation) and publish draws for three unreported names in
`res.bootstrap.draws`, at about 1.3 times the cost. `attach_bootstrap` reads only reported names
(`base.py:1700`), so the reported bootstrap intervals would not change. "Silent target-set
mismatch" overstates it. The fix is still right.

Required plan change.
- Pass the point fit's resolved tuple into the replicate closure (for example
  `lambda replicate: self._bootstrap_point_estimates(replicate, intermediate_value, estimands)`,
  with `estimands` from the fit), and delete the `resolve_estimands` call at line 4154. This
  also stops a replicate that loses an arm from resolving a different name set.
- Regression tests: (a) `delta=` + `"all"` + `n_bootstrap=3` succeeds and
  `set(res.bootstrap.draws) == set(res.estimates)`; (b) the same for `intermediate=` + `"all"`;
  (c) a test that a replicate exception other than a refusal is still counted, so the fix does not
  change failure accounting.
- Rewrite the D7 row and the 2.6 bootstrap row with the corrected description.

### 2. The declared seeds collide with `canonical-cde-tmle` (High; must fix before the declaration commit)

Evidence. `tests/studies/canonical_cde_tmle.py:35` `SEED = 20261021` and line 54
`resampling_seed=20261022`; `tests/canonical/tmle_cde/manifest.json:27-28` records both. The plan
declares the same pair. `replicate_seed` (`tests/studies/evidence/seeds.py`) spawns
`SeedSequence(entropy=record.seed, spawn_key=(scenario_index, replicate))`, so scenario 0,
replication k of both studies would get the same generator state. Property streams from
`stream_seed` collide on any shared label (for example `"double_robustness"`). No gate catches a
cross-study seed collision with different laws, so this would ship silently.

Required plan change. Use an unused pair. `git grep` across all beta worktrees and plans shows
2026200x is used once (`SEED = 20262000`), and X23 reserves 20262301/20262302. Proposal:
`SEED = 20262021`, `resampling_seed = 20262022`. The implementer must re-grep after the merges,
including the RM36, X20, F4 and X23 worktrees and plans, and record the check in
`F20-progress.md`.

### 3. D1 (separate targeting) is valid. Keep it, and add two safeguards (Low)

Theory. Each parent TMLE solves its own efficient score on the same n iid rows and is
asymptotically linear with its own curve, under its own conditions. A finite stack of
asymptotically linear estimators on the same rows is jointly asymptotically linear with the
stacked curve: the remainders are each $o_P(n^{-1/2})$, and Cramer-Wold gives joint normality with
covariance $P_0[D_jD_k]$. No shared fluctuation parameter is needed. X18's contract says so
("Separate targeting of each parent is valid too, because the stack needs only that each parent is
asymptotically linear"). The plan's two-sentence reason (each coordinate stays the shipped
estimator bit for bit; a pooled fluctuation would move co-reported arm means) is correct. The
same holds for the stacked CV form, because both stacked parents use the same package-generated
folds (`_repeat_draws` does not read the estimands) and the same learner seeds
(`_resolve_learner(..., seed=seed)` per role, so fitting `g` in the joint fit does not shift the
`Q` or `pi` seeds).

Consequence to state in the contract. $\hat\psi_{\mathrm{obs}}$ and $\hat\psi_{a_0}$ are plug-ins
of two different targeted regressions. The report is therefore not a single substitution
estimator: $\hat\psi_{\mathrm{obs}}$ need not equal $\sum_a P_n[1\{A=a\}\bar Q^*_{\mathrm{mean}}(a,W)]$.
This does not affect validity. The page states it in one sentence.

Required plan change.
- Implementation hazard. `_estimates_for` (`tmle.py:4052-4055`) maps `group == "natural_course"`
  to `target_group = "mean"` and builds every requested mean-group target from that context. On
  the joint route the natural-course iteration must build **no** target. Otherwise it would emit
  `ey0`, `par`, and so on from the natural-course submodel context, and dict order would decide
  which copy survives. Add mutation **M9**: let the natural-course iteration build the
  mean-group targets; the bit-identity test (3.1) must fail.
- Replace the X18 contract sentence "Joint targeting is one pooled fluctuation..." in the shipped
  documentation with the chosen construction, and cite X18's own validity sentence.

### 4. D3 (lift the natural course's two-arm rule) qualifies. Add one preflight and three reader tests (Low-Medium)

Theory. Diaz, Carone and van der Laan (2016) put the whole covariate vector in their `W`; a
categorical `A` is part of it. `natural_course_submodel` (`fluctuation/submodel.py:493-525`)
already builds the realised-arm covariate from a `(n, K)` `pi` matrix. Nothing in the parent's
derivation reads the number of arms. Under the generous rule this is a natural extension and not
a new result.

Gap. `_preflight_natural_course_folds` asks response and outcome-class questions only. With
K = 3 a scalar stacked `ey_obs` fit can draw a training complement with no respondent in one arm.
The outcome learner then never sees that arm's design column, and the held-out predictions
extrapolate. The joint stacked route is safe, because it also runs the arm-indexed preflight. The
scalar K-arm stacked route is not.

Required plan change.
- For the scalar stacked natural course at K >= 3, also run the per-arm respondent check
  ("two respondents in each arm in the sample; one respondent in each arm in each complement"),
  with the natural-course subject sentence. Add a `DataError` test.
- Add K = 3 scalar `ey_obs` tests for `diagnostics.nuisance_models()`, the fit-time positivity
  warning (`missingness_at_realised_arm` at K = 3), and `truncation_curve(mechanism=True)`.
- The K = 3 scalar `ey_obs` evidence comes from the F20 three-arm cells through the bit-identity
  test. The evidence page must state that path.

### 5. D5 ("centered" for every estimate of a joint fit) moves no shipped number. The quoted identity is right (Low)

Evidence. The only `second_moment` site is `tmle.py:4046-4048`
(`"second_moment" if group == "natural_course" and self.cross_fit else "centered"`). On the joint
route the natural-course group reports nothing (finding 3), and the mean context declares
`"centered"`. The scalar stacked `ey_obs` keeps its rule. The arm-indexed stacked contract
already declares `"centered"`. No existing fit changes. The plan's relation
`var_c = var_sm * n/(n-1) - mean(ic)**2/(n-1)` is algebraically exact: it follows from
$\sum(\mathrm{IC}-\overline{\mathrm{IC}})^2=\sum\mathrm{IC}^2-n\overline{\mathrm{IC}}^2$ and the
two definitions at `inference/cluster.py:249-285`. The two rules differ by $n/(n-1)$ plus a
term of the order of the squared targeting tolerance.

Required plan change.
- Pin the relation with `rtol=1e-12`, not as a bit-exact equality. The two association orders
  differ in the last bits (the docstring at `cluster.py:268-269` warns about this).
- State on the CV page that the same `ey_obs` reports a second-moment SE alone and a centered SE
  in a joint fit, and that the ratio is $\sqrt{n/(n-1)}$ to the targeting tolerance.

### 6. D6 (no new PAF guard) is right (Low; no change)

On the MAR route $\hat\psi_{\mathrm{obs}}=P_n m^*$, and a logistic fluctuation of a bounded
binary regression gives $m^*\in(0,1)$. The shipped `observed.psi <= 0.0` `ValueError`
(`targets/builtin.py:347`) and `undefined_when` stay. The complete-data rule can actually reach
zero (no events); the MAR rule cannot. The inherited "bounded away from zero" condition is the
honest statement. Keep the X20 log-ratio pointer as an option, as written.

### 7. Refusal list under the generous rule (Medium; decision)

`_f20_review_parents.py` shows that in sample, with `delta=`, the **arm parent** (`ey0`, `ey1`)
accepts `id=`, `weights=` and `n_bootstrap`, and the **natural-course parent** refuses all three
(`tmle.py:1961-1966`). The R comparator `tmle` 2.1.1 supports `id=` and `obsWeights=` on both
paths: `calcParameters` multiplies each curve by `obsWeights` and aggregates by
`by(IC, id, mean)` (verified in the `cleverly-tmle-mar:2.1.1` image, finding 10).

| composition | plan | decision | reason |
| --- | --- | --- | --- |
| `id=` (in sample) | refuse | **admit**, scalar and joint | "cluster as unit" is an enumerated standard step in the brief. The targeting is unchanged; only the variance uses cluster sums, which `TargetContext.finish` already does. R `tmle(id=)` pairs it. `few_cluster_plugin` and the X24 rules apply unchanged. Cross-fitted stays refused, because `second_moment` refuses clusters (`results.py:86`) and X24/X25 own the stacked clustered case |
| `weights=` fixed (in sample) | refuse | **admit**, scalar and joint | a fixed weight defines a tilted law, the step that X23 and both complete-data parents use. `natural_course_mean` already takes `weights`. R `obsWeights=` pairs it. `weights_estimated=True` keeps `estimated_weight_plugin` |
| `strata=` | refuse | keep | the stratum natural course needs a stratum-indexed fluctuation, which X8 (tracker row 4d) delivers for the targets fluctuated marginally. Cite X8 in the message |
| `n_bootstrap` | refuse | keep | no audited bootstrap result covers any TMLE fit here (roadmap F2: "existing bootstrap inference is not this procedure"), and no registered study sets `n_bootstrap`. D7 still lands |
| `CTMLE` | refuse | keep | no collaborative natural-course parent (`ctmle.py:1268-1273`); F5 |
| `DRTMLE` | refuse | keep in this PR, see Q1 (finding 8) | |
| `DRTMLE(guard=())` | refuse | keep, but write the remedy | after X23 this route is the shipped missing-outcome TMLE path bit for bit. The message should say "`guard=()` is the ordinary TMLE; use `TMLE`". This is not an alias, because `_assessment_method` differs and every post-fit reader would need a check |

Required plan change. Lift the `id=` and `weights=` refusals in sample for the natural-course
contract (scalar and joint). Add a primary scenario for each, paired with R:
`binary_mar_attributable_clustered` (a clustered MAR sampler with a declared cluster count of at
least 40, so the fit stays on `influence_curve`) and `binary_mar_attributable_weighted` (L1 with a
declared weight function, truth from `discrete_law_mar.weighted_functional`). Add Gateaux witnesses
on `weighted_eif` and a cluster-sum variance test. If the clustered sampler costs more than
1 CPU-hour, record the measured cost and the reason in the plan, and keep only the clustered
refusal. Do not add a roadmap row. Update `scope-and-refusals.md` (the natural-course contract
table "rows" line) to match.

### 8. Q1: DR-TMLE PAR/PAF is not feasible in this PR. Record the reason and the follow-up in the plan (decision)

The orchestrator's condition is "a fixed-dimension stack of the DR-TMLE natural-course mean
(Benkeser Theorem 1 with Delta as the treatment) and the shipped/X23 DR-TMLE arm mean, with
modest code." The stack step qualifies. The first coordinate does not exist.

- No DR-TMLE natural-course parent ships, and X23 does not build one. X23's composite
  (`X23-plan.md` 2.3, I1-I4) is per arm. It uses $C_a=\Delta_A\Delta_Y1\{A=a\}$, covariates `W`,
  and counterfactual columns evaluated with the arm set on every row. The natural course needs
  Theorem 1 on $O'=((A,W),\Delta_Y,\Delta_YY)$, with the regression and the mechanism evaluated
  at the **realised** arm, and reduced regressions over $\bar m(A,W)$ and $\pi(A,W)$. That is a
  second view kind, a second set of reduced regressions, and a second set of post-fit readers
  (correction check, truncation, retarget, nuisance diagnostics through X23's
  `targeting_data`).
- Evidence for it is a parent's evidence: Gateaux and remainder witnesses for the corrected curve
  $D^*-D^*_Q-D^*_g$, guard and reduction variants, and a DR study with one-wrong and both-wrong
  coverage cells. It also needs a new R pairing: `drtmle` 1.1.2 with `A = rep(1, n)`,
  `W = cbind(A, W)`, `Y` with `NA` (`DeltaY = !is.na(Y)`), and supplied `Qn`/`gn`. That pairing
  is plausible but unverified. The scope is the size of X23 and not "modest code".

Required plan change. Replace the Q1 row with: "DR-TMLE PAR/PAF: refused in this PR because no
DR-TMLE natural-course parent exists. Follow-up (not a roadmap row yet): (1) a realised-arm
composite view in `estimators/composite.py` after X23, with indicator $\Delta_Y$ and covariates
$(A,W)$; (2) the DR-TMLE natural-course mean `ey_obs` at each guard and reduction; (3) the F20
stack through the same `TargetContext.natural_course` hook; (4) a study paired with `drtmle`
1.1.2 through the constant-treatment form, after a probe confirms that `drtmle` accepts a
one-level `A`." Design the F20 hook generically now: `TargetContext.natural_course` takes any
`ArmMean`, so the follow-up adds no second spelling.

### 9. Control-cell semantics: wire the study to the shared verdict machinery (Medium)

Evidence and gaps.
- **Family name.** The plan's DR cells (`mechanisms_correct`, `product_only`, `response_wrong`)
  are not description keys of `double_robustness` (`tests/studies/evidence/descriptions.py:654-688`).
  The MAR parent uses `mar_robustness`, with keys `both_correct`, `outcome_correct`,
  `mechanisms_correct`, `treatment_wrong` and `observation_wrong` (control)
  (`mar_tmle_properties.py:125`, `descriptions.py:710-745`). A key without a description fails
  the gate. Use `mar_robustness` and the existing keys. Rename `response_wrong` to
  `observation_wrong` (same configuration: `Q` and `pi` wrong, `g` right; PAR bias -0.195). Add
  `treatment_wrong` as a reference-path control (`Q` and `g` wrong, `pi` right). Its first-order
  PAR bias is -0.0371, about 2.5 per-replication SDs; review probe, `WRONG_G` from
  `mar_tmle_properties.py:58`. Add one new key, `("mar_robustness", "product_only")`. The
  benchmarking rule "double robustness includes a both-wrong nuisance control"
  (`method-benchmarking.md:146`) is met by `observation_wrong`, which is both-wrong for the
  natural-course coordinate. Say so in the page, or add `both_wrong` (PAR bias -0.414) as well.
- **Control verdict.** In a union-model family a control passes only when
  `bias_discriminated` **and** `se_ratio` lies in `UNION_MODEL_SE_BAND = (0.1, 10.0)`
  (`property_verdicts.py:100, 186-195`). State that rule in the plan's pass-rule paragraph.
- **The dropped-covariance controls are not a known calibration kind.** `calibration_verdicts`
  raises "unknown calibration cell kind" for an undeclared suffix
  (`test_evidence_framework.py`, `SE_CONTROL_SIDES` at `property_verdicts.py:826-829`). Dropping
  a positive cross-covariance inflates both SEs (exact ratios 1.951 and 1.715, confirmed). Name
  the cells `par__inflated_se_control` and `paf__inflated_se_control`, which already read the
  "above the band" rule. Do not add a new kind. Describe them in `descriptions.py` as "the
  cross-covariance of the two parent curves is dropped".
- **Bias margin.** The default `standardized_bias = 0.25` SD
  (`registry.py:39`). The complete-case controls displace PAR by 1.96 SD and PAF by 1.79 SD
  (`_f20_design.py`; PAF SD $1.437/\sqrt{2000}$). Both are discriminated at 1,200 replications.
  State the standardized numbers in the design test, not only the raw ones.

### 10. Comparator pairing: R `tmle` 2.1.1 returns curves. Use them (Low; resolves Q3)

Evidence. In the `cleverly-tmle-mar:2.1.1` image, `deparse(tmle:::calcParameters)` builds
`IC.EY1 <- obsWeights * (Delta/pDelta1 * (Y - Q[, ...]) + ...)` for the population-mean branch and
`IC.EY0`/`IC.EY1` for the arm branch. It aggregates by `id` and returns
`IC = list(IC.EY0, IC.EY1, IC.ATE, IC.logRR, IC.logOR)`. Its variance is `var(IC)/n.id`, the
centered rule.

Required plan change. Resolve Q3: read `fit$estimates$IC$IC.EY1` (natural course, constant `A`)
and `IC.EY0` (reference arm). Before the run, assert in the runner that `fit$estimates$IC` is
non-null, and check the access path once in a smoke run. Keep the `Qstar` rebuild only as a
cross-check in the smoke run, not as the primary source. With finding 7, pass `id=` and
`obsWeights=` to both R calls in the new scenarios. Name the reused container in the plan:
`tests/canonical/tmle_mar/Dockerfile` (gated hash), as `tmle_mar_natural_course` does. Add the new
directory's `regenerate.py` and `__init__.py`, and register the study in
`tests/canonical/regenerate.py`.

### 11. The band-control power is high. The plan's fallback is unnecessary (Low)

Evidence. `_f20_review_band.py`, exact EIF on L1 for (`ey_obs`, `ey0`, `par`, `paf`): SDs
0.7719, 1.0634, 0.6736, 1.4374. The correlation matrix has rank 2: `par` and `paf` are exact
linear combinations of the two parent curves at the EIF level, with eigenvalues {0, 0, 1.079,
2.921}. The pointwise joint coverage is p0 = 0.885, and the oracle max-t critical value is 2.320.
RM36's control rule (the 99% upper endpoint below 0.95; `default_band_properties.control_power`)
then has power > 0.9999 at R = 2,400.

Required plan change.
- Declare R = 2,400. Compute p0, c and the power with RM36's `design()` (it factorizes with
  `eigh` and clips eigenvalues, so the rank-2 matrix is handled). Commit the numbers in the design
  test. Delete the "may not reach 0.99" risk.
- **Q5 (adopted).** RM36 registers shapes (`default_band_properties.SHAPES`,
  `tests/unit/test_simultaneous_cell_design.py`). F20 adds new default-band shapes: in-sample
  binary (m = 4), in-sample K = 3 (`ey_obs`, three `ey`, `par[low]`, `paf[low]`), and the stacked
  binary and K = 3 joint fits. The stacked shape is the one D5 creates, so it must be measured.
  Add band cells for in-sample binary, in-sample K = 3 and stacked binary. Map the stacked K = 3
  shape to the stacked binary cell with a one-line reason, or add a fourth cell (about 2,400 x 1.5 s
  = 1 CPU-hour). Register every shape in RM36's gate.

### 12. Study record omissions (Medium)

The plan does not list several items that the framework requires (`method-benchmarking.md`
steps 1-6):

- the `StudyRecord` in `tests/studies/evidence/registry.py` (name, slug, artefacts, document and
  anchor, scenarios, `Margins()`, policy `gated`);
- `descriptions.py` entries for each new scenario, estimand label (`par[low]`, `paf[low]`), cell
  and family key (finding 9);
- the limitations cell, which names what the study does not reach: cross-fitted continuous,
  strata, bootstrap, DR-TMLE, C-TMLE, the realised-arm product-only rescue (it measures it
  rather than claims it);
- the measured-values table, and the three empty `<!-- generated: ... -->` blocks of the page;
- `declared_cells()` for the property families as well as the band, so that the truth-binding gate
  reads every cell;
- the primary-sampler seed ownership: the three L1 scenarios and the two L3 scenarios share laws.
  Decide `scenario_seed_owners` explicitly. Pairing in-sample with stacked on the same samples
  (owner = the in-sample scenario) makes the in-sample-versus-stacked comparison paired.

Truths, sizes and MC errors check out: truths 0.494, 0.380, 0.114, 0.2307692 (L1) and
0.533, 0.380, 0.153, 0.2871 (L3, arm index 0 = "low", which is not the default reference,
because codes sort to "high" first). EIF SDs 0.67359 and 1.43735. Coverage MC SEs 0.0077, 0.0063
and 0.0034. The DR limits are -0.177 (product only) and -0.195 (observation wrong). The budget
estimate (about 3 CPU-hours) is plausible; finding 7 adds about 0.3 CPU-hour.

### 13. Post-fit audit corrections (Medium)

- **Missingness tilt.** `reported_arm_parameters` already excludes attributable targets
  (`sensitivity/_parameters.py:222-234`), so the tilt never tilts `par`. The real hazard is
  narrower than "PASSED and silently tilt only `ey0`". An **explicit** request
  `estimands=["par", "ey0"]` silently returns `ey0` alone (only the stratum check runs on explicit
  names, `missingness.py:318-324`). The plan's rule to raise on the **default sweep** contradicts
  the shipped convention ("the default sweep skips whatever it cannot tilt -- a ratio, a stratum").
  Required: raise the natural-course sentence on an explicit request that names `ey_obs`, `par` or
  `paf`. Keep the default sweep skipping, but have it name the skipped natural-course targets in
  the capability row's note. Make the row `unavailable` with the new sentence only when no
  tiltable parameter is reported (the existing `tiltable_parameters` slot). Check what bare
  `tipping_gamma()` selects by default. If it picks `ey0` on a fit whose primary target is `par`,
  refuse; otherwise leave it.
- **Omitted-variable bound.** The plan is correct: append `_RESPONSE_TILT_POINTER`
  (`omitted_variable.py:290-293`) only when the requested parameter is tiltable.
- **E-value.** The sentence "target 'par' has no reference arm" is at `sensitivity/evalue.py:394`,
  and it is false. Q4 is accepted.
- **Missing row.** `is_natural_course_fit` stays scalar, so the joint fit gets the arm-propensity
  support report. The plan says so. Add one test that `diagnostics.support()` on a joint fit does
  **not** raise `NATURAL_COURSE_SUPPORT_REFUSAL`, and one that a scalar K = 3 `ey_obs` fit still
  does.

### 14. Tests and witnesses (Low)

- W1-W3 and M1-M8 are adequate. The covariance witness has ample power: correlation 0.7754, so
  M1 changes the PAR SE by a factor of 1.951, and the 1e-12 variance test fails on any dropped
  term. Add M9 (finding 3). Add **M10**: on the stacked joint fit, give `ey_obs` the
  `second_moment` rule; the band construction must raise and the D5 test must fail.
- The plan's sentence "a check at the truth is blind to the residual terms" holds for **point**
  checks and remainders, not for pointwise curve values. At exact nuisances the Gateaux check
  already sees $\Delta(Y-m)/\pi$ at each support point. The mutation rows remain right to run away
  from the truth. Reword the trap sentence so a later reader does not drop the at-truth curve test.
- The bit-identity test must use deterministic learners in **both** routes. State that the
  scalar route does not fit `g`, so the comparison covers `Q`, `pi`, the folds and the
  fluctuation only.

### 15. Overlaps and ordering (Low)

- X23 changes DR-TMLE routing (`missing_data_route`) and adds `treatment_delta=`. The natural-course
  contract must still refuse `ey_obs`, `par` and `paf` with a declared missing treatment through
  X23's shared gate (X23 M0). Re-pin after the merge.
- DR-TMLE's own estimand check (`drtmle.py:1201-1210`) admits `par`/`paf`/`ey_obs`, because they
  are `group == "mean"` (`MEAN_GROUP_ESTIMANDS`, `base.py:93`). The natural-course contract then
  refuses them. Keep that order and pin the message for `par` and `paf` under `DRTMLE` (the
  `test_estimator_variants_refuse_before_nuisance_fitting` parametrization in the plan).
- X20: `ratio("ey0", "ey_obs")` works on a joint fit only because every estimate is centered
  (D5). Add the one test the plan names.
- F4 and RM36 touch `tests/studies/evidence/*`, `descriptions.py` and the band gate. Re-read them
  in phase A.

### 16. Docs and roadmap (Low)

The plan's list is complete for the engine. Add: `scope-and-refusals.md` line 45 (the
"outside its two scalar TMLE contracts" row), because the contract is no longer scalar; the
`mar_robustness` description entries; the validation-grid row path
`docs/technical-reference/method-evidence/validation-grid.md`; and the reasons for the Q1 deferral
and the strata and bootstrap refusals on the theory page (with X8 and F2 links). The roadmap
deletes only F20's row and section. Q1 creates no row.

---

## Decisions on open questions

| id | decision |
| --- | --- |
| D1 | **accept** separate targeting (finding 3); add M9 and the non-substitution sentence |
| D2 | accept |
| D3 | **accept**, with the per-arm preflight for the scalar K-arm stacked fit and the reader tests (finding 4) |
| D4 | accepted by the orchestrator; no change |
| D5 | **accept**. It moves no shipped number. Pin with `rtol=1e-12` (finding 5) |
| D6 | accept (finding 6) |
| D7 | **accept**; real defect. Correct its description and add the `intermediate=` test (finding 1) |
| Q1 | **infeasible in this PR**. Record the reason and the four-step follow-up in the plan; no roadmap row (finding 8) |
| Q2 | **admit `id=` and fixed `weights=` in sample**, paired with R; keep strata (X8) and bootstrap (F2) refused (finding 7) |
| Q3 | R `tmle` 2.1.1 returns `fit$estimates$IC`; use it (finding 10) |
| Q4 | accept |
| Q5 | adopt. Register the in-sample binary, in-sample K = 3 and stacked shapes in RM36's gate (finding 11) |
| Q6 | accept (out of scope) |
| seeds | **change** to an unused pair, for example 20262021/20262022 (finding 2) |

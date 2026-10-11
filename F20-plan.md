# F20 plan: missing-outcome attributable effects (PAR and PAF with missing outcomes)

Revision 2 (planning agent, 2026-10-02). Adopts every finding and decision of
`F20-plan-review.md` (Opus review, 16 findings); see "Review disposition" at the end. Revision 2
changes: seeds (finding 2), D7 rewrite (1), M9/M10 and the non-substitution sentence (3, 14), the
scalar K-arm preflight (4), in-sample `id=` and fixed `weights=` admitted with two new paired
scenarios (7, Q2), the DR-TMLE follow-up recorded in the roadmap's F5 row (8, Q1), study wiring
to the shared verdict machinery (9, 12), R curves from `fit$estimates$IC` (10), band cells
registered in RM36's gate at R = 2,400 (11, Q5), and the narrowed tilt rule (13).

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f20` (branch `agent/beta-f20`, at
origin/main `6a55f038`, includes RM37). Merge order ahead of this row: RM36, X20, X18, F4, X23.
X18 moves F20 into the main grid (priority 1.4 in `_x18_roadmap_apply.py`) and rewrites its
section as a contract (`_x18_roadmap_sections.md`, "F20"). This PR delivers that contract and
deletes the row.

Planning probe (plans dir, never commit): `_f20_design.py` (exact-law limits of the controls).
All line numbers below are at `6a55f038`; re-grep after the merges.

---

## 1. Scope, contract, Definition of done

### 1.1 The row as X18 writes it (quoted from `_x18_roadmap_sections.md`)

| item | contract |
| --- | --- |
| base results | Díaz, Carone and van der Laan (2016), for the natural-course mean with an outcome missing at random. It ships as `ey_obs`, and Equation (3) gives its remainder. The shipped observational missing-outcome arm mean, with Díaz and van der Laan (2017), Section 2.1 and Equation (1), and Gruber and van der Laan (2012), Section 2.3 |
| steps | a fixed-dimension stack of $\hat\psi_{\mathrm{obs}}$ and $\hat\psi_{a_0}$ on the same rows. Linearity gives PAR; the delta method gives PAF, with the shipped complete-data denominator rule. Joint targeting is one pooled fluctuation with both clever covariates ... Separate targeting of each parent is valid too, because the stack needs only that each parent is asymptotically linear |
| objection search | none recorded |
| inherited conditions | the conditions of both parents on one observational law, with one outcome regression $E(Y\mid A,W,\Delta=1)$; treatment and response positivity; a PAF denominator bounded away from zero |
| scope | in sample first. The cross-fitted form is admitted only where both cross-fitted parents ship: the binary-outcome stacked natural course and the stacked arm-indexed contract. Otherwise F21 keeps the refusal |

Acceptance (quoted): exact reduction to complete-data PAR and PAF when $\Delta\equiv1$; nonzero
response-score witnesses on the natural-course and reference paths; covariance and denominator
mutation controls; a registered study on both attributable scales; an audit of every post-fit
capability, which keeps each unsupported assessment unavailable with a target-specific reason.

### 1.2 The contract this PR ships

**Estimand.** With $X=(A,W)$, $m(X)=E(Y\mid\Delta=1,X)$, $\pi(X)=P(\Delta=1\mid X)$,
$g(a\mid W)=P(A=a\mid W)$ and a declared reference arm $a_0$:

$$
\psi_{\mathrm{obs}}=E\{m(A,W)\},\qquad \psi_{a_0}=E\{m(a_0,W)\},\qquad
\mathrm{PAR}=\psi_{\mathrm{obs}}-\psi_{a_0},\qquad
\mathrm{PAF}=1-\psi_{a_0}/\psi_{\mathrm{obs}}.
$$

**Base results and locators.**

| parent | locator | shipped as |
| --- | --- | --- |
| natural-course mean under MAR | Díaz, Carone and van der Laan (2016), Section 2, Equations (1)-(5) (journal pp. 335-337; `docs/references.md` ~line 342). Their `W` is the package's `(A, W)`, their `A` is `Delta` | `ey_obs`, group `natural_course` (`fluctuation/submodel.py:480`, `inference/influence.py:820`) |
| stacked CV form of the same | Zheng and van der Laan (2011) Sections 2, 2.1, Theorem 2; Levy (2018) abstract and Section 3.1 (`point-treatment-tmle.md` ~line 200) | stacked natural-course contract, binary outcome |
| arm mean with MAR outcome | Díaz and van der Laan (2017) Section 2.1 and Equation (1); Gruber and van der Laan (2012) Section 2.3 (`docs/references.md` ~line 383) | `ey`/`ey0`/`ey1` in group `mean`, $h_a=1\{A=a\}/(g\pi)$ |
| stacked CV form of the same | the arm-indexed audit chain (`docs/references.md` "Source audit of stacked CV-TMLE for arm-indexed means with missing outcomes") | arm-indexed stacked contract |
| complete-data PAR/PAF transforms | Hubbard and van der Laan (2008) Equation (2), Section 4.6 | `_par`, `_paf` in `targets/builtin.py:329-355` |

**Steps (each a standard step of the Eligibility table).**

1. *Fixed-dimension stack.* Each parent is asymptotically linear on the same iid rows with
   curves $D_{\mathrm{obs}}=\frac{\Delta}{\pi}(Y-m)+m(A,W)-\psi_{\mathrm{obs}}$ and
   $D_{a_0}=\frac{1\{A=a_0\}\Delta}{g(a_0\mid W)\pi(a_0,W)}(Y-m)+m(a_0,W)-\psi_{a_0}$. By
   Cramér-Wold the pair is jointly asymptotically normal with covariance from the same-row curves.
2. *Linearity.* $D_{\mathrm{PAR}}=D_{\mathrm{obs}}-D_{a_0}$.
3. *Delta method.* $D_{\mathrm{PAF}}=-D_{a_0}/\psi_{\mathrm{obs}}+\psi_{a_0}D_{\mathrm{obs}}/\psi_{\mathrm{obs}}^2$,
   which is the shipped `_paf` curve verbatim.
4. *Targeting.* **Separate targeting** of each parent (decision D1, section 5): the shipped
   `natural_course` fluctuation and the shipped `mean` fluctuation, each from the same initial
   fit. X18 records separate targeting as valid ("Separate targeting of each parent is valid
   too, because the stack needs only that each parent is asymptotically linear"). It makes each
   coordinate of the stack the shipped estimator, bit for bit, so the parents' registered studies
   cover the coordinates. The stacked form holds for the same reason: both stacked parents use
   the same package-generated folds (`_repeat_draws` does not read the estimands) and per-role
   learner seeds (`_resolve_learner(..., seed=seed)`), so fitting `g` does not shift `Q` or `pi`.
   **Non-substitution sentence (contract and page):** $\hat\psi_{\mathrm{obs}}$ and
   $\hat\psi_{a_0}$ are plug-ins of two different targeted regressions, so the report is not one
   substitution estimator; $\hat\psi_{\mathrm{obs}}$ need not equal
   $\sum_a P_n[1\{A=a\}\bar Q^\*_{\mathrm{mean}}(a,W)]$. Validity does not depend on it.
5. *Cluster as the unit* (in sample, `id=`): the same curves summed within clusters, as
   `TargetContext.finish` already does for both parents' curves. *Fixed weights* (in sample,
   `weights=`): a fixed weight defines a tilted law; both curves carry the weight, as
   `natural_course_mean` and `counterfactual_means` already compute (finding 7).

**Inherited conditions (stated in the contract, one row each).**

| condition | from |
| --- | --- |
| iid rows, or independent clusters as the units (in sample, at least 40 clusters for the `influence_curve` status; the X24 rules apply unchanged), with optional fixed analysis weights that define the target law; one observational law for both means; one outcome regression $m$ fitted on respondents, one response mechanism $\pi(A,W)$ fitted on all rows; the treatment mechanism fitted on all rows | both parents |
| MAR: $Y\perp\Delta\mid A,W$; consistency and $Y(a_0)\perp A\mid W$ for the reference arm | both parents; the natural-course mean needs no treatment exchangeability |
| response positivity $\pi(A,W)>0$ a.s.; product positivity $g(a_0\mid W)\pi(a_0,W)>0$ a.s. | natural course; reference arm |
| remainder of the natural course $E_0[(1-\pi_0/\hat\pi)(\hat m-m_0)]$ is $o_P(n^{-1/2})$; remainder of the reference arm $E_0[(1-g_0\pi_0/(\hat g\hat\pi))(\hat Q-Q_0)(a_0,\cdot)]$ is $o_P(n^{-1/2})$ | D,C&vdL Eq. (3)/(5); `submodel.py` docstring lines 63-100 |
| in sample: the Donsker conditions of each parent. Cross-fitted: the stacked remainder $\sum_v (n_v/n)R_{2,v}$ of each parent | parents |
| PAF: $\psi_{\mathrm{obs}}$ bounded away from zero; binary outcome | delta method; shipped `requires_family="binomial"` |

**Consistency (union model), stated explicitly.** PAR and PAF are consistent if $\hat m$ is
consistent, or if both $\hat\pi$ and $\hat g\hat\pi$ at $a_0$ are consistent. A correct product
$\hat g\hat\pi$ with a wrong $\hat\pi$ rescues the reference arm and **not** the natural course.
That is the intersection of the parents' union models, and the study's `product_only` control
measures it (section 3).

### 1.3 Applicable Definition-of-done items (roadmap "Definition of done")

| item | how this PR meets it |
| --- | --- |
| estimand registered and covered in both directions by the oracle and evidence gates in `tests/unit/test_registry.py`, with an evidence row | `par`/`paf` are already registered. This PR adds `par`/`paf` to `tests/discrete_law_mar.functional` (that law is not one the registry gate walks, `discrete_law_mar.py` ~245), and rewrites the `par` and `paf` rows of `docs/technical-reference/evidence.md` (lines 55-56) to name the MAR oracle, the new Gateaux and remainder tests, and what none of them sees |
| every well-posed composition still refused has a pre-fit test pinning the refusal and message | section 2.7 lists each remaining refusal with its test |
| signs, masks, guards, counterfactual blocks that can vanish at truth have a nonzero witness or mutation control | section 3.2 (response-score witnesses on both paths; covariance, sign, denominator, complete-case and wrong-path mutations; `product_only` study control) |
| cross-module changes satisfy the architecture invariants | section 2.9 |
| reader-facing behavior, methodology, references, evidence updated | section 4, phases I and J |
| every relevant check ran locally; CI green | section 4, phases K and L |

---

## 2. Design

### 2.1 Estimators and routes covered

| route | admitted by this PR | why |
| --- | --- | --- |
| `TMLE` in sample, binary treatment, binary outcome | yes | both parents ship in sample |
| `TMLE` in sample, binary treatment, bounded-continuous outcome with declared `q_bounds` | yes, PAR only (`paf` keeps `requires_family="binomial"`) | both parents ship it; PAF is binary-only already |
| `TMLE` in sample, K ≥ 3 arms, any `reference=` | yes (decision D3) | the arm parent ships K arms in sample; the natural-course parent is arm-agnostic (A is part of D,C&vdL's `W`), and `natural_course_submodel` already builds a K-column $\pi$ |
| `TMLE` stacked CV-TMLE, binary outcome, binary or K-arm treatment | yes | both stacked parents ship for a binary outcome; arm-indexed is K-arm |
| `TMLE` stacked CV-TMLE, continuous outcome | refused | the stacked natural course refuses it (F21 follow-up "bounded-continuous stacked natural-course mean") |
| `TMLE` fold targeting, fold evaluation, repeats > 1, supplied split plan | refused | F21 (both parents refuse) |
| `TMLEMethod` / `CausalStudy` typed `PopulationAttributableRisk`, `PopulationAttributableFraction` with `PointTreatment(missingness=...)` | yes, on the admitted routes | `study.py:2227` refusal is lifted for those routes |
| `ey_obs` jointly with arm targets (`ey*`, `ate`, `rr`, `or`) and, in sample, `att`/`atc` | yes (decision D2) | the same stack; today refused by "request ey_obs by itself" (`tmle.py:1937`) |
| `CTMLE` | refused | no collaborative natural-course parent (`ctmle.py:1271` sentence; F5) |
| `DRTMLE` (every guard) | refused | no DR-TMLE natural-course parent ships, and X23 builds none (Q1, finding 8). The follow-up is recorded in the roadmap F5 row and section. `DRTMLE(guard=())` gets the remedy "`guard=()` is the ordinary TMLE; use `TMLE`" (not an alias: `_assessment_method` differs) |
| in-sample `id=` (scalar `ey_obs` and joint) | **admitted** (Q2, finding 7) | cluster as the unit; `TargetContext.finish` already sums curves by cluster; R `tmle(id=)` pairs it; `few_cluster_plugin` and X24 rules unchanged |
| in-sample fixed `weights=` (scalar and joint) | **admitted** (Q2) | a fixed weight defines a tilted law; `natural_course_mean` already takes `weights`; R `obsWeights=` pairs it. `weights_estimated=True` keeps `estimated_weight_plugin` |
| cross-fitted `id=` or `weights=` | refused | `second_moment` refuses clusters (`results.py:86`); X24/X25 own stacked clustered cases; the stacked parents admit unweighted iid rows only |
| baseline strata | refused | a stratum natural course needs a stratum-indexed fluctuation; the message cites X8 |
| `intermediate=` | refused | shipped `tmle.py:1357-1369` refusal |
| `n_bootstrap > 0` | refused | no audited bootstrap result covers these fits; the message cites F2 |
| missing treatment | refused | X23's data-layer refusal (`att`, `atc`, `ey_obs`, `par`, `paf` row of X23 M0); untouched |
| learned-rule, regime, shift, incremental, MSM axes | refused | `par`/`paf` are arm-axis targets; `resolve_estimands` refuses the axis mix |

### 2.2 Route predicate and estimand resolution (`estimators/tmle.py`)

- New module-level predicate beside `_is_natural_course` (line 232):

  ```python
  def _is_joint_natural_course(data: CausalData, estimands: tuple[str, ...]) -> bool:
      """Missing outcomes, and the natural-course mean enters with at least one other target."""
      return (
          data.has_missing_outcome
          and bool({NATURAL_COURSE_TARGET, *POPULATION_INTERVENTION_TARGETS} & set(estimands))
          and tuple(estimands) != (NATURAL_COURSE_TARGET,)
      )
  ```

  `par` alone and `paf` alone take this route (they need the mean group's reference arm).
- `_preflight_fit_configuration` (lines 1331-1349): delete the `population_intervention_refusal`
  raise for missing outcomes. Keep the `intermediate=` refusal (lines 1357-1369) unchanged; it
  runs on complete data too.
- **`estimands="all"` (decision D4).** Keep the drop of `ey_obs`, `par`, `paf` under missing
  outcomes (lines 1338-1346) and in `_resolve_natural_course_contract` (lines 1918-1924).
  Rewrite both comments: the reason is no longer "the composition cannot express them" but "a
  joint natural-course fit is a named request, so an `all` fit keeps the shipped arm-only
  fluctuation set and its bit-identical estimates". Update the
  `test_all_means_all_targets_supported_by_the_data_composition` docstring accordingly.
- `_resolve_natural_course_contract` (lines 1914-1977) becomes the resolver for both the scalar
  and the joint route. Changes:
  - delete `refuse("request ey_obs by itself; joint targeting is not implemented")`;
  - generalize the trigger from `NATURAL_COURSE_TARGET not in estimands` to "neither `ey_obs` nor
    a population-intervention target is requested";
  - delete `if not data.is_binary_treatment: refuse("the treatment must have exactly two arms")`
    (decision D3);
  - delete the in-sample `data.is_weighted` and `data.cluster is not None` refusals
    (`tmle.py:1963-1964`; Q2). Keep both for a cross-fitted fit, with reasons "the stacked
    contract covers unweighted iid rows" (cross-fitted `id=` also meets `results.py:86`).
    `weights_estimated=True` keeps the `estimated_weight_plugin` status, unchanged;
  - strata refusal reason becomes "baseline strata need a stratum-indexed natural-course
    fluctuation (X8 in docs/roadmap.md)"; bootstrap reason becomes "set n_bootstrap=0; no
    audited bootstrap result covers this fit (F2 in docs/roadmap.md)";
  - `DRTMLE(guard=())` reaching this resolver gets the estimator refusal plus the remedy
    "guard=() is the ordinary TMLE; use TMLE";
  - keep every other refusal, with the subject sentence widened:
    `"NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE under
    their audited implementation contracts; {reason}"` (exact text in 2.7). The estimator
    refusal keeps "use ordinary TMLE; collaborative and doubly robust estimator variants need
    separate targeting and inference results".
- `_refuse_cross_fitted_missing_off_contract` (lines 1710-1745): delete the early return for
  `POPULATION_INTERVENTION_TARGETS` (line 1735). PAR/PAF are arm-axis targets, so the axis test
  already admits them; the docstring sentence "A requested population-intervention target keeps
  its F20 refusal" goes.
- `_on_arm_indexed_stacked_surface` (line 1803) and `_is_arm_indexed_missing_crossfit`
  (line 257): the joint cross-fitted fit must meet **both** stacked contracts' refusals and both
  preflights. Change `_is_arm_indexed_missing_crossfit` to drop the `NATURAL_COURSE_TARGET not
  in estimands` clause and `_on_arm_indexed_stacked_surface` to drop the
  `POPULATION_INTERVENTION_TARGETS` clause, then exclude only the scalar natural course
  (`not _is_natural_course(data, estimands)`). The arm-indexed contract then refuses `att`/`atc`
  under cross-fitting for the joint fit too, and its `_ARM_INDEXED_ADMITTED` set gains `ey_obs`,
  `par`, `paf` (the refusal message lists what may be requested).
- `_preflight_missing_outcome_folds` (line 1981): run the natural-course response-support
  preflight for the joint route too (generalize `_preflight_natural_course_folds`'s
  `_is_natural_course` guard to `_is_natural_course or _is_joint_natural_course`; its messages
  say "cross-fitted NaturalCourseMean"; widen to "cross-fitted NaturalCourseMean, PAR or PAF").
  The arm-indexed preflight already runs once the surface predicate admits the joint fit.
- **Scalar K-arm stacked preflight (finding 4).** For the scalar stacked `ey_obs` at K ≥ 3,
  `_preflight_natural_course_folds` also runs the per-arm respondent check: "two respondents in
  each arm in the sample; one respondent in each arm in each training complement", with the
  subject "cross-fitted NaturalCourseMean" and the shipped `_IN_SAMPLE_NATURAL_COURSE_REMEDY`
  (sample shortfall) or the redraw sentence (complement shortfall). `DataError` test for each.
  Without it a complement can lack respondents in one arm and the outcome learner extrapolates
  that arm's held-out predictions.
- `_nuisances` (line 2866) and `_config` (line 2922): `fits_treatment` stays
  `not _is_natural_course(...)`, so the joint fit fits `g`. No change.

### 2.3 Targeting: separate fluctuations, one stack (`_retarget_detailed`, ~line 3140)

- Group list: `["natural_course"] if _is_natural_course(...)` stays. New branch:
  `["natural_course", *self._groups(requested)]` when `_is_joint_natural_course(...)`. The
  `mean` group is in `self._groups(requested)` because `ey_obs`, `par` and `paf` are
  `group="mean"` targets.
- The `natural_course` iteration builds its submodel with the shipped code path
  (`targeting.py:359`) and solves the shipped fluctuation. On the joint route it **reports no
  estimate** of its own. It computes `natural_course_mean(scaled, targeted, submodel, weights,
  observed)` and holds the `ArmMean` for the `mean` iteration. `fluctuations["natural_course"]`
  records its fit, as the scalar route does.
- **Hazard (finding 3).** `_estimates_for` (`tmle.py:4052-4055`) maps
  `group == "natural_course"` to `target_group = "mean"` and builds every requested mean-group
  target from that context. On the joint route the natural-course iteration must build **no**
  target; otherwise it emits `ey0`, `par`, ... from the natural-course context and dict order
  decides which copy survives. Mutation M9 (3.2) pins this.
- **Generic hook (finding 8).** `TargetContext.natural_course` takes any `ArmMean`, so the
  recorded DR-TMLE follow-up (Q1) plugs its natural-course mean into the same hook without a
  second spelling.
- New `TargetContext` field `natural_course: ArmMean | None = None` (targets/base.py, beside
  `covariance_rule`, ~line 410). `observed_mean` (lines 416-438) becomes:

  ```python
  if not np.all(self.observed):
      if self.submodel.group == "natural_course":
          return natural_course_mean(...)            # the scalar route, unchanged
      if self.natural_course is not None:
          return self.natural_course                 # the joint route
      raise <internal guard>  # see below
  ```

  The last line is now unreachable from the public API. Replace the
  `population_intervention_refusal` call with a `ValueError` naming the missing argument (an
  internal invariant, not a user refusal). `_estimates_for` (line ~4000) passes the held
  `ArmMean` into the `mean` context, after the same `index` slicing as every other array (the
  joint route admits no index slicing: no strata, no fold evaluation; assert `index is None`).
- **Covariance rule.** Every estimate of a joint fit is finished by the `mean` context, so it
  declares that context's rule: `"centered"` in sample and cross-fitted. The scalar stacked
  `ey_obs` keeps `"second_moment"`. Decision D5 records why (one rule per fit; the band
  refuses `"second_moment"`, `multiplier.py:458-466`; the two rules agree to first order). The
  joint `ey_obs` therefore has the scalar fit's point and curve exactly and its variance under
  the centered rule. A unit test pins the relation
  `var_centered = var_second_moment * n/(n-1) - mean(ic)**2/(n-1)` with `rtol=1e-12`, not as a
  bit equality (the association orders differ in the last bits, `cluster.py:268-269`). The CV
  page states that the same `ey_obs` reports a second-moment SE alone and a centered SE in a
  joint fit, with ratio $\sqrt{n/(n-1)}$ to the targeting tolerance (finding 5). D5 moves no
  shipped number: the only `second_moment` site is `tmle.py:4046-4048`, and on the joint route
  the natural-course group reports nothing.
- **`PAF` denominator.** Unchanged code: `observed.psi <= 0.0` raises
  `ValueError("paf is undefined when the observed outcome risk is zero")`, and the target's
  `undefined_when` lets subsample consumers drop it. On the MAR route $\psi_{\mathrm{obs}}=P_n m^\*$
  with a logistic fluctuation of a bounded binary regression, so it is positive unless every
  targeted prediction is zero. The rule stays the shipped rule; the doc states that near-zero
  behaviour is the delta-method condition "bounded away from zero", with no added refusal and
  no warning (decision D6). X20's ratio/transform conveniences give the `tmle3`-style log-ratio
  interval for $1-\mathrm{PAF}=\psi_{a_0}/\psi_{\mathrm{obs}}$ on the same fit (documented as an
  option, not a new claim).
- `retarget()` (truncation sweeps, missingness override): the loop replays both groups with the
  same override $\pi$; no change beyond the group list. Pin with a test that
  `res.retarget(...)` on a joint fit returns the same estimates as the fit at the same bounds.

### 2.4 Influence curve of the stack (what the code computes)

| estimate | curve (scaled outcome scale, then `finish`) | source |
| --- | --- | --- |
| `ey_obs` | $D_{\mathrm{obs}}$ from the natural-course fluctuation | `natural_course_mean` |
| `ey[a]`, `ey0`, `ey1` | $D_a$ from the mean fluctuation | `counterfactual_means` |
| `par[a0]` | $D_{\mathrm{obs}}-D_{a_0}$ | `_par`, unchanged |
| `paf[a0]` | $-D_{a_0}/\psi_{\mathrm{obs}}+\psi_{a_0}D_{\mathrm{obs}}/\psi_{\mathrm{obs}}^2$ | `_paf`, unchanged |
| `ate`, `rr`, `or` | shipped | shipped |

`covariance()`, `contrast()`, the default simultaneous band, and X20's `ratio`/`contrast(transform=)`
read the same-row curves, so the cross-covariance $\mathrm{Cov}(D_{\mathrm{obs}},D_{a_0})$ enters
every joint output. On the study law it is large: correlation 0.775, and dropping it multiplies
the PAR SE by 1.951 and the PAF SE by 1.715 (`_f20_design.py`, exact EIF).

### 2.5 Inference status

Both parents report `inference="influence_curve"` on the admitted routes. The joint fit's
estimates declare the same status through `make_estimate`; no new status row in
`_inference_status.py`. A test asserts `reported_status(result.estimates) == "influence_curve"`
on each admitted route. RM36's default-band rule applies: a joint fit reports ≥ 2 estimates, so
`simultaneous=True` builds a band. F20 creates four default-band shapes: in-sample binary
(m = 4), in-sample K = 3 (`ey_obs`, three `ey`, `par[low]`, `paf[low]`), stacked binary and
stacked K = 3. The stacked shapes are the ones D5 creates. The study measures in-sample binary,
in-sample K = 3 and stacked binary (3.4, `simultaneous_coverage`); the stacked K = 3 shape maps to
the stacked binary cell with a one-line reason in the design test (same construction and rule;
the K = 3 family adds arm coordinates whose pointwise calibration the primary cell measures).
Every shape is registered in RM36's gate (`default_band_properties.SHAPES`,
`tests/unit/test_simultaneous_cell_design.py`) (Q5, finding 11). A clustered in-sample joint fit
with at least 40 clusters is the RM36 `clustered` shape kind with cluster multipliers; map it to
the clustered primary scenario's band in the same gate.

### 2.6 Post-fit capabilities (audit of every capability; acceptance item 5)

The audit read every capability for three fits: complete-data PAR/PAF, scalar MAR `ey_obs`, and
MAR arm means. "Joint" below is the F20 fit. `is_natural_course_fit` stays the **scalar**
predicate (all keys `ey_obs`), so it is False on a joint fit. Add a sibling predicate in
`targets/population_intervention.py`:
`reads_natural_course_mean(result) -> bool` = missing outcome and any key in
`{"ey_obs", "par", "paf"}`. It is the one spelling the post-fit rules read.

| capability | file:line | joint-fit behaviour after this PR | change |
| --- | --- | --- | --- |
| `ci`/`pvalue`/`std_error` | `inference/influence.py:396-460` | all estimates centered; PAF on the identity fraction scale | none (D5 removes the mixed-rule hazard) |
| `covariance()`/`contrast()` | `inference/results.py:68-88` | works across `ey_obs` and arm means, because one rule | test: `covariance(["ey_obs","ey0"])` off-diagonal equals the exact covariance on the finite law |
| default simultaneous band | `tmle.py:1514-1527`, `multiplier.py:458-467` | built; would have raised on a mixed `second_moment` family | study cell `simultaneous_coverage` (3.4) |
| X20 `ratio()` / `contrast(transform=)` | X20 code (after merge) | `ratio("ey0", "ey_obs")` gives the `tmle3` log-ratio form of $1-\mathrm{PAF}$ | one test after the merge; doc sentence |
| `summary()` | `estimators/base.py:235, 1313-1320` | prints the g-bound line (g is fitted) | none |
| `diagnostics.support()` | `positivity.py:773`; row `assessment.py:511-522` | available (g is fitted); the report covers the arm propensity only | doc sentence: response positivity is read in `nuisance_models()`. Tests: a joint fit does **not** raise `NATURAL_COURSE_SUPPORT_REFUSAL`; a scalar K = 3 `ey_obs` fit still does (finding 13). K = 3 scalar reader tests: `nuisance_models()`, the fit-time positivity warning (`missingness_at_realised_arm` at K = 3), `truncation_curve(mechanism=True)` (finding 4) |
| `nuisance_models()` | `validation/nuisance.py:815-917` | propensity, missingness, outcome rows | none |
| score diagnostics | `validation/score.py:587-650` | one row per group: `natural_course` and `mean` | test both rows exist and are near zero |
| `truncation_curve()` | `positivity.py:1267-1323, 1525-1537, 1671-1675` | both axes; retargets through the joint group list. The mechanism clip fraction counts every arm's $\pi$, a superset of the realised-arm values the natural course reads | test that both axes run on a joint fit and that the zero-truncation point equals the fit |
| `retarget()` | `tmle.py:3075-3141` | replays both fluctuations | the group-list change of 2.3; test |
| replayability row | `assessment.py:1168-1181` | true, and now correct | none |
| bootstrap | `tmle.py:4154`, `inference/bootstrap.py:305-323` | the joint route refuses `n_bootstrap` | **defect fix (D7, finding 1; reproduced by `_f20_review_d7.py`):** `TMLE._bootstrap_point_estimates` calls the raw `resolve_estimands(self.estimands, ...)`, so an in-sample `delta=` fit with `estimands="all"` and `n_bootstrap>0` makes every replicate request the `ey_obs`/`par`/`paf` that the point fit dropped. Today each replicate raises the F20 refusal, `run_bootstrap` swallows it, and the user reads the false "all N bootstrap replicates failed; the fit is too unstable" message. The same re-resolution hits `intermediate=` with `"all"`. After F20 without the fix the replicates would run the joint route and publish draws for three unreported names in `res.bootstrap.draws` at about 1.3 times the cost; `attach_bootstrap` reads only reported names (`base.py:1700`), so reported intervals would not change. Fix: pass the point fit's resolved tuple into the replicate closure (`lambda replicate: self._bootstrap_point_estimates(replicate, intermediate_value, estimands)`) and delete the `resolve_estimands` call; a replicate that loses an arm then cannot resolve a different name set. Tests: (a) `delta=` + `"all"` + `n_bootstrap=3` succeeds and `set(res.bootstrap.draws) == set(res.estimates)`; (b) the same for `intermediate=` + `"all"`; (c) a non-refusal replicate exception is still counted as a failure. No registered study sets `n_bootstrap` (verified by grep of `tests/studies/*.py`), so no study moves |
| fit-time positivity warning | `tmle.py:2996-3001` | the all-arm $\pi$ matrix and the arm guidance; a superset of the natural course's realised values | none; doc sentence |
| E-value | `sensitivity/evalue.py:302-448`, keys `study.py:2909-2911` | default picks `rr`/`ate` if co-reported, else not applicable. Derived-RR retarget works on the joint route | reword the PAR/PAF sentence for complete and missing fits: "an E-value is defined for a two-arm risk ratio or contrast, and {target} compares the natural course with one reference arm" (today: "target 'par' has no reference arm", which is false). Test both fits |
| omitted-variable bound | `omitted_variable.py:259-293, 322-342, 437-446` | `_RESPONSE_BOUND_REFUSAL` (missing outcome) | the tilt pointer (`_RESPONSE_TILT_POINTER`) must not send a PAR/PAF request to a tilt that refuses it: append the pointer only when the requested parameter is tiltable. Test with `parameter="par"` and with `"ey0"` |
| missingness tilt / `tipping_gamma` | `sensitivity/missingness.py:119-121, 188-222, 314-336`; `_parameters.py:222-234`; rows `assessment.py:3741-3767, 4020-4034, 1440-1449` | `reported_arm_parameters` already excludes attributable targets, so the tilt never tilts `par`. Two real hazards: an **explicit** `estimands=["par", "ey0"]` silently returns `ey0` alone (only the stratum check reads explicit names, `missingness.py:318-324`); and bare `tipping_gamma()` resolves its default through `_default_estimand_candidates(result, arm_parameters(result))` (`assessment.py:4033`), which returns the one reported arm name, so on a `par`+`ey0` fit it silently tilts `ey0` | (finding 13) (1) an explicit request naming `ey_obs`, `par` or `paf` on a fit where `reads_natural_course_mean` holds raises `CapabilityError("the implemented missingness tilt is arm-specific; {names} read the natural-course mean, which needs a natural-course sensitivity parameter that is not implemented. Request the arm means by name with estimands=")`. (2) The default sweep keeps the shipped convention (it skips what it cannot tilt) and the capability row's note names the skipped natural-course targets. (3) The row reads `unavailable` with the new sentence only when no tiltable parameter is reported (the existing `tiltable_parameters` slot). (4) Bare `tipping_gamma()` on a fit where `reads_natural_course_mean` holds refuses with the same sentence instead of substituting the single arm candidate. Tests for each |
| simulated confounding | `_simulated_confounding_request.py:192-196, 377-397` | the F12 missing-outcome refusal fires first | none; test pins the F12 sentence on a joint fit |
| refute | `validation/refute.py:1041-1091, 1229-1242, 1495-1514` | placebo on `par` runs by refit (null 0); generated tests refuse missing outcomes | test that placebo and subset run on a joint fit |
| `variable_importance` | `variable_importance.py:226-286` | runs per candidate through the joint route | none. The pre-existing oddity that `ey_obs` does not depend on the exposure is out of scope (Q6) |
| serialization | `estimators/serialize.py` | pickles both fluctuations | round-trip test |
| `CausalStudy` | `study.py:1300-1330, 1497-1501, 1688-1689, 1817-1841, 1900-2040, 2226-2231, 2909-2913` | identify/estimate work on the admitted routes | section 2.8 |

### 2.7 Remaining refusals and exact messages

All raise `CapabilityError` before any learner unless noted. `{reason}` slots use the shipped
sentences.

| composition | message | test |
| --- | --- | --- |
| joint or scalar natural course, `CTMLE` or `DRTMLE` at a non-empty guard | "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE under their audited implementation contracts; use ordinary TMLE; collaborative and doubly robust estimator variants need separate targeting and inference results". DR-TMLE's own estimand check (`drtmle.py:1201-1210`) admits them first because they are `group == "mean"`; keep that order (finding 15) | update `test_natural_course_boundary.py::test_estimator_variants_refuse_before_nuisance_fitting` (parametrize over `ey_obs`, `par`, `paf` and both estimators) |
| `DRTMLE(guard=())` | the same sentence, then "guard=() is the ordinary TMLE; use TMLE" | new parametrization |
| repeats ≠ 1, linear fluctuation, one-step, `target_weights`, `intermediate=`, cross-fitted non-pooled / `cv_evaluation` / `split_plan` / `id=` / `weights=`, cross-fitted continuous outcome, continuous outcome without `q_bounds` | the same prefix, then each shipped `{reason}` of `tmle.py:1939-1976` verbatim (cross-fitted `id=`/`weights=`: "the stacked contract covers unweighted iid rows") | extend `test_unsupported_method_settings_refuse_before_fitting` and `test_unsupported_data_compositions_refuse_before_fitting` with `par`/`paf` requests; replace the in-sample weights/cluster refusal tests with admission tests |
| baseline strata | the prefix, then "baseline strata need a stratum-indexed natural-course fluctuation (X8 in docs/roadmap.md)" | same tests |
| `n_bootstrap > 0` | the prefix, then "set n_bootstrap=0; no audited bootstrap result covers this fit (F2 in docs/roadmap.md)" | same tests |
| cross-fitted joint fit with `att`/`atc` | the arm-indexed contract message with the widened admitted list, e.g. "... Request estimands from ['ey_obs', 'par', 'paf', 'ate', 'ey', 'ey1', 'ey0', 'rr', 'or']" (registry order) | update `test_population_intervention.py::test_a_cross_fitted_all_request_names_the_admitted_estimands`. Note: `estimands="all"` drops `ey_obs`/`par`/`paf` before this check (D4), so that test's admitted-list assertion changes only if the list includes them; pin both |
| `ctmle_estimand` on `ey_obs`/`par`/`paf` | shipped `ctmle.py:1268-1273` | existing |
| `intermediate=` beside `ey_obs`/`par`/`paf` | shipped `tmle.py:1363-1369` | existing |
| missing treatment | X23 M0 row, through X23's shared gate | re-pin `ey_obs`, `par`, `paf` with a declared missing treatment after the merge (finding 15) |
| PAF at $\psi_{\mathrm{obs}}\le0$ | `ValueError("paf is undefined when the observed outcome risk is zero")` | new unit test through `TargetContext` with a supplied natural-course `ArmMean` of `psi=0` |
| internal: `observed_mean` with missing outcomes and no natural-course input | `ValueError("observed_mean needs the natural-course fluctuation's ArmMean when outcomes are missing")` | unit test on `TargetContext` |

`population_intervention_refusal`, `POPULATION_INTERVENTION_TARGETS`' role as a refusal set,
`_ROADMAP_ROW` and `_ROADMAP_SENTENCE` (`targets/population_intervention.py:101-160`) lose their
last caller once `tmle.py:1349`, `targets/base.py:433` and `study.py:2227` change. Delete the
function, `_ROADMAP_*`, `_name_phrase` and its doctest; keep `POPULATION_INTERVENTION_TARGETS`
(the predicate and messages still read it) and rewrite the module docstring. Grep for
`population_intervention_refusal` in `tests/` and delete its pins.

### 2.8 `CausalStudy` (`study.py`)

- Lift `study.py:2223-2231` for `PopulationAttributableRisk`/`Fraction` under
  `PointTreatment(missingness=...)`.
- Statement (`study.py:1497-1501`): with missingness, the observed term reads
  `E_{A,W}[E(Y | Delta=1, A, W)]` (reuse the `ey_obs` branch at 1480-1485), and the reference
  term `E_W[E(Y | Delta=1, A=a0, W)]`.
- Identification (`study.py:1900-2040`): nuisances outcome regression, treatment mechanism,
  missingness mechanism; assumptions add MAR, response positivity $\pi(A,W)>0$ and product
  positivity at $a_0$ (the `target not in POPULATION_INTERVENTION_TARGETS` guard at ~2020 is
  dropped so the MAR sentence is appended); references add Díaz, Carone & van der Laan (2016) and
  Díaz & van der Laan (2017).
- `_bound_dr_condition` (~1817): a `par`/`paf` branch with missingness: "consistent if m(A, W)
  is consistent, or if both P(Delta = 1 | A, W) and the product g(a0 | W) P(Delta = 1 | a0, W)
  are consistent; a correct product with a wrong response mechanism does not rescue the
  natural-course term".
- Method catalog: the typed study's method list for PAR/PAF with missingness offers `TMLE` only.

### 2.9 Architecture invariants to re-check

`docs/architecture-invariants.md`: one exception type per refusal (CapabilityError), refusals
before learners, capability rows `unavailable` versus `not_applicable`, and "one place spells a
composition" (the new predicate is the only spelling of the joint route; `is_natural_course_fit`
stays the scalar predicate). Run the invariant tests that grep for refusals.

---

## 3. Evidence

### 3.1 Exact-law tests (finite law `tests/discrete_law_mar.py`, N = 1,000 count frame)

Add to `functional()`: `"par"` returns `ey_obs - psi_zero`; `"paf"` returns
`1 - psi_zero / ey_obs` (arithmetic only, so the complex-step `gateaux` still works; the
reference arm is 0, the law's lowest arm). Add both to `TRUTH`. Truths: `ey_obs` 0.494, `ey0`
0.380, `par` 0.114, `paf` 0.2307692. The law stays outside the registry walk (module comment at
~245), so no registry collision.

| file (new) | test | asserts |
| --- | --- | --- |
| `tests/unit/test_influence_gateaux_attributable_mar.py` | Gateaux equality | a joint in-sample fit with the exact sample nuisances (`OracleOutcome/Treatment/Missingness` on `Q_EXACT`, `G_EXACT`, `PI_EXACT`) reports, at each of the 18 support points, `par` and `paf` curves equal to `eif("par")`, `eif("paf")` to 1e-12, and `ey_obs`, `ey0` equal to theirs. Points equal truth exactly |
| same | variance and covariance | `result["par"].variance == var(D_obs - D_0)/n` under the centered rule, and `result.covariance(["ey_obs","ey0"])[0,1]` equals the same-row sample covariance (law value 0.63641/n) |
| `tests/unit/test_remainder_attributable_mar.py` | exact remainder | at perturbed nuisances, $\psi(\hat P)-\psi_0+P_0D_{\mathrm{PAR}}(\hat P)=R_{\mathrm{nc}}-R_{a_0}$ to 1e-12, with $R_{\mathrm{nc}}=E_0[(1-\pi_0/\hat\pi)(\hat m-m_0)]$ and $R_{a_0}$ the arm formula. Three cases: $\hat m$ correct (both zero); $\hat m$ wrong with $\hat\pi$ wrong and $\hat g$ correct (both nonzero); **product-only**: $\hat m$ wrong, $\hat g\hat\pi=g_0\pi_0$ at $a_0$, $\hat\pi$ wrong ($R_{a_0}=0$, $R_{\mathrm{nc}}\ne0$). PAF: the first-order identity through the delta method, as `test_remainder_mar.py` treats ratios |
| same | weighted Gateaux (Q2) | a joint in-sample fit with a declared fixed weight function reports `par`/`paf` curves equal to `discrete_law_mar.weighted_eif("par"/"paf", weights)` to 1e-12 (extend `weighted_functional` through `functional`) |
| same | cluster-sum variance (Q2) | on a clustered frame (≥ 40 clusters), `result["par"].variance` equals the cluster-sum variance of $D_{\mathrm{obs}}-D_{a_0}$ (`influence_variance(..., cluster=)`), and the status is `influence_curve`; with fewer than 40 clusters it is `few_cluster_plugin` |
| `tests/unit/test_attributable_mar_stack.py` | bit identity (D1) | deterministic learners in **both** routes; the scalar route fits no `g`, so the comparison covers `Q`, `pi`, the folds and the fluctuation only. In sample and stacked (10 folds, same `random_state`): the joint fit's `ey_obs` point and curve equal the scalar `ey_obs` fit's bit for bit; `ey0` (and every `ey[a]` at K = 3) equals the arm-only fit's bit for bit; `att` beside `par` in sample equals the `att`-only fit; `par` psi and curve equal `ey_obs - ey0` exactly. Stacked: the exact centered-versus-second-moment variance relation of 2.3 |
| same | reduction | (a) function level: `natural_course_mean` with every row observed and $\pi\equiv1$, after the shipped fluctuation, gives the complete-data `observed_mean` point and the curve `Y - psi` to the targeting tolerance; (b) API level: a `delta=` column that is identically one takes the complete-data path bit for bit for `par` and `paf` (extend `test_causal_study.py:1179-1211` to the engine) |
| same | denominator | `TargetContext` with a supplied natural-course `ArmMean(psi=0.0, ...)` raises the shipped PAF `ValueError`; on a subsample consumer (`drop_undefined=True`) `paf` drops and `par` stays |

### 3.2 Nonzero witnesses and mutation controls

At the truth every within-`(A, W)` residual has mean zero, so a **point** check or a remainder
check at the truth is blind to the residual terms. A pointwise curve check is not: at exact
nuisances the Gateaux test already sees $\Delta(Y-m)/\pi$ at each support point, so keep the
at-truth curve test. Every mutation below still runs **away from the truth** (a perturbed initial
$\hat m$, as `test_influence_gateaux_natural_course_mar.py` does) and must fail the named assertion.

| id | what | witness / failing check |
| --- | --- | --- |
| W1 | natural-path response score | at each $\Delta=1$ support point, the term $\frac{\Delta}{\pi}(Y-m)$ of $D_{\mathrm{PAR}}$ has magnitude above 0.1 and equals the natural-course parent's term |
| W2 | reference-path response score | at each $A=a_0,\Delta=1$ point, $\frac{1\{A=a_0\}\Delta}{g\pi}(Y-m)$ is nonzero and equals the arm parent's term; at $A\ne a_0$ it is zero |
| W3 | cross-covariance | the exact correlation of $D_{\mathrm{obs}}$ and $D_0$ is 0.775; the test asserts it exceeds 0.5, so M1 has a large effect |
| M1 | drop the cross-covariance (`par` variance = var_obs + var_0) | the 3.1 variance test fails (exact SE ratio 1.951; PAF 1.715) |
| M2 | sign flip (`D_obs + D_0`) | Gateaux equality fails |
| M3 | complete-case natural course (`mean(Y[Delta == 1])`, curve `Delta (Y - psi)`) | point 0.4874 versus 0.494; Gateaux fails |
| M4 | drop $1/\pi$ in the natural course (curve $Y-\psi$ on respondents) | Gateaux fails at $\Delta=1$ points |
| M5 | drop $1/\pi$ in the reference covariate ($1\{A=a_0\}/g$) | Gateaux fails at $A=a_0,\Delta=1$ points |
| M6 | PAF denominator: the complete-case respondent mean, or drop the $\psi_{a_0}D_{\mathrm{obs}}/\psi_{\mathrm{obs}}^2$ term | PAF Gateaux fails |
| M7 | wrong path: read $\psi_{\mathrm{obs}}$ from the mean-group targeted $Q^\*$ at the realised arm | the bit-identity test fails away from the truth |
| M8 | reference mix-up: read `ctx.means` at the wrong arm (K = 3, `reference="low"`) | the K = 3 checks fail |
| M9 | let the joint route's natural-course iteration build the mean-group targets (the `_estimates_for` hazard of 2.3) | the bit-identity test fails |
| M10 | on the stacked joint fit, give `ey_obs` the `second_moment` rule | the band construction raises and the D5 test fails |

Mutation proofs run once, serially, in this worktree only, with a hash-verified backup of each
touched source file (memory: "Mutation proofs need a hash-verified backup"; "Never parallelize
mutation probes"). Record each mutation, the failing test, and the restored hash in
`F20-progress.md`.

### 3.3 Comparator pairing

| candidate | disposition |
| --- | --- |
| `tmle3` 0.2.0 at `ed72f8a`, `tmle_PAR` | **rejected.** `R/Param_mean.R` lines 49-72 uses $Y-\psi$ with no response score (`docs/references.md` ~line 492), and its generic outcome fit can use `Delta = 0` pseudo-outcomes (stacked natural-course README). It is a complete-data reduction comparator only; the canonical-TMLE study already pairs complete-data PAR/PAF |
| R `tmle` 2.1.1 with `Delta=` | **adopted, composed.** `tmle` reports no PAR. The R runner fits two shipped paths on the same rows with the same supplied predictions: the population-mean path (`A = rep(1, n)`, as `tmle_mar_natural_course/run_study.R`) and the arm path with `Delta` (as `tmle_mar/run_study.R`; at K = 3 the indicator reduction of `tmle_mar_arm_indexed_cvtmle/run_study.R` line ~165). It forms `par`, `paf` and their curves in R from R's own curves, by the same delta method. R's curves (finding 10, verified by the reviewer in the `cleverly-tmle-mar:2.1.1` image: `calcParameters` returns `IC = list(IC.EY0, IC.EY1, IC.ATE, IC.logRR, IC.logOR)`, weighted by `obsWeights` and aggregated by `id`, variance `var(IC)/n.id`): `fit$estimates$IC$IC.EY1` from the constant-`A` fit (natural course) and `IC.EY0` (reference arm; the reduced arm at K = 3). The runner asserts `fit$estimates$IC` is non-null; the smoke run checks the access path once and cross-checks against the `Qstar` rebuild (1e-12), which is not the primary source. The clustered and weighted scenarios pass `id=` and `obsWeights=` to both R calls. The continuous law reuses the planted-scale workaround on both R paths. Container: reuse `tests/canonical/tmle_mar/Dockerfile` (gated hash), as `tmle_mar_natural_course` does. Add `tests/canonical/tmle_mar_attributable/regenerate.py` and `__init__.py`, and register the study in `tests/canonical/regenerate.py` |
| zEpid 0.9.1 | rejected (targets inside each fold) |

Every primary scenario is paired. The comparison conditions on the supplied predictions, as both
parents' studies state. The PAF row needs no scale exemption: R's composed PAF uses the identity
scale too.

### 3.4 Registered study

| field | value |
| --- | --- |
| name / slug | "missing-outcome attributable-effect TMLE" / `mar-attributable-tmle` |
| modules | `tests/studies/canonical_mar_attributable.py` (record, primary), `tests/studies/mar_attributable_properties.py`, `tests/studies/missing_outcome_study_helpers.py`, `tests/studies/mar_arm_indexed_laws.py`, `tests/discrete_law_mar.py`, `tests/discrete_law_multi.py`, `tests/conftest.py`, `tests/studies/evidence/simultaneous.py` (RM36), and the `tests/studies/evidence/*` modules imported. Run `tests/unit/test_study_provenance.py` after writing the list |
| artifacts | `tests/canonical/tmle_mar_attributable/` (`run_study.R`, README, `scale-probe.csv` for the continuous law) |
| document | `docs/technical-reference/method-evidence/missing-outcome-attributable-effects-tmle.md` |
| reference | `tmle-r-composed-attributable` (R `tmle` 2.1.1, tarball sha as in `canonical_mar_natural_course.py`) |
| seeds | `SEED = 20262021`, `resampling_seed = 20262022` (finding 2: 20261021/20261022 belong to `canonical-cde-tmle`, `canonical_cde_tmle.py:35, 54`). Before the declaration commit, `git grep` both values across this worktree and the RM36, X20, F4 and X23 worktrees and plans (X23 reserves 20262301/20262302); record the check in `F20-progress.md` |
| policy | `gated` (declared now; red-cell route below) |
| record | a `StudyRecord` in `tests/studies/evidence/registry.py` (name, slug, artifacts, document and anchor, scenarios, `Margins()`, policy), `property_cells`, `efficiency_bounds`, `extra_artifacts=("scale-probe.csv",)` (finding 12) |
| descriptions | `tests/studies/evidence/descriptions.py` entries for each scenario, each estimand label (`par[low]`, `paf[low]`, `ey[low]`), each cell, and the new key `("mar_robustness", "product_only")`; the `*_inflated_se_control` cells read "the cross-covariance of the two parent curves is dropped" |
| declared cells | `declared_cells()` for every property family, not only the band, so the truth-binding gate reads each cell |
| seed owners | `scenario_seed_owners`: the stacked scenarios take their samples from the in-sample scenario on the same law (`binary_mar_attributable_cvtmle` → `binary_mar_attributable`; `three_arm_mar_attributable_cvtmle` → `three_arm_mar_attributable`), so the in-sample-versus-stacked comparison is paired. `binary_mar_attributable_weighted` also takes the L1 samples (weights are a function of `W`). The continuous and clustered scenarios own their samples |
| page | the method-evidence page with the measured-values table, the three `<!-- generated: ... -->` blocks, and a limitations cell: no cross-fitted continuous, clustered or weighted fit; no strata, bootstrap, DR-TMLE or C-TMLE; the realised-arm product-only rescue is measured as a control, not claimed; the K = 3 scalar `ey_obs` evidence comes from the three-arm cells through the bit-identity test |

**Primary scenarios** (800 replications, n = 2,000, paired with R):

| scenario | law | fit | estimands | truth |
| --- | --- | --- | --- | --- |
| `binary_mar_attributable` | L1 (`discrete_law_mar`) | in sample, exact oracle `Q`, `g`, `pi` | `ey_obs`, `ey0`, `par`, `paf` | 0.494, 0.380, 0.114, 0.230769 |
| `continuous_mar_attributable` | the natural-course continuous law (Beta, concentration 24, `q_bounds=(0, 1)`) | in sample, the parent's oracle affine outcome learner, oracle `g`, `pi` | `ey_obs`, `ey0`, `par` | 0.494, 0.380, 0.114 |
| `three_arm_mar_attributable` | L3 (`discrete_law_multi` + `PI_THREE`) | in sample, oracles, `reference="low"` (not the default reference) | `ey_obs`, `ey`, `par`, `paf` | `ey_obs` 0.533, `ey[low]` 0.380, `par[low]` 0.153, `paf[low]` 0.287 (compute exactly in the module) |
| `binary_mar_attributable_cvtmle` | L1 | stacked, 10 folds, depth-5 trees (min leaf 25) for `Q` and `pi` (the parent's learners) and for `g` | as binary | as binary |
| `three_arm_mar_attributable_cvtmle` | L3 | stacked, the same trees | as three-arm | as three-arm |
| `binary_mar_attributable_weighted` | L1 with a declared fixed weight function of `W` | in sample, oracles, `weights=` | `ey_obs`, `ey0`, `par`, `paf` | `discrete_law_mar.weighted_functional` (computed in the module) |
| `binary_mar_attributable_clustered` | a clustered MAR sampler on L1 cell probabilities with a declared cluster count ≥ 40 (so the fit stays `influence_curve`) and a declared within-cluster dependence | in sample, oracles, `id=` | as binary | as binary (cluster dependence does not move the marginal truth) |

If the clustered sampler costs more than 1 CPU-hour at 800 replications, record the measured cost
and the reason here, drop that scenario, and keep the in-sample `id=` refusal (finding 7). The
weighted scenario stays in any case.

**Property families** (L1, in sample, oracles, n = 2,000 unless stated):

| family | cells (role) | reps | design note |
| --- | --- | ---: | --- |
| `mar_robustness` (the MAR parent's family and keys, `mar_tmle_properties.py:125`, `descriptions.py:710-745`) | `both_correct` (+), `outcome_correct` (+; `WRONG_G`, `WRONG_PI`), `mechanisms_correct` (+; `WRONG_Q`), `treatment_wrong` (control; `Q` and `g` wrong, `pi` right: reference-path control), `observation_wrong` (control; `Q` and `pi` wrong, `g` right; both-wrong for the natural-course coordinate, which meets the `method-benchmarking.md:146` both-wrong rule; the page says so), `product_only` (control, new key; `Q` wrong, $\hat g\hat\pi=g\pi$ at arm 0, $\hat\pi$ wrong) | 1,200 | first-order PAR bias: `treatment_wrong` -0.0371 (about 2.5 per-replication SD), `observation_wrong` -0.195, `product_only` -0.177 (the natural-path witness at study level) (`_f20_design.py`, review probe). The module computes the exact targeted limits (as `mar_arm_indexed_laws.targeted_limit` does); a design test asserts each control's limiting bias in standardized units (per-replication SD) and at least 4 bias margins. Control verdict: `bias_discriminated` **and** `se_ratio` in `UNION_MODEL_SE_BAND = (0.1, 10.0)` (`property_verdicts.py:100, 186-195`) |
| `root_n_and_efficiency` / `root_n_rate` | `n_500`, `n_2000`, `n_8000`; `empirical_sd`, `reported_se` | 800 | exact EIF SD: `par` 0.67359, `paf` 1.43735 |
| `interval_calibration` | `par__correctly_specified` (+), `paf__correctly_specified` (+), `par__shrunken_se_control` (0.70), `par__inflated_se_control`, `paf__inflated_se_control` | 4,000 | the controls reuse the same fits. The inflated-SE controls drop the cross-covariance: SE $\sqrt{\mathrm{se}_{\mathrm{obs}}^2+\mathrm{se}_0^2}$ (and its PAF analogue), exact limiting SE ratios 1.951 and 1.715. They use the existing `inflated_se_control` kind, which reads the "above the band" rule (`SE_CONTROL_SIDES`, `property_verdicts.py:826-829`); no new calibration kind (finding 9) |
| `targeting_necessity` | `par__targeted` (+), `par__untargeted` (control) | 1,200 | the parents' untargeted design (`natural_course_initial_estimate` and the arm initial) |
| `missingness_necessity` | `par__declared` (+), `par__complete_case_control`, `paf__complete_case_control` | 1,200 | complete-case limits: PAR displacement -0.0295 (1.96 per-replication SD), PAF -0.0574 (1.79 SD, PAF SD $1.437/\sqrt{2000}$). Both are discriminated at 1,200 replications under the default `standardized_bias = 0.25` margin (`registry.py:39`). The design test states the standardized numbers |
| `simultaneous_coverage` | per shape (2.5): `binary__simultaneous_band` / `binary__pointwise_joint_control` (in sample, `ey_obs`, `ey0`, `par`, `paf`), `three_arm__...` (in sample K = 3), `binary_cvtmle__...` (stacked binary, trees) | 2,400 each | L1 binary (review probe `_f20_review_band.py`, exact EIF): SDs 0.7719, 1.0634, 0.6736, 1.4374; correlation rank 2 (eigenvalues {0, 0, 1.079, 2.921}); p0 = 0.885; oracle max-t critical value 2.320; control power > 0.9999 at 2,400 under RM36's rule. Compute p0, c and power with RM36's `design()` (it clips eigenvalues, so the rank-2 matrix is handled) and commit them in the design test. The K = 3 and stacked cells use the same procedure (stacked design covariance from the exact EIF too, as the stacked estimator has the same limit) |

Monte Carlo error at the declared sizes: coverage SE 0.0077 at 800 replications, 0.0063 at
1,200, 0.0034 at 4,000. Pass rules are the shared machinery's: 99% bounds on bias, coverage and
SE calibration with the default `Margins()`, paired similarity and non-inferiority at 99%, and
the property-family verdicts (positive cells pass; a union-model control passes when it is
bias-discriminated and its SE ratio lies in `UNION_MODEL_SE_BAND`; a calibration control passes
when its SE ratio is on its declared side of the band).

**Red-cell policy, declared before any run.** The study is `gated`. The full run happens once,
last. If a cell is red, do not change a budget, margin, law, learner or size. Diagnose from the
committed rows (the RM36 section 5 shape). If the diagnosis names a defect in `cleverly`, fix it
and regenerate (the defect rule). Otherwise commit a declaration that switches the study to
`reporting` and adds a Red-cell owners row (id `F20`, acceptance written then). Then re-run once
with the same seeds and publish the red cell. Cells at most risk: cross-fitted `paf` coverage and
the clustered scenario's coverage.

**Budget.** Measured costs from RM36: an in-sample fit 0.1-0.3 s, a cross-fitted fit 1-2 s. About
29,000 in-sample fits (2-2.5 CPU-hours, including the weighted and clustered primaries and the
in-sample band cells), about 4,000 cross-fitted fits (1,600 primary plus 2,400 for the stacked band
cell; about 1.7 CPU-hours), and the R phase (about 11,200 R fits with supplied predictions, about
0.5 CPU-hour). Total about 4.5 CPU-hours, about 20-30 minutes of wall time at 16 cores. Python first on every core, then the R
container, never both (memory "Saturate cores, never contend"; the tracker's one-heavy-run rule
across worktrees).

---

## 4. Ordered checklist

### A. Sync
- [ ] Wait for X23 to merge. `git fetch && git merge origin/main` (RM36, X20, X18, F4, X23 in).
- [ ] Assert `cleverly.__file__` is under this worktree with `.venv/Scripts/python.exe`.
- [ ] Re-grep every line number in this plan. Read the X18 F20 section and verdict-page row (e),
      X20's `ratio`/`contrast(transform=)`, RM36's `tests/studies/evidence/simultaneous.py` and
      any shape gate, F4's and X23's edits to `tmle.py`, `scope-and-refusals.md` and the study
      helpers. Note drift in `F20-progress.md`.

### B. Law and failing tests first
- [ ] `tests/discrete_law_mar.py`: `par`, `paf` in `functional` and `TRUTH` (and through
      `weighted_functional`).
- [ ] Write the 3.1 tests; they fail until C lands.

### C. Engine
- [ ] `tmle.py`: `_is_joint_natural_course`; the 2.2 edits (including the in-sample `id=`/
      `weights=` admission, the X8/F2 reasons, the `guard=()` remedy and the scalar K-arm
      preflight); the 2.3 group list, the held `ArmMean`, and the `_estimates_for` guard (no
      target built in the joint natural-course iteration).
- [ ] `targets/base.py`: the generic `natural_course: ArmMean | None` field; `observed_mean`; the
      internal `ValueError`.
- [ ] `targets/population_intervention.py`: delete the refusal machinery; add
      `reads_natural_course_mean`; rewrite the module docstring.
- [ ] Bootstrap fix (D7, finding 1): pass the resolved tuple into the replicate closure; tests
      (a), (b), (c) of 2.6.

### D. Refusals
- [ ] Every row of 2.7. Update the tests named there, `test_causal_study.py:89, 715-716,
      1204-1205, 1267, 1299-1311`, `test_cross_fitted_missing_off_contract.py:13, 251, 255-266`
      (the intermediate case now meets the `intermediate=` refusal), and
      `test_population_intervention.py`. Re-pin X23's missing-treatment refusal for `ey_obs`,
      `par`, `paf`.

### E. `CausalStudy` (2.8), with tests for statement, identification, DR condition and estimate,
including a weighted and a clustered `PointTreatment(missingness=...)` design.

### F. Post-fit capabilities (2.6), one test per changed row, including the support tests, the
K = 3 scalar reader tests, the narrowed tilt rules (1)-(4), the OVB pointer and the E-value
sentence. After X20 merges: `ratio("ey0", "ey_obs")` on a joint fit.

### G. Mutation proofs (3.2: M1-M10), serial, with a hash-verified backup. Then the full fast suite.

### H. Study
- [ ] Re-grep the seeds 20262021/20262022 across all beta worktrees and plans; record it.
- [ ] `StudyRecord` in `registry.py`; `descriptions.py` entries (scenarios, labels, cells, the
      `("mar_robustness", "product_only")` key, the inflated-SE wording); `declared_cells()` for
      every family; `scenario_seed_owners`; modules; R runner (asserts non-null
      `fit$estimates$IC`; `id=`/`obsWeights=` in the two new scenarios); `regenerate.py`,
      `__init__.py`, registration in `tests/canonical/regenerate.py`; README; reuse
      `tests/canonical/tmle_mar/Dockerfile`.
- [ ] Register the four band shapes in RM36's gate (2.5).
- [ ] Smoke run to a disposable path (4 replications, `--skip-properties`, `--allow-failures`);
      check the R IC access path once against the `Qstar` rebuild; then one fit from every
      property arm. Measure the clustered sampler's cost; apply the 1 CPU-hour rule of 3.4.
- [ ] Design tests: exact control limits (standardized), band p0/c/power with RM36's `design()`
      at R = 2,400, the inflated-SE ratios.
- [ ] Declaration commit: cells, sizes, budgets, seeds, policy, design numbers. Before any run.

### I. Docs (STE; rewrite only what the change touches)
- [ ] `point-treatment-tmle.md`: "Population interventions" (lines 84-95) gains the MAR estimand,
      the stack, separate targeting with X18's validity sentence, the non-substitution sentence,
      the cluster and weight steps, and the inherited conditions. The missing-outcome section
      (lines ~196-215) admits joint requests, K arms, in-sample `id=` and fixed `weights=`. The
      arm-indexed contract's "the request contains no `NaturalCourseMean`, PAR, or PAF" and "PAR
      and PAF keep their own refusal" (lines ~250-258) change to the joint rule. State why
      DR-TMLE (no DR-TMLE natural-course parent; F5 link), strata (X8 link) and bootstrap (F2
      link) stay refused.
- [ ] `scope-and-refusals.md`: the row at line 45 ("outside its two scalar TMLE contracts"; the
      contract is no longer scalar-only); the natural-course contract table (lines 112-130:
      target, estimator, treatment and "rows" rows); line 184; the OVB (line 78) and tilt rows.
- [ ] `cv-tmle.md` lines 114-180 (joint stacked fit, centered rule, the $\sqrt{n/(n-1)}$
      sentence); `inference.md` lines 35-47.
- [ ] `evidence.md` rows `ey_obs`, `par`, `paf` (lines 54-56).
- [ ] `index.md` line 22; the new method-evidence page; `method-evidence/index.md`;
      `docs/technical-reference/method-evidence/validation-grid.md` row (numbers after the run).
- [ ] `validation-methods.md` tilt and OVB sentences. `user-guide/estimands.md` (~line 78) gains a
      short working example (explicit learners, fast tier, no refusal shown).
- [ ] `references.md`: the 2026-09-11 record (lines 368-374) and the 2026-09-12 audit record
      (lines 496-510) gain an implementation record that names the stack, separate targeting, the
      cluster and weight steps, and the study. Keep the `tmle3` rejection (lines 482-494).
- [ ] X18 verdict page row (e): the owner column points to the shipped contract.

### J. Roadmap
- [ ] Delete the F20 main-grid row and the `### F20` contract section. Renumber nothing (X20/F4
      practice).
- [ ] **F5 (Q1, coordinator instruction).** In the existing future-investigation row that owns
      refused DR-TMLE compositions, F5 ("Other refused C-TMLE and DR-TMLE compositions"), record
      DR-TMLE PAR/PAF with missing outcomes. Grid row: append to the "current boundary" cell
      "`DRTMLE` refuses `NaturalCourseMean`, PAR and PAF with missing outcomes, because no
      DR-TMLE natural-course mean ships". Section `### F5`: add one paragraph and a four-row
      table (STE):

      > `DRTMLE` refuses `NaturalCourseMean`, PAR and PAF with missing outcomes. The stack that
      > F20 shipped for ordinary TMLE needs a DR-TMLE natural-course mean, and none exists. The
      > composite construction of X23 is per arm: it evaluates the regression and the mechanism
      > with the arm set on every row. The natural-course mean needs them at the realised arm.
      > Benkeser et al. (2017) Theorem 1, applied with $\Delta$ as the treatment and $(A, W)$ as
      > the covariates, supplies the parent. The work has four steps.

      | step | work |
      | --- | --- |
      | 1 | a realised-arm composite view in `estimators/composite.py`, with the indicator $\Delta$ and the covariates $(A, W)$, and reduced regressions over $\bar m(A, W)$ and $\pi(A, W)$ |
      | 2 | the DR-TMLE natural-course mean `ey_obs` at each guard and reduction, with Gateaux and remainder witnesses for the corrected curve $D^*-D^*_Q-D^*_g$, and its post-fit readers (correction check, truncation, retarget, nuisance diagnostics) |
      | 3 | PAR and PAF through the shipped `TargetContext.natural_course` hook, with no second spelling |
      | 4 | a registered study with one-wrong and both-wrong coverage cells, paired with `drtmle` 1.1.2 through the constant-treatment form (`A = rep(1, n)`, `W = cbind(A, W)`, `DeltaY = !is.na(Y)`), after a probe confirms that `drtmle` accepts a one-level `A` |

      The F5 "missing published result" cell needs no change (the stop is the composition-specific
      parent). No new roadmap row.
- [ ] Fix cross-references: grep `#f20-` and `F20` in `docs/`, `src/`, `tests/`. Known: the F21
      grid row and section ("the package supports the ordinary natural-course estimator, ..."),
      the scope page, `references.md`, the verdict page.

### K. Checks
- [ ] `ruff format .` and `ruff check .` over the tree; mypy as configured.
- [ ] `python -m tests.prose`; review each finding; `python -m tests.prose --update`; judge every
      retained finding in `tests/prose-report.md`.
- [ ] `nox -s docs` (sphinx `-W`).
- [ ] `pytest -q -n auto --dist loadgroup`.

### L. Full study run, once, last
- [ ] Run the regenerate driver (Python on every core, then R). Write LF artifacts; verify hashes.
- [ ] Apply the red-cell policy if a cell is red.
- [ ] Fill the grid row and the page numbers from the artifacts; rerun prose, docs, fast suite.
- [ ] PR body per `docs/development/pull-requests.md`.

---

## 5. Decisions, risks and open questions (revision 2: all closed)

| id | question | decision | reason |
| --- | --- | --- | --- |
| D1 | pooled joint fluctuation or separate fluctuations | **separate** (review: accept) | X18 records both as valid. Each coordinate stays the shipped estimator bit for bit, so the parents' evidence covers the coordinates. M9 and the non-substitution sentence are added. The X18 sentence "Joint targeting is one pooled fluctuation" is replaced in the shipped docs by the chosen construction, citing X18's validity sentence |
| D2 | `ey_obs` beside arm targets | yes: every `mean`-group target; in sample also `att`/`atc` | the same stack |
| D3 | lift the natural course's two-arm rule | yes, in sample and stacked, scalar and joint, with the scalar K-arm stacked preflight and the K = 3 reader tests (finding 4) | D,C&vdL's covariate is general |
| D4 | `estimands="all"` with missing outcomes | keep dropping `ey_obs`/`par`/`paf` (orchestrator) | every `all` report stays unchanged |
| D5 | covariance rule of a joint fit | `"centered"`; pinned at `rtol=1e-12`; moves no shipped number (finding 5) | one rule per fit; bands refuse `"second_moment"` |
| D6 | near-zero PAF denominator | no new guard (finding 6) | $P_nm^\*\in(0,1)$ on the MAR route |
| D7 | bootstrap re-resolves `"all"` | fix here, with the corrected description and three tests (finding 1) | real shipped defect; no study moves |
| Q1 | DR-TMLE PAR/PAF | **infeasible in this PR** (finding 8): no DR-TMLE natural-course parent exists and X23 builds none; its scope is X23-sized. Refused here; the reason and the four-step follow-up go into the roadmap F5 row and section (phase J); no new row | coordinator instruction |
| Q2 | weights and clusters | **admit in-sample `id=` and fixed `weights=`**, scalar and joint, paired with R; keep strata (X8), bootstrap (F2) and every cross-fitted `id=`/`weights=` refused (finding 7) | cluster as unit and fixed-weight tilt are standard steps; both parents' code already carries them |
| Q3 | R curves | `fit$estimates$IC` (`IC.EY1`, `IC.EY0`); `Qstar` rebuild as a smoke cross-check only (finding 10) | verified in the image |
| Q4 | E-value sentence | accept | message change, pinned |
| Q5 | RM36 shape gate | register the four F20 shapes; three measured cells at R = 2,400; stacked K = 3 mapped to stacked binary (finding 11) | RM36 amendment |
| Q6 | `variable_importance` on `ey_obs` | out of scope | pre-existing |
| seeds | | `20262021` / `20262022` (finding 2) | the old pair collides with `canonical-cde-tmle` |

**Risks.**

- *Moves to other studies.* None expected. The scalar `ey_obs` and arm-only paths are unchanged
  (bit-identity tests pin both), the bootstrap fix touches no registered study, and adding
  `par`/`paf` to `discrete_law_mar.functional` is result-neutral; no test gates Python module
  hashes. The scalar `ey_obs` gains in-sample `id=`/`weights=` admission, which no existing study
  exercises.
- *Merge drift.* F4, X23 and RM36 edit `tmle.py` estimand resolution, `drtmle.py`,
  `scope-and-refusals.md`, `descriptions.py`, the band gate and the evidence modules. Re-read
  them in phase A.
- *Clustered scenario cost.* The 1 CPU-hour rule of 3.4 decides whether it stays.

---

## Review disposition (F20-plan-review.md, Opus, 2026-10-02)

| finding | disposition | where |
| --- | --- | --- |
| 1 D7 real; description corrected | adopted | 2.6 bootstrap row; C; D7 |
| 2 seed collision | adopted (20262021/20262022, re-grep step) | 3.4; H |
| 3 D1 valid; M9; non-substitution sentence; replace X18 sentence | adopted | 1.2 step 4; 2.3 hazard; 3.2 M9; I |
| 4 D3 per-arm preflight; K = 3 reader tests | adopted | 2.2; 2.6 support row; F |
| 5 D5 `rtol=1e-12`; page sentence | adopted (formula restated as `var_sm*n/(n-1) - mean(ic)**2/(n-1)`) | 2.3; I |
| 6 D6 | adopted, no change | 2.3 |
| 7 refusal list; admit `id=` and `weights=`; two paired scenarios; Gateaux/cluster tests | adopted, with the 1 CPU-hour rule for the clustered scenario | 1.2 step 5; 2.1; 2.2; 2.7; 3.1; 3.4 |
| 8 Q1 infeasible; four-step follow-up; generic hook | adopted; per coordinator instruction the follow-up lives in the roadmap F5 row and section rather than only the plan | 2.1; 2.3; J; Q1 |
| 9 `mar_robustness` keys, `treatment_wrong`, `observation_wrong`, union verdict rule, `inflated_se_control`, standardized biases | adopted | 3.4 |
| 10 R IC; assertion; container; registration | adopted | 3.3; H |
| 11 band power high; R = 2,400; register shapes | adopted; the "may not reach 0.99" risk is deleted | 2.5; 3.4; H |
| 12 record, descriptions, limitations, generated blocks, `declared_cells()` for all, seed owners | adopted | 3.4; H |
| 13 tilt narrowed; OVB; E-value line; support tests | adopted. Code check for bare `tipping_gamma()`: `assessment.py:4033` returns the single reported arm name from `arm_parameters`, so on a `par` + `ey0` fit it picks `ey0`; rule (4) refuses that case | 2.6 |
| 14 M10; trap sentence reworded; deterministic learners in both routes | adopted | 3.1; 3.2 |
| 15 X23 re-pin; DR-TMLE check order; X20 ratio test; re-read F4/RM36 | adopted | 2.7; D; F; A |
| 16 docs additions | adopted | I |

No finding is rejected.

## Orchestrator decisions (2026-10-02)
- D4: accepted (estimands="all" keeps its current membership; no default change).
- Q1: do NOT open a new row X27. Bring DR-TMLE PAR/PAF into THIS PR if, after X23 lands (observational `delta=` DR-TMLE), it is a fixed-dimension stack of the DR-TMLE natural-course mean (Benkeser Theorem 1 with Δ as the treatment) and the shipped/X23 DR-TMLE arm mean, with modest code. The plan reviewer decides feasibility; if it is infeasible in this PR, record the reason and the follow-up in the plan (not as a roadmap row yet).
- Q5: yes, register F20's band shape in RM36's gate if RM36 adds one.
- Revision 2 (coordinator, 2026-10-02): adopt every review finding; Q1 is infeasible here, so record the reason and the four-step follow-up inside the existing F5 future-investigation row and section (no new beta row); admit in-sample `id=` and fixed `weights=` per Q2.

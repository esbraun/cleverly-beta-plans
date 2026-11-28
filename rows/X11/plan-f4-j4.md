# X11 parts (f4) and (j4): plan (rev 6)

## Rev 6

Rev 6 resolves both minors of `rows/X11/plan-review-f4-j4-r5.md`; both are adopted, and nothing
else changes.

| finding | decision | sections changed |
| --- | --- | --- |
| 1 (minor): every arm by default refuses an identified `ey1` or `ey0` fit (probe B: `ey1` at Z = 1 on the cut table gives 0.462274, bit-identical to `Static(1)`'s `ey_regime`) | adopted. `_intermediate_arms_read` keeps every arm by default and maps three more cases to fewer arms: arm 1.0 when every stem is `ey1`, arm 0.0 when every stem is `ey0`, their union when the stems are only `ey1` and `ey0` (the codes in their `reads=`, `targets/builtin.py:633-641`). W-r6-7 gains the `ey1` and `ey0` cases and a mutation control | 1.2 (R6), 2.4, 3.7, 4.9 (W-r6-7), 7 |
| 2 (minor): no witness tells "every resolved target is a regime stem" from "regimes are declared" | adopted. W-r6-7 gains the learned rule beside `Static(1)`, no strata, which raises R6 at level 1 naming arm 0; relaxing on declared regimes fails it | 4.9 (W-r6-7) |

## Rev 5

Rev 5 resolves every finding of `rows/X11/plan-review-f4-j4-r4.md` (0 blockers, 2 major, 3 minor,
1 nit). All six are adopted and none is rejected. The changes stay inside what the findings touch.
Where a rev 4 passage conflicts with this table, the section named here supersedes it. The earlier
tables stay as the record.

| finding | decision | sections changed |
| --- | --- | --- |
| 1 (major): the arms rule's "otherwise" branch reads no arm for the CDE projection (`('cate_projection',)`, `interventions=()`), so R6 misses it (probe 12: at Z = 1 with no (1, 1) row, `cate_projection[W1]` 0.3938 (0.264, 0.523) against 0.2687 intact) | adopted. The default is inverted: every arm for every target, relaxed to the arms with positive regime density only when every resolved target is a known-regime value or contrast (`ey_regime`, `ate_regime`). The regimes passed to `RegimeSet.evaluate` are those with a density, not `self.interventions` raw. The projection contrasts the arms at Z = z, so it reads every arm. New W-r6-9 on probe 12's table, with a mutation control on the old rule | 1.2 (R6), 2.4, 3.7, 4.9, 7 |
| 2 (major): no TMLE fit can reach a jackknife refit at a level (`_jackknife_configuration_refusal`, `tmle.py:1638-1684`, refuses `cluster_variance="jackknife"` on every point TMLE at 415fca9) | adopted; the r3 premise is withdrawn. The jackknife case leaves W-r6-8, section 5, the 6.1 row and the release-notes line. 3.7 says a later jackknife refit would meet R6 through `refit`, a path unreachable today; if the X54 work admits the stacked jackknife before this PR merges, whichever PR lands second adds the case | 3.7, 4.9, 5, 6.1, 8 |
| 3 (minor): the bootstrap change happens on data R6 admits | adopted. Section 5 and the release note say that on data R6 admits, a replicate whose resample empties a cell the fit reads is dropped and counted in `n_failed`, and the interval is from the replicates that ran. The PR body names `test_bootstrap_resolved_estimands.py:46` and `test_planned_fits.py` (`n_bootstrap=2`) as run and unchanged | 5, 8 |
| 4 (minor): W-r6-5's seed fallback is unneeded and would change shipped bootstrap output | adopted. Both levels draw from `SeedSequence(random_state).spawn(n)` (`inference/bootstrap.py:724`); the fallback is deleted, and a W-r6-5 failure is a defect to report, not a reason to re-seed | 4.9 |
| 5 (minor): the study routing reaches `population-impact.ipynb` and study-level doc examples | adopted. Commit 4 runs `pytest -q tests/unit/test_documentation_runtime.py -k population-impact -m slow`, and the fast documentation tests cover `conditional-effects.md:453-458` and `estimands.md:254` | 4.8, 8 |
| 6 (nit): W-p6's design omits the intermediate | adopted, with probe 13's design (`intermediate="Z"`, `adjustment=("W1", "W2")`, `strata=("W2",)`, `cv_evaluation=False`), which gives 0.5532 | 4.6 (W-p6) |

The r4 review also corrects r3's study paragraph: `canonical_cde_tmle.py:164` and
`cde_tmle_properties.py:144` fit with `delta="Delta"` beside the intermediate, so the masked check
of section 5 meets registered study data and must not be skipped. Section 5 says so.

## Rev 4

Rev 4 resolves every finding of `rows/X11/plan-review-f4-j4-r3.md` (0 blockers, 3 major, 2 minor,
1 nit, all on R6). All six are adopted and none is rejected. Where a rev 3 passage conflicts with
this table, the section named here supersedes it. The Rev 3 and Rev 2 tables stay as the record.

| finding | decision | sections changed |
| --- | --- | --- |
| 1 (major): in `TMLE.fit`, R6 in `_single_preflight` runs after the shared nuisance learners, and its order against the configuration refusals differs between `fit` and `refit` | adopted. The check runs in `_intermediate_preflight` (`tmle.py:2808-2830`), after `_preflight_fit_configuration`, for the levels the call fits, so `fit`, `_plan_prepared` and the study meet it before `_prepare_shared`. `_single_preflight` keeps it for `refit` and `planned_refit`, also after `_preflight_fit_configuration`, so the order is the same on every path. W-r6-1 spies on learners through `TMLE.fit` and through the study | 1.2 (R6), 3.7, 4.9 |
| 2 (major): refusing the whole call refuses an identified level the request reads; the remedy names no real option; R3's data source becomes unreachable | adopted, option one: a decision per level. `_fit_prepared` and `_plan_prepared` take the `levels` that `_prepare_shared` already takes (`:2843`), and the study fits only the level its estimand reads. Probe 9 shows a fit of one level equals that level of the two-level fit bit for bit (both reports, learned and known regimes, with strata, on probe 8's table). `TMLE.fit` still reports both levels by contract, so it refuses when either fails, and its remedy names the study estimand at the other level and `TMLE.refit(data, intermediate_value=)`. Option two (a result set holding the failed level's refusal) is not taken: `TMLEResultSet` is a `Mapping` (`base.py:1931`), and a level that `__getitem__` refuses while `__iter__` and `len` skip it breaks that contract for every reader of the set. R3's data source is reachable through the study at level 0, and W-p6 builds its fixture that way | 1.2 (R3, R6), 2.4, 3.7, 4.6 (W-p6), 4.9 |
| 3 (major): R6 misses a cell with rows but no observed outcome | adopted. With `delta=`, the cell mask adds `data.delta == 1`, and the condition reads "no positive-weight observation with an observed outcome". W-r6-6 uses the reviewer's table (254 (A = 1, Z = 1) rows with `D = 0`), with a control in which one observed row in the cell passes | 1.2 (R6), 2.4, 3.7, 4.9, 5 |
| 4 (minor): without strata, R6 refuses an identified known-regime fit | adopted. Without strata the check requires only the arms the targets read: every arm for a learned rule, an optimal rule or an arm estimand, and for known regimes the arms with positive regime density on some row (`RegimeSet.evaluate`, which reads $W$ only and fits no learner). Per stratum it keeps every arm, as `absent_arm_error` does. W-r6-7 is the reviewer's `Static(1)` fit with an empty (A = 0, Z = 1) cell, which runs and equals the intact value | 2.4 (supersedes its last paragraph), 3.7, 4.9 |
| 5 (minor): bootstrap replicates bypass R6; jackknife refits change status | adopted. `_bootstrap_point_estimates` (`tmle.py:8208-8245`) calls the check per replicate, and its `DataError` drops the replicate as every failed replicate is dropped today (`bootstrap.py:20-27`, `_run_draws` `:860-890`, counted in `n_failed`). The jackknife status change (a left-out cluster that empties a cell becomes a recorded failure and the estimate's status becomes `jackknife_refit_plugin`, `:3946-3953`) is named in section 5, the PR body and the release notes | 3.7, 4.9, 5, 8 |
| 6 (nit): `WeightSpec` has no `weights_type` field | adopted: `weights_type=d.weight_spec.kind`, `weights_estimated=d.weight_spec.estimated` (`data/weighting.py:380-383`) | 3.5 |

Probe 9 (`rows/X11/scripts/f4j4-probe9.py`) is new in rev 4.

## Rev 3

Rev 3 resolves every finding of `rows/X11/plan-review-f4-j4-r2.md` (1 blocker, 1 major, 2 minor,
1 nit). All five are adopted and none is rejected. It also takes into scope the reviewer's side
note on the shipped level fit, which this plan judges a defect and fixes (new R6, section 3.7,
witnesses 4.9). Where a rev 2 passage conflicts with this table, the section named here
supersedes it. The Rev 2 table below stays as the record of round 1.

| finding | decision | sections changed |
| --- | --- | --- |
| 1 (blocker): the plain part of the detail, `_placebo_detail` (`refute.py:4608-4623`), still prints "against the exact null" and the degrees of freedom | adopted. At a level the plain part comes from its own branch, as the computed-projection branch does (`refute.py:6295-6306`); `_placebo_record` (`:4653`) takes the level's `expectation`; W-p4 drops the exemption and asserts that neither the detail nor the condition contains "exact null" or "degrees of freedom" | 3.5 (detail), 4.6 (W-p4) |
| 2 (major): R3 misses the reachable failure (a stratum without one level of Z fails in the derived fit's stratum targeting, after the nuisance fits); the build source does not fire | adopted. `level_reference_refusal` gains a data-only check, every stratum holds positive weight at both levels of Z, computed as the targeting step computes it (`arm_share` per stratum code, `tmle.py:7099-7112`); it is R3's reachable source and W-p6's fixture (level 0 of the reviewer's data). The build and the preflight sources are defensive and are tested by patching | 1.2 (R3), 2.3 (which cells the reference needs), 3.5, 4.6 (W-p6), 9 (question 8) |
| side note: the shipped level fit admits a stratum with no row at Z = 1 under the stacked report | adopted as a defect of the shipped fit, fixed here (R6). Probe 8 shows it reports a stratum value with an interval where the target is not identified, and that the same happens without strata when no row has (A = 1, Z = 1). A data-only preflight refuses an empty (arm, Z = z) cell of the sample or of a stratum before any learner | 1.2 (R6), 2.4 (new), 3.6, 3.7 (new), 4.9 (new), 5, 6.1, 7, 8 |
| 3 (minor): `from_arrays` drops the strata labels and Z's labels | adopted. Strata are passed as the fit's level rows with `strata_names`, so labels and codes survive; every read is by code; 2.3 and 3.5 say "Z's name and its 0/1 codes"; W-p2 adds a fixture whose first row is in the second stratum | 2.3, 3.5, 4.6 (W-p2) |
| 4 (minor): the printed p-value of the `t` | adopted. At a level `statistic_pvalue` is `None` (`refute.py:4665`, documented at `:526-528` as the probability under the stated law, which a level does not state); W-p4 asserts it | 3.5, 4.6 (W-p4), 5, 6.1, 7 |
| 5 (nit): build arguments | adopted. "Y with its family" (bounds stay estimator settings, kept by `level_reference_estimator`); the build passes `weights_type` and `weights_estimated` from `result.data.weight_spec` | 3.5 |

Probe 8 (`rows/X11/scripts/f4j4-probe8.py`) is new in rev 3.

## Rev 2

Rev 2 resolves every finding of `rows/X11/plan-review-f4-j4.md` (0 blockers, 2 major, 6 minor,
1 nit). All nine are adopted and none is rejected. Where a rev 1 passage conflicts with this
table, the section named here supersedes it.

| finding | decision | sections changed |
| --- | --- | --- |
| 1 (major): `with_treatment(Z)` keeps A's arm declaration, labels and covariate restriction | adopted. The derived design is built from scratch with `CausalData.from_arrays` (`causal_data.py:713-803`), Z under its own name, levels and codes, no known mechanism and no treatment-covariate restriction. The alias is read by Z's level label. A failed build reaches R3. W-p2 adds a fit whose A is coded `("control", "treated")` and a three-arm A at a level | 1.2 (R3), 2.3 (the reference), 3.5, 4.6 (W-p2, W-p6) |
| 2 (major): the printed detail claims the `t` keeps its reference law, a large-sample claim with no study | adopted. The detail, the condition line and `validation-methods.md` say what the reference is and that the reading is descriptive; no sentence states the `t`'s law. Section 2.3's argument is relabelled the design reason for an efficient reference, under the rate conditions, not a calibration result. W-p4 stays a single-seed witness of the reference's direction. The reviewer's 40-dataset pilot is recorded in 2.3 | 2.3 (supersedes "Why the `t` reading still has its reference law" and the probe 7 paragraph), 3.5 (detail), 4.6 (W-p4), 5, 7 |
| 3 (minor): docs list misses pages | adopted: `scope-and-refusals.md:116` and `:1054-1063`, the witness table `validation-methods.md:2036-2042`, the docstring `simulated_confounding.py:1855-1857` ("and repeat seeds"), the comment `:2002-2005`, the sweep docstring `_capability_sweep_support.py:540` | 3.3, 7 |
| 4 (minor): the stratum gap range in W-f4s3 is wrong | adopted. Observed gaps in probe 3 are 0.032, 0.064, 0.055 and 0.023; the margin is 0.01, half the smallest, recorded beside the observed values | 4.1 |
| 5 (minor): R3's witness may be unreachable | adopted. Before writing W-p6 the implementer probes for a configuration the fit admits and the derived preflight (`tmle.py:4234-4272`) refuses, and records it. If none exists, R3's preflight source is defensive and is tested by patching the preflight. The derived-data build (finding 1) is a second, reachable source of R3 and gets its own case | 1.2 (R3), 4.6 (W-p6) |
| 6 (minor): a new public field while 3.6 says none | adopted. `SimulatedConfoundingResult.rule_replay` gets its `Parameters` entry (`simulated_confounding.py:259-290`) and is listed in 3.6 as the one public addition | 3.3, 3.6, 6.4 |
| 7 (minor): no witness that a comparator or contrast alias gets its fit's reading | adopted as W-f4r8 and W-f4c-read | 4.2, 4.5 |
| 8 (minor): no fold-weight witness for (f4c) | adopted. The fold-weight witness (folds of 81 and 80 rows) is extended to one (f4c) alias and to the frozen level replay | 4.3, 4.5 |
| 9 (nit): W-f4r5's "named floor" | adopted. Under `simultaneous=False` each column is targeted on its own, so the comparator cell is asserted at `abs=1e-12`. If the probe shows otherwise, that is a defect to diagnose, not a floor to set | 4.2 |

The review's answers to the open questions agree with rev 1's recommendations, and section 9
records them. On question 1 the coordinator should tell the (n2) plan's author that this plan
owns `_refuse_learned_rule_comparators`. On question 2 the PR body says that a roadmap rule is
reworded. On question 3 the behaviour change goes into the release notes of the next release.
Question 5 is closed: no reading is needed.

Roadmap X11 in cleverly-tmle `docs/roadmap.md` ("### X11. Learned-policy follow-ups", the parts
table rows (f4) at line 888 and (j4) at line 890). Base: cleverly-tmle `main` 415fca9. Every code
anchor is `file:line` at that commit. A parallel plan (`rows/X11/plan-n2.md`) owns part (n2), the
omitted-variable bound compositions; this plan touches no bound code. The earlier X11 plan
(`rows/X11/plan.md`, rev 2) and its PR 3 notes (`impl-notes-pr3.md`, `impl-review-pr3.md`) built
the relearning replay this plan extends; their decisions hold unless this plan says otherwise.

Probes run for this plan at 415fca9 are in `rows/X11/scripts/f4j4-probe{2,3,6,7}.py` (run from the
cleverly-tmle root with `PYTHONPATH=.`); "probe N" below quotes them where they decide a design
point. Probe 3 and probe 6 bypass the refusals by patching `_FIT_WIDE_RULES` and call the shared
checks directly.

## 0. Sources read

No external paper was read in this session: journals, arXiv and PMC are blocked in this
container. The plan needs none, because every step is the shipped estimator applied to another
table, the shipped regime freezing, or the linearity step of the roadmap's Eligibility table.
The base results are the repository's own written contracts, which record their sources:

| source | locator | what it gives |
| --- | --- | --- |
| cleverly-tmle `docs/technical-reference/point-treatment-tmle.md` | "An intermediate held at each level", lines 2553-2600 | the target at level $z$, $\tilde\psi^z = V^{-1}\sum_v E_0\bar Q_0(d^z_{v}(W), z, W)$ with $d^z_v(w) = \arg\max_a \bar Q_v(a, z, w)$; the clever covariate $1\{A = d^z\}1\{Z = z\}/(g\,q)$; the composition table, including the (j4) refusals this plan replaces |
| same page | lines 2432-2436 | the value of the optimal rule at a level, $\Psi^z_{d_0^z}$, and its sensitivity rows |
| cleverly-tmle `docs/technical-reference/validation-methods.md` | "Learned rules" and "The value of the optimal rule" under the simulated common-cause surface, lines 2022-2061; the CDE row at line 1699; the refusal table at lines 2321-2340; the placebo rules at lines 3081, 3884-3897 and 3962-3968 | the frozen replay and the relearning replay as shipped, with their witnesses; the controlled-direct-effect axis (treatment held, intermediate flipped, outcome moved); the placebo law, its `t` rule and the rung table (a learned-rule placebo is descriptive) |
| cleverly-tmle `docs/references.md` | lines 19-25 (van der Laan and Rubin 2006, DOI 10.2202/1557-4679.1043, Section 4.2) and lines 630-645 (van der Laan and Luedtke 2015, DOI 10.1515/jci-2013-0022, Sections 6, 7, Theorem 6) | the TMLE expansion and remainder that the placebo reference inherits; the learned-rule target. Both read first-hand by the project, per that page; not re-read here |
| cleverly-tmle `docs/roadmap.md` | "Eligibility" lines 234-372; "Definition of done" lines 373-413 | the standard steps (linearity is the one this plan adds) and "an interval or another repeated-sampling claim also needs a registered study" |
| cleverly-tmle `docs/development/method-benchmarking.md` | line 436 | "Repeated-sampling, large-sample, and flexible-learner claims belong in a registered study" |

Rev 1's open question 5 listed two optional readings. The review closed it: no reading is
needed, because the reference's influence function and product remainder are the shipped `ey`
contract.

## 1. Scope

### 1.1 What ships

**(f4a) The relearning replay of the value of the optimal rule with baseline strata.**
`simulated_confounding` of a fit of `ey_optimal_rule` with `strata=` (`OptimalRuleValue()` on
`PointTreatment(strata=...)`, or the engine fit through a study) runs for the marginal alias and
for every stratum alias. Each cell refits the stored estimator with the declared `LearnedRule` on
the fit's folds and repeat seeds, as the shipped replay does, and reports the requested alias of
that refit: one rule learned per fold and read stratum by stratum, the shipped stratified
fold-evaluated construction (X28). Probe 3 shows the cells already compute once the refusal is
lifted; the work is the witnesses and the docs.

**(f4b) The relearning replay of the value of the optimal rule beside comparators.** On a fit of
`ey_optimal_rule` beside known regimes (`OptimalRuleContrast(against=(...))` or
`interventions=[...]` on a study-identified fit), with `Static`, known `Rule`, known
`Stochastic` or `NaturalCourse()` comparators, the replay runs for `ey_optimal_rule[...]`, every
`ey_known_regime[...]`, every `ate_optimal_rule[... vs ...]`, and each of their stratum aliases.
Each cell refits with the rule relearned and every comparator frozen at the arrays the fit stored
(the shipped fixed-regime freezing, `_simulated_confounding_fixed.py:237-289`). The comparators
read only $W$, which no cell moves, so freezing equals re-evaluation; the freeze guards against a
stateful callback, as on a fixed-regime replay. The alias `ey_natural_course[...]` refuses (text
R2 below); the contrast with the natural course runs.

This also fixes a defect found while planning (probe 2): `OptimalRuleContrast(against=(NaturalCourse(),))`
passes `_refuse_optimal_rule` today, because the natural course sits outside the regime set, and
then `validate_optimal_rule_replay` raises "simulated_confounding found inconsistent
optimal-rule parameter metadata" (`invalid_declaration`, `_simulated_confounding_learned.py:146-166`)
for a well-formed fit.

**(j4a) The frozen replay of a learned-rule fit at a level of the intermediate.**
`simulated_confounding` of `LearnedRuleValue(intermediate=z)` (and of a known-regime value, a
contrast or a stratum alias beside it) runs. Each cell holds the treatment, flips $Z$ in the latent
tail with `ConfounderStrengthGrid(intermediate=...)`, moves $Y$, and refits with the fit's folds,
its repeat seeds and the `FrozenLearnedRule` of the level (`learned.py:667-712`, whose
`intermediate_level` the shipped `freeze_learned_rule` already records, `learned.py:777-811`). The
refit holds $Z$ at the fit's level (`simulated_confounding.py:2147-2157` passes
`intermediate_value=result.intermediate_value`). A treatment strength keeps the shipped F15
refusal (`_INTERMEDIATE_REFUSAL`, `_simulated_confounding_request.py:194-205`).

**(j4b) The relearning replay of the value of the optimal rule at a level.**
`simulated_confounding` of `OptimalRuleValue(intermediate=z)` (and `OptimalRuleContrast(...,
intermediate=z)`) runs as (j4a), with the rule relearned at the level in every cell, as (f3) does
without an intermediate.

**(j4c) The placebo of a level.** `refute(..., tests=("placebo",))` runs on the learned-rule value,
the value of the optimal rule, a known-regime value beside either, and each stratum alias, with
`intermediate=` held at $z$. The refits are the shipped placebo refits (the treatment permuted,
the rule relearned as the fit did). The reference is a TMLE of
$\theta_z = E_W E(Y \mid Z = z, W)$ fitted once on the original rows with the intermediate as the
treatment (section 2.3). The reading stays descriptive (no pass or fail), as every learned-rule
placebo is today (`validation-methods.md:3896-3897`).

**(f4c) The frozen replay of a learned-rule value beside comparators** (subject to open question
1). `_refuse_learned_rule_comparators` (`_simulated_confounding_request.py:388-418`) refuses a
replay and cites (n2), but (n2) holds no replay. It is the frozen twin of (f4b): the learned rules
frozen as `FrozenLearnedRule`, the comparators frozen as in (f4b). This plan builds it in the same
helper, so either owner can take it; the recommendation is that this plan does.

**A seed fix found while planning.** The relearning replay passes the fit's repeat seeds only when
the requested alias is `ey_optimal_rule` (`simulated_confounding.py:2004-2008`). Once (f4b) admits
`ey_known_regime[...]` and `ate_optimal_rule[...]` on an optimal fit, those cells would redraw the
learner seeds of an unseeded fit, the defect PR 3's review found (impl-review-pr3.md, M2). The
condition becomes "the request freezes folds" (every learned-rule replay, frozen or relearning).
The frozen replay then also keeps the fit's repeat seeds, which it does not today, so a stochastic
outcome learner on an unseeded fit no longer displaces a frozen cell by learner noise (open
question 3).

### 1.2 Refusals that remain or are new, with text

- R1 (kept, unchanged). A nonzero treatment strength on any fit at a level:
  `_INTERMEDIATE_REFUSAL` (`_simulated_confounding_request.py:194-205`, F15). The intermediate and
  outcome axes run.
- R2 (new, `invalid_declaration`, no roadmap id). The natural-course alias beside a learned or
  optimal rule:
  "simulated_confounding refuses {estimand!r}, the value of the natural course beside the rule: it
  is E[Y], with no counterfactual treatment dependence for a simulated common cause to move."
  Alternative: "Replay the contrast {contrast!r}, which compares the rule's value with the natural
  course." It mirrors the `NaturalCourseMean` refusal (`_simulated_confounding_request.py:1764-1775`).
- R3 (new). The placebo reference cannot be built or fitted under the fit's settings. It has three
  sources, read in this order. The reachable one is a data check: on a stratified fit, some
  stratum holds no positive weight at one level of $Z$, so the derived fit's stratum targeting
  (`tmle.py:7099-7112`) would raise after the nuisance fits (review r2 finding 2). R6 decides per
  level, so it is reached through a study request at the identified level, for example level 0
  when a stratum has no row at $Z = 1$ (W-p6). `TMLE.fit` reports both levels and refuses such
  data with R6 first. Its inner condition is the text of `absent_arm_error` (`_strata.py:113-153`) for the
  derived data, built before any learner. The other two, the build of the derived design and the
  derived estimator's preflight, are defensive (W-p6). Reason, roadmap and remedy are the inner
  refusal's; the condition is
  "the placebo of {estimand!r} reads its refits against the value of every rule at Z = {z:g} under
  the placebo law, E_W E(Y | Z = z, W), which a TMLE with the intermediate as the treatment
  estimates, and that fit refuses: {inner condition}". The alternative is the inner one, followed
  by "The stability tests run on this fit: refute(result, estimand={estimand!r},
  tests=('random_common_cause', 'subset'))." It is decided before any permutation, from the
  data check, the derived build and the derived estimator's preflight
  (`TMLE._refit_configuration_refusal`, `tmle.py:4234`). None fits a model. The data check reads
  the data, so a fit whose data fail it has a capability row that admits the placebo and a call
  that raises R3 before any draw; the capability row reads configuration only, as for every
  data refusal (`absent_arm_error` itself is not a capability row).
- R6 (new, a fix to the shipped level fit, `DataError`, rev 4). A fit at level $z$ of the
  intermediate that reads arm $a$ at $Z = z$, where the sample or one of its baseline strata holds
  no positive-weight row with $A = a$, $Z = z$ and, with `delta=`, an observed outcome. The arms
  read are those of section 2.4: per stratum every arm; in the sample every arm, except that a fit
  whose every resolved target is a known-regime value or contrast reads only the arms with
  positive regime density on some row (rev 5), and a fit whose every resolved target is `ey1`
  and/or `ey0` reads only arm 1 and/or arm 0 (rev 6). Condition:
  "the fit at {intermediate} = {z:g} reads E(Y | A = {arm}, Z = {z:g}, W), and {where} contains
  no positive-weight observation{observed} with {treatment} = {arm} and {intermediate} = {z:g};
  the value at this level is not identified there". `{where}` is "the sample" or "baseline stratum
  {label}"; `{observed}` is " with an observed outcome" when `delta=` is set, else empty.
  Remedy on `TMLE.fit`, which reports both levels: "Estimate the other level alone, with the
  study estimand at intermediate={other:g} or TMLE.refit(data, intermediate_value={other:g}); or
  drop or merge the stratum, or collect rows in the empty cell." The first clause is printed only
  when the other level passes. On a study request, a refit or a single-level plan the remedy is
  the second clause, plus "or a regime that does not assign {arm}" for a known regime in the
  sample. It is raised before any learner on every path, after the configuration refusals
  (section 3.7). A study request at a level that passes is fitted at that level only and is
  unchanged.
- R4 (kept). The frozen replay of a fit with `repeats` above 1 keeps `learned_rule_splits`
  (`_simulated_confounding_request.py:314-326`), at a level and beside comparators too. The
  relearning replay keeps admitting `repeats` above 1.
- R5 (kept text, new use). Stored comparator arrays that disagree with the declared comparators on
  any stored draw: `DataError("declared regime densities disagree with a stored cross-fitting
  draw")` raised as `invalid_declaration`, the fixed replay's text (`_simulated_confounding_fixed.py:268`).
- Every composition the fit itself refuses keeps that refusal: strata with `id=` (X28), strata
  with an intermediate under `cv_evaluation=True` (X28), a rule learner with `intermediate=` (j2),
  a natural course with `intermediate=` (`natural_course_intermediate_refusal`, `learned.py:2063`).
- An engine fit (`TMLE(...).fit(...)`, no study) keeps "simulated_confounding needs
  identification metadata" (unchanged). The placebo needs no identification and runs on engine
  fits at a level.

Removed: `OPTIMAL_RULE_REPLAY_REGIMES_REFUSAL` (`learned.py:339-352`),
`OPTIMAL_RULE_REPLAY_STRATA_REFUSAL` (`learned.py:354-363`), the intermediate branch of
`_refuse_optimal_rule` (`_simulated_confounding_request.py:372-384`), `_refuse_learned_rule_level`
(`:329-353`), `_refuse_learned_rule_comparators` (`:388-418`, under (f4c)), and
`_refuse_learned_rule_intermediate_placebo` (`refute.py:1696-1726`).

### 1.3 Out of scope

The omitted-variable bound in every composition (part (n2), the parallel plan); rule learners
with an intermediate (j2); the treatment axis of a controlled direct effect (F15); a verdict for
any learned-rule placebo (open question 4); longitudinal learned regimens (b2); more than two
arms at a level (admitted and experimental as today; the replay runs there through the same code
and carries no claim).

## 2. Theory

### 2.1 What a replay cell is

`simulated_confounding` makes no repeated-sampling claim. A cell is the shipped estimator run on
one perturbed table $O' = (W, A', Z', Y')$, and the surface reports its movement from the fit.
The new cells read:

| item | cell estimand on the perturbed law $P'$ |
| --- | --- |
| (f4a) stratum $s$ | $V^{-1}\sum_v E_{P'}[\bar Q'(d'_v(W), W) \mid S = s]$, with $d'_v$ relearned on fold $v$'s perturbed training rows |
| (f4b) comparator $K$ | $\Psi'_K = E_{P'}\sum_a K(a \mid W)\bar Q'(a, W)$, with $K$ frozen; the contrast is the relearned rule's value minus $\Psi'_K$ (or minus $E_{P'}Y'$ for the natural course) |
| (j4a) frozen rule at $z$ | $V^{-1}\sum_v E_{P'}\bar Q'(d^z_v(W), z, W)$ with $d^z_v$ the fit's level-$z$ fold rules |
| (j4b) relearned at $z$ | the same with $d'^z_v(w) = \arg\max_a \bar Q'_v(a, z, w)$ |
| (f4c) frozen beside comparators | the frozen value of the fit's rules and each frozen comparator, and their difference |

Identification on $P'$ is the fit's own (backdoor, plus the controlled-direct-effect conditions
at a level), now violated by the latent $U$ by construction; that violation is what the surface
displays. No cell carries an interval, an influence curve or a remainder claim, so there is no
new estimating equation. Every number is a shipped estimator's output, and the step that makes a
cell equal to "the estimator on the perturbed table" is checked by an exact witness (section 4).
The frozen comparators are fixed functions of $W$, and no cell moves $W$, so the frozen arrays are
the arrays the refit would compute. The latent is independent of $(W, A, Z, Y)$ given the data, so
a declared known treatment mechanism is rebuilt for a flipped treatment as shipped; at a level the
treatment never moves (R1), so the declaration is kept unchanged.

### 2.2 Linear-remainder verdict for the replays

Not applicable: no replay ships an interval. The fits they replay keep their own remainders,
unchanged by this plan.

### 2.3 The placebo of a level

**The placebo law.** The placebo permutes $A$ among the units and keeps $(W, Z, Y)$. On the
permutation law $A \perp (W, Z, Y)$, so for every arm $a$
$E(Y \mid A = a, Z = z, W) = E(Y \mid Z = z, W) =: Q_z(W)$ and $q(z \mid a, W) = q(z \mid W) :=
P(Z = z \mid W)$. The value of every rule $d$ at level $z$, learned or known, is therefore
$$\theta_z = E_W Q_z(W),$$
independent of $d$. Inside baseline stratum $s$ it is $\theta_{z,s} = E[Q_z(W) \mid S = s]$. With
weights it is the weighted-population value. $\theta_z = E[Y]$ only when $Z$ carries no
information on $Y$ given $W$, which is why the shipped reference $E_n[Y]$ is wrong at a level
(`refute.py:1696-1726`, and `test_learned_rule_intermediate.py:875-951`, whose strong-$Z$ law
has $E[Y] = 0.563$ and $\theta_0 = 0.295$, $\theta_1 = 0.731$).

**The reference.** $\theta_z$ is the treatment-specific mean of $Y$ with $Z$ in the role of the
treatment and $W$ as the adjustment set, a statistical functional of the observed law. Its
efficient influence function is
$$D_\theta = \frac{1\{Z = z\}}{q(z \mid W)}\,(Y - Q_z(W)) + Q_z(W) - \theta_z,$$
the influence function of the shipped `ey` arm mean on the derived design $(W, Z, Y)$. That design
is built from scratch, with $Z$ as the treatment under its name and its 0/1 codes (the build
keeps no labels of $Z$, `causal_data.py:919`), and no declaration carried over from $A$
(section 3.5). The
reference $\hat\theta_z$ is the shipped TMLE of `ey[z]` on that design: the fit's own outcome
learner (now reading $(Z, W)$), the fit's intermediate learner as the mechanism of $Z$ given $W$,
the fit's folds, seed, report (`cv_evaluation`), targeting scheme, bounds, weights, clusters and
strata. It is fitted once per call on the original rows and does not involve $A$, so it is
constant across permutations, as $E_n[Y]$ is.

**Why an efficient reference (the design argument, not a calibration result).** The argument below
is why the plan chooses an efficient reference over a plug-in. It holds under the rate conditions
of the fit and of the reference. It is not printed and makes no claim about the `t`'s null law:
that would be a large-sample claim, and such a claim needs a registered refuter-calibration row
(`method-benchmarking.md:435-436`; open question 4). Write the placebo law's nuisances with a
superscript $\pi$. A placebo draw is the shipped CV-TMLE at level $z$ on the permuted table, so
$\hat\psi^\pi - \theta_z = P_n D^\pi + R^\pi$ with
$D^\pi = \frac{1\{A^\pi = d^\pi(W)\}1\{Z = z\}}{g^\pi(A^\pi \mid W)\,q(z \mid W)}(Y - Q_z(W)) +
Q_z(W) - \theta_z$, since $g^\pi(a \mid w) = p_a$, the arm share, and $\bar Q^\pi(a, z, w) =
Q_z(w)$. The reference satisfies $\hat\theta_z - \theta_z = P_n D_\theta + R_{\rm ref}$. Subtract:
$$\hat\psi^\pi - \hat\theta_z = P_n\!\left[\Big(\frac{1\{A^\pi = d^\pi(W)\}}{p_{d^\pi(W)}} - 1\Big)
\frac{1\{Z = z\}}{q(z \mid W)}(Y - Q_z(W))\right] + R^\pi - R_{\rm ref}.$$
A permutation keeps the arm counts, so $E_\pi 1\{A^\pi_i = a\} = p_a$ exactly. With the fold rule
learned on other rows than the validation row it is applied to, the bracket has conditional mean
zero over permutations up to the learning of $d^\pi$ and $g^\pi$, which is second order. Its
spread across draws is of order $n^{-1/2}$, the spread the `t` reads. Both remainders are
$o_P(n^{-1/2})$ under the rate conditions of the fit and of the reference TMLE. So for a fixed
number $R$ of draws the deviation of the draws' mean from $\hat\theta_z$ is the Monte Carlo term
plus $o_P(n^{-1/2})$. A plug-in reference would add a first-order error. With no intermediate the same display holds with $D_\theta = Y - E Y$,
$\hat\theta = E_n[Y]$ and $R_{\rm ref} = 0$; that is the shipped case. The only new term is
$R_{\rm ref}$, the remainder of a shipped TMLE of an arm mean, a product of the errors of
$\hat q(z \mid W)$ and $\hat Q_z$. The step is the standard linearity step (the difference of two
asymptotically linear estimates on the same rows). No limit theorem is new.

This is not the computed-projection case the shipped placebo withholds (`refute.py:6270-6276`,
X82 plan 5.1.4). There the reference is a plug-in projection of the fitted regression, whose
first-order term is not the draws' first-order term, so the mean misses it by order $n^{-1/2}$.
Here the reference is efficient for $\theta_z$, so the first-order terms cancel. Two measurements
point the same way, and neither is calibration evidence. Probe 7, one dataset at $n = 2{,}000$ on
the strong-$Z$ law with the fixture's GLM learners and 20 draws, gives a `t` of $+0.01$ at $z = 0$
and $-1.30$ at $z = 1$ against the reference, and $-53.4$ and $+49.8$ against $E_n[Y]$. The
review's pilot ran 40 datasets per law. It found pooled rejection rates of 0.050 (strong-$Z$) and
0.037 (confounded), but per-level `t` SDs of 0.75 to 1.34 against 1.057 for $t_{19}$, each 2 to
2.5 Monte Carlo SEs away. So the reading stays descriptive and prints no law.

**Designs not chosen, and why.**

- The plug-in $E_n \hat Q_z(W)$ of a regression of $Y$ on $(Z, W)$: not efficient, so its error
  is first order and the `t` loses its reference law (the projection case above).
- Mixing the fit's own $\bar Q_n(a, z, W)$ with an estimate of $P(A = a \mid Z = z, W)$: a
  plug-in again, and it needs a nuisance no fit stores.
- Permuting $(A, Z)$ jointly against $(W, Y)$: the null would be $E_n[Y]$ again, exactly, but the
  placebo law would then have $Q(a, z, w) = E(Y \mid W = w)$ free of $z$. A pipeline that reads
  $\bar Q$ at the observed $Z$ instead of $z$, or drops the factor $1\{Z = z\}/q$, still returns
  $E[Y]$ there, so the test would be blind to exactly the level-specific mistakes the shipped
  witnesses guard (`test_learned_rule_intermediate.py:404-420` and `:616`). Under the permutation
  of $A$ alone, reading $\bar Q$ at the observed $Z$ returns $E[Y] \ne \theta_z$, so the chosen
  design sees it.

**Linear-remainder verdict for the placebo.** The reference TMLE is the shipped cross-fitted
TMLE of an arm mean; its remainder is the product $\int (\hat q - q)\,(\hat Q_z - Q_z)/\hat q$,
with no reduced regression on an estimated index, so it is not of the linear-remainder form. No
interval ships: the placebo reading of a learned-rule fit is descriptive at every rung
(`validation-methods.md:3896-3897`), and stays so.

**Which cells the reference needs.** $\theta_{z,s}$ needs only rows with $Z = z$ in stratum $s$.
The shipped stratified `ey` fit targets every arm of its treatment in every stratum
(`_strata.py:644`, "The stratum targets read every arm, so every arm is required"), so on the
derived design it needs both levels of $Z$ in every stratum. The plan keeps that rule and refuses
with R3 rather than relaxing the shipped stratum targeting for one caller: a relaxation would
change the shipped stratified arm-mean fit and its witnesses, and it is recorded as open
question 8.

### 2.4 The shipped level fit with an empty (arm, Z = z) cell (the side note, R6)

At level $z$ the value of rule $d$ is $\tilde\psi^z = E_W \bar Q_0(d(W), z, W)$ with
$\bar Q_0(a, z, w) = E(Y \mid A = a, Z = z, W = w)$, identified where
$P(A = a, Z = z \mid W) > 0$ for every arm the rule can take. A learned rule $d^z_v(w) =
\arg\max_a \bar Q_v(a, z, w)$ compares every arm, and so does the clever covariate
$1\{A = d^z\}1\{Z = z\}/(g\,q)$ across the rows, so the fit needs every arm at $Z = z$. Inside
stratum $s$ the stratum value $E[\bar Q_0(d(W), z, W) \mid S = s]$ needs it on the rows of $s$.

If the sample or a stratum holds no row with $A = a$ and $Z = z$, positivity fails on a set of
positive mass (the whole stratum), $\bar Q_0(a, z, \cdot)$ is not identified there, and neither is
the stratum value nor the marginal, which is the share mixture of the stratum values. The shipped
fit does not see this. Probe 8, on `cde_frame(800, 0)` with $Z = 0$ on every $W_2 = 1$ row,
`strata=["W2"]` and the stacked report, reports at $Z = 1$
`ey_learned_rule[learned rule][W2=1.0]` 0.5248 with interval (0.511, 0.538), the marginal 0.5729,
and `ey_known_regime[always 1][W2=1.0]` 0.3749 beside it; the plain known-regime fit reports
the same 0.3749. The stratum's fluctuation is 0, because its clever covariate is 0 on every row of
the stratum, so the number is the outcome learner's extrapolation to $Z = 1$ with an interval that
sees only the plug-in's spread. Without strata, with no row at $(A = 1, Z = 1)$, the fit at
$Z = 1$ reports 0.4752 with interval (0.429, 0.521). Both are well-posed requests for a target
that is not identified on the data, returned as numbers, which the project rule forbids. The
fix is an explicit refusal (R6). It is the level analogue of `absent_arm_error`, which refuses a
stratum without an arm, and it runs at preflight because it reads the data only. The
fold-evaluated report already refuses strata with an intermediate (X28), so the stratified case
is reached only under the stacked report; the whole-sample case is reached under both.

**Which arms a cell check reads (rev 4, review r3 finding 4; default inverted in rev 5, review
r4 finding 1).** Without strata, the check requires only the arms the targets read, and the
default is every arm. A learned or optimal rule compares every arm, an arm estimand (`ey`, `ate`)
reports every arm, and the CDE projection (`cate_projection`) projects the contrast of the arms at
$Z = z$, so all of them need every arm. Review r4's probe 12 shows the projection meets the defect:
with no (1, 1) row, `cate_projection[W1]` at $Z = 1$ is 0.3938 (0.264, 0.523) against 0.2687
intact. The default is relaxed only when every resolved target is a known-regime value or
contrast (`ey_regime`, `ate_regime`), or every resolved target is `ey1` and/or `ey0`, which read
arm 1 and arm 0 only (`targets/builtin.py:633-641`; review r5 probe B gives `ey1` at $Z = 1$ on
the cut table 0.462274, bit-identical to `Static(1)`'s `ey_regime`). The condition is on the
resolved targets, not on the declared regimes, so a target this list does not name cannot slip
through with no arm read. A known regime $K$ reads arm
$a$ only where $K(a \mid W) > 0$, so it needs the arms with positive density on some row.
Known regimes read $W$ only, so `RegimeSet.evaluate` gives those arms from the data without a
learner. The reviewer's probe shows the coarse rule would refuse an identified target: with
$Z = 0$ on every $A = 0$ row, `Static(1)` at $Z = 1$ gives 0.4409 (0.382, 0.502) at $n = 800$ and
0.4107 (0.399, 0.422) at $n = 20{,}000$, equal to the intact table's values to four places,
because it reads only the (1, 1) cell. Inside a stratum the check keeps every arm. The shipped
stratum targeting reads every arm's share and refuses an absent one (`absent_arm_error`,
`tmle.py:7099-7112`), so a stratum without one arm at $Z = z$ leaves that arm's stratum score
without rows. The check is a data condition on whole cells; it does not test positivity row by
row, which no data check can do.

**Missing outcomes (review r3 finding 3).** With `delta=` the level fit reads
$E(Y \mid A = a, Z = z, \Delta = 1, W)$, identified only where that cell holds observed
outcomes. The reviewer's probe sets $D = 0$ and $Y$ missing on all 254 rows with
$(A = 1, Z = 1)$; the arm CDE without cross-fitting then reports `ey[1]` 0.5752 (0.562, 0.589)
and `ate` 0.0376 at $Z = 1$, the same defect. So the cell mask adds $\Delta = 1$. Learned-rule
and cross-fitted level fits already refuse `delta=` (F27 and the cross-fit CDE refusal), so the
reachable case is the arm CDE without cross-fitting.

**Per level (review r3 finding 2).** The two levels are different parameters, and one can be
identified while the other is not. A request that reads only level $z'$ (a study estimand with
`intermediate=z'`, or `refit(..., intermediate_value=z')`) is answered at $z'$ and does not meet
the other level's cells. Probe 9 shows the shipped shared-nuisance fit of one level equals that
level of the two-level fit bit for bit, on the intact table and on probe 8's, for the learned rule
and a known regime with strata, and under both reports without strata, so fitting the requested
level only changes no number. `TMLE.fit(..., intermediate=)` reports both levels by its contract
(`_fit_prepared`, `tmle.py:2109-2133`), so it reads both and refuses when either fails.

## 3. Code

### 3.1 `src/cleverly/sensitivity/_simulated_confounding_request.py`

- Remove `_refuse_learned_rule_level` (`:329-353`) and `_refuse_optimal_rule` (`:356-385`), and
  under (f4c) `_refuse_learned_rule_comparators` (`:388-418`), with their rows in
  `_FIT_WIDE_RULES` (`:559-561`) and the imports at `:26-31`. `learned_rule_splits` stays.
- `_eligible_binary_parameter_names` (`:677-708`): a learned-rule-axis alias is eligible when its
  stem is in the fit's replay family (below) and is not `ey_natural_course`.
- Dispatch (`:1817-1823`): route by the fit, not the alias. On `key.axis == "learned_rule"`:
  `reports_optimal_rule(result)` goes to `validate_optimal_rule_replay`, any other learned-rule
  fit to `validate_learned_rule_replay`. Before either, `key.estimand == "ey_natural_course"`
  raises R2.
- `_ValidatedRequest` (`:74-114`) gains `rule_replay: Literal["frozen", "relearned"] | None`,
  set by the two validators.

### 3.2 `src/cleverly/sensitivity/_simulated_confounding_learned.py`

One shared check replaces the duplicated blocks of the two validators (`:44-103`, `:106-167`):

- `_LEARNED_FAMILY = {"ey_learned_rule", "ey_known_regime", "ate_learned_rule", "ey_natural_course"}`
  and `_OPTIMAL_FAMILY = {"ey_optimal_rule", "ey_known_regime", "ate_optimal_rule",
  "ey_natural_course"}` (the stems of `targets/builtin.py:1215-1290`, all `parameter_axis
  ="learned_rule"`).
- `check_registered_target` (`_simulated_confounding_common.py:116-137`) compares
  `identified.functional.target` with `key.estimand`. Probe 6: on
  `OptimalRuleContrast(against=(Static(1), Static(0)))` the functional's target is
  `ate_optimal_rule` and `ey_optimal_rule[learned rule]` fails it. The learned-rule validators call
  a family form instead: `key.estimand` in the fit's family and in `result.config.estimands`, the
  functional's target in the same family, and `_matches_registered_point_identification`
  (`study.py:5123-5150`) read with the functional's own target.
- `check_only_declared_axis` (`_simulated_confounding_common.py:192-215`): admit
  `functional.intermediate` on the `learned_rule` axis (`:208` today admits it on `arm` only;
  probe 6 shows this is the only shared check a level fit fails), and admit the estimator slot
  `interventions` on the `learned_rule` axis when the functional declares comparators after the
  rule (`:209` and `_AXIS_SLOTS` at `:85-94`).
- Structure checks: `tuple(functional.interventions)` equals `(rule, *comparators)` with
  `comparators` the estimator's `interventions` plus its `natural_course`; `regimes.names` equals
  `(rule.name, *known names)` with the learned column first; `regimes.values` has shape
  `(n, n_arms, 1 + K)`; the record's `intermediate_level` equals `result.intermediate_value` and
  `functional.intermediate` (a mismatch is `invalid_declaration`); fold sizes match the record per
  stored split, as today.
- `_freeze_comparators(result, estimator)`: evaluate the known comparators with
  `RegimeSet.evaluate` on the stored data, require every stored draw's columns `1..K` to equal
  them (R5), and return a copy of the estimator whose `interventions` are `_FrozenRegime` columns
  on `_BaselineRows` (reuse `_checked_regimes`, `_FrozenRegime` and `_BaselineRows` from
  `_simulated_confounding_fixed.py:109-289`; move them to `_simulated_confounding_common.py` if
  the import would be circular). The natural course carries no array and is left as declared.
- `validate_learned_rule_replay` returns `frozen_rule_replay(_freeze_comparators(...),
  freeze_learned_rule(result))`, the fit's folds, and `rule_replay="frozen"`. The one-hot check of
  the realized rule (`:95-99`) reads column 0 only.
- `validate_optimal_rule_replay` returns `_freeze_comparators(result, estimator)` (the declared
  `LearnedRule` kept), the folds of every stored split, and `rule_replay="relearned"`.
- The module docstring (`:1-11`) names the level and the comparators.

### 3.3 `src/cleverly/sensitivity/simulated_confounding.py`

- `:2000-2008`: `frozen_seeds = _fit_repeat_seeds(result, root_seed) if request.frozen_folds is not
  None else None`.
- `SimulatedConfoundingResult` gains `rule_replay` (`"frozen"`, `"relearned"` or `None`), set from
  the request at `:2223-2265`. The reading lines at `:523-540` and the summary notes
  `learned_rule_reading` and `optimal_rule_reading` key on it, not on the alias prefix, so a
  comparator or contrast alias of either fit gets its reading. At a level, the reading adds
  "every rule holds the intermediate at {name} = {z:g}"; the existing intermediate line (`:600-607`)
  stays. The field gets its own `Parameters` entry in the class docstring
  (`simulated_confounding.py:259-290`), because numpydoc reads the generated signature (review
  finding 6).
- Docstring `:1855-1860`: replace the refusal sentence with the admitted compositions. The
  sentence "A learned-rule fit keeps the fit's folds and each row's realized rule" (`:1855-1857`)
  becomes "keeps the fit's folds, its repeat seeds and each row's realized rule".
- The comment at `:2002-2005` describes the seeds of every learned-rule replay, frozen or
  relearning, not only the relearning one.

### 3.4 `src/cleverly/interventions/learned.py`

Remove `OPTIMAL_RULE_REPLAY_REGIMES_REFUSAL` and `OPTIMAL_RULE_REPLAY_STRATA_REFUSAL`
(`:337-363`), and their `__all__` entries if present.

### 3.5 The placebo: `src/cleverly/validation/refute.py` and a new module

- New module `src/cleverly/validation/_level_placebo.py` (joins the validation area of
  `tests/docs_map.py`):
  - `level_reference_estimator(result) -> TMLE`: a copy of `result.estimator` with
    `learned_rule=None`, `interventions=()`, `natural_course=None`, `estimands=("ey",)`,
    `treatment_learner=result.estimator.intermediate_learner`, `intermediate_learner=None`; every
    other setting kept.
  - `level_reference_data(result) -> CausalData`: built from scratch with
    `CausalData.from_arrays` (`causal_data.py:713-803`), not with `with_treatment`.
    `with_treatment` (`causal_data.py:1908-1965`) is the placebo's replacement: it requires A's
    arm codes and keeps A's name, levels and any `with_treatment_covariates` restriction
    (`:1867`), so it would raise on a three-arm A and mislabel a non-0/1 A. With `d =
    result.data`, the build passes the covariates $W$ with `covariate_names`; `d.intermediate`
    as the treatment with `treatment_name=d.intermediate_name`, so $Z$ keeps its name and its 0/1
    codes (the build keeps no labels of $Z$, `causal_data.py:919`); `d.outcome` with
    `family=d.family`; `weights=d.weights` with `weights_type=d.weight_spec.kind` and
    `weights_estimated=d.weight_spec.estimated` (`data/weighting.py:380-383`); `id=d.cluster`; and the strata as the fit's level rows,
    `np.array([d.strata_levels[c] for c in d.strata], dtype=object)` with
    `strata_names=d.strata_names`. Passing the codes instead would turn the labels into codes
    (`from_arrays` passes `strata_levels=()`, `:792`, and re-encodes in first-appearance order,
    `_codes_for_rows`, `:2598-2615`). The same rows in the same order give the same
    first-appearance codes, and the module asserts that the derived codes equal `d.strata`
    (a mismatch is an internal error). Bounds are estimator settings, kept by
    `level_reference_estimator`. It declares no known mechanism, no treatment-covariate
    restriction and no intermediate.
  - `level_reference_refusal(result, estimand) -> Refusal | None`, three sources in order, each
    wrapped as R3 and none fitting a model. (1) The data check (reachable): on a stratified fit,
    for each stratum code $s$ and each level $c \in \{0, 1\}$,
    `arm_share(d.intermediate, d.weights, c, mask=d.strata == s) > 0`, the computation of the
    targeting step (`tmle.py:7099-7112`); a failure is the `absent_arm_error` of the derived data
    (`_strata.py:113-153`, built after the build succeeds, so its label is the stratum's own).
    (2) A `DataError` or `CapabilityError` from the build (defensive: `from_arrays` checks only
    what the fit's own data already passed, `causal_data.py:843-960`). (3) The derived
    estimator's `_refit_configuration_refusal(derived data)` (defensive unless the
    implementation probe of W-p6 finds a case). Sources (2) and (3) say so in the docstring.
  - `level_reference(result, estimand) -> float`: refit the derived estimator with
    `frozen_folds` and `frozen_seeds` of every stored split and the fit's seed. Every read is by
    code. It reads the derived `ey` alias of the derived arm whose code is the fit's
    `intermediate_value` (the derived `arm_label` of that code), or, for a stratum alias of the
    fit, the stratum alias of the fit's stratum code (from `_learned_rule_stratum`,
    `refute.py:1523-1538`) through the derived `stratum_label(code)`. With several splits it
    takes the mean of the split estimates, as the learned-rule fit combines them.
- `refute.py`:
  - Remove `_refuse_learned_rule_intermediate_placebo` (`:1696-1726`) and its row
    `("learned_rule_placebo", ...)` in `_REQUEST_RULES` (`:1943`). Add a row
    `("level_reference", ...)` in the same position that returns `level_reference_refusal` for a
    placebo request on a learned-rule level at an intermediate.
  - `_placebo_null` (`:1668-1683`) returns a marker `_ESTIMATED_LEVEL_REFERENCE` (a float NaN is
    not usable: `_refuse_no_effect_null` treats `None` as refused, `:1728-1752`) on a level at an
    intermediate, so the request rules admit it without fitting.
  - In the run (`:6123-6126`) resolve the marker once with `level_reference(result, estimand)`
    before any permutation.
  - Detail. At a level the plain part does not come from `_placebo_detail` (`:4608-4623`, called
    at `:6309`), whose sentence calls the reference "the exact null" and names the `t`'s degrees
    of freedom (review r2 finding 1). A separate branch builds it, placed beside the
    computed-projection branch (`:6295-6306`): "{mean_kind} mean placebo estimate {mean:+.5g}
    beside the estimated reference {ref:.5g}; the t statistic of the {R} draws is {t:+.4g}".
    It names no null and no degrees of freedom. The learned-rule suffix (`:6311-6315`) then
    reads, at a level, "The reference is the TMLE of E_W E(Y | Z = z, W) with the intermediate
    as the treatment, the value of every rule at Z = {z:g} under the placebo law, estimated on
    these rows. The reading is descriptive." The condition line takes the same sentences.
  - `_placebo_record` (`:4653`): it gains a keyword `level_reference: float | None = None`. When
    it is set, `expectation` reads `~ {ref:g} (estimated)` and `statistic_pvalue` is `None`
    (`:4665`, review r2 finding 4). The field is documented at `:526-528` as the probability of
    the statistic "under its stated reference law"; a level states none, so it prints none.
    The `statistic` itself, the `t`, stays as a descriptive number. The fit-without-intermediate
    path passes nothing and is unchanged.
  - Docstrings of `_learned_rule_reference` (`:1499-1520`) and `_placebo_null` updated.

### 3.6 Signatures that do not change

`simulated_confounding(...)`, `refute(...)`, `ConfounderStrengthGrid`, every estimand class and
every result class's public methods. The one public addition is the field
`SimulatedConfoundingResult.rule_replay` (`"frozen"`, `"relearned"` or `None`), documented under
`Parameters`. No new public function, class or estimand. R6 (section 3.7) adds a refusal to the
shipped level fit and changes no public signature. The private
`_fit_prepared`, `_plan_prepared` and `_intermediate_preflight` take `levels`.

### 3.7 The shipped level fit: `src/cleverly/estimators/_strata.py`, `tmle.py` and `study.py` (R6)

- `_strata.py`: `refuse_absent_intermediate_cells(data: CausalData, intermediate_value: float,
  arms: Sequence[float]) -> None`, exported in `__all__` beside `refuse_absent_tilt_arms`
  (`:157-192`), whose shape it follows. `arms` are the arms the targets read in the sample
  (section 2.4). The cell mask is `(data.intermediate == z)`, and with `data.delta` set also
  `data.delta == 1`. For the sample it requires positive weight on the mask and `A = a` for
  each arm in `arms`; for each stratum code it requires it for every arm in `data.arm_codes`. It
  raises the R6 `DataError` at the first empty cell, naming the stratum by
  `data.stratum_label(code)`, the arm by `data.arm_label(arm)` and the intermediate by
  `data.intermediate_name`. The docstring gives section 2.4's reason. A continuous or vector
  treatment returns at once: no shipped level fit admits one (the implementation probe
  confirms; if one does, the check covers it by the same rule or the gap is recorded).
- `tmle.py`, the arms read: a method `_intermediate_arms_read(data, estimands) -> tuple[float,
  ...]` gives every arm by default. Only when every resolved target's stem is `ey_regime` or
  `ate_regime` does it give the union, over the known regimes with a density (not
  `self.interventions` raw; a `NaturalCourse` has none and is admitted only beside a learned rule,
  which takes the default), of the arms whose `RegimeSet.evaluate` density is positive on some
  row of `data`. When every resolved stem is `ey1` it gives `(1.0,)`, when every stem is `ey0`
  `(0.0,)`, and when the stems are only `ey1` and `ey0` both, the codes their `reads=` declare
  (`targets/builtin.py:633-641`). Every other mix, including a learned rule beside a regime,
  takes the default. `RegimeSet.evaluate` (`interventions/base.py:1052-1097`) reads data only and
  is the call the shipped `_regimes` makes on the same data (`tmle.py:6035`, `:6048`), so it adds
  no refusal. It fits nothing.
- `tmle.py`, placement (review r3 finding 1). Every path runs the configuration refusals first
  and R6 second, before any learner:
  - `_intermediate_preflight(data, levels)` (`:2808-2830`) calls
    `_preflight_fit_configuration`, then the check at each level in `levels`. `_fit_prepared`
    (`:2109-2133`) and `_plan_prepared` (`:2241-2272`) call it before `_prepare_shared`, so
    `TMLE.fit`, the study fit and `planned_fits` meet R6 before the shared learners.
  - `_single_preflight` (`:3957-3965`) calls `frozen_level_refusal`, then
    `_preflight_fit_configuration`, then the check at `intermediate_value`. That covers
    `refit` (`:2867`), `_planned_refit` and the engine path (`:2980`). On the `fit` path
    `_fit_single` meets it again after `_intermediate_preflight` passed, where it is a no-op.
  - The bootstrap (review r3 finding 5): `_bootstrap_point_estimates` (`:8208-8245`) calls the
    check at its level before `_nuisances`. Its `DataError` drops the replicate, as
    `_run_draws` drops every replicate that raises (`bootstrap.py:860-890`), and `n_failed`
    counts it. That is the module's stated contract for a resample that leaves an arm out
    (`bootstrap.py:20-27`).
  - The cluster jackknife: `_jackknife_configuration_refusal` (`:1638-1684`) refuses
    `cluster_variance="jackknife"` on every point `TMLE` at 415fca9, so no level fit reaches a
    jackknife refit today (review r4 finding 2). A later jackknife refit would meet R6 through
    `refit`. If the X54 work admits the stacked jackknife before this PR merges, whichever PR
    lands second adds a witness for it.
- `tmle.py`, levels (review r3 finding 2). `_fit_prepared(prepared, levels=(0.0, 1.0))` replaces
  the fixed `levels = (0.0, 1.0)` (`:2122`) and passes `levels` to `_prepare_shared` (which
  already takes it, `:2843`) and to the per-level loop; the non-sharing branch loops over the
  same `levels`. `_plan_prepared(data, levels=(0.0, 1.0))` loops over them at `:2255` and
  `:2266` and multiplies by `len(levels)`. A private `TMLE._fit_levels(data, levels)` runs
  `fit`'s preparation on a `CausalData` and then `_fit_prepared(prepared, levels)`, and
  `_planned_fits` gains the same private `levels`. Public `TMLE.fit` is unchanged and passes
  both levels.
- `study.py`: `_estimate_point` (`:7876-7885`) calls `estimator._fit_levels(self._study.data,
  (functional.intermediate,))` when `functional.intermediate` is set, in place of
  `estimator.fit(...)`, and `planned_fits` (`:7637`) passes the same level. The implementer greps
  `study.py` for every other `.fit(self._study.data)` or `_planned_fits(self._study.data)` on a
  functional with an intermediate and routes it the same way.
- The other estimators that fit a level inherit both preflights. The implementer lists, from
  `grep -n "intermediate_value" src/cleverly/estimators`, any estimator that fits a level
  without them, and gives it the same calls.
- Order with the X28 refusal: it is a configuration refusal, so it comes first on every path by
  construction (W-r6-4).
- A replay cell that flips $Z$ (j4a, j4b) can empty a cell on a small table, and its refit then
  meets R6 through `refit`. That is the shipped situation of a flipped treatment emptying a
  stratum's arm (`absent_arm_error` at targeting). The implementer reads how a replay surface
  treats a refit `DataError` today and makes R6 follow it, so the cell is reported the same way,
  only earlier.

## 4. Tests

Margins follow the repository practice: each declared margin is about half the value observed at
implementation, recorded beside it in a comment (as `W_J2_SHARE` at
`test_learned_rule_intermediate.py:74-75`). Near-zero comparisons use a named floor, never
`atol=0`. Fixtures are the shipped ones: `test_optimal_rule_sensitivity.py:703-751` (`_study`,
`_replay_fit`, `_perturbed`, `_relearned`), `test_learned_rule_intermediate.py:145-167` and
`:875-913` (`cde_tmle`, `fit_cde`, `strong_z_frame`, `_strong_z_placebo_values`), and
`test_learned_rule_optimal_compositions.py:268-318` (`_method_level_pair`, `PAIRS`).

### 4.1 (f4a) strata, in `tests/unit/test_optimal_rule_sensitivity.py`

- W-f4s1. Anchor: the zero cell of the marginal and of each stratum alias equals the stored
  estimate, and a manual relearning refit on the fit's folds and seeds reproduces each exactly.
- W-f4s2. Every nonzero cell of each alias equals the same alias of the manual relearning refit
  of its perturbed table with the rebuilt known mechanism (`abs=1e-12`), at `repeats=1` and
  `repeats=2`.
- W-f4s3 (the stratum mask, nonzero). In one refit the marginal cell equals the share mixture of
  the stratum cells (`1e-12`), and the two stratum cells differ by more than a declared margin
  of 0.01, so a replay that read the marginal for a stratum alias fails. The margin is half the
  smallest gap observed in probe 3, where the two stratum cells of the four cells differ by
  0.032, 0.064, 0.055 and 0.023. Those values are recorded beside the constant, and the margin is
  re-derived from the witness fixture's own observed gaps if the fixture differs from probe 3's.
- W-f4s4 (one rule per fold). The refit's fold rules are one set shared by the strata, equal to
  the manual refit's, and differ from the fit's on more than 2% of entries (the relearning
  witness of `:767-777`).
- W-f4s5 (the population). A stratum cell's `target_population_fraction` and induced association
  are computed on the stratum's rows (`_baseline_population`, `_simulated_confounding_request.py:711-741`)
  and differ from the marginal cell's.
- Mutation controls: a replay that froze the rules (the frozen validator) fails W-f4s2 by more
  than a declared margin on a flipped cell; a replay that redrew the folds fails it too.

### 4.2 (f4b) comparators, in `tests/unit/test_optimal_rule_sensitivity.py`

Fits: `OptimalRuleContrast(against=(Static(1), Static(0)))`, one with a known `Stochastic` plan
and `NaturalCourse()`, and `known_regimes_strata`, all study-identified, known $g$ supplied.

- W-f4r1. Anchor and manual refit for every alias, as W-f4s1.
- W-f4r2. Each nonzero cell of each alias equals the manual relearning refit with frozen
  comparators (`1e-12`), at `repeats=1` and `repeats=2`.
- W-f4r3 (the contrast's sign and columns). In each cell the contrast equals the rule cell minus
  the comparator cell of the same refit (`1e-12`); the rule cell and each comparator cell differ
  by more than a declared margin, so a column swap fails; a fit with `reference=` naming the rule
  reverses the sign of every contrast cell.
- W-f4r4 (the comparators are frozen). The replay estimator's comparator columns equal the
  stored ones bit for bit; a `Stochastic` comparator whose callback returns a different array on
  its second call is refused with R5 before any draw (mutation control of the freeze).
- W-f4r5 (the rule is relearned). The refit's learned column differs from the fit's on more than
  2% of entries; the frozen-rule replay of the same cell moves the rule and contrast cells by more
  than a declared margin, while the comparator cell equals the manual refit's at `abs=1e-12`.
  Under `simultaneous=False` each column is targeted on its own, so the comparator cell does not
  read the rule. If the implementation probe shows a difference above `1e-12`, diagnose it as a
  defect; do not set a floor.
- W-f4r6 (the natural course). The contrast with the natural course equals the relearned value
  minus the weighted mean of the cell's perturbed outcome (`1e-12`), and moves at an outcome-only
  cell by more than a declared margin (nonzero). `ey_natural_course[...]` raises R2 before any
  draw (`forbid_draw_and_refit`), and its capability row reads the same text.
- W-f4r7 (seeds for every alias). On an unseeded fit with a random-forest outcome learner, the
  refit a cell runs for `ate_optimal_rule[...]` and for `ey_known_regime[...]` carries
  `frozen_seeds` equal to the repeat seeds, and rerun on the unperturbed table reproduces the
  stored estimate exactly (the spy pattern of `:794-842`). Mutation: the 415fca9 condition
  (`key.estimand == "ey_optimal_rule"`) fails the spy for the contrast alias.
- Defect witness: the `NaturalCourse()`-only fit of probe 2 replays its contrast instead of
  raising "inconsistent optimal-rule parameter metadata".
- W-f4r8 (the reading follows the fit, review finding 7). On the (f4b) fit the surfaces of
  `ey_known_regime[always 1]` and `ate_optimal_rule[learned rule vs always 1]` carry the
  `optimal_rule_reading` note and population line and not `learned_rule_reading`, and their
  `rule_replay` is `"relearned"`. The same holds for the strata and level aliases of 4.1 and 4.4.
  Mutation: routing a comparator alias of an optimal fit to the frozen validator gives
  `rule_replay == "frozen"` and the wrong note, and this test fails.

### 4.3 (j4a) frozen at a level, in `tests/unit/test_simulated_confounding_learned_rule.py`

Fit: `LearnedRuleValue(intermediate=z)` at both levels (the `_method_level_pair` setting), plus
one beside `Static(1)`.

- W-j4f1. Anchor equals the stored estimate; a manual frozen refit at level $z$ on the fit's folds
  and seeds reproduces it exactly.
- W-j4f2. Each nonzero cell of the intermediate and outcome axes equals the manual frozen refit at
  level $z$ of its perturbed table (Z flipped by the published flip, Y moved, A identical)
  (`1e-12`).
- W-j4f3 (moves with the latent, nonzero). An intermediate-only cell (intermediate 0.2, outcome 0)
  moves the estimate by more than a declared margin, and reports
  `induced_intermediate_association` above a declared floor.
- W-j4f4 (the rules are the level's). The refit keeps every row's level-$z$ rule and the folds. A
  relearning refit changes the level's rules on more than 2% of entries and the cell by more than a
  declared margin (mutation). Replaying with the other level's frozen rules, built by hand past the
  validator, misses the cell by more than a declared margin: the planted fixture's two levels'
  rules differ on a quarter of the rows (`test_learned_rule_intermediate.py:326-337`).
- W-j4f5 (the guard). A record whose `intermediate_level` disagrees with the fit's level is refused
  as `invalid_declaration` before any draw.
- W-j4f6. A nonzero treatment strength raises R1 before any draw.
- W-j4f7 (seeds, the frozen replay). The spy of W-f4r7 on an unseeded frozen level fit: the refit
  carries `frozen_seeds`; without them it does not reproduce the stored estimate (mutation).
- W-j4f8 (fold weights at a level, review finding 8). On folds of 81 and 80 rows (the shipped
  witness, `validation-methods.md:2042`) the level cell equals the mean of the fold values and
  not the row-weighted mean.

### 4.4 (j4b) relearned at a level, in `tests/unit/test_optimal_rule_sensitivity.py`

Fit: `OptimalRuleValue(intermediate=z)` at both levels, and `OptimalRuleContrast(against=(Static(1),),
intermediate=1.0)`.

- W-j4o1, W-j4o2 as W-j4f1, W-j4f2 with a manual relearning refit at the level.
- W-j4o3 (relearned, nonzero). At a flipped-$Z$ cell the refit's level-$z$ rules differ from the
  fit's on more than 2% of entries; the frozen-rule replay of that cell misses it by more than a
  declared margin.
- W-j4o4. R1 on a treatment strength.

### 4.5 (f4c) frozen beside comparators, in `tests/unit/test_simulated_confounding_learned_rule.py`

`LearnedRuleContrast(against=(Static(0), offer))` and `(NaturalCourse(),)` (the sweep fixtures at
`_capability_sweep_support.py:1293-1311`): anchor, manual frozen refit of every alias, the
contrast identity and column-swap margin of W-f4r3, the freeze of W-f4r4, R2, and R4 at
`repeats=2`. Also:

- W-f4c-fold (review finding 8). On folds of 81 and 80 rows, the frozen rule's cell and the
  contrast cell beside `Static(0)` equal the mean of the fold values, not the row-weighted mean.
- W-f4c-read (review finding 7). Every alias of these fits, `ey_known_regime[...]` and
  `ate_learned_rule[...]` included, carries `learned_rule_reading` and not
  `optimal_rule_reading`, with `rule_replay == "frozen"`.

### 4.6 (j4c) the placebo, in `tests/unit/test_learned_rule_intermediate.py`

Replace `TestThePlaceboWithAnIntermediate` (`:916-951`). Add a second law,
`strong_z_confounded_frame`, with $W_1$ moving $Z$ strongly (for example
$\mathrm{logit}\,P(Z = 1) = 0.2 + 0.6A - 1.5W_1$) so that $\theta_z$ differs from the unadjusted
$E(Y \mid Z = z)$; on the shipped strong-$Z$ law they are only 0.016 and 0.008 apart (probe 7).

- W-p1 (the exact law, nonzero). On each law, by the quadrature helper, $|\theta_z - E[Y]| > 0.1$
  at both levels (kept from `:919-922`), $|\theta_0 - \theta_1|$ above a declared margin, and on the
  confounded law $|\theta_z - E(Y \mid Z = z)|$ above a declared margin (target 0.05).
- W-p2 (the reference is the derived TMLE). `level_reference` equals the estimate for level $z$
  of a manual `TMLE` fit on $(W, Z, Y)$ with the fit's learners, folds and seed, bit for bit. It
  is checked at both levels, under the fold-evaluated and the stacked report, with weights, and
  for each stratum alias of a stacked stratified fit. That stratified fixture has its first row
  in the fit's second stratum (`W2 = 1`, so the fit's code 0 is `W2=1.0`), so a read by label, or
  a build from the codes, fails. The test asserts that the derived codes equal `d.strata`, that
  the derived `stratum_label(c)` equals the fit's for every code, and that each stratum alias of
  the fit gets the reference of its own stratum (review r2 finding 3). A further case codes $Z$
  as `("no", "yes")`: the reference still reads the level by code. Two more cases come from
  review finding 1.
  One is a fit whose A is coded `("control", "treated")`: the reference reads Z's label, not A's.
  The other is a three-arm A at a level: the derived build does not raise. In both the derived
  design carries Z's name and its 0/1 codes and no restriction from A.
- W-p3 (the reference is consistent). At $n = 20{,}000$ with correct parametric learners the
  reference is within 3 of its own SEs of $\theta_z$ at both levels (probe 7 has 0.290 against
  0.295 at $n = 2{,}000$). Mutations, each failing by more than a declared margin: $E_n[Y]$;
  the unadjusted mean of $Y$ on $Z = z$ (confounded law); the other level's reference; the
  unweighted reference on the weighted fit; the marginal reference for a stratum alias.
- W-p4 (the reference's direction, a single-seed witness; not calibration). On the strong-$Z$
  law at $n = 2{,}000$ with 20 draws and a fixed seed, the reading's `t` lies in $[-3, 3]$ at both
  levels, and the same draws read against $E_n[Y]$ give $|t| > 10$ (probe 7: $|t| \approx 50$).
  `passed is None`, the `expectation` is `~ {ref:g} (estimated)`, `statistic_pvalue is None`, and
  the detail and condition line carry the sentences of section 3.5. A negative check, with no
  exemption, asserts that neither the detail nor the condition contains "exact null", "degrees
  of freedom" or "p-value" (review r2 findings 1 and 4). Mutation: routing a level record
  through `_placebo_detail` fails it. A fit without an intermediate keeps its shipped detail and
  a numeric `statistic_pvalue` (control).
- W-p5 (aliases). The placebo runs on `ey_learned_rule[...]`, `ey_known_regime[always 1]` beside
  it, `ey_optimal_rule[...]` and each stratum alias, each against its own reference; the contrast
  still reads 0 (`:940-945`), and a fit without an intermediate still reads $E_n[Y]$
  (`:947-951`).
- W-p6 (R3, review findings 5 and r2-2). Each case raises R3 before any permutation and before
  any learner of the reference (`forbid_draw_and_refit`):
  - The data source (reachable). The fixture is probe 8 part 1: `cde_frame(800, 0)` with
    $Z = 0$ on every $W_2 = 1$ row, identified through a study as `LearnedRuleValue(intermediate=0.0)`
    on `PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2"), intermediate="Z",
    strata=("W2",))`, estimated with `cv_evaluation=False`, `random_state=0`, `n_folds=5` and the
    fixture learners (review r4 probe 13 gives 0.5532 on the intact table). The study fits level 0 only (section 3.7),
    which R6 admits, and `TMLE.fit` on the same table refuses with R6 (W-r6-1). The level-0 fit
    runs; its placebo raises R3 whose inner condition
    names stratum `W2=1.0` (its own label, not a code) and level 1 of `Z`. The capability row
    for that fit admits the placebo, as it does for every data refusal (R3 text), and the test
    records that. Mutation: removing the data check lets the call reach the derived fit, which
    raises the raw `DataError` of `tmle.py:7112` after learners have run (the spy sees a
    learner call), and the test fails.
  - The build source (defensive). Patch `CausalData.from_arrays` in the module to raise a
    `DataError`; R3 carries its text. The capability row reads the same text when the patch
    is in place.
  - The preflight source. Before writing it, probe for a configuration that the level fit admits
    and that the derived estimator's `_refit_configuration_refusal` (`tmle.py:4234`) refuses, and
    record what was tried. If none exists, this source is defensive. Mark it so in the docstring
    and test it by patching the preflight to return a refusal; the capability row reads the same
    text.
- W-p7. The default `refute(result, estimand=...)` on a level now runs its three default tests
  (replaces `:933-935`).

### 4.9 R6, the shipped level fit, in `tests/unit/test_learned_rule_intermediate.py`

Fixtures are probe 8's two tables and the reviewer's tables of review r3 findings 3 and 4. Each
refusal is asserted before any learner by a learner spy with zero calls, through `TMLE.fit`,
through the study fit, and through `refit`; `planned_fits` and `_planned_refit` meet it too.

- W-r6-1 (the stratified case, per level). Probe 8 part 1, stacked report. `TMLE.fit` of the
  learned-rule fit, the learned-rule fit beside `Static(1)`, the known-regime fit
  (`interventions=[Static(1)]`) and the arm CDE (`estimands=("ey", "ate")`) each raise R6 naming
  `W2=1.0`, an arm and `Z = 1`, with the remedy naming intermediate=0. The study estimand at level
  1 raises R6 too. The study estimand at level 0 runs and equals, at `abs=1e-12`, level 0 of the
  shipped two-level fit at 415fca9 (`ey_learned_rule[learned rule]` 0.5532 at the probe's seed;
  probe 9 shows the equality holds bit for bit). `refit(intermediate_value=1.0)` raises R6 and
  `refit(intermediate_value=0.0)` runs.
- W-r6-2 (the whole sample). Probe 8 part 2 (no strata, no row at $(A = 1, Z = 1)$): the learned
  rule at level 1 raises R6 naming "the sample" and arm 1; level 0 runs unchanged (0.5451).
- W-r6-3 (the boundary, nonzero). The part 1 table with one $W_2 = 1$ row of each arm moved back
  to $Z = 1$ passes the check and reaches the learners. A stratum whose $Z = 1$ rows are all of
  arm 0 raises R6 naming arm 1, so a check that read $Z$ alone fails. A zero-weight row in an
  otherwise empty cell still raises R6 on a weighted fit.
- W-r6-4 (order). The part 1 table under `cv_evaluation=True` keeps the X28 refusal text on
  `fit`, on the study and on `refit` (`CapabilityError`, "cv_evaluation=True with baseline strata
  reports ..."). A configuration refusal and an empty cell together give the configuration
  refusal on every path.
- W-r6-5 (one level equals that level of two). On the intact `cde_frame(800, 0)` with
  `strata=["W2"]`, the study estimand at each level equals that level of `TMLE.fit` at
  `abs=1e-12` (point, variance, curve), also with `n_bootstrap` set, so the bootstrap draws of a
  level do not depend on which other level was fitted. Both levels draw from
  `SeedSequence(random_state).spawn(n)` (`inference/bootstrap.py:724`), so a failure here is a
  defect to report, not a reason to re-seed.
- W-r6-6 (missing outcomes, review r3 finding 3). `cde_frame(800, 0)` with `D = 0` and `Y` missing
  on all (A = 1, Z = 1) rows, `delta="D"`, `cross_fit=False`, `learned_rule=None`,
  `estimands=("ey", "ate")`, `missingness_learner=LogisticRegression()`: level 1 raises R6 with
  "with an observed outcome" in the condition, and level 0 runs. Control: one observed row in the
  cell passes the check.
- W-r6-7 (arms a known regime reads, review r3 finding 4). `cde_frame(800, 0)` with $Z = 0$ on
  every $A = 0$ row, `learned_rule=None`, `interventions=[Static(1)]`, no strata: level 1 runs and
  gives 0.4409 at the reviewer's seed, equal at `abs=1e-12` to the 415fca9 value. The learned rule
  and the arm CDE on the same table raise R6 naming arm 0. With `strata=["W2"]` the `Static(1)`
  fit raises R6, because a stratum keeps every arm. On the same table without strata (rev 6):
  `estimands=("ey1",)` at level 1 runs and equals 0.462274 at `abs=1e-12`; `estimands=("ey0",)`
  at level 1 raises R6 naming arm 0; and the learned rule beside `Static(1)` raises R6 at level
  1 naming arm 0, before any learner, because its resolved targets are not all regime stems.
- W-r6-8 (bootstrap, review r3 finding 5). A spy shows each bootstrap replicate calls the check
  before `_nuisances`, and a replicate whose resample empties a cell is dropped and counted in
  `n_failed` (a fixture with two rows in the (1, 1) cell and `n_bootstrap=50`; about $e^{-2}$, or
  14%, of resamples empty it).
- W-r6-9 (the projection, review r4 finding 1). Probe 12's table (`cde_frame(800, 0)` without
  its (A = 1, Z = 1) rows), `learned_rule=None`, `cv_evaluation=False`,
  `effect_modification=EffectModification(CDE_BASIS, CDE_MODIFIERS, "difference")`: level 1
  raises R6 naming arm 1, before any learner; level 0 runs and equals the 415fca9 value at
  `abs=1e-12`. Mutation: the rev 4 rule (every arm only for a named list, otherwise the regime
  union) reads no arm here and fails the test.
- Mutation controls: removing the call from `_intermediate_preflight` lets W-r6-1's `TMLE.fit`
  reach the learners (the spy fails) and report 0.5248 for the stratum; dropping the $\Delta$ mask
  fails W-r6-6; requiring every arm in the sample fails W-r6-7; the rev 4 "otherwise" rule fails
  W-r6-9; dropping the `ey1` case fails W-r6-7's `ey1` assertion; relaxing on declared
  regimes instead of on the resolved stems fails W-r6-7's learned-rule-beside-`Static(1)` case;
  fitting both levels in the study
  fails W-r6-1 at level 0.

### 4.7 Tests that change with the removed refusals

`test_optimal_rule_sensitivity.py:853-899`, `test_learned_rule_optimal_compositions.py:79-80`
and `:1057-1070`, `test_learned_rule_optimal.py:778`, `test_learned_rule_intermediate.py:700-709`,
`:808-817` and `:916-951`, the rule-name pins of `_FIT_WIDE_RULES` in
`test_simulated_confounding.py:2236-2238` and `:2281-2282`, and the `refute` request-rule order pin
that names `learned_rule_placebo` (`test_capability_row_predicates.py:612`).

### 4.8 Checks before handoff

`pytest -q -n auto --dist loadgroup` on the files above plus `tests/unit/test_capability_row_sweep.py`,
`tests/unit/test_capability_row_predicates.py`, `tests/unit/test_sweep_coverage.py`,
`tests/unit/test_plotting_result_matrix.py`, `tests/unit/test_documentation_api.py` and
`tests/unit/test_registry.py`; `nox -s docs`; `python -m tests.prose`; `python -m tests.docs_impact`.
No callback changes. The study routing of section 3.7 reaches `docs/examples/population-impact.ipynb`
(`ControlledDirectEffect(intermediate=1.0)` at `:776-787`, `intermediate=0.0` at `:1596`), so
commit 4 runs `pytest -q tests/unit/test_documentation_runtime.py -k population-impact -m slow`. The
fast documentation tests run the study-level examples of `docs/user-guide/conditional-effects.md:453-458`
and `estimands.md:254`. If R6 refuses a notebook's or an example's data, that is a finding to
report, not a reason to weaken R6 (review r4 finding 5).

## 5. Studies

No registered study. The rule: a registered study carries an interval or another repeated-sampling
claim (`roadmap.md` Eligibility, "its own evidence"; `method-benchmarking.md:436`). This plan adds
none:

- A replay cell is one estimate on one perturbed table and carries no interval. The shipped
  frozen replay (`validation-methods.md:2036-2042`, `test_simulated_confounding_learned_rule.py`)
  and the shipped relearning replay (`validation-methods.md:2056-2061`,
  `test_optimal_rule_sensitivity.py:758-899`) shipped on exact witnesses with no study, and the
  first X11 plan recorded that choice (`rows/X11/plan.md`, section 5). The new cells are those
  replays on more aliases, so exact witnesses (a cell equals a manual refit, with mutation
  controls) are the evidence the rule asks for.
- The placebo of a learned-rule fit prints no verdict: a verdict needs rung `L2`, which only a
  registered refuter-calibration row gives, and no row covers a learned-rule fit
  (`validation-methods.md:3884-3897`). The level placebo keeps that status. Its `t` is printed as
  a descriptive statistic, and nothing printed or documented states its null law (review finding
  2): the detail names no null and no degrees of freedom, and `statistic_pvalue` is `None` at a
  level (review r2 findings 1 and 4). A sentence that the `t` keeps its $t_{R-1}$ law would be a large-sample claim, and it waits
  for a registered refuter-calibration row (open question 4). The review's 40-dataset pilot
  (section 2.3) shows that one probe cannot carry such a claim. Section 2.3 is the design reason
  for an efficient reference, and W-p2 to W-p4 are exact or single-seed witnesses of the
  reference.
- R6 refuses data on which the shipped level fit returned a number for a non-identified target.
  It moves no number it admits (W-r6-1, W-r6-5, W-r6-7). The registered level studies
  (`canonical_cde_tmle`, `cde_tmle_properties` with smallest $n$ 500,
  `learned_rule_intermediate(_properties)`, the `intermediate` setting of
  `learned_rule_optimal_compositions`, `ovb_limit_coverage` O2 and `projection_evidence`, as the
  r3 review lists them) draw $Z$ and $A$ from expit laws with positivity, and none combines strata
  with an intermediate. A study moves only if one of its datasets, or a bootstrap resample of one,
  has an empty cell, now including a cell with no observed outcome. In commit 4 the implementer
  runs the check, with the $\Delta$ mask, on each study's generated data at its recorded seeds;
  any study that meets R6 is regenerated, and its change is reported in the PR body. The
  expectation is none.
- `canonical_cde_tmle.py:164` and `cde_tmle_properties.py:144` fit with `delta="Delta"` beside the
  intermediate, so the $\Delta$-masked check meets registered study data; the commit-4 check is
  load-bearing and is not skipped (review r4). It also covers `projection_evidence`'s data, which
  R6 now reads at every arm (rev 5).
- One shipped output changes on data R6 admits: a bootstrap replicate whose resample empties a
  cell the fit reads is now dropped and counted in `n_failed`, and the interval is from the
  replicates that ran (review r4 finding 3). A replicate whose resample keeps every cell is
  unchanged: the check draws nothing, and replicate seeds come from
  `SeedSequence(random_state).spawn(n)` (`inference/bootstrap.py:724`). The PR body names
  `test_bootstrap_resolved_estimands.py:46` and `test_planned_fits.py` (`n_bootstrap=2`) as run
  and unchanged. No level fit reaches a jackknife refit today (section 3.7).

Study CPU-hours: 0. Fast-tier cost: about 25 new fits of 400 to 2,000 rows (0.1 to 0.3 s each,
probe 7) plus one $n = 20{,}000$ reference fit and about 120 placebo refits; under two CPU-minutes
in total.

The X11 header (`roadmap.md:877-878`) says each part needs "its own contract, witnesses and
registered study". Open question 2 proposes the wording that matches the Eligibility rule.

## 6. Plots and assessment

### 6.1 Per operation

Fits affected: the learned-rule value and the value of the optimal rule at a level, beside
comparators, and with strata, each study-identified (engine fits differ only where noted).

| operation | after this plan |
| --- | --- |
| `simulated_confounding` | supported on the compositions of section 1.1 (tests 4.1 to 4.5). Refused: R1 (`implementation_gap`, F15), R2 (`invalid_declaration`), R4 (`different_estimand`), R5 (`invalid_declaration`); an engine fit keeps "needs identification metadata" (`invalid_declaration`) |
| the fit itself at a level | refuses with R6 (`DataError`, before any learner) when a cell the request reads is empty (4.9); a study request at an identified level runs at that level, unchanged. On admitted data, a bootstrap replicate whose resample empties a cell is dropped and counted in `n_failed` |
| `refute`: `placebo` | supported at a level, descriptive (4.6), with no printed p-value. R3 carries the derived fit's reason, including a stratum without one level of Z. Without an intermediate, unchanged |
| `refute`: `random_common_cause`, `subset`, `bootstrap_stability`, `bootstrap_measurement_error` | unchanged: they already run at a level with the frozen rules (`test_learned_rule_intermediate.py:867-872`) |
| `refute`: `negative_control_outcome` | unchanged: a level has no fixed null, `_refuse_no_effect_null`, `invalid_declaration`. A contrast runs |
| `refute`: `dummy_outcome`, `simulated_outcome`, `plasmode` | unchanged: refused, a learned rule has no generated truth (`validation-methods.md:3403`, `implementation_gap`, X82) |
| `refute`: `future_treatment` | unchanged: longitudinal only |
| `omitted_confounding`, `robustness_value`, `elements`, `contour`, `benchmark` | unchanged here. At a level, beside comparators (optimal) and with strata they refuse with `implementation_gap`, X11 (n2), the parallel plan's scope |
| `evalue` | unchanged: `implementation_gap`, F27 |
| `missingness`, `tipping_gamma` | unchanged: `implementation_gap`, F27 |
| `marginal_bounds` | unchanged: refused, not an arm mean |
| `support`, `nuisance_models`, `score_equations`, `truncation_curve`, `corrections` | unchanged: the fits do not change |
| `assess()` | runs the rows above; at a level its default `refute` now runs the placebo |
| `plotting.confounding` | draws each new surface, including the intermediate axis (`plotting/_confounding.py:790-801`, `:973-975`); one test per surface kind (`confounding(surface).axes`, as `test_optimal_rule_sensitivity.py:847-851`) |
| `plotting.sensitivity` | unchanged: `TypeError` on a surface, as on every surface (asserted beside the draw test) |
| `forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `calibration`, `repeats`, `bootstrap` | unchanged: they read the fitted results, which do not change. No plot reads a `RefutationResult` |
| `targeting`, `zipper`, `notes` | unchanged: other inputs |

### 6.2 Capability sweep (`tests/unit/_capability_sweep_support.py`)

- New kinds: `optimal_rule_strata_study` (`OptimalRuleValue()` on `PointTreatment(strata=("W2",))`),
  `optimal_rule_level_study` (`OptimalRuleValue(intermediate=0.0)` on the `fit_learned_rule_level`
  design, `:535-570`) and `optimal_rule_natural_course_study`
  (`OptimalRuleContrast(against=(NaturalCourse(),))` through `_learned_contrast_study`,
  `:1273-1290`). Each is `_kind(..., *_LIVE, "simulated_confounding")`, with the grid supplied the
  way the continuous-survival kinds supply theirs (`:3391-3401`); confirm with `sweep_arguments`
  (`:3612-3631`).
- Changed kinds: `learned_rule+level` (`:3171`) and `optimal_rule_contrast_study` (`:3353`) add
  `"simulated_confounding"` to their must-run rows; under (f4c) so do `learned_rule_contrast_study`
  and `learned_rule_natural_course` (`:3349-3350`). Update the comments at `:3170` and `:3351-3352`.
- Mutation M3 (`:3898-3972`): remove `learned_rule+level` and `optimal_rule+intermediate` from its
  `fails_on` set (`:3945-3950`), because their default `refute` now runs.
- `OPTIMAL_RULE_KINDS` (`:3848`) picks up the new `optimal_rule_*` kinds by prefix; M1 (`:3858-3879`)
  then expects them to fail as every optimal kind does. M8 (`:4001-4053`): the bound refuses on the
  three new kinds with (n2), so add them only if the sweep shows the benchmark row reads available
  under the identity gate. Record what the sweep shows in the implementation notes.

### 6.3 Plot result matrix

`tests/unit/test_plotting_result_matrix.py` pins plots per fitted-result family. No result class
or family is added and no fit changes, so it needs no entry; the surfaces are drawn in the tests of
section 4.

### 6.4 What is added

Result classes: none. New fields: `SimulatedConfoundingResult.rule_replay`, a public field
documented under the class's `Parameters` (section 3.6), and the private
`_ValidatedRequest.rule_replay`. Fitted methods, target families, estimands and support-key values:
none. The placebo reading's rung stays descriptive.

## 7. Docs

- `docs/technical-reference/validation-methods.md`: the "Learned rules" replay paragraph and table
  (`:2022-2042`, a level and comparators, seeds, (f4c)). Its witness table (`:2036-2042`) gains
  the seed witness (W-j4f7) and the (f4c) fold-weight witness; "The value of the optimal rule" paragraph
  and table (`:2044-2061`, strata, comparators, a level, the new witnesses); the stops sentence at
  `:2279-2281` (drop `optimal_rule` and `learned_rule_level`); the `learned_rule_comparators` row at
  `:2298` (removed under (f4c)); the refusal rows at `:2326-2327` (removed) and new rows for R2
  and R5; the learned-rule refute paragraph at `:3962-3968` (the level reference, its condition,
  the descriptive reading, no p-value at a level). The paragraph says what the reference is and that the reading is
  descriptive. It may give section 2.3's argument as the reason for choosing an efficient
  reference, labelled a design argument under the rate conditions. It states no law for the `t`
  (review finding 2).
- `docs/technical-reference/point-treatment-tmle.md`: the optimal-value `simulated_confounding` row
  at `:2436`; the intermediate table rows at `:2598-2599`; and in "An intermediate held at each
  level" (`:2553-2600`) a sentence on R6: the fit at level $z$ needs a positive-weight row, with an
  observed outcome under `delta=`, in every (arm, Z = z) cell it reads (every arm in each
  baseline stratum; in the sample, every arm, except that a fit of known-regime values and
  contrasts only reads the arms its regimes assign, and a fit of `ey1` or `ey0` only its arm), and refuses before any learner otherwise, because the level's value is
  not identified there (section 2.4). It also says that a study estimand at one level fits that
  level only, and that `TMLE.fit` reports both levels and refuses when either is not identified.
- `docs/technical-reference/scope-and-refusals.md`: the R6 refusal beside the stratum's
  absent-arm refusal wherever that page lists data refusals of a stratified fit (the
  implementer locates it with `grep -n "absent\|no positive-weight" `); and the placebo's R3
  data source in the learned-rule row.
- `docs/technical-reference/scope-and-refusals.md`. In row `:113`, drop "the placebo and
  `simulated_confounding` of a level with `intermediate=`" and the matching sentence. In row `:116`
  (the value of the optimal rule), drop "`simulated_confounding` beside known regimes, with strata
  or with an intermediate" and "The replay ... does not rebuild known regimes, strata or a level of
  an intermediate". In `:1054-1063`, drop the learned-rule and optimal-rule compositions from the
  fit-wide stops. Edit rows 113 and 116 together with the (n2) plan, which edits the same rows.
- `tests/unit/_capability_sweep_support.py:540`: the `fit_learned_rule_level` docstring no longer
  says `simulated_confounding` "refuses the level by name (X11 (j4))".
- `docs/technical-reference/evidence.md`: the rows for `test_learned_rule_intermediate.py`
  (`:206`), and rows naming the replay witnesses in `test_optimal_rule_sensitivity.py` and
  `test_simulated_confounding_learned_rule.py`.
- `docs/user-guide/learned-rules.md`: `:200-207` (where the replay of the optimal value runs) and
  `:271-285` (the placebo and `simulated_confounding` at a value of the intermediate now run; say
  in plain words what the placebo compares against at a held value). Data-scientist page: plain
  words, a link to the owning technical page instead of a list of cases.
- Docstrings: `simulated_confounding` (`simulated_confounding.py:1855-1860`), the two validators,
  `_placebo_null`, `_learned_rule_reference`, the new module.
- `docs/roadmap.md`: remove rows (f4) (`:888`) and (j4) (`:890`); drop (f4) and (j4) from the
  header list (`:877`) and from the readiness cell of the main grid (`:114`); rewrite the sentences
  at `:1012-1013` ("The placebo and the simulated confounding of a level are part (j4)") and the
  optimal-value paragraph's replay sentence (`:1045-1046`) as shipped prose; `:2540` keeps "(i2)
  to (n2)" only if still accurate, else list the parts. X11 stays: parts (b2), (c2), (c3), (c4),
  (d2), (f2b), (i2), (j2) and (n2) remain.
- `docs/roadmap-delivered.md`: a row "X11 parts (f4) and (j4)" linking the roadmap at the last
  commit that holds them.
- `tests/docs_map.py`: the new module joins the validation area.
- Run `python -m tests.docs_impact --worktree --body-file <draft>`, `python -m tests.prose`, judge
  each finding, `--update` the ledger.

## 8. Order of work, PR split, dependencies

One cleverly-tmle PR for (f4), (j4) and (f4c). They share `_simulated_confounding_request.py`,
`_simulated_confounding_learned.py`, one dispatch, one fit-wide rule table and the same docs
tables, there is no study to wait for, and splitting would make the second PR re-edit every
first-PR line. Commits, in order:

1. The shared learned-rule validator, the comparator freeze, the seed condition and
   `rule_replay`; remove the (f4) refusals; tests 4.1, 4.2 and the R2 path.
2. The level: `check_only_declared_axis`, the level guard; remove `_refuse_learned_rule_level`
   and the intermediate branch; tests 4.3, 4.4.
3. (f4c), if open question 1 lands here; tests 4.5.
4. R6 in the shipped level fit (section 3.7); tests 4.9, and the study check of section 5. It
   goes before the placebo, because W-p6's reachable fixture is the study fit at the level R6
   admits. It includes the `levels` change of `_fit_prepared` and the study routing.
5. The placebo reference module and `refute.py`; tests 4.6.
6. Sweep kinds and mutations (6.2), pins (4.7), docs (section 7), roadmap.

R6 is a fix to shipped behaviour, so the PR body and the next release's notes say that a level
fit that reads an empty (arm, Z = z) cell, or one without an observed outcome, now refuses
instead of returning a number; that a study request fits only its own level; and that on data
R6 admits, a bootstrap replicate whose resample empties a cell the fit reads is dropped and
counted in `n_failed`, so the interval is from the replicates that ran.

Dependencies. The (n2) plan edits the same docs rows (`scope-and-refusals.md:113`,
`point-treatment-tmle.md:2435-2436` and `:2597`, the X11 paragraphs of the roadmap) and the M8 set
of the sweep; whichever PR lands second rebases those lines. Neither PR's code depends on the
other's. No other row is a dependency.

The 0.2.9 release thread: this work touches no notebook source and no callback, but the study
routing of commit 4 reaches `population-impact.ipynb`, so commit 4 runs its `slow` refit cells
(section 4.8) and the release thread is told the result. `treatment-rules.ipynb` calls
`simulated_confounding` on a fixed-regime contrast and `assess()` on a learned-rule value with no
comparator and no intermediate, whose rows do not change. It can merge before or after the
release.

## 9. Open questions

1. **Who owns `_refuse_learned_rule_comparators`** (`_simulated_confounding_request.py:388-418`)?
   It refuses the frozen replay of a learned-rule value beside comparators and cites X11 (n2), but
   (n2)'s row holds only bound work. Recommendation: this plan owns it as (f4c), because it is a
   replay built from the same freeze as (f4b); the (n2) plan should leave it alone, and its text's
   citation goes away with it. The review agrees. The coordinator tells the (n2) plan's author,
   so that neither plan edits the refusal.
2. **The X11 header** (`roadmap.md:877-878`) asks every part for a registered study. Recommendation:
   reword to "its own contract and witnesses, and a registered study for each interval or other
   repeated-sampling claim", matching Eligibility, since (f3)'s replay already shipped without
   one and this plan's parts carry no such claim. The PR body says that a roadmap rule is
   reworded.
3. **The frozen replay's seeds.** The plan makes every learned-rule replay pass the fit's repeat
   seeds (section 1.1), which changes the shipped frozen replay on an unseeded fit with a
   stochastic learner: its cells stop carrying learner-seed noise. Recommendation: adopt it; the
   frozen replay already freezes the folds for the same reason, and the docs' "keeps the fit's
   folds" becomes "folds and repeat seeds". The review verified it: with the seeds, an unseeded
   random forest reproduces the stored estimate exactly, and without them it moves by 6.4e-4.
   Record it as a behaviour change in the next release's notes.
4. **A verdict for the learned-rule placebo.** No refuter-calibration row covers any learned-rule
   placebo, with or without an intermediate. Recommendation: no verdict in this row. A verdict is
   a new repeated-sampling claim for every learned-rule placebo, a refuter-calibration study's
   subject, and the level placebo should not be the only learned-rule placebo with one. By the
   same rule, the level placebo prints no law for its `t` (review finding 2).
5. **Readings for the local research thread.** Closed in rev 2: the review found none needed,
   because the arm-mean influence function and its product remainder are the shipped `ey`
   contract. The rev 1 text follows for the record. (Not blocking:) (a) van der Laan and Rubin (2006),
   DOI 10.2202/1557-4679.1043, Section 4.2, to confirm that the remainder of the reference TMLE is
   the product form section 2.3 states; (b) a published statement of the efficient influence
   function of $E_W E(Y \mid Z = z, W)$, for example van der Laan and Rose (2011), *Targeted
   Learning*, DOI 10.1007/978-1-4419-9782-1, the chapter on the treatment-specific mean.
   Recommendation: proceed without waiting; the reference is the shipped `ey` arm mean applied
   with $Z$ as the treatment, so its curve is the one the shipped fit already uses.
6. **The reference's report.** The plan fits the reference under the fit's own report
   (`cv_evaluation`) and targeting scheme. The pooled cross-fitted TMLE is equally efficient.
   Recommendation: mirror the fit, so the reference and the draws share folds and construction and
   differ only in the treatment part.
7. **The treatment axis at a level.** The roadmap's (j4) text says the replay "would ... flip the
   treatment or the intermediate". The shipped controlled-direct-effect surface refuses a treatment
   flip (F15) because the latent would then confound the intermediate by an unnamed path.
   Recommendation: keep F15 at a level; (j4) ships the intermediate and outcome axes.
8. **The reference with a stratum that lacks the other level of Z** (rev 3). At level $z$ the
   reference $\theta_{z,s}$ needs only rows with $Z = z$ in each stratum, but the shipped
   stratified `ey` fit targets every arm, so the plan refuses with R3 when a stratum lacks the
   other level (section 2.3). Recommendation: keep the refusal in this row. Relaxing the shipped
   stratum targeting to the arms a fit reports is a change to the stratified arm-mean fit, with
   its own witnesses, and it would also relax `absent_arm_error` for every stratified arm fit.
   Not blocking.

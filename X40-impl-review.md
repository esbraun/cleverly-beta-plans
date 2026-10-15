# X40 implementation review (steps B to H)

**Verdict: remediate then proceed to study design.** One blocker (B1) must be fixed before
studies. It is small (a refusal, or one term in the working-model curve). The majors do not touch
S1 or S2 laws or cells, so study design can start in parallel with them, but they block the merge.

| severity | count |
| --- | ---: |
| blocker | 1 |
| major | 5 |
| minor | 6 |
| nit | 0 |

Reviewed: `git diff origin/claude/project-thread-11hqi6...HEAD` at `77e0e6d` (63 files), against
`X40-plan.md` rev 3.1, its reviews, `X40-erratum-notes.md`, `X40-acf2006-notes.md` and
`X40-progress.md`. Scratch files: `reviews/x40/impl-review/` (probes, mutation plugins, logs).
Every command ran from `/home/claude/cleverly-tmle` with `.venv/bin/python`, at most 2 processes.

## Verified items

| item | evidence | result |
| --- | --- | --- |
| new test modules pass | `pytest -q -n 2 tests/unit/test_mtp_{atoms,declared_support,interpretations,outcome_bounds,vector_support,spine_declarations}.py` | `119 passed` |
| tuned-cap modules pass | `pytest -q -n 2 tests/unit/test_mtp_tuned_caps.py tests/unit/test_point_tuned_caps.py` (unmutated control inside the runs below) | `101 passed` |
| ruff, mypy | `ruff check .`; `ruff format --check .`; `mypy` | exit 0; `1133 files already formatted`; `no issues found in 117 source files` |
| numpydoc on new public objects | `pytest -q -n 2 tests/unit/test_documentation_api.py` | `147 passed` |
| prose ledger | `python -m tests.prose` | exit 0, no new unjudged finding |
| no plan file in the repo | `git diff --name-only ...HEAD \| grep -i -E "plan\|x40"` | nothing |
| no backward-compat code | read of the diff: no alias, shim, `__setstate__` or migration | none found |
| T-r1, default paths unchanged | `python -m tests.canonical.replay_committed replay --studies policy-point-mtp longitudinal-mtp longitudinal-sdr shift-policies --replicates 2 --jobs 2`, on HEAD and on a `git archive` of the X31 base run with the same venv (`cleverly.__file__` checked under the archive) | both: max abs diff `5.55e-17`, `6.66e-16`, `1.11e-16`, `3.55e-15`, exit 1 at the default `rtol=0`. The diffs are identical on base and HEAD, so they are the documented platform last-bit drift, and X40 moves no committed row |
| seam `_ATOM_CHECK` (m-c) | `grep -rn _ATOM_CHECK src/`: one store (`policy.py:182`), one load (`policy.py:2669`), read at call time by module-global lookup; T-s1's three tests | unreachable from the public API; gates the refusal only |
| R-b4 witnesses bite | plugin `norb4` (`_ATOM_CHECK = False`) over `test_mtp_atoms.py` and `test_mtp_vector_support.py` | `9 failed, 72 passed`: T-b8 (A) to (D), T-s1 default, the vector R-b4 and spine tests |
| R-b3 witness bites (M-b5) | plugin `noimage` (`_check_atom_images` a no-op) | `2 failed`: `test_t_b5_...[density]`, `[classifier]` |
| mutation plugin reaches xdist workers | plugin `slope0` (`|e'| = 0` on every tuned map) | `12 failed, 89 passed` (T-e4 (ii) longhand, M-e4), so the surviving mutations below are real |
| refusal texts and classes | R-a1, R-a2, R-b1 to R-b4, R-e1 to R-e4, R-f1 (longitudinal) read in source and pinned by exact text in the tests with raising learners | match plan 1.2 and 3.2 |
| pre-fit order, longitudinal | `estimator.py:3351-3436`: `preflight_declared_doses` (R-a2, R-b4, R-b2), plan resolution with `check_continuous_policy` (R-b1, R-b3, R-a1), R-f1, `preflight_mechanism_support`, then `fit_mechanism` | matches plan 3.2 (R-f1 moves before the mechanism preflight; harmless) |
| mixed ratio, both routes | `policy.mixed_ratio` (1378-1444), `MixedDensity.mass_between`, `lowered_ratio`, `classifier_ratio(atoms=)` | the atom ratio is `[(1 - Σp)∫_C f + Σ_{j: d(a_j)=a_k} p_j] / p_k`; elsewhere Equation (3) with the `(1 - Σp)` factor cancelled; no double count of an atom inside a collapse interval; matches plan 2.3 |
| lowered forms equal the closed forms | `_ShiftBranch.lowered`, `_ScaleBranch.lowered`, `_PiecewiseBranch.lowered`, `_PieceBranch.lowered` read against `_shift_ratio` and each `ratio`; T-b6 | equal (capped shift: moved piece `s + δ ≤ c`, held `b > c − δ`) |
| tuner influence functions | `tuning.tuner_influence`, `powell_jacobian` | quantile `-(1{A≤θ} − q) 1{r} / (π f(θ))`; LQR `J^{-1} H̃ (q − 1{A ≤ β'H̃}) 1{r} / π` with Powell's box `J` at `h = C n^{-1/3}`; signs match `∂_β E[H̃(q − F(β'H̃))] = −J` |
| kernel `∂Φ_n` | `tuning.cap_derivative`, `sequential.tuning_term`, `tuned_cap_parts` | Leibniz term `g(e) |e'| {m(c) − m(e)} ∂c/∂θ`; `e = c − δ`, `|e'| = 1` (Shift), `e = c/f`, `|e'| = 1/f` (Scale); prefix is the node t−1 clever covariate `W_{1:t−1}` |
| library `∂Φ_n` against the oracle | `reviews/x40/impl-review/deriv_probe_hgb.py 8000` (law Q, `DoseQuantile(0.5)`, HGB regressions, 3 seeds) | oracle `[0.0357] [0.1393]`; library node 2 `0.1433, 0.1347, 0.1401`, node 1 `0.0416, 0.0513, 0.0456`. The probes and the prefix are right |
| fold handling, (e1) and (e2) | `regimen._resolve_tuned_plan`, `sequential._untargeted_recursion_in_fold` (`carry_plan = fold_plans[fold]`), `_finish_fold_average`; T-e1, T-e2, T-e3, T-e7, M-e9 | fold k trains under `d_{θ^{(−k)}}`; density route reads `θ_n`; classifier stacks fold k's map; fold average centres each fold at its own `ψ_k`, variance `V^-2 Σ_k W_k^-2 Σ w_i² (D_i − ψ_k)²` |
| part (d) | `targets/base.py:Interpretation`, `builtin._POLICY_INTERPRETATIONS`, `study._LONGITUDINAL_MTP_INTERPRETATIONS` | MTP effect: Theorem 1 (ii), Assumption 3, the erratum's strong exchangeability; LMTP-SI: Theorem 1 (i), Assumption 2; the one-node coincidence stated. Matches JASA p. 849 and `X40-erratum-notes.md` |

Check 6 (fast-tier hygiene) has no finding other than minors m5 and m6.

## Findings

### B1 (blocker). A population-target tuned regimen under `msm=` drops the chain-rule term

`msm.py:1045-1059` builds the working-model curve from `step.clever * (step.pseudo_outcome -
step.targeted)` and `raw`. It never reads `RegimenFit.tuning_term`, which only
`_finish_regimen_fit` and the SDR finish add. `_refuse_fold_average_compositions` refuses `msm=`
for the fold average only. So a population target under a working model reports the interval of
`Φ(P, θ_n)` at a known map, which is a different parameter.

Evidence: `reviews/x40/impl-review/msm_probe.py` (law Q, n = 1,500, seed 11, `DoseQuantile(0.5)`
at both nodes, intercept-only `MSM`, one fold):

```
plain psi 0.7257655954169314
plain SE (with term) 0.010930955041849691
SE without term      0.008799607331077779
msm_regimen[intercept]  0.7258    0.0088      [0.7085, 0.7430]
```

The MSM standard error equals the term-dropped one. No test covers this composition (plan 4.3
lists `msm=`).

Remediation: either refuse `msm=` with any tuned regimen, or add `w_i Σ_t ∂_tΦ_n' IF_t` of each
cell to the bracket at `msm.py:1057` (linearity, a standard step), on the in-sample and
cross-fitted MSM paths. Add a witness: the intercept MSM over one tuned regimen equals the plain
fit's estimate and curve, and dropping the term fails it. Hunt the same pattern in every consumer
that rebuilds a curve from steps (`grep "step.clever \*" src/`: `msm.py:1050`, `msm.py:1086`).

### M1 (major). The tuned `Scale` path has no witness

Every tuned-cap test uses `Shift`. The only tuned `Scale` in the tests is a target-declaration
check (`test_mtp_tuned_caps.py:312`). So `|e'| = 1/f` (plan m1), the edge `c/f`, and the `Scale`
branch of `resolve_tuned_policy` ship untested.

Evidence: plugin `slope` sets `|e'| = 1` on every tuned map
(`reviews/x40/impl-review/mut/slope_plugin.py`). Run over both tuned-cap modules:
`101 passed`. The control plugin `slope0` fails 12 tests, so the plugin is active.

Remediation: add a tuned `Scale(f, cap=DoseQuantile(q))` and a `Scale` with a
`LinearQuantileRegression` boundary to the law Q oracles (point and longitudinal). Run T-e4 (i)
and (ii) on them, and add a mutation (`|e'| = 1`) that must fail T-e4 (i) at the library level
(the longhand of (ii) must compute its own slope, not read the library's).

### M2 (major). Plan 4.3 composition tests are missing for parts (a), (b) and (e)

Plan 4.3 asks one test each for weights, clusters, `n_folds > 1`, survival and competing risks,
`msm=`, the bootstrap, truncation replay, the spine, `dumps`/`loads` and `subset`. The X40 modules
cover `n_folds > 1`, the bootstrap, the spine, `subset` (`3486b76`) and `msm=` for the fold
average only. A count over the five new modules finds no cluster, survival, competing-risk,
truncation or `dumps`/`loads` test, no weighted fit of a tuned cap, and no censored tuned-cap
fit.

Evidence: plugin `share` removes the at-risk share `π` from the tuner influence function
(`reviews/x40/impl-review/mut/share_plugin.py`): `101 passed` over both tuned-cap modules. So
the censored path of (e2) (`π < 1`, `W_{1:t-1}` with censoring factors) has no witness. B1 is
what an untested composition hides.

Remediation: for each composition, add a witness or an explicit refusal. At least: a censored
law Q variant (T-e4 (ii) longhand with `π < 1`, and the `share` mutation must fail it); a weighted
tuned fit (the weighted quantile and the `w` in `cap_derivative`); clusters; a survival horizon
past a tuned node (the `step is None` branch of `tuning_term`); `dumps`/`loads` of a result with
`Support`, `dose_atoms` and a tuned plan; truncation replay on an atom node.

### M3 (major). A tuned cap at a node with declared atoms is neither derived nor refused

Plan 2.3 derives the mixed law for a known map. Plan 2.5 derives the tuner curve for a dose with
a continuous law at the cap: the quantile curve divides by `f_t(θ_t)`, and `∂Φ/∂θ` assumes a
density at `e`. On a mixed law the quantile is locally constant when `q` falls inside an atom's
jump, and it is not pathwise differentiable at the jump's edge. Neither case is derived, and
neither the point nor the longitudinal path refuses it (no `atom` reference in
`_tuned_policies.py`, `tuning.py` or `resolve_tuned_plans`; no tuned-cap test declares atoms).

Evidence: `reviews/x40/impl-review/atom_tuned_probe.py` (point, n = 3,000, a 41% atom at 3,
`Shift(0.5, cap=DoseQuantile(0.5), target="population")`, `dose_atoms=(3.0,)`):

```
share at the atom 0.4106666666666667 sample median 3.0
fit ran: psi 0.5574686954885582 se 0.002913708455275128
```

The cap sits on the atom, and the fit reports an interval from the continuous-law curve.

Remediation: refuse a tuned cap at a node with declared atoms, before any learner, with a text
that names the missing step (the quantile of a mixed law is not differentiable at an atom's
edge, and the cap derivative needs a density at the moved boundary). An alternative is to derive
the composition, but that is not a standard step at the jump edge.

### M4 (major; item 5a). Declared atoms on a vector or mixed-node dose: a standard extension, so ship it

The plan lists this in scope (section 7 re-sync item 2: "the factor `g_k` becomes mixed on the
density route; the stacked design gains component indicators"). The progress log
(Step H part 2) left it refused and called it "a part of its own".

Theory call: standard steps only. The dominating measure is the product of Lebesgue measure
plus counting measure on each continuous component's declared atoms, with counting measure on
the categorical components. The joint law factorizes by the chain rule as `Π_j g_j(a_j | a_<j,
h)`, and each continuous factor is the mixed law of plan 2.3 conditional on `(h, a_<j)`. A finite
partition by atom status per component reduces the existence condition `P^d ≪ P` to plan 2.3's
two conditions per factor, read on the frame each factor is evaluated on. The influence-curve
step is plan 2.3's (Theorem 2 with `r` a Radon-Nikodym derivative), which the plan already
records as its own derivation. No new limit theorem is needed, and no source records a step as
open. Under the best-theoretical-option rule it ships in this row.

What to build:

1. `joint_density`: a mixed factor for each continuous component with declared atoms. Fit
   `p_{j,k}(h, a_<j)` with a multinomial over "which atom, or none" on the chain-rule
   conditioning set. Fit the binned density on the non-atom rows. Enumerate collapse intervals
   and atom images with the preimages.
2. Per component: R-b1 and R-b3 on the observed frame and on each X31 counterfactual frame, and
   R-b2 per training fold (overall and in each categorical conditioning cell the ratio divides
   by).
3. `classifier_ratio`: `_with_atoms` per component (it now raises for a block wider than one).
4. Outcome and history designs: the atom indicator of each component, from the assigned dose.
5. R-b4 at a component: the remedy becomes the declaration, not the categorical coding.

Witnesses: T-b1 on the X31 point-vector and mixed-node exact laws with an atom at one dose, both
routes, `LTMLE`, `SDR` and `TMLE`, estimate and curve to `EXACT`; the nonzero requirements (atom
ratio > 2 on some cell, a flag-dependent branch that moves mass onto the atom); M-b1 and M-b2
analogs; an R-b3 analog for a flag move that sends the atom to an undeclared value; a T-b6 analog
(a no-atom vector node is bit-identical to the X31 path).

### M5 (major; item 5b). Tuned caps inside `JointPolicy` components: a standard extension, so ship it

The plan lists this in scope (section 7 item 2). The progress log keeps the refusal and says
"missing theory blocks this claim". The refusal text (`policy.py:984-990`) says only "which this
release does not resolve".

Theory call: standard steps only. `Ψ(P) = Φ(P, θ(P))`, and `D_Ψ = D_Φ + Σ_t ∂_tΦ' IF_t` by the
chain rule, with `D_Φ` from X31. The tuner is the same Z-estimator on the component's natural
dose among the units at risk (a quantile, or a linear quantile regression whose features may
name other components' natural values). The derivative is plan 2.5's Leibniz term with the
history augmented by the other components:
`∂Φ/∂θ = E[W_{1:t-1} g_j(e | h, a_other) |e'| {m(v^d[D = c]) − m(v^d[D = e])} ∂c/∂θ]`, with
`v^d` the full assigned vector. The kernel estimate `P_n[W K_h(D − e) Δm ∂c/∂θ]` averages against
the joint law, so it estimates this term unchanged. Plan 2.5's fold argument (N3) does not use
the node's dimension.

What to build: lift the refusal; resolve tuners in the joint branch resolution (in sample,
`θ^{(−k)}` per training fold, fold maps for (e1)); predict the probes at the joint designs with
the tuned component set to `c` and to `e`. Witnesses: a vector extension of law Q (a binary flag
`F` with `D | F, H`) with quadrature truths; T-e4 (i) and (ii); M-e4; T-e7; the `Scale` slope of
M1. If the parent decides to keep the refusal, rewrite its text to name what is missing (the
tuner's curve given the other components and the derivative term at the joint design). The
progress log's "missing theory" reading is not correct.

### m1 (minor). The classifier-route atom indicator has no witness

Plan 2.3 says the indicator columns let the classifier represent the jump of the odds at an atom.
The exact law uses a cell classifier, which separates the atom value without the indicator.

Evidence: plugin `noind` (`_with_atoms` returns the dose alone) over `test_mtp_atoms.py` and
`test_classifier_ratio_controls.py`: `81 passed`.

Remediation: a witness with a smooth classifier (logistic in the dose and the history) on a
mixed law, where dropping the indicator moves the atom ratio or the estimate by more than
`CAUGHT`.

### m2 (minor). Point fold-average maps are checked after the density learner

`resolve_point_policies` resolves the fold maps before any learner. But only `in_sample_policies`
(the map at `θ_n`) meets `preflight_point_policies`. The fold maps meet R-a1, R-b1 and R-b3 in
`PolicySet.evaluate` (`policy.py:4098`), after `fit_conditional_density` on the density route
(`_nuisance.py:1438-1463`). Plan 3.2 runs every resolved map's checks before any learner. The
refusal still fires, so no result is wrong.

Remediation: run `check_continuous_policy` on each fold map in the preflight. Add a raising
learner test with an `h`-dependent support that only a fold cap violates.

### m3 (minor). T-e4 (ii) shares the library's probes and prefix; the (e2) SE needs a consistent outcome regression

`_longhand_term` reads `step.probes` and `by_time[node - 1].clever` from the fit, so it checks the
assembly only. My probe above shows the probes are right with flexible regressions. But the
tests' `LinearRegression` gives a derivative far from the oracle:
`reviews/x40/impl-review/deriv_probe.py 8000` reads node 2 `0.0550, 0.0539, 0.0524` against the
oracle `0.1393`, and node 1 `0.0222, 0.0191, 0.0183` against `0.0357`. So the (e2) variance is not
doubly robust: it needs `m_t` consistent near the boundary. Plan 2.5 says only that the kernel
needs consistency, and the contract does not state this condition.

Remediation: add one fit-level check of `fit.tuning_derivatives` against `LawQ.derivative` with
a consistent learner (a tolerance from the kernel rate). State the condition in the (e2) contract
and the docs. For S2 design, keep the declared correctly specified node-2 `QuasiBinomialGLM`, and
confirm in the design test that the node-1 spline recovers `∂_1Φ` (the derivative is the
quantity, not the point estimate).

### m4 (minor). M-b6b skips its oracle fit for a cost reason

Deviation 8 drops the (B) oracle fit because the all-atom oracle costs about 15 s. That cost is
small for the fast tier. The (D) exemption has a real reason (no moving policy keeps 200 list
atoms on declared atoms).

Remediation: run the (B) oracle comparison, or mark it slow-tier, and keep the (D) exemption.

### m5 (minor). Source docstrings cite the private plan file

`X40-plan.md` appears in 5 docstrings: `policy.py` (3, including the public `mixed_ratio`), and
`sequential.py` and `_tuned_policies.py` (1 each). `git grep -c -E "X[0-9]+-plan\.md"` finds none
on the X31 base. `docs/technical-reference/scope-and-refusals.md` names "R-b4" in reader text. A
reader cannot reach the plans repo.

Remediation: cite the technical-reference section (step K writes it) and the test names. Drop the
plan ids from reader-facing docs.

### m6 (minor). `Support` and `Interpretation` are not on the API pages

`Support` is in `cleverly.interventions.__all__` and `Interpretation` in `cleverly.targets`. Neither
appears in `docs/api/*.md` or `docs/api/object-index.rst` (the tuners do). Step K owns the docs,
but plan section 6 lists `Support` there.

Remediation: add both in step K.

## Deviations in `X40-progress.md`

| step | deviation | judgment |
| --- | --- | --- |
| B/C 1 | point R-b4 remedy reads `dose_atoms=(...)` | acceptable |
| B/C 2 | R-b1 only for a flat run on observed frames; a separate text otherwise | acceptable: R-b1 claims an interval of natural mass |
| B/C 3 | R-b3 on every row at risk; R-a1 counts rows any branch sends outside | acceptable |
| B/C 4 | R-b2 per fold after plan resolution (longitudinal) and in `fit_nuisances` (point) | acceptable: before any learner, tested (`test_t_b3_the_point_fold_check_precedes_every_learner`) |
| B/C 5 | supports and atoms refused at vector components | superseded: support shipped in step H; atoms are M4 |
| B/C 6 | `policy_frame` gains no atom indicators | acceptable: the regressions read them from the assigned dose (T-b4, M-b4) |
| B/C 7 | fixture on more grid-dose modules | acceptable: no assertion changed |
| B/C 8 | M-b6b and M-b6d without oracle fits | (D) acceptable; (B) must fix when cheap (m4) |
| B/C 9 | M-b1, M-b2 read the curve; M-b3 the plug-in | acceptable: on a saturated law the curve is the witness |
| B/C 10 | M-b5 read by the mean policy ratio | acceptable: R-b2 refuses the oracle the plan named |
| B/C 11 | T-b6 at 1e-12 absolute or relative | acceptable |
| B/C 12 | `_atom_rules(off=)`, `_atom_rule_flags` split out | acceptable |
| B/C 13 | R-b4 only for the MTP classes on a point fit | acceptable |
| B/C 14 | spine, grid and docs deferred | spine done in H; docs are step K (m6) |
| D | fixed-weight logistic for T-c3; closed forms for T-c4's density route | acceptable |
| E 1, E 8 | point (e) and point fold average not built | superseded by `dd296c1` |
| E 2 | R-e1, R-e2 at `DynamicRegimen` construction | acceptable: earlier than the fit |
| E 3 | T-e5 at 32 seeds | acceptable: the slope band is unchanged, and 8 seeds ranged from −0.17 to −0.63 |
| E 4, E 5, E 6 | T-e3 mean score; T-e7 largest gap; 1e-6 oracle derivative | acceptable |
| E 7 | `JointPolicy` tuned cap refused; `msm=` and bootstrap refuse the fold average | the first is M5; the `msm=` scope is B1 |
| E point 1 | point (e1) by pooled cross-fitting with fold-masked components | acceptable: each component's ε solves its own fold's score; the cv-tmle page must say so (step K) |
| E point 2 | `∂Φ_n` reads the initial outcome regression | acceptable: first order |
| E point 3, 4 | no estimator guard; vector, strata, intermediate, missing data, resampling refused | acceptable |
| F | point R-f1 held out | accepted already, not reopened |
| G | `Interpretation.meaning`; one shared exchangeability line | acceptable: the line names both forms and points to the readings |
| H | component atoms refused | must fix (M4) |
| H | atom-image check on counterfactual frames moot | follows M4 |
| H | tie check on counterfactual frames covered by `_check_monotone` | acceptable |
| H | no declared-support refusal on counterfactual frames | acceptable: positivity reads the assigned doses (R-a1 checks them per branch) |
| H | tuned caps in `JointPolicy` refused | must fix (M5) |
| H | `test_point_tuned_caps[CTMLE]` text | acceptable |
| H | T-r1 `vector-mtp` pending | accepted already |
| H | `exact_grid_law` on 11 X31 modules | acceptable: the fixture turns off R-b4 only |

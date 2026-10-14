# X41 implementation review (branch `claude/x41-sequential-baselines-8n6r2e`, head `08e88d8`)

**Verdict: remediate the 3 blockers, then proceed to the study design.** The stacked curves are
correct. I checked them against central finite differences in every observation weight, on
configurations that the suite does not cover. The blockers are a silent wrong mechanism in
`GLM`, an HT estimate that is not the documented estimator on a continuous outcome, and a
g-computation fit that reports an interval under a structural positivity failure.

| severity | count |
| --- | --- |
| blocker | 3 |
| should-fix | 7 |
| nit | 9 |

Probe scripts: `/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41/`
(`probe_common.py`, `p1.py` to `p13.py`, `mutplugin.py`). The scratchpad is session-local; copy
it to `reviews/x41/` if it must persist.

## What was verified

| check | result |
| --- | --- |
| `test_sequential_baselines.py`, `_study.py`, `test_glm.py` | 117 passed; the 2 W9 tests fail on the missing `reference.csv` (expected) |
| docs, prose ledger, links, registry, status registry, estimator contract, capability sweep, cluster status, study provenance | 3510 passed |
| FD of the curve in each observation weight (`IF_i / (n w_i)`, h = 1e-5, n = 300), **3-arm multinomial** nodes, censoring, weights; static, known rule, known stochastic policy; gcomp, Hajek, HT (`p1.py`, `p2.py`) | worst relative error 2.1e-6. The multinomial b-term, the censoring score rows and the policy numerator are right |
| FD, survival and 2-cause competing risks with a known stochastic policy at binary nodes, all three estimators, all estimands including contrasts (`p5.py`) | worst 9.9e-7. The HT per-node prefixes, the hazard product and the Aalen-Johansen delta method are right |
| FD with `g_bounds=(0.08, 1)` binding on 59% of node-2 cells, Hajek and HT (`p2.py`) | agrees (the residual "errors" are 1e-11 noise against an analytic 0) |
| FD with a Gaussian outcome GLM whose `(0, 1)` clip binds (`p4.py`) | worst 6.5e-4 relative on a 2e-7 value: rounding. The zero derivative where clipped is right |
| FD with a declared known A1 mechanism (`p6.py`) | worst 6.9e-8. A known factor adds no term, as it should |
| FD, g-computation of a continuous `Shift` and of the randomized `ModifiedPolicy` `RANDOM` at continuous nodes (`p9.py`) | worst 2.9e-8. The branch derivative is right |
| clusters (`p6.py`) | cluster-summed curve; SE moves as expected |
| status: replay recipe carries `parametric`; `_fitted_replay_matches` compares `estimates`, which carry `inference`, so the replay restamps the same status | correct |
| precedence `estimated_weight` > `adaptive_baseline` > `few_cluster` > `constant_node` | matches `PRECEDENCE` and `inference.md` |
| upstream refusals (estimated-density `Stochastic`, undeclared rule, no follower at a node) reach both baselines before any learner (`p8.py`, `p12.py`) | refused |

Mutations run through a pytest plugin (`mutplugin.py`, no repository edit) over
`test_sequential_baselines.py` and `_study.py`:

| mutation | result |
| --- | --- |
| `_Means.free` all true (ignore `g_bounds` binding in the b-term) | **survives** (105 passed). See S1 |
| `_clipped_jacobian` ignores the clip | **survives**. See S1 |
| zero the projected score of every multinomial factor | caught (policy-law Gateaux test) |
| Aalen-Johansen with the cause hazard as the all-cause hazard | caught (competing Hajek Gateaux test) |
| drop `(1 - Y_t)`, or use the cause event, in the g-comp `N_t` link | survives, but is **not a defect**: `_clipped_jacobian` already zeroes rows not at risk at `t + 1`, so the factor is redundant (N5) |

## Blockers

### B1. `GLM(family="binomial")` on a node with three or more labels fits a wrong mechanism silently

`src/cleverly/learners/glm.py:237-246` (`_binomial_target`) and `:371-392` (`predict_proba`).

Scenario (`p13.py`): `SequentialIPW(..., treatment_learner=GLM(family="binomial"))` on a 3-arm
node. `_binomial_target` sets `classes_ = [0, 1, 2]` and fits "label 2 against the rest".
`predict_proba` returns two columns. The caller maps them to classes 0 and 1 and gives class 2
probability 0:

```text
treatment_observed[0][:3] = [[0.625 0.375 0.] [0.552 0.448 0.] [0.696 0.304 0.]]
psi(bc) = 0.4544 (correct mechanism: 0.4810), status influence_curve
```

Arm `c` gets probability 0, `g_bounds` clips it to 0.01, and the fit reports a stacked interval.
The same learner on an LTMLE or SDR node is wrong in the same way.

Fix: in `_binomial_target`, raise `ValueError` (or `DataError`) when integer labels hold more than
two values ("family='binomial' takes two labels; this target holds K. Pass family='multinomial'
or 'auto'"). Add a `test_glm.py` case, and a baseline test that passes `GLM(family="binomial")`
at a 3-arm node and expects the refusal.

### B2. The Horvitz-Thompson estimate of a continuous outcome is not `P_n[w lambda R Y]`; it moves with `q_bounds` and with the sample minimum

`src/cleverly/longitudinal/baselines.py:532` and `:577-592`. `terms[horizon] = seed_carried(data,
scaler)` puts the outcome on the `[0, 1]` scale. HT is linear but not affine-equivariant, so the
estimate mapped back is `a + P_n[w lambda R (Y - a)] = HT(Y) + a (1 - P_n[w lambda R])`, with
`a` the lower end of the scale.

Scenario (`p7.py`, law G, n = 500, `P_n[w lambda R] = 1.018`):

| HT fit | `psi(always)` |
| --- | --- |
| as drawn, `q_bounds=None` | 0.180 |
| one **non-follower's** `Y` moved to -50 (it is never weighted) | 1.162 |
| as drawn, `q_bounds=(-60, 10)` | 1.248 |

Hajek is unchanged in all three (0.1393), as it should be. With `q_bounds=None` and an outcome
with unbounded support, `a(1 - P_n[w lambda R])` is `O_p(sqrt(log n / n))`. That term is not in
the curve, so the interval is invalid. With `q_bounds` declared, the estimator is a valid
estimator, but not the documented one (`sequential-baselines.md` table: `P_n[w lambda_T R_T Y]`),
and a scale setting changes a point estimate.

Fix: compute HT on the outcome scale. Either (a) on the scaled run set
`psi_scaled = HT_scaled + a (P_n[w lambda R] - 1) / (b - a)` and add `a/(b - a)` times the curve of
`P_n[w lambda R]` (the `mass` mean with its own b-term, which `_end_of_study` already computes for
Hajek), or (b) refuse `normalization="horvitz_thompson"` on a continuous outcome. (a) is cheap.
Add a witness: shifting a non-follower's outcome leaves HT unchanged, and HT with two different
`q_bounds` agrees. Binary and survival outcomes have `a = 0` and are not affected.

### B3. g-computation reports an interval when the treatment mechanism separates, by extrapolating through an aliased outcome column

`src/cleverly/longitudinal/estimator.py:5151-5163` (`SequentialGComputation._fit_mechanism`),
`src/cleverly/learners/glm.py:537-560` (`_active_columns`), and the test
`test_a_diagnostic_mechanism_that_cannot_fit_leaves_the_estimate`.

Scenario (`p11.py`, the test's own data): `W = +1` exactly when `A1 = 1`. No unit with `W = -1`
can follow `always`. The treatment GLM separates; the fit warns that "the estimate and its stacked
interval stand". The node-1 outcome GLM is fitted on followers only, where `W` is constant, so
`W` is aliased and its coefficient is fixed at zero. Every unit, including the `W = -1` half, is
predicted at the intercept:

```text
node-1 predictions unique: [0.616387]; followers' W unique: [1.]
ey_regimen[always] = 0.616, std_error 0.049, inference_status influence_curve
```

The target is not identified on this design (structural positivity failure). The fit returns the
convenient approximation "W has no effect" with an interval. This is the case CLAUDE.md forbids:
an unsupported composition that silently returns an approximation to a different estimand.
`preflight_mechanism_support` checks only that each level occurs among the rows at risk, so it does
not catch this. The docs claim it does (`sequential-baselines.md`, "Refusals" closing paragraph,
and the natural-extension row (z) condition "positivity at each node").

Parametric extrapolation of a *non-aliased* term across a region with no followers is the declared
model reliance of a plug-in, and can stand with a warning. Fixing an aliased column at zero on rows
where that column leaves the fit rows' span cannot stand.

Fix: let `GLM` record, for each aliased column, its fitted linear relation on the fit rows. Give it
a method that reports whether a design row leaves that span beyond the alias tolerance. In
`fit_gcomp_cell` (or `_fit_node_regression` with `keep_model`), raise `DataError` when an
at-risk row leaves the span. Name the node, the column and the count, as `_unidentified_message`
does. Rewrite the m5 test to use a separation that does not alias an outcome column (or drop it).
Change the warning text so it no longer says the interval "stands" without qualification, and
correct the two doc sentences.

## Should-fix

### S1. No witness reads the `g_bounds` zero-derivative branch or the Gaussian clip branch

`baselines.py:449` (`self.free`) and `:323-330` (`_clipped_jacobian`). Both mutations above pass
the whole suite. The exact laws use `NO_TRUNCATION`. W6 uses default bounds that do not bind at
n = 200, and its Gaussian law never reaches the clip. The code is correct (`p2.py`, `p4.py`).
Fix: add two W6 cases: Hajek and HT with `g_bounds=(0.08, 1)` on `_draw_binary` (assert that some
follower prefix binds), and g-computation with a Gaussian GLM on a draw whose clip binds (the
construction in `p4.py`: give C2-censored rows an extreme `L2`; assert that a prediction sits at 0
or 1).

### S2. The suite pins neither the non-saturated multinomial b-term nor policy and rule nodes against FD

`tests/unit/test_sequential_baselines.py:421-457`. W5, W6, W7 and W10 use binary nodes and static
plans only. The 3-arm and policy paths are checked only on saturated laws, where a defect that
happens to vanish at saturation would pass. `p1.py` shows they are right today. Fix: add a
`three_arm` random kind (the `draw3` law in `probe_common.py`: multinomial nodes, continuous W and
L2, censoring, weights) with a static plan, a known rule and a W-dependent known stochastic
policy to W5 and W6.

### S3. `_mechanism_factors` rebuilds the mechanism's fit rows, design and labels instead of reading them from the fit

`baselines.py:373-400`. It recomputes `regimen_masks(data.treatment)`, `history_design(time)` and
the `stayed` label. Plan section 3 said the `Mechanism` keeps "the GLM and its fit mask". If
`fit_mechanism` changes its eligibility (`fit_rows=`, a new node kind), the score rows silently
differ from the fit. Fix: store each kept model with its fit mask (and the target) on the
`Mechanism` (`treatment_fit_rows`, `censoring_fit_rows`), and read them. Alternatively assert
`np.allclose(score.sum(0), 0)` per factor, which catches drift at run time for free.

### S4. `test_the_replay_restamps_the_adaptive_status` does not assert the status

`tests/unit/test_sequential_baselines.py:752-763`. It asserts `recipe.parametric is False` and a
zero delta. The status check is implicit in `_fitted_replay_matches`. Fix: call `_refit_bound` at
the fitted bound and assert `replay.estimates[name].inference == "adaptive_baseline_plugin"`. Also
add the IPW case `stacked=False`, so that a replay that rebuilt the stacked curve would fail.

### S5. The W9 test fails in the fast suite until `reference.csv` lands

`tests/unit/test_sequential_baselines_ltmle_r.py`. The fast suite is the handoff gate. The branch
must not reach a PR without the R run. If the R run slips, mark the two tests
`skipif(not (FIXTURE / "reference.csv").exists())` and record that in the plan. When the R run
lands, check that ltmle's `stratify=FALSE` IPTW call fits `g` on the same rows as
`fit_mechanism` (uncensored, every arm), which plan review M6 flagged.

### S6. The roadmap deletes X41 and its acceptance list before the registered study exists

`docs/roadmap.md` (the X41 section and its B3 grid row). Acceptance item 3 (a registered study
with a declared interval rule) is plan step 8, not yet run. CLAUDE.md says a shipped method is
validated by its rows in the implementation validation grid, and the branch adds none. Fix: keep
the X41 section and grid row until the study commit, or move the deletion into the study PR.

### S7. g-computation status reads learner classes, while the curve reads the fitted models

`estimator.py:5165-5193` decides the status from `isinstance(outcome_learner, GLM)` and
`max(horizons) == 1`. `fit_gcomp_cell` (`baselines.py:226`) decides the curve from the fitted node
models, and `_run_baseline` (`estimator.py:2687`) discards that flag. Example: a survival fit at
horizons `[1, 2]` with a GLM outcome learner and a forest pseudo learner. The horizon-1 cell gets
the stacked curve but the fit takes `adaptive_baseline_plugin`, and the docs then call its
diagnostic "the efficient influence curve at the untargeted fits". Fix: OR the per-cell flags
from `fit_gcomp_cell` into the status, as IPW does through `mechanism_reads_parametric`. Then
remove the class-based `_parametric`, or keep it only as a pre-fit fast path.

## Nits

- **N1** `baselines.py:333-336`: `_replace_curve` imports `dataclasses.replace` inside the
  function. Import it at module top.
- **N2** `baselines.py:339-347`, `:414-420` and `glm.py:527-534`: three copies of
  "solve or raise DataError on a singular information". Share one helper.
- **N3** `baselines.py:531-538`: two consecutive `if not survival:` blocks. Merge them.
- **N4** `baselines.py:143`, `:226-230`: `fit_gcomp_cell` returns `(fit, bool)` and the only
  caller discards the bool. Use it (S7) or drop it.
- **N5** `baselines.py:286`: the `(1 - Y_t)` factor in the `N_t` link is redundant, because
  `_clipped_jacobian` zeroes rows not at risk at `t + 1`. Keep it, with a comment that says so.
  Otherwise a future reader may "verify" the survival chain through a line that cannot fail.
- **N6** `baselines.py:527-530`: HT survival flags a node constant when the **all-cause** event
  is constant. HT reads only the cause term. This is conservative and harmless, but give it a
  one-line comment.
- **N7** `tests/unit/test_sequential_baselines.py:824-825`: `test_resolve_names_used_here_exist`
  exists only to use imports. Remove the unused imports instead.
- **N8** `docs/technical-reference/sequential-baselines.md`:
  - line 93 says the Gateaux tolerance is `1e-9`. The test uses `atol=1e-10`.
  - line 168 cites "the plans repository" in a reader-facing page. Name the test file, or drop
    the row until the mutation record is in the repository.
  - The status table's first row lists "a constant node" under `influence_curve`. Row 4 gives
    `constant_node_plugin`. Reword the first row as "a node with no learner (a declared known
    factor or no censored unit)".
  - The natural-extension row (z) omits the shipped g-computation of a modified treatment policy
    (the branch derivative of plan 2.3). Add it to the steps column.
- **N9** The no-follower refusal that IPW raises (`p8.py`) says "the sequential regression there
  has nothing to fit". IPW fits no regression. Make the text name the estimator, or say "no unit
  to weight".
- The plan 3 claim "a test pins that predictions recomputed from the stored coefficients equal
  the stored predictions to 1e-12" has no test. Add it (cheap), or drop the claim.

## Items checked and found correct (no action)

- g-computation chain `a_t`, `M_t`, `N_t`: matches 2.3 (B3 of the plan review), with policy and
  MTP branch Jacobians. Constant later node ends the chain correctly (`later is None`).
- IPW b-term sign `+ S I^{-1} b`, with `b = -P_n[x d log(g c)]`. Weighted centering
  `summand - w P_n summand`. Hajek delta `(IF_num - psi IF_den)/den`. Survival prefixes per node
  (`factor.node > time` skipped). `log_derivative` at unit weight times a `w`-weighted summand.
  These are right, with weights.
- Refusals of plan 1.3: all present and pre-fit. `n_folds`, `alpha/max_iter/tol` (TypeError),
  and `msm` raise in the constructor. The estimated tilt, MTP on IPW and the M9 scale refusal
  raise in `fit` before any learner. `ratio`, `density_bins`, `outcome_learner` and
  `pseudo_learner` on IPW raise in the constructor. The truncation curve on g-computation is
  refused, and assessment marks it unavailable.
- Numpydoc on the new public objects: the docs-API tests pass. The `_Factor` fields are under
  `Parameters`.

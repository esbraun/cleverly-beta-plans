# Fix-5 implementation review (stages 1 to 4)

**Verdict: merge after fixes.** No blocker. The arithmetic of every changed path checks out. The
gaps are in the evidence: two shipped code paths have no witness that fails when they are wrong, a
stage-4 deliverable is missing, and the A/B replay of the default path has not been run.

Counts: blocker 0, major 4, minor 5, nit 2.

Reviewed: `git diff origin/main...c4ce9d0` (863944e, e461317, 23abfc5, cfe15bd, c4ce9d0) in a
detached worktree, against plan rev 3.3 and `progress.md`. Not re-raised, as the brief asks:
witness 3, law-P own curves and guard constants, the study, the `"available"` text, docs and
roadmap.

Run: `test_policy_variance.py`, `test_mtp_tail_size.py` and `test_heavy_ratio_reading.py` gave
109 passed in 146 s (2 workers). Ad hoc scripts are in
`rows/Fix-5/impl-review-checks/`
(`density_check.py`, `scale_check.py`, `cross.py`, `cat_check.py`, `nat_check.py`).

## Verified, no finding

- **Recursion and diagonal form (plan 3.2).** `_recursion` and `_measure` implement
  `S_t = E[e_t e'_t + carry | A_t, H_t]`. The carry is
  `sum_beta p_beta r^{right}(d^{left}_beta(A)) S(d^{left}_beta(A), H)` at a continuous node, and
  the exact sum `g^L g^R / g` over the levels at a categorical node. Poisson loss is used on the
  diagonal and squared error off it. The sample mean of `base_i base_j` plus the carried term gives
  each entry. `base = curve - sum clever*e` reproduces `Q^d_1 - psi`. The residual is always read
  at the observed dose (`pseudo_outcome - targeted` on `trained_on`).
- **Scale.** The matrix is on the targeting scale and multiplied by `scaler.range**2`. Refitting
  law P with `Y' = 3Y + 2` (`q_bounds=(2, 5)`) multiplies every entry of `Sigma_pw` and the
  influence-curve variance by exactly 9.0, for both LTMLE and SDR (`scale_check.py`).
- **Density-route shifted ratios.** These are not in the suite (see major 2), so I checked them
  by hand. On law B (n = 3,000, `CorrectOutcome`, `OracleHazard`, density route), the shipped
  ratio of `p4` at `p4`'s dose matches `law.node_ratio` to a median relative error of 0.005 at
  both nodes, which is the binning error. The natural ratio is exactly 1 (`density_check.py`).
- **Classifier route.** Witness 6 reproduces the probe to 1e-10 for LTMLE and SDR rep 0.
  Witness 5 meets the quadrature (3.205 against 3.1357).
- **Static, dynamic and stochastic categorical plans.** These run, and the matrix is finite and
  symmetric with positive diagonal: always, never, `Stochastic(0.5)` and `Stochastic(0.3/0.7)`
  (`cat_check.py`). The disjoint-plan zero carry is correct: `fit_rows` is empty exactly where
  every weight is zero.
- **The max and the fallback.** `PolicyVariance.usable` applies the 1e-12 floor. `source` and
  `variance` take the larger value. `quadratic` returns nan on a non-finite entry or a
  non-positive diagonal entry among the levels it reads. Witness 4 (negative constant, nan, and a
  forced negative contrast) passes.
- **Composed interval and test (rev 3.2).** The interval is the union of the default interval
  (t when `reference_df` is set) and `z * SE_pw` on the same inference scale. The test takes the
  larger p-value, so it rejects exactly when the interval excludes the null. Mutation control B
  (interval returns the policy part only) fails two cases of
  `test_the_half_width_is_the_larger...`.
- **Contrast, ratio and transform gradients.** The gradient rides below the curve through
  `delta_method`, the `1/value` log map, complements and transform slopes. These maps are all
  linear, so `lambda` is exact. Witnesses 12 and 13 pass.
- **Consumers.** These refuse: `covariance()`, `simultaneous_bands()` and `median_estimates`.
  These read the stored record: `ci`, `pvalue`, `wald_test`, `to_dict`, `to_frame`,
  `spread_columns`, `diagnostics.influence()` and the summary line. Cause totals and MSM
  estimates are unreachable because survival and `msm=` are refused. The truncation replay
  (`_refit_bound`) rebuilds the matrix with the same seed, and `_exact_replay_equal` recurses into
  `PolicyVariance`.
- **Row check, containment.** In every path that builds an estimate under the rule, the interval
  is the union with the default. No longitudinal consumer recomputes an interval from the bare
  curve while the option is on.
- **Row check, `SE_pw < SE_IC`.** No path reports it. `std_error` is `sqrt(max)`. The
  `policy_weighted_std_err` column of `to_dict` is a labelled record, not the reported SE.
- **Row check, `thread_limit()`.** Used around both fit and predict, the same pattern as
  `learners/_fitting.py:186-277`.
- **Mutation control C.** Dropping `/ g` from the categorical weight fails the static-binary
  test (ratio 0.26).
- **Refusals beyond 4.2.** Each one is a needed refusal of a composition the code does not
  implement, and none was promised by the plan:
  - `msm`: the plan requires it (rev 3.1).
  - `repeats`: redundant with `n_folds`, harmless, and it makes the refusal reachable.
  - censoring: the IPCW factor is not evaluated at the policy dose. In theory this is a static
    intervention on C and a natural extension later, but the code does not do it.
  - weights: no weighted recursion exists.
  - mixed nodes: no shifted ratio is computed for them.
  - held treatment: no per-node change of measure.
  - tuned caps: these add an influence-curve term.
  - learned and separable regimens: no fixed intervened law.

  No over-refusal.
- **Save and load.** `variance_source`, the shared covariance and `contrast()` survive
  `save`/`load` and `dumps`/`loads`. No migration code.
- **Python 3.11.** Every changed `.py` file parses under 3.11.

## Findings

### Major 1: the covariance of two plans that both move a dose has no witness

**Where:** `src/cleverly/longitudinal/policy_variance.py:278-282`.

**What:** In this branch `_measure` reads
`mechanism.shifted_ratios[other.label][time][(source.label, branch)]`. I ran a mutation that
reads `shifted_ratios[source.label]` instead (copy of the tree, `mutA`). Every test in
`test_policy_variance.py` still passes, apart from the deselected witness 5, which uses only
`natural` and `p4`. On the witness-11 fit (law P, `tau = 2`, n = 2,000), the mutation moves
`n Cov(price_up, price_down)` from 0.043 to 0.537. It flips `contrast(up - down)` from
`policy_weighted` (`n` pw 0.859) to a negative quadratic form that falls back to the curve
(`cross.py`).

The contrast tests compare `lambda' Sigma lambda` with the matrix they read, so they cannot see a
wrong entry. Witnesses 1 and 6 pair a plan only with itself or with the natural plan. The same gap
exists at a categorical node: `g^L g^R / g` with two drawn plans (stochastic or MTP) is never
checked against an exact value.

**Smallest fix:** extend `mtp_tail_size_common.diagonal_variance` to a pair of moving plans, for
example `p4` with `p1` (the right plan's ratio at the left plan's dose). Assert it against
`moments_covariance` to 1e-8, and add the mutation above as a control that must move it. For the
categorical branch, add one exact check on a two-node binary law with two known stochastic plans,
where `E[D^L D^R]` has a closed form or can be computed by enumeration.

### Major 2: the density route of the shifted ratios is untested, and it is the route the gated `p4` cells use

**Where:** `src/cleverly/longitudinal/sequential.py:2234-2261`, the `moved = [...]` list on the
density branch.

**What:** Witnesses 5 and 6 both run `ratio="classifier"`. No test fits the option with
`ratio="density"`. A defect there passes every test, for example evaluating `_density_numerator`
at `dose` instead of `target`, or keying the result by the wrong source. Plan 6.1 gates
`interval_calibration/p4_{ltmle,sdr}__policy_variance` on the density route with the oracle
hazard. My hand check found the route correct today, but nothing in the suite would catch a
regression.

**Smallest fix:** add a fast test. Fit law B (about 2,000 rows) on the density route with
`OracleHazard` under the option, spy on the mechanism, and assert
`shifted_ratios["p4"][t][("p4", 0)]` against `law.node_ratio("p4", t, d_t(A_t), ...)` within the
binning tolerance. A median relative error of 0.005 was measured; asserting below 0.02 works.
Assert the natural plan's ratio is exactly 1. `density_check.py` is a template.

### Major 3: stage 4 is missing the probe rebuilds that plan 4.7 requires

**Where:** `tests/diagnostics/fix5_heavy_ratios/run.py`, `reading.csv`.

**What:** Plan 4.7 requires the committed diagnostic to hold:
- probes 1 and 2 (the BCa numbers that the refusal text and the `"available"` advice quote:
  0.908 to 0.923 linearized, about 0.92 full refit);
- probe 4;
- the probe 5 learner screen;
- probe 6 (the max over probe 5's draws, and the held-out preview whose d5 choice the docs cite).

`progress.md` says these were not ported. The brief's known-state list does not cover them. Today
`reading.csv` rebuilds only the 2.1 table, plus the quadrature and the diagonal. Docs and warnings
are about to cite these numbers with no committed source.

**Smallest fix:** port at least probes 1 and 2 (the cited BCa numbers) and probe 6's max table into
`run.py`, writing rows to `reading.csv` that `test_heavy_ratio_reading.py` checks. Probe 4 and the
preview could alternatively be dropped from the docs once the registered screen (6.2) and
`sdr_default_pseudo` replace them. The plan should say which.

### Major 4: the default path was refactored without the A/B replay

**Where:** `influence.py:825-861` (`_wald_interval` and `_inference_limits`), `results.py`
(`_reported_curve` and `_reported_vector`), `sequential.py:2234-2261` and `:2316-2360`
(`_classifier_numerator` now returns a list), and `estimator.py:4206-4277` (`_estimates`).

**What:** `docs/architecture-invariants.md`, "Option defaults keep the shipped code path", says:
"Prove a default with the A/B replay." By reading, the arithmetic is unchanged, and witness 11
checks `psi` and the influence-curve variance to 1e-12 on one fit. But `progress.md` records no
`replay_committed ... compare --rtol 0` run.

**Smallest fix:** run `python -m tests.canonical.replay_committed replay --all --replicates 20`
at `1702164` and at the branch, `compare --rtol 0`, and record the result in `progress.md`.

### Minor 1: the natural plan can read `variance_source == "policy_weighted"` from a one-ulp difference

**Where:** `policy_variance.py:117-118` against `influence.py:1496` and `policy.py` (`source`).

**What:** The natural diagonal is `range**2 * var(scaled)/n`. The curve variance is
`var(range*scaled)/n`. With a non-unit outcome range they differ in the last bit. Refitting law P
with `Y' = 0.37 Y + 0.2` gives `pw - ic = +3.4e-21`, and the natural level reports
`policy_weighted`. The summary then lists it as lifted, and `variance_sources` counts it
(`nat_check.py`). The variance itself is unaffected. `test_both_sources_win_somewhere` passes
only because law P is binary (range 1).

**Fix:** for a natural plan, put the unscaled curve's `influence_variance` on the diagonal, or
make `source` require `pw > ic * (1 + 1e-12)`.

### Minor 2: witness 1 on p1 to p3, and quadrature convergence, read committed columns only

**Where:** `tests/unit/test_heavy_ratio_reading.py:95-103` and `:84-88`.

**What:** `form` is compared with `moments`, and order 40 with order 80, both inside the committed
CSVs. A change to `diagonal_variance` or `law_b_moments` leaves the CSVs stale and the tests
green. Only the `p4` rows are recomputed.

**Fix:** recompute one row each of `p1` to `p3` in the fast tier (they are cheap at order 40), or
compare a recomputed `form` against the CSV.

### Minor 3: witness 5's tolerance is weak and partly circular

**Where:** `test_policy_variance.py:685-688`.

**What:** `LAW_B_MC_SE = 0.05` comes from three pilot draws, which is an SD with 2 degrees of
freedom. Seed 1, the tested draw, is one of them. `3 SE` is 4.8% of the target, so a bias below
about 5% passes. The witness also runs only on the classifier route.

**Fix:** declare the SE from at least 8 to 10 seeds that exclude the tested one, or state in the
docstring that the witness detects only gross errors (above 5%), and lean on major 2's
density-route test.

### Minor 4: witness 6 pins `HistGradientBoostingRegressor` output to 1e-10 against a CSV

**Where:** `test_policy_variance.py:625-628`.

**What:** `CLAUDE.md` says library versions float and a test must survive a library's rounding
changes. A scikit-learn release that changes HGB binning or split tie-breaks fails this test with
no defect. The plan asked for 1e-10.

**Fix:** keep 1e-10 under a `sklearn.__version__` guard that records the probe's version, and fall
back to about 1e-3 otherwise. Or record the version in the CSV and skip with a message on a
mismatch.

### Minor 5: docstrings fall short of the refusals and of plan 4.9

**Where:** `estimator.py`, `LTMLE` docstring at `variance` (about line 7224).

**What:** The docstring says "Every other setting, and `msm=`, `n_bootstrap`, `ratio_trim` and
`repeats`, raises". The refusals also cover mixed nodes, held treatment, data-tuned caps, learned
regimens and separable regimens. Plan 4.9 asks the `influence_curves` docstring
(`estimator.py:2022`) to say the curves do not carry the option's variance. It is unchanged, and
`covariance()` does not document its refusal.

Also on the refusal tests: `test_each_design_refusal` checks mixed, held, learned, separable and
tuned only through a `SimpleNamespace`. "Before any learner" is shown on real data only for
censoring, cluster and weights. The call site does precede `preflight_known_mechanisms`, so the
claim holds today.

**Fix:** complete the list, and add the two docstring sentences.

### Nit 1: with a t reference, `variance_source` and `std_error` can disagree with the interval

**Where:** `policy.py:118-150`.

**What:** If `t_df * SE_IC > z * SE_pw > z * SE_IC`, the estimate reports
`variance_source = "policy_weighted"` and `std_error = SE_pw`, but the interval is the default's.
No allowed fit has `reference_df` set today, because clusters are refused. This becomes reachable
when Fix-3 PR 2 lands.

**Fix:** decide whether `source` names the variance or the wider half-width, and document it.

### Nit 2: `shared_policy` treats two fits with equal content as one fit

**Where:** `results.py:206-221`.

**What:** `same_as` compares content, so two separately run fits with identical matrices pass
the check. That needs identical data and seeds, and then the curves agree too.

**Fix:** none needed; optionally a comment.

## Pattern search (check 6)

- **Missing exact witness for a cross term.** Besides major 1, the categorical two-drawn-plan
  weight is also unchecked. The same-plan categorical weight is guarded (control C fails).
- **Default refactor without the replay.** Every touched default path is listed under major 4.
  None of them changes arithmetic by reading.
- **One-ulp source flip.** It applies only to the natural shortcut (`policy_variance.py:117`).
  No other entry compares two independently rounded copies of the same number.

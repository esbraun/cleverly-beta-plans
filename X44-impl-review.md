# X44 implementation review: `StructuralNestedMean` (linear SNMM g-estimation)

Reviewer: implementation-review subagent (Opus). Branch `claude/project-thread-g6jdeq` at `78c9b1c`
(main merged). Diff `git diff origin/main...HEAD`. Inputs: `X44-plan.md` rev 2,
`X44-plan-review.md`, `src/cleverly/longitudinal/structural.py`, the two test modules, the
`tests/canonical/econml_dynamic_dml/` directory, `tests/discrete_law_structural.py`, and the
changed docs. Paper locators: plan section 7 only.

Probes are in the scratchpad,
`/tmp/claude-0/-home-claude/6a747fe2-a909-5bce-a186-e00e0b1570a3/scratchpad/x44impl/`
(`mc.py`, `mc2.py`, `check.py`, `check2.py`, `wscale.py`, `roles.py`, `vec.py`, `mut/mutplug.py`).
All runs were under 4 GB and under 10 minutes.

Counts: **1 BLOCKER, 3 MAJOR, 11 MINOR.**

Verdict: the estimator is statistically correct as far as I can test it. The g-estimating
equations, product nuisances, Jacobian orientation, every influence curve (including the feature
term with mean-one weights), weights, clusters and the status rule check out by Monte Carlo and by
the exact-law suite. The branch is not ready to merge. The plan's merge gate (a registered study)
is missing. The model check is anti-conservative at `n_folds=2`, which is the fold count of every
docs example. Three shipped components have no failing witness.

## What I verified

### Fast tests

- `tests/unit/test_structural_nested_mean.py` and `test_structural_econml_parity.py`: 67 passed.
- Documentation runtime, documentation API, estimator contract, study provenance (filtered): 138
  passed. `tests/unit/test_documentation_prose.py`: 18 passed. `python -m tests.prose --path` on
  the new page: one advisory (a display equation).
- The implementer's `docs.log` in the scratchpad shows 164 warnings. All are offline intersphinx
  failures (`python:bltin-boolean-values`, `python:sequence`, ...). None names a structural page or
  object. I did not rebuild the docs, because the build writes into the repo tree.

### Code against plan sections 2, 3 and 5

| item | finding |
| --- | --- |
| nuisances | `q_t` and every `m_{j,t}` regress on `history_design(t)` = `[W, L_1..L_t, A_1..A_{t-1}]` = H_t. Factors that H_t determines are multiplied back in (`_Factor.determined_at`: baseline always, covariate `node <= t`, treatment `node < t`). Matches 5.2 step 1 and MAJOR-1 |
| score and solve | `_g_estimation` is the backward solve of 5.2 step 3. `_scores` is `w * Z~_tt * (Y~_t - sum_{j>=t} Z~_jt' psi_j)` |
| Jacobian | block (t, j) = `E_n[w Z~_tt Z~_jt']`, the derivative of equation t in psi_j. Upper triangular. Orientation fixed independently of EconML by W3 + M4 on law K |
| psi curve | `G^-1 s_i`. Each node equation is solved exactly, so `E_n[s] = 0` and the centered and uncentered variances agree |
| E[Y(0)] curve | `w(u_i - mu0) - IC_psi' E_n[w Z]`. Matches 5.3 |
| level curve | `IC_mu0 + sum_t w_i (phi_ti - phibar_t(a))' Psi_t c(a_t) + IC_psi' (phibar_t(a) ⊗ c(a_t))`, with phi evaluated at the regimen's past (`_regimen_inputs` overrides nodes `< t`). `np.kron(mean_phi, coding)` matches the `k*d + l` layout of `_outer`. Matches 5.3 with the rev-2 correction (contrast = difference of level curves) |
| weights | normalized to mean one inside `_solve`. Every nuisance fit receives `data.weights`. W3 compares `curve_i / w_i` with `n dT/dw_i` on exact laws with non-uniform cell weights, so a missing `w_i` factor fails (my mutation "now" fails 3 tests) |
| weight-scale invariance | `wscale.py`: weights times 1, 10 and 0.01 give identical SEs and identical model-check statistics |
| clusters | `make_estimate(cluster=data.cluster)`; `random_partition(cluster=...)` folds hold whole clusters |
| status rule | `_status` matches the 5.3 table: cross-fit any learner, or `n_folds=1` with only `GLM`, gives `influence_curve`; `n_folds=1` with another learner gives `adaptive_baseline_plugin`; `weights_estimated=True` gives `estimated_weight_plugin`; fewer than 20 clusters gives `few_cluster_plugin` |
| structural label | `SNMM_LABEL` on the result, in `summary()`, in the `model` column of `to_frame()`, and through `save()`/`load()` (W6) |
| refusal codes | the `_DYNAMIC`, `_TILT`, `_CENSORING`, `_SURVIVAL`, `_REPEATED`, `_HELD`, `_KNOWN_MECHANISM` and `_MSM` refusals are `API_REDIRECTION`. A time-varying-covariate feature refuses with `IMPLEMENTATION_GAP` and `roadmap="X72"`. `### X72. ...` exists in `docs/roadmap.md` (RM42a contract met). A vector node with a dose component refuses with `IMPLEMENTATION_GAP` X31 from the data layer (`vec.py`). Range, dose-reference, singular-block, bad-feature and continuous-node check refusals are `INVALID_DECLARATION`. A non-inferential status in `check_model` is `INFERENCE_GAP` |
| model check | shared `Folds` (monkeypatched `_folds`), same `LongitudinalData` (so the same weights and clusters), joint Wald with `df = #contrasts`. The rank rule is "smallest eigenvalue of the difference covariance below `rank_floor` times the largest eigenvalue of the two contrast covariances". Plan 5.4 said a ratio within the difference covariance. The implemented rule is better, because a scale-free ratio cannot see a uniformly small difference. Acceptable and documented |

### Monte Carlo calibration (cross-fitted unless stated; GLM nuisances correctly specified)

Law: binary W, A1, L2, A2, Gaussian Y, `phi_1 = (1, W)`, `phi_2 = (1, W, A1)`, n = 1,000,
R = 1,000, `n_folds = 2` (`mc.py`). Truths by enumeration. Ratio = mean SE / MC SD.

| variant | ratio range over 13 parameters (blips, `ey_reference`, 4 levels, 3 contrasts) | coverage range | largest abs bias / MCSE |
| --- | --- | --- | --- |
| plain | 0.970 to 1.023 | 0.941 to 0.958 | 1.7 |
| known weights U(0.3, 2) | 0.943 to 1.026 | 0.938 to 0.958 | 1.9 |
| clusters of 5 with a shared effect (200 clusters) | 0.951 to 0.978 | 0.930 to 0.949 | 1.2 |
| `n_folds = 1` (GLM) | 0.994 to 1.047 | 0.943 to 0.961 | 1.5 |

`mc2.py` (R = 600, n = 1,500, `n_folds = 5`): three-level nodes (vector Jacobian), ratios 0.969
to 1.024; continuous doses with an interior static level, ratios 0.990 to 1.052, means on the
truth (1.42, 0.50, 0.00, 1.92). The feature term `w_i(phi_i - phibar)`, the `E_n[Z]` term and the
past-treatment product nuisances are all active in the first law, and its contrasts are calibrated.

### Implementer's flagged points

| point | finding |
| --- | --- |
| EconML transposed Jacobian blocks for categorical codings | confirmed. I regenerated the fixture with the scratch EconML venv (`-I`). Its installed distributions equal the `requirements.txt` pins exactly (plus `cleverly`; Python 3.13.16). The output is byte-identical to the committed `parity_fixture.json`. In the `categorical` case EconML's covariance equals the `block_transposed` sandwich to 2e-17. The coefficient SEs are low by 0.85% and 0.68% only. The cross-node covariance is wrong, so the contrast SE (theta_1[level 1] + theta_2[level 2]) is 0.1769 against the correct 0.1967, which is 10.1% low. The fixed-residual bootstrap gives 0.1956. The orientation does not rest on the generator's own "correct" sandwich: W3 (finite differences) passes on law K and M4 (the transpose) fails it |
| `n / (n - 1)` | not a defect. `make_estimate` uses the sample variance for every cleverly estimator. The parity tests apply the factor, and the page says so. Measured gaps after the factor: coefficients <= 3.3e-15, scalar covariances <= 4.5e-17 |
| `positivity_margin` replaces `g_bounds` | acceptable. The estimator inverts no probability, so it has nothing to truncate. The keyword is diagnostic only and documented as such. It is untested (MINOR-3) |
| Dockerfile pin, not built | the base digest `sha256:a1165e27...` exists on Docker Hub and is the current `python:3.13-slim-bookworm` digest (registry API check). The container was never built; see MINOR-4 |
| `CausalStudy` integration not done | the plan does not require it. The result breaks the assessment layer with a bare `TypeError`; see MINOR-10 |
| MINOR-1 future-investigations row not filed | confirmed; see MINOR-9 |

## BLOCKER

### BLOCKER-1. The plan's merge gate, a registered Python property study, does not exist

Plan 5.8: "Python property phases gate the merge", with the listed cells (S2, S3, K, C, H, P, M, L
calibration; N adaptive; weighted; clustered; expected-red L and V-base; model-check size on S2
and H; power on L). The branch has no study module, no manifest, no grid row. The technical page
says "No registered study exists yet ... The model check has no size or power cell".

Three consequences go beyond the missing evidence.

- `docs/technical-reference/index.md`, `evidence.md` and the technical page carry the label
  "Python property evidence, with comparator runs pending". `docs/development/method-benchmarking.md`
  (line 507) defines that label for a registered study whose comparator runs are pending. No study
  exists here, so the label overstates the evidence.
- X44 is removed from `docs/roadmap.md`. Nothing in the repo now tracks the study or the
  comparator phase.
- MAJOR-1 below shows that the model check needs exactly the size cells the study would have run.

Remediation. Register the study before merge, as plan 5.8 says, with a model-check size cell at
`n_folds = 2` and at the default 10 (MAJOR-1). If Eric decides in the thread to split the study
into a follow-up PR: keep an open roadmap row (or reinstate X44 with acceptance "registered
study"), and replace the label with "fast-tier evidence only; no registered study" in the three
pages.

## MAJOR

### MAJOR-1. The model check is anti-conservative at `n_folds = 2`, the fold count of every docs example

Law of `mc.py`, structural model correct, saturated-enough GLMs, R = 300 (`check.py`, `check2.py`).
Nominal level 5%, 3 contrasts.

| n | folds | rejection rate | MC SD of difference (3 contrasts) | mean SE of difference |
| --- | --- | --- | --- | --- |
| 1,000 | 1 | 1.3% | 0.012 / 0.018 / 0.021 | 0.013 / 0.018 / 0.020 |
| 1,000 | 2 | **16%** | 0.022 / 0.034 / 0.035 | 0.018 / 0.024 / 0.028 |
| 4,000 | 2 | **14%** | 0.0077 / 0.0108 / 0.0126 | 0.0064 / 0.0091 / 0.0103 |
| 1,000 | 5 | 2% | 0.014 / 0.021 / 0.023 | 0.015 / 0.020 / 0.024 |
| 1,000 | 10 | 1% | 0.013 / 0.019 / 0.022 | 0.014 / 0.020 / 0.023 |

Power is fine: with `phi = 1` on the same law (node-1 blip varies with W) the check rejects 97%.
Each estimator alone is calibrated at 2 folds (LTMLE SD 0.090 against SE 0.093, structural
above). The difference is a near-cancellation of two curves, so a 2-fold cross-fitting term that
the curve does not carry dominates it. The excess variance over the in-sample difference shrinks
roughly as 1/n (0.018 at n = 1,000, about 0.005 at n = 4,000), so it is a finite-sample term. At
n = 4,000 it still gives 14% size. The check is conservative in sample and at 5 and 10 folds
(1% to 2%).

The user guide and the technical page both run `check_model()` on an `n_folds=2` fit, and
`test_check_model_*` uses 2 and 3 folds.

Remediation. (a) Refuse `check_model` below 5 outer folds with `INVALID_DECLARATION` and say why,
or warn and report no p-value. (b) Change the docs examples to the default folds, or drop
`check_model()` from them. (c) Give the registered study size cells at 2, 5 and 10 folds and the
power cell on law L (BLOCKER-1). (d) State in the page that the check is conservative at the
default folds in this probe.

### MAJOR-2. The model-check statistic has no failing witness

These mutations of `check_model` (scratch plugin `mut/mutplug.py`, applied in every xdist
worker) leave all 67 tests green:

| mutation | result |
| --- | --- |
| difference curve -> structural curve only (`structonly`) | 67 passed |
| `chi2.sf(statistic, df=1)` for any number of contrasts (`df1`) | 67 passed |
| `cluster = None` in the check (`nocheckcluster`) | 67 passed |

`test_check_model_size_and_power_on_exact_population_limits` never calls `check_model`. It
checks structural contrasts against the truth only, so its name claims more than it tests.
`test_check_model_scope_and_rank_rule` asserts only that the statistic is finite and the p-value
lies in [0, 1].

Remediation. (a) On exact law L with `phi = 1`, `n_folds = 1` and saturated GLMs, call
`check_model()` and assert that `check.difference` equals the closed-form W4 gap (nonzero), and
that `check.nonparametric` equals the g-formula truth. (b) Recompute the covariance in the test
from `result[name].influence_curve - check.ltmle[name].influence_curve` with
`influence_covariance` and assert equality to `check.covariance`. Assert that it differs from the
structural-only covariance by a stated margin. (c) Assert `check.pvalue == chi2.sf(statistic, df=k)`
with k = 2 or more contrasts. (d) A clustered fit whose check covariance differs from the
unclustered one. (e) Rename the misnamed test.

### MAJOR-3. The cluster variance wiring has no failing witness

The mutation `cluster=data.cluster` -> `cluster=None` in `StructuralNestedMean._estimates`
(`nocluster`) leaves all 67 tests green. The only cluster-variance test compares a fit with one
unit per cluster against an unclustered fit. Under that comparison the two are equal whether or
not the code sums the curve within a cluster. The other clustered test checks the fold assignment
and the status. Plan MINOR-9 ships clusters ("cluster-summed curves"), and the docs claim them.

Remediation. Add a test on data with a strong shared cluster effect (for example 40 clusters of
10 and a cluster random intercept). Assert that each SE equals the square root of the cluster-summed
curve covariance computed by hand. Assert that it exceeds the unclustered SE by a stated factor.
The `simultaneous` bands with `cluster=` need the same witness.

## MINOR

1. **Learner routing fails on a binary outcome with a dose node.** Every non-binary target goes to
   `outcome_learner` as a regression. With a binary outcome a user passes a classifier.
   `roles.py`: `GLM(family="binomial")` raises "a binomial target must lie in [0, 1]", and
   sklearn `LogisticRegression` raises "Unknown label type: continuous". The same happens for a
   continuous covariate feature (`L_s * A_j`). No explicit learner pair can fit this design.
   Remediation: add a `regression_learner=` (default: the outcome learner, or a Super Learner), or
   refuse up front with `INVALID_DECLARATION` and name the fix. Document it in the nuisance table.
2. **Docs overstate the refusal tests.** The page and `scope-and-refusals.md` say W7 "pins the
   code of each refusal". These refusals have no test: repeated outcome, competing risk, held
   decision, declared mechanism, `check_model` on a continuous node, both `INFERENCE_GAP` branches
   of `check_model`, `reference=` with no regimen. The W4 row of the validation table names only
   the law-L test. Remediation: add the cases to W7 and name both W4 tests.
3. **`extreme_share` is untested.** Mutating `_extreme_share` to return 0.0 leaves the suite
   green. Remediation: one exact-law assertion on a law with a known extreme cell.
4. **Fixture provenance.** `parity_fixture.json` records `dockerfile_sha256`, and the README says
   "Run `./run_generator.sh`". The fixture was made in a venv, not in the container. I confirmed
   that the venv equals the pins and that it reproduces the fixture byte for byte, so the numbers
   are right. The record still implies a container run that never happened. Remediation: record
   the generation environment (Python version, "venv built from requirements.txt" or
   "container") in the fixture and the README, and build the container once before the
   comparator phase.
5. **Wrong test file named.** `tests/canonical/econml_dynamic_dml/README.md` and the generator
   docstring say `tests/unit/test_structural_nested_mean.py` reads the fixture and checks the
   generator hash. The file is `tests/unit/test_structural_econml_parity.py`.
6. **Orientation of Psi.** The page defines Psi_t with "one row per coding component and one
   column per feature" (consistent with `c(a)' Psi phi`). `result.blip(node)` returns `(p_t, d_t)`,
   one row per feature, which is Psi_t transposed. The user guide describes the returned shape
   correctly but does not say it is the transpose. The page also says psi_t = vec(Psi_t) "in the
   order of the result names". The names are emitted level-major and vec is feature-major, so the
   orders differ when a node has two or more levels and features. Remediation: say "`blip(node)`
   returns Psi_t transposed", and drop "in the order of the result names" or emit the names in vec
   order.
7. **Wording on the page.** "Three assumptions apply beyond those of `LTMLE`" lists sequential
   exchangeability, which `LTMLE` shares. Only the linear blip is extra, and the positivity form
   differs. Line 166 uses an undefined symbol `\bar w_i`; define it as `w_i / E_n[w]`.
8. **Robins (2004) in `index.md`.** The technical-basis cell cites "Robins (2004)". Plan section 0:
   Robins was not read, and cleverly cites the supplement, not Robins. The Sources table's "after
   Robins (2004)" relays section 7 and can stay. Remediation: drop Robins from the index cell.
9. **MINOR-1 of the plan review not done.** No future-investigations row for locally efficient
   (variance-weighted) g-estimation, and the page has no sentence that the unweighted g-estimator
   is not the semiparametric efficient estimator in the SNMM (plan 5, 5.9). Remediation: file the
   row in `docs/roadmap.md` "Future investigations" and add the sentence.
10. **Assessment layer.** `StructuralNestedMeanResult` declares `fitted_method = "snmm"` with the
    comment "the method identity the assessment layer reads". It declares no `assessment_family`, so
    `cleverly.assessment.assessment_capabilities(result)` raises a bare `TypeError`. Remediation:
    declare a family whose operations refuse with a reason code and a roadmap id (for `CausalStudy`
    and assessment integration), or fix the comment and file the row.
11. **Private override in `check_model`.** It replaces `LTMLE._folds` on the instance with a lambda.
    This works, and a test pins it, but it couples the check to a private method. Remediation:
    give `LTMLE` a `folds=` argument (or an internal constructor hook) and use it.

## Test blindness summary (priority 2)

| witness or control | can it fail when its component is wrong? |
| --- | --- |
| W1 exact laws S2, S3, K, C, H, P; product-nuisance lookup | yes. Independent g-formula enumeration (`expectation` with fixed variables) and per-cell nuisance lookup. Weights reach the nuisances (mutation "dropfirstwrong", nuisance weights removed, fails 4 tests) |
| W3 finite differences in the weights | yes for psi, mu0, levels and contrasts, including the `w_i` factor of the feature term (mutation "now" fails). The nuisances are held fixed, which is right for an orthogonal score |
| W4 laws P and L | yes. Closed-form limit asserted for the blip. The contrast is asserted only `> 0.05` from the truth on law L |
| W5 / M2 law M | yes. The test computes the M2 limit and asserts that it differs from 0.5 by more than 0.01 |
| M1, M3, M4, M5, M6, M7 | yes. Each asserts a nonzero gap computed from the law. M4 has the scalar-law blind control |
| W2 parity | yes for points and scalar covariances (nonzero guards present). Categorical covariance shows the transposition |
| W6 label | yes |
| model check statistic, covariance, df, clusters | **no** (MAJOR-2) |
| cluster-summed variance of the estimates | **no** (MAJOR-3) |
| `extreme_share` | **no** (MINOR-3) |
| several W7 refusals | **not present** (MINOR-2) |

## Docs (priority 4)

The technical page matches the code and plan section 7 on the model, the derivation (2.2 steps
1-5), the estimating equation, the remainder sentence, the curves, the status table, the label,
the inherited 20-cluster floor, the refusals, and the EconML numbers. Checked against the fixture:
the coefficient gap is at most 3.3e-15; the categorical contrast SEs are 0.1967 (cleverly), 0.1769
(EconML) and 0.1956 (bootstrap). Every paper locator is in section 7: supplement App A Assumptions 1
and 2, Lemma 6, Thm 8; arXiv Thm 4, Thm 8, Corollary 9. The X72 roadmap text states correctly that
the inference result is preprint-only. STE: no em dashes in the new text. The prose ledger test
passes. The numpydoc sections look correct (`name : type`; frozen-dataclass fields under
`Parameters`; `Examples` and `See Also` on `StructuralNestedMean`, `snmm` and the result). The
docs build showed no structural warning in the implementer's log. Findings: BLOCKER-1 (label),
MAJOR-1 (examples at 2 folds), MINOR-2, -6, -7, -8, -9.

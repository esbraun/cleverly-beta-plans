# X39 package code review (pre-PR)

Reviewer: Opus, 2026-10-16. Code: cleverly-tmle `claude/project-thread-qy2g99` at `a83b143a`
(up to date with `origin/main`). Scope: `git diff origin/main...HEAD -- src/` (12 files, +1,933)
and the unit tests that cover it. The study modules' scientific design is out of scope. Context:
`X39-se-design.md` rev 2.1, `X39-se-design-review.md`, `X39-plan.md` rev 4.4, `CLAUDE.md`.
Nothing in either repository was edited or committed except this file.

Scratch scripts and logs: `/tmp/claude-0/-home-claude/62609173-54a1-5c2d-a146-e152e5fcf5e0/scratchpad/`
(`fp_edge.py`, `checks2.py`, `checks2.log`, `subset.log`). Every run used `.venv/bin/python`,
`OMP_NUM_THREADS=1`, at most two worker processes.

Note: the worktree holds uncommitted edits to four docs files (`docs/roadmap.md`,
`docs/technical-reference/longitudinal-tmle.md`, `.../full-refit-bootstrap-and-derived-contrasts.md`,
`docs/user-guide/longitudinal.md`), apparently from a parallel session. `src/` is clean. This
review reads the committed `src/`.

## Verdict

**Fix, then open the PR.** Counts: **1 blocker, 2 major, 7 minor, 6 nit.**

The core is sound. The frequency-weighted fast path equals the materialized refit in every one of
the six cases the design review named, as far as this review probed (committed T1 plus new scratch
resamples: lost treatment levels, separation, continuous outcome with a data-derived scaler). The
BCa and sup-t formulas are right, the defaults move no committed study, and every BCa, bootstrap
band and SDR bootstrap prints `experimental`. The blocker is a red fast-suite test that came in
with the `origin/main` merge. The two majors are BCa accelerations computed on the wrong
curve: per row under cluster resampling, and with the wrong sign for a derived estimate under a
decreasing `transform=`. Both are confirmed by scratch runs.

Test runs at `a83b143a` (`subset.log`): 3,295 unit tests over every bootstrap, LTMLE, SDR,
longitudinal, support, assessment, inference, serialization, contract and few-cluster file,
**1 failed** (B1). A `-x` run of the full fast suite stopped at the same test after 576 passes. The
full fast suite (about 19,000 tests) was not run to completion at two workers.


## What was checked and holds

| item | evidence |
| --- | --- |
| fast path = materialized refit, row presence | every presence test reads `trained_on & present` (`frequency.py:490-523`); the preflights of the materialized fit that are skipped are all "for every row" checks (`preflight_known_mechanisms`, `_refuse_unidentified_regimens`) or skipped for declared nodes (`preflight_mechanism_support`). Scratch `fp_edge.py`: on m = 3, resamples that drop each level of `A2` fail on both paths; 6 random resamples agree to 4.4e-16 or fail on both with the same exception type |
| solver path / separation | `GLM` starts from zero, aliasing tolerance is relative (`glm.py:592-615`), separation raises on both paths; `QuasiBinomialGLM` starts from the weighted mean. The fluctuation score and its scale are both means over the same rows, so the relative tolerance is count invariant (`fluctuation/_score.py:71-86`) |
| frequency vs sampling weights | counts reach the learners and `_fluctuate_node` as weights; SE is the ddof-1 count-weighted variance over n (`frequency.py:471-486`); a weighted fit is ineligible. T1 compares SEs to 1e-10 |
| learner eligibility | class attribute or plain `LinearRegression` plus `supports_sample_weight` (`frequency.py:106-128`, `estimator.py:4985-5011`); cross-fitted and penalized fits take the materialized path (tested) |
| data-dependent transforms | scaler recomputed on `present` (`frequency.py:494-499`), matching `_SequentialEstimator._scaler`; continuous and mixed nodes ineligible. Scratch: continuous outcome, `q_bounds=None`, resamples without the largest outcomes: LTMLE and SDR agree to 1.0e-15 |
| RNG | `run_index_bootstrap` draws `_bootstrap_draw(n, None, default_rng(draw.sequence))` from the same spawned `SeedSequence` as `_BootstrapDesign.sample` (`bootstrap.py:117-136`, `:655-666`); `TestTheSameRowIndex` pins it |
| BCa formulas | $z_0 = \Phi^{-1}(\#\{\psi^*<\hat\psi\}/B)$, $\hat a = \sum D^3/(6(\sum D^2)^{3/2})$ (Efron's infinitesimal-jackknife acceleration), level map $\Phi(z_0 + (z_0+z_q)/(1-\hat a(z_0+z_q)))$, nan when all draws lie on one side or the denominator is not positive (`bootstrap.py:261-350`). One-sided limits use the two-sided map at $2\alpha$ |
| sup-t band | $T_b = \max_j \lvert\psi^*_{bj}-\hat\psi_j\rvert/SE^*_{bj}$ with the replicate's own plug-in SE; $c^*$ the $\lceil(1-\alpha)(B'+1)\rceil$-th order statistic over usable replicates; band $\hat\psi_j \pm c^*\widehat{SE}_j$ with the full-sample plug-in SE; skipped under a t reference (`bootstrap.py:379-466`, `estimator.py:4940-4960`). Replicate SE and full-sample SE are the same functional, so the cluster case studentizes consistently |
| failed resamples | `_run_draws` drops raising replicates, counts `n_failed`, BCa and band read the successes; contract violations escape the guard (`bootstrap.py:678-731`) |
| Edgeworth term | `q2` in `sparse.py:198-203` is twice Hall's studentized $q_2$, and the loss is $-\phi(z)q_2/n$, which is the two-sided term; sign convention positive = shortfall (design N2) |
| compatibility | default `bootstrap_interval="percentile"` keeps `np.quantile`; no committed study takes the fast path (`full_refit_bootstrap_properties` uses `CellMeans`, `known_mechanism_properties` is point TMLE); no migration, alias or `__setstate__` code in the diff |
| labels | no row in `_support_rows.py` lists `bootstrap_bca` or `bootstrap_band` (`TestSupport::test_no_row_lists_the_new_kinds`); BCa and bands get `experimental` with the row's reason; G01 percentile stays `supported`; SDR rows have engine `sdr`, so no SDR fit matches a `bootstrap` row; unclassified estimates are `experimental` (`_support.py:109`) |
| warning texts | cross-fitted text names X20 and does not mention `n_bootstrap`; hazard and isotonic fits get the unmeasured text (`sparse.py:313-374`, `estimator.py:4844-4862`) |

## Findings

### Blocker

**B1. The fast suite fails: `tests/unit/test_few_cluster_reference.py::TestNoSecondNormalQuantile::test_only_the_allowed_modules_read_a_quantile`.**
- Where: the guard (`tests/unit/test_few_cluster_reference.py:658-705`, from `origin/main`
  `73fbc41d`, merged in `4553b5ac`) allows `norm.ppf`/`norm.cdf` only in listed modules.
  `src/cleverly/inference/bootstrap.py:332-342` (BCa: three `norm.ppf`, one `norm.cdf`) and
  `src/cleverly/inference/sparse.py:196, 259` (Edgeworth `z`, influence-row `z0`) read normal
  quantiles and are not listed.
- Failure: CI's fast job is red on the PR. The guard exists so that every interval honours the
  Student t reference below 40 clusters.
- Fix: add both modules to `ALLOWED` with a reason ("the BCa level map of the bootstrap draws,
  not a Wald reference; a t-reference fit prints the bootstrap as a range" and "a diagnostic
  Edgeworth term and BCa bias correction, not an interval"). Confirm the BCa claim: under a t
  reference, `bootstrap_line` prints a range, and the band is skipped (`has_t_reference`). Then
  run the whole fast suite, which the branch has not done since the merge (progress note: "The full
  fast suite was not run").

### Major

**M1. Under cluster resampling the BCa acceleration (and `diagnostics.influence()`) reads the row curve, not the cluster curve.**
- Where: `src/cleverly/inference/results.py:681-690` (`attach_bootstrap`) and `:476-483`
  (`derived_bootstrap`) call `bca_acceleration(estimate.influence_curve)` whatever
  `bootstrap.resampling` is. `inference/sparse.py:244-268` computes Kish, skewness, kurtosis and
  `bca_acceleration` on rows too. Nothing refuses `bootstrap_interval="bca"` with `id=`
  (`longitudinal/estimator.py:4109-4118`).
- Failure: the infinitesimal-jackknife acceleration belongs to the resampled unit. With `id=`,
  the bootstrap draws clusters (`_BootstrapDesign`, `resampling="cluster"`), so $\hat a$ should be
  $\sum_c S_c^3 / (6(\sum_c S_c^2)^{3/2})$ with $S_c$ the cluster sums. Scratch `checks2.py` part C
  (K = 3, m = 2, 900 rows in 60 clusters of 15, B = 19): `ey_regimen[low]` row acceleration
  -0.0220 against cluster acceleration -0.0091; `ey_regimen[high]` -0.0380 against -0.0454. The
  row value is off by a factor of up to 2.4 in either direction, so the BCa limits move. In
  general the row value scales as $1/\sqrt n$ and the cluster value as $1/\sqrt G$. The label is
  `experimental`, but the interval is a different construction from the one named, which
  CLAUDE.md asks to refuse or fix rather than return silently. The same row unit makes
  `influence()` report a row Kish count for a clustered fit, while the warning is skipped there.
- Fix: in `attach_bootstrap` and `derived_bootstrap`, when `bootstrap.resampling == "cluster"`,
  take the acceleration of `np.bincount(codes, weights=curve)` over the fit's cluster codes
  (pass `result.data.cluster`). Do the same in `influence_row` for a clustered fit, and add a unit
  test: a clustered fixture whose row and cluster accelerations differ in sign or by 2x, with the
  mutation "row curve" failing. If the fix is deferred, refuse `"bca"` with clusters with a message
  that names the missing cluster acceleration.

**M2. A derived BCa interval under a decreasing `transform=` uses an acceleration of the wrong sign.**
- Where: `src/cleverly/inference/results.py:476-483` reads `derived.influence_curve`. With
  `transform=`, `smooth_contrast` stores `slope * curve` (`results.py:251-259`), the curve of
  $f(\psi)$, while the draws are values of `function`, on the scale of $\psi$. `Transform`
  explicitly allows a decreasing $f$ (`inference/delta.py:79-90`).
- Failure: scratch `checks2.py` part B, a BCa fit (B = 59) with `result.contrast(lambda x: x[0],
  [ey], transform=Transform("neg", ...))`: acceleration +0.0402 against -0.0402 without the
  transform. The upper limit moves from 0.8337 to 0.8832 for the same draws and estimate. An
  increasing transform only rescales the curve, so it is unaffected. The derived BCa path has no
  test at all: `derived_bootstrap(..., interval="bca")`, the "mix intervals" `ValueError` and the
  "needs the derived estimate" `ValueError` are unexercised (`grep bca tests/unit`).
- Fix: use `_reported_curve(derived)` (`results.py:265-289`), which undoes both the transform and
  the ratio log, as the curve for `bca_acceleration`. Add tests: `ratio()` and `contrast()` on a
  BCa fit equal a hand BCa of the derived draws, with the acceleration from the reported-scale
  curve; a decreasing transform leaves the BCa limits unchanged (mutation: the stored curve flips
  them); mixed intervals raise.

### Minor

**m1. The user-facing texts still say B = 399; rev 4.4 fixed B = 199, and the advice does not say BCa is experimental.**
- Where: `inference/sparse.py:313-316` ("Refit with n_bootstrap=399, bootstrap_interval='bca'"),
  `longitudinal/estimator.py:4113-4118` (`ValueError` "such as n_bootstrap=399"), `:5570-5575`
  (LTMLE docstring "399 replicates is the X39 study setting"), and the pinned match
  `tests/unit/test_sparse_influence.py:125`. The in-sample advice is also given to in-sample `SDR`
  and rule/policy fits, which no row measures (`bootstrap_measured=not hazard and not isotonic`,
  `estimator.py:4861`), against `warn_sparse_influence`'s own parameter text "Whether a registered
  study measures the bootstrap of this kind of in-sample fit" (`sparse.py:347-349`).
- Failure: a user follows the warning to a configuration the claims will not name, and reads
  an unmeasured interval as the remedy.
- Fix: say `n_bootstrap=199` (or "at least 199") in all three places and in the test; append
  "The BCa interval is experimental until a registered study measures it." to `_IN_SAMPLE_ADVICE`;
  fix the `bootstrap_measured` docstring to say what it decides (hazard or isotonic fits).

**m2. The order-statistic ranks are computed with an exact `floor`/`ceil` on a rounded level.**
- Where: `inference/bootstrap.py:288-297`; `studentized_critical_value` `:411`.
- Failure: at $z_0 = 0$, $\hat a = 0$, B = 199: `norm.cdf(norm.ppf(0.025)) * 200 = 4.999999999999996`,
  so the lower limit is the 4th order statistic, not the 5th (plan rev 4.4 disclosure 2 says 5th
  and 195th); B = 99 gives the 2nd for the 3rd. Real fits rarely land on the boundary
  ($z_0 = 0$ needs B even), so the effect is a one-rank asymmetry in edge cases, and the T2
  hand computation (`test_bootstrap_intervals.py:49-67`) copies the same arithmetic, so it cannot
  see it.
- Fix: round the product before `floor`/`ceil` (for example `math.floor(x + 1e-9)` and
  `math.ceil(x - 1e-9)`), and add a witness with $z_0 = 0$, $\hat a = 0$ that pins ranks 5 and 195
  at B = 199 against `np.sort`.

**m3. A percentile bootstrap fit suppresses `SparseInfluenceWarning`, although its printed primary interval is still Wald.**
- Where: `longitudinal/estimator.py:4847-4862` (`and not self.n_bootstrap`).
- Failure: `LTMLE(..., n_bootstrap=199)` on a sparse estimand prints the Wald `ci` first and the
  percentile interval, which the design itself says keeps the skew shortfall (SD 4.5,
  "reads like the percentile interval"); no warning fires.
- Fix: suppress only when `bootstrap_interval == "bca"`, or keep the warning and change its
  advice for a percentile fit.

**m4. `to_dict()`/`to_frame()` do not name the bootstrap interval.**
- Where: `inference/influence.py:1020-1028`.
- Failure: a BCa fit and a percentile fit export the same `bootstrap_ci_lower/upper` columns, so a
  saved frame cannot be read back to the interval it holds; the band is not exported at all.
- Fix: add `bootstrap_interval` (and, for BCa, `bootstrap_z0`, `bootstrap_acceleration`) to the
  row; consider a `bootstrap_band` frame.

**m5. T1 lacks a committed witness for case 5 (data-dependent transforms) and for continuous-node eligibility.**
- Where: `tests/unit/test_bootstrap_fast_path.py` uses only the binary-outcome law; no test fits a
  continuous outcome or a continuous treatment node through `_frequency_replicate`.
- Failure: a regression that reads the scaler from all distinct rows passes the suite. Scratch
  `checks2.py` part A shows the witness is cheap and sensitive: continuous outcome, resample
  without the three largest outcomes: fast path gap 4.9e-16; mutation (scaler from every
  distinct row) gap 9.6e-5.
- Fix: add that witness and its mutation, plus an eligibility test that a continuous or mixed
  treatment node returns `None` from `_frequency_replicate`.

**m6. Several BCa and band witnesses cannot see the slip they guard.**
- `test_sparse_influence.py:57-63`: the `bca_z0` witness sits at $z_0 = 0$ exactly (draws
  0.1..0.4, estimate 0.25), so a sign slip in `influence_row`'s $z_0$ passes. Use an asymmetric
  draw set.
- No end-to-end test checks that `attach_bootstrap(interval="bca")` passes each estimate's own
  `psi` and curve (for example the contrast curve `fit - base`): `TestSupport` checks labels only.
  Add a test comparing each estimate's summary to `bca_interval(draws, psi, bca_acceleration(curve))`,
  with a mutation that swaps the contrast curve's sign.
- `TestTheBootstrapBand::test_the_band_reads_the_replicate_standard_errors` checks $c^*$ only,
  not that the half-width uses the full-sample plug-in SE. Assert `bands[name] == psi ± c* SE`.
- No fit-level test covers the hazard and isotonic advice, or the suppression for a clustered or
  MSM fit (`estimator.py:4847-4862`).

**m7. `frequency_exact` is inherited by subclasses.**
- Where: `longitudinal/frequency.py:124` reads `getattr(type(learner), ...)`.
- Failure: a user subclass `class RidgeGLM(GLM)` that adds a penalty inherits `True` and takes
  the fast path, which is not exact for it (the design's own reason for the declaration).
  `LinearRegression` subclasses are excluded by `type(...) is`, so the two rules disagree.
- Fix: read the attribute from `type(learner).__dict__`, or document that a subclass must reset
  it, and test it.

### Nit

| # | where | nit |
| --- | --- | --- |
| n1 | `bootstrap.py:332`, `sparse.py:259` | $z_0$ counts ties as above the estimate; the common convention adds half the ties. Harmless for continuous draws |
| n2 | `influence.py:1155` | `BootstrapSummary.interval` is typed `str`; use `BootstrapInterval` |
| n3 | `sparse.py:331-352` | `warn_sparse_influence` has no `Warns` section; `influence.py:288-295` (`bootstrap_line`) and `:246-250` still say "percentile" for every interval |
| n4 | `estimator.py:4855` | `stacklevel=3` points into `study.py:4398` on the `CausalStudy` route (seen in `subset.log`) |
| n5 | `estimator.py:5013-5018` | the fast path falls back silently when the contributor order differs from `result.estimates`; a debug assertion would catch an ordering change that costs the speed-up |
| n6 | `estimator.py:4940-4960` | `simultaneous` defaults to `True`, so every `n_bootstrap` fit of LTMLE, SDR, IPSI, IPW or g-computation now computes and prints an experimental sup-t band; `run_all()` gains the `influence` item (battery 15 → 16). No committed study reads either. Worth one line in the PR description |

## Answers to the brief's checklist

| check | answer |
| --- | --- |
| fast path, six cases | exact to rounding; failure sets equal; separated `QuasiBinomialGLM` agrees to its tolerance only, as disclosed (`frequency.py:20-28`) |
| BCa formulas | correct (M2 is the derived-curve input, M1 the resampling unit, m2 the rank rounding) |
| sup-t studentization | correct |
| `n_failed` | correct; equal on both paths in T1 and in scratch |
| seeds | same `SeedSequence` spawn on both paths; `merge_equal_rows` uses a fixed projection |
| clustering | M1 |
| weights, censoring, MSM | weighted and MSM fits take the materialized path; censoring is in T1; the warning skips MSM |
| defaults move a committed study | no |
| migration or alias code | none |
| labels | BCa, the bootstrap band and every SDR bootstrap print `experimental`; no path claims `supported` without a row |
| warning threshold and text | 0.125 with $0.125^2 = 1/64$ (tested); cross-fitted text does not advise the bootstrap; m1, m3 |
| `influence()` numbers | correct for iid fits (Kish $= n/\hat\kappa$, raw kurtosis, Edgeworth term); row unit on clustered fits (M1) |
| docstrings | numpydoc form holds on the new public surface (`SparseInfluenceWarning`, `run_bootstrap`, `LTMLE`/`SDR` parameters, `LongitudinalResult.bootstrap_band`, `DiagnosticsFacade.influence` with an Example); `EXAMPLE_TARGETS` is unchanged and `test_documentation_api.py` passes; stale text in m1, n3 |


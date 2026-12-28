# X333 independent plan review

# Verdict — Return rev 4 for revision. Its own stopping condition is met.

**2 blockers · 5 major findings · 1 minor finding**

The distinction between an unidentified fold diagnostic and an unidentified targeting update is valuable. But R2 does not guarantee coding-invariant estimates from the actual estimator. I reproduced a failure with the iterative solver, positive weights, no separation, identical learner inputs and a design satisfying R2.

I would retain refusal for the affected cases until the numerical and repeated-split issues are resolved.

## Findings

### B1 — Blocker · The log-ratio estimate still depends on coding after the proposed fix

**Location** — Plan §§2, 2a.1, 2a.4, 3.3 and 4. `src/cleverly/estimators/targeting.py:1009–1033`.

**Breaking input** — 300 observations, five folds, seed 1. One fold has no rare observations. Each other fold has one rare control and five rare treated observations. The outcome is continuous, with \(Y=5+A(1+7V)+\epsilon\), bounded for fitting at `(0,20)`.

I implemented the proposed independent-column solve for the singular fold in memory, omitted that fold's projection, and normalized the modifier inside the outcome learner so its inputs were identical across codings. The treatment learner was constant.

Every fold satisfies R2. The observed outcome range was 1.4512–14.6587. Both projection and fluctuation reported convergence.

| Coding | Rare-value contrast | Plugin SE | Outer iterations by fold |
|---|---:|---:|---|
| 0/1 | 0.6364977617 | 0.0939697493 | 7, 24, 22, 37, 28 |
| 0/50,000 | 0.6364949851 | 0.0939697692 | 7, 13, 12, 20, 15 |
| 0/300,000 | 0.6364800110 | 0.0939700373 | 7, 11, 10, 17, 13 |

The largest point difference is **0.00001775**, approximately **28 times the proposed relative tolerance**. The whole-sample reciprocal condition number at the largest coding was `1.278e-10`, above the shipped `1e-10` cutoff.

The stopping calculation uses

\[
\frac{\|\beta_{\rm new}-\beta_{\rm old}\|_\infty}
{1+\|\beta_{\rm old}\|_\infty}.
\]

Changing units shrinks the coefficient changes without shrinking the corresponding changes in predictions. Independent columns in the singular fold cannot fix the stopping decisions in the other folds.

**Confidence — High.**

**Smallest fix** — Test convergence and stalling in fitted-linear-predictor space on relevant rows, including nonsingular folds. Add this example as a mandatory early challenge. Until it passes, apply §2a.4 and return to refusal for this route.

### B2 — Blocker · Repeated splits break the coding-invariance claim independently of rank

**Location** — Plan §§1–2, 2a.2 and 4. `src/cleverly/inference/influence.py:5494–5520`.

**Breaking input** — Difference projection, 300 observations, ten rare observations, data seed 42, split seed 1, five folds, five repeats, constant propensity. I omitted only the singular fold projections.

I compared the same physical point, the common feature level, under two equivalent bases.

| Coding | Reported intercept | Reported slope | Fitted value at original \(V=0\) |
|---|---:|---:|---:|
| \(V\) | 1.2342094624 | 0.6930840018 | 1.2342094624 |
| \(V+1\) | 0.5404618076 | 0.6930840018 | 1.2335458094 |

The difference is **0.000663653**, despite the slope agreeing to floating-point precision.

The library takes componentwise medians across splits. Generally,

\[
\operatorname{median}(b_0-b_1)+\operatorname{median}(b_1)
\ne\operatorname{median}(b_0).
\]

R2 cannot detect this. Testing the slope alone misses it. The same mathematical problem applies to transformations mixing MSM coefficients.

**Confidence — High.**

**Smallest fix** — Explicitly exclude repeated coefficient-vector aggregation from the invariance claim, or refuse the newly admitted repeated fits pending an equivariant aggregation design. Test the complete back-transformed vector and predictions at both original feature levels.

### M1 — Major · R2 is sufficient for structural prediction identification under its assumptions, but it does not characterize actual coding dependence

**Location** — Plan §§1 R2, 2 and 2a.

**Breaking input** — In-sample identity MSM with intercept, treatment, modifier and interaction. Repeat the following six rows 50 times.

| A | V | Y |
|---:|---:|---:|
| 0 | 0 | 4 |
| 0 | 0 | 6 |
| 0 | 1 | 4 |
| 0 | 1 | 6 |
| 1 | 0 | 4 |
| 1 | 0 | 6 |

Use a constant outcome regression and propensity.

The received-arm design has rank three. The predicted design has rank four. R2 refuses.

The shipped fits produced:

| Modifier | Coefficients, rounded |
|---|---|
| \(V\) | `[5, 0, 0, 0]` |
| \(V+1\) | `[5, 0, 0, 0]` |
| \(V+2\) | `[5, 0, 0, 0]` |

The largest spurious modifier coefficient was approximately `5.6e-15`. The initial regression already satisfies the score equations. The solver takes no substantive update in any coding.

The structural ambiguity is real. But the assertion that the reported estimate necessarily changes is false. Conversely, B1 and B2 give admitted designs where estimates do change.

**Confidence — High.**

**Smallest fix** — Describe R2 as a conservative, design-based guarantee of prediction identification under an attained, strictly convex loss in the fitted predictors. State explicitly that it can reject numerically invariant fits and cannot certify solver or aggregation invariance. Keep the conservative refusal if that is the intended product decision.

### M2 — Major · The registered-study exclusion overlooks pooled and in-sample MSM cells

**Location** — Plan §5. `tests/studies/projection_thin_cells.py:140–142,261,281,305–319,560–589` and `projection_thin_cells_law.py:46,155–166,303–331`.

**Breaking input** — The registered `projection-thin-cells` study contains `in_sample_msm_24`. Its law places the feature on exactly 24 rows and independently assigns treatment with probability 0.4. The fitted MSM includes the interaction.

The probability that all feature carriers receive one arm is

\[
0.6^{24}+0.4^{24}=4.73866\times10^{-6}.
\]

For 10,000 independent first attempts this gives a **4.63% probability of at least one affected attempt**.

Other exposed cells include:

| Registered cell | Rare rows | Single-arm probability per draw |
|---|---:|---:|
| `in_sample_msm_24` | 24 | \(4.74\times10^{-6}\) |
| `rows_msm` | 40 | \(1.34\times10^{-9}\) |
| `rows_logit` | 40 | \(1.34\times10^{-9}\) |
| `packed_msm` | 44 | \(1.73\times10^{-10}\) |
| `msm_boot` in `replicate-thin-projections` | 55 | \(6.29\times10^{-13}\) |

These are exposure probabilities, not observed changes to pinned results. The existing inference-withholding rules may already discard some such draws. Nevertheless, the registered runner distinguishes a withheld fit from a refusal, retries attempts, and classifies refusal messages. The proposed new message would currently be `unclassified` under `tests/studies/snmm_near_floor.py:406–428`.

I also checked registered conditional-contrast routes. Ordinary complete binary-treatment contrasts satisfy the structural span condition automatically. The multi-treatment and controlled-direct-effect studies require a separate support argument. Their much larger samples and continuous modifier make the corresponding failures substantially less plausible.

**Confidence — High** that exposed registered designs exist. **Unverified** whether a pinned replicate changes.

**Smallest fix** — Replace the blanket exclusion with a registered-cell impact audit. Check the relevant pinned design draws and attempted refits for R2/R3 before deciding on reruns. Include changes in refusal accounting, even where the eventual kept sample is unchanged.

### M3 — Major · The bootstrap can publish a severely selected interval

**Location** — Plan §§1 R4, 2a.1, 4 and 8. `src/cleverly/inference/bootstrap.py:340–390,915–948`.

**Breaking input** — The plan's admitted interaction fit losing 79% of its bootstrap draws.

With 1,000 requests, approximately 210 draws remain. Each endpoint of a nominal 95% percentile interval is then determined by roughly five surviving observations in its tail.

There is a more fundamental problem than Monte Carlo precision. Survival depends on having sufficient treatment-by-feature support. That support also affects the fitted coefficient and its variability. The retained bootstrap distribution conditions on a design event related to the quantity being estimated.

For an extreme example, the current summary code accepts two finite draws. With 998 failures and surviving estimates 1 and 3, it returns a nominal 95% percentile interval of **[1.05, 2.95]**.

Counting failures and warning about them does not establish coverage. Increasing the original number of requests cannot eliminate the selection.

**Confidence — High.**

**Smallest fix** — Withhold the ordinary bootstrap interval when substantial R2/R3 loss occurs, retaining the estimate, draws and failure counts. Record failures by reason. A route-specific safeguard is possible without changing unrelated bootstrap procedures. Any numerical threshold should be identified as a reporting policy pending calibration.

I would not approve the §8 recommendation as written.

### M4 — Major · The proposed implementation omits inherited and diagnostic routes

**Location** — Plan §§2a.2, 3 and 6.

Three concrete gaps remain.

| Route | Failure mechanism |
|---|---|
| `CTMLE` | `estimators/ctmle.py:3110–3141` overrides `_repeat_draws` with the existing signature. Passing the new `levels` keyword through the planned callers produces an unexpected-keyword `TypeError` unless the override is updated. CTMLE also has a supported conditional-projection route at lines 4599–4605. |
| Public `retarget` | `estimators/tmle.py:9237–9285` explicitly performs no preflight and accepts an intermediate level. Passing nuisance fits prepared for a supported level and retargeting a different, unsupported level invalidates the assumption that the requested update already passed R2. |
| Log-ratio fold diagnostics | `estimators/targeting.py:816–840` retains per-fold projection coefficients in `ProjectionFluctuation.folds`. `tmle.py:10749–10776` collects the records and reads their final traces. Omitting `cv_targeting.fold_estimates` alone leaves another exposed coefficient vector, and a skipped zero-mass fold needs defined trace handling. |

My zero-mass probe independently reproduced the log-ratio error, `DataError: the log ratio is undefined: both arms predict zero everywhere`, even after suppressing the fold report.

The ordinary difference and MSM targeting path also uses `_solve_by_fold` through `tmle.py:10498–10536`, outside `solve_with_projection`. A zero-mass policy confined to the latter does not implement the promised common behavior.

**Confidence — High** on the signature and diagnostic paths, **medium** on the practical reach of changed-level retargeting.

**Smallest fix** — Update the override and forwarding call, validate retarget requests against the actual level and design being used, and implement a common zero-mass fold path. Represent unidentified projection coefficients explicitly as unavailable across both diagnostic surfaces.

### M5 — Major · The proposed tests do not enforce the strongest claims

**Location** — Plan §§2a.4, 3.1 and 4.

Concrete defects that could pass the proposed gates include:

- **Numerical invariance.** The seed-0 examples pass while B1 fails. The income-scale test inspects fold reporting without requiring invariant targeted predictions and final estimates at that scale.
- **Repeated fits.** Checking a transformed slope passes B2 while the fitted function changes.
- **Bootstrap equivalence.** Equal positive `n_failed` values permit different replicates to survive at each coding. For example, success sets `{1,2}` and `{3,4}` both give two failures in four requests.
- **Rank boundaries.** An informative design spanning `(1,1)` and a predicted row `(1,1+10^-7)` differ in exact rank. The orthogonal residual is approximately `7.07e-8`, below the proposed `1e-6` tolerance under unit column scaling. A block may therefore pass despite a genuine missing direction. Relative versus absolute residual normalization is also unspecified.
- **MSM subset construction.** `msm.py:1319–1323,1667–1698` recomputes rank when producing a subset through `replace`. A scaled pre-check alone cannot make the subsequent unscaled constructor accept the fold.
- **Link coverage.** R3 requests “both links” while the plan covers identity, log and logit.

**Confidence — High.**

**Smallest fix** — Add mandatory failure controls using B1 and B2, compare the surviving bootstrap indices and matched draws, specify the scaled residual calculation and its boundary behavior, and exercise all three links. Test the actual MSM subset and downstream fold report after a scaled-pass/unscaled-fail example. Include direct tests for the routes in M4.

### m1 — Minor · The missing-fold probability argument needs sampling assumptions

**Location** — Plan §2, lines 66–72.

**Breaking input** — Five hundred observations in 50 clusters of ten, with feature prevalence 0.1 and complete within-cluster agreement. Split ten clusters into each of five folds.

The probability that a particular fold misses the feature is \(0.9^{10}=0.3487\). Using the row count gives \(0.9^{100}=0.0000266\).

The stated asymptotic argument works under appropriate independent sampling and increasing effective sample size. It does not follow from fixed marginal prevalence alone, especially for clustered data, fixed splits or feature-dependent sampling.

For log-ratio targeting, uniqueness at each fixed covariate also does not by itself prove convergence or uniqueness of the alternating fixed point.

**Confidence — High.**

**Smallest fix** — State the independent-unit and fold-size assumptions, require growing support in relevant cells, and distinguish conditional uniqueness of each update from convergence of the alternating procedure.

---

## Checks with no finding

| Check | Result |
|---|---|
| Basic feasibility of omitting an unidentified fold diagnostic | **No finding.** The stitched headline and whole-sample projection can be computed independently of that diagnostic. |
| Exact span argument for a fixed, finite, strictly convex fitted-predictor solve | **No finding.** Null-space directions invisible to the informative rows are invisible to the predicted rows exactly when the stated inclusion holds. |
| Difference projection, rare feature absent from a fold | **No finding.** My seed-0 probe reproduced `1.1823434458`, plugin SE `0.4951833647`, across the ordinary codings. |
| Identity MSM with supported nonempty folds | **No finding.** The corresponding result was `1.2178861872`, plugin SE `0.4493144189`. |
| Ordinary log-ratio example after independent-column reduction | **No finding.** Seed 1 gave `0.1129103221` across 0/1, 1/0 and 37.2/41.9. This confirms that the proposed local fix addresses the original example. |
| Full-rank unchanged control | **No finding.** Original and patched difference fits returned identical floating-point values in both controls. One pair was `0x1.07621bbbc7d70p-2` and `0x1.019769d91c1ddp-2` for estimate and plugin SE. |
| R3 motivation | **No finding.** Rank of an unweighted working model cannot establish identification of its observation-weighted projection. |
| Separate longitudinal and blip scope | **No finding** in the point-treatment changes reviewed. |
| Stated end of the row | **No finding on clarity.** Section 2a.4 supplies a decisive stopping result. B1 meets it, so the current direction should stop now. |

## What I could not verify

- No final implementation exists. My numerical checks used isolated in-memory modifications of the pinned library. They establish counterexamples to the specified design, not the behavior of future code.
- I did not run registered studies, test suites, coverage simulations or a sweep of registered seeds. Registered-study exposure is established analytically. Actual affected pinned attempts remain unverified.
- I did not independently reproduce the plan's 3,000-draw diagnostic, its 400-fold-draw refusal rates, or its bootstrap loss percentages.
- I did not execute every dose, clustered, sensitivity, delete-one, replicate-weight, saved-result or plotting route. The route findings above distinguish source inspection from executed probes.
- No defensible bootstrap failure threshold can be calibrated from these short probes.

## Commits reviewed

| Repository | Commit |
|---|---|
| `cleverly-tmle` | `0c2e4d0b10d18cfe5c62e57d4531848690a5d936` |
| `cleverly-beta-plans` | `cd4b7e3ca2106e69c57b52cd621bf16bd26d909b` |

The plan checkout matched the requested commit for the permitted paths. I read rev 4, `scope.md` and the five evidence scripts. I opened no other file in the plan row.

## Commands and tools

**Complete shell command transcript** — `commands.txt` (scratch, not kept). It contains the setup, source queries, Python probe bodies, intermediate failed attempts, corrections and verification commands. Repository account components are redacted.

The probe scripts were scratch files and are not kept:

| File | Purpose |
|---|---|
| `p.py` | Independent-column feasibility and unchanged controls |
| `l.py` | Log-ratio projection isolation |
| `s.py` | Declared stopping-rule probe |
| `b.py` | Large-scale modifier probe |
| `c.py` | Unequal rare-arm counts |
| `f.py` | Identical learner inputs across codings |
| `r.py` | Repeat aggregation, conservative refusal and study probabilities |
| `z.py` | Zero-weight fold probe |

The full command and tool inventory was `bash`, `stty`, `export`, `cd`, `pwd`, `git clone`, `git sparse-checkout init`, `git checkout`, `git rev-parse`, `git diff`, `printf`, `echo`, `wc`, `ls`, `cat`, `df`, `which`, `rg`, `grep`, `head`, `tail`, `sed`, `history`, `pip install` and `python` including `python -m pip install`. The missing dependencies were `narwhals` and `cloudpickle`, installed into scratch.

One persistent shell was used throughout, through `exec_command` and `write_stdin`. No app, connector, browser, `gh`, delegated reviewer, test suite or registered study was used. Nothing was pushed or posted. All created files were scratch.

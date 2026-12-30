# X369 independent plan review, second round

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

**Stop** under §2a.4. The variance limit fails under the stated conditions. Resolve the refusal decision in `plan.md:158` before implementing. Holding the realized policies still makes sense for the stated target.

**2 blockers · 2 major · 2 minor**

## Round one

| Finding | Status |
|---|---|
| 1. Finite-sample factor | Closed. The illustration now has the right scope. |
| 2. Shared holding code | Closed. The remaining shared split helper is a separate issue. |
| 3. Coverage near ties | Not closed. The new comparison with default fails in a second design. |
| 4. Unconverged deletions | Not closed. X393 tracks it, but shipping order still matters. |
| 5. Joint expansion | Not closed. The products are present. Centring and sufficient conditions remain unresolved. |
| 6. Routes and caller | Closed for the original omissions. Additional qualifications follow below. |

## Findings

### Blocker · Vanishing mass does not ensure consistent variance

§§2.3, 2a.4 · `plan.md:57-73,158` · High confidence

Take two folds of (J+1)/2 and (J−1)/2 clusters. Each independent cluster has a Bernoulli(.2) value X shared by its rows. Give one cluster weight √J and all others 1. A constant fitted identity policy, known randomized treatment, no censoring and intercept targeting suffice. The row curve X−.2 is fixed and bounded, B is zero and the interior solve is regular with probability tending to one.

In a fold of mass T and count m, the exact deletion is w(mean−X)/[2(T−w)]. Using 2T(m−1)/m as denominator costs O(J⁻¹) for the heavy cluster and O(J⁻²) for each light one. Thus (e) holds. Maximum mass share vanishes. Yet J times true variance tends to .32 and J times jackknife variance approaches .16+(Xheavy−.2)². Grand centring costs o(1) on this scale. The variance ratio tends to **.625 with probability .8 and 2.5 with probability .2**.

`mass.py`, seed 369, 100,000 exact binomial draws per size, gave conditional mean ratios (.675, 2.379), (.629, 2.485), (.625, 2.499) at J=101, 10001, 1000001. Replacing √J by 2 gave (.983, 1.124), (1.000, 1.001), (1, 1). This checks the assumption without recommending weight trimming. At 100 clusters a site ten times typical size with strong within-site correlation poses this risk. Prevalence is unknown.

Require representative independent clusters, exogenous folds with positive limiting proportions and a law of large numbers for squared **cluster** contributions, training scores included. For bounded cluster means at unit average mass, impose Σw²=O(J) and max w²/Σw²→0. If (c) intends weighted cluster convergence, specify this control explicitly. Ordinary grouped draws balance counts within one (`crossfit.py:1359-1366`). They do not enforce variance balance.

### Blocker · The default can cover better at a tie

§§1, 2a.3, 7, 9 · `plan.md:26,137-154,198-200,223` · High confidence for these designs

`probes/ties.py:13` omits the default cluster multiplier √[J/(J−1)]. `default.py`, seed 369, verified ratios 1.017095 and 1.005038 against actual fits. In the balanced normal design held SE divided by corrected default SE is exactly (J−1)/(J−5). Coverage ordering follows automatically.

`price.py` and corrected `cv3.py` used 100,000 paired draws per cell, seeds (9369,J,100h), h=effect×√J. Coverage Monte Carlo SE was at most .0011. The last column gives main and held mean SE divided by error SD.

| J | h | Default | Main | Held | SE/SD |
|---:|---:|---:|---:|---:|---:|
|30|0|.871|.964|.926|1.64 / .88|
|30|1|.881|.967|.930|1.59 / .90|
|30|2|.904|.972|.944|1.47 / .98|
|30|3|.921|.973|.955|1.28 / 1.03|
|30|4|.928|.970|.961|1.14 / 1.06|
|30|6|.931|.965|.964|1.07 / 1.07|
|100|0|.886|.942|.903|1.74 / .84|
|100|1|.897|.948|.912|1.68 / .87|
|100|2|.917|.957|.929|1.50 / .93|
|100|3|.934|.962|.943|1.28 / .99|
|100|4|.941|.958|.950|1.10 / 1.01|
|100|6|.943|.953|.953|1.02 / 1.02|

At a tie main alone covered 3.79% and 3.90%, held alone about .01% each. Extra width buys real coverage. At 100 the median main SE/SD was only 1.10. The mean alone cannot explain calibration. At equal values the target jump is zero.

`projection.py` varies the cited `q.py` design. Each cluster has ten subjects per covariate level, treatment probabilities (.35,.65), outcome probabilities (.05,.90) plus a treated increment, estimated training-cell propensities and an outcome intercept. Choose the higher training standardized mean and recompute weighted fold means on deletion. With 20,000 paired draws per cell, seeds (369,J,100×increment), default/main/held coverage was

| J | 0 | .03 | .06 |
|---:|---:|---:|---:|
|30|.942/.978/.950|.961/.984/.966|.987/.983/.976|
|100|.951/.957/.926|.988/.968/.959|.996/.957/.957|

At 100 and a tie, default beat held by **.0241** (paired Monte Carlo SE .00161). Error SD was .01306 and mean SEs .01325/.02941/.01153. Estimating treatment removes variation the default retains. This applies when a strong outcome predictor enters only the treatment model. Usage frequency is unknown. The milder (.1,.7) version in `score.py` also reversed ordering at 100 (.9162 versus .9114).

Limit the dominance claim to the normal example, add the second design and drop the three-SE threshold. Section 1 quantifies a loss. The proposed user warning should say upgrading can narrow intervals and cost about four coverage points in the example. Comparing fixed policies answers a different question.

### Major · Population and deletion scores are conflated

§2.3 · `plan.md:65-73` · High confidence

Differentiating the fold ratio and training equations gives the error contribution for i in u

`[(Aᵢ−ψᵤ wᵢ)/(mᵤ E w) + Σᵥ≠ᵤ Bᵥ Sᵥᵢ/(J−mᵥ)] / V`.

A includes the targeting residual. S is the negative inverse training Jacobian times the population score. Use deterministic limits before squaring the whole expression. For deletions use empirical scores centred at the fitted equations, the fitted fold value and denominator Tᵤ−wᵢ.

The fold-centred D in `sequential.py:5653-5685` sums to zero. With B=0 the proposed error sum would vanish in every mean calculation, even for independent identically distributed unit-mass data with variance σ². Population centring restores σ²/30 at 30 clusters. Empirical centring works for second moments.

(a) permits mᵤ≈√J. An L₂ difference of J⁻¹⁄⁸ can then have held-out average of order J⁻³⁄⁸. (b) gives local differentiation with regularity, without guaranteeing uniform remainders. (c) needs stable training influences too. (d) removes outcome scores by orthogonality and is stronger than necessary for fixed policies. (e) suffices for deletion errors given the leading variance order. Require a separate full-fit linearization with negligible drift. The learner gate (`cluster_jackknife.py:346-370`) cannot establish specification, inactive bounds, convergence or policy stability.

### Major · Silent nonconvergence persists

§§1, 2a.2 · `plan.md:33,121` · High confidence for this setting

`convergence.py` and `counts.py` paired 60 seeds (369–428), 20 clusters of eight, binary outcomes, two folds and the higher training arm mean. Default targeting gave 0/1,200 bad deletions on each version. With `step_bound=.1, max_iter=5`, 36 full fits converged. Main silently counted 129/720 unconverged deletions in 25 fits and held counted 105/720 in 20 fits. All 24 discordant flags were main-only. Both recorded zero failures.

`retry.py` kept the bound and raised the limit to 20. At seed 375 held went from ten bad deletions to zero and SE .04626 to .04405. At 386 it went from four to zero and .05080 to .04210. Default risk looked low here. The reduction under short bounded walks gives no general ordering. Keep X393 separate but ship its check first or temporarily withhold affected intervals at `estimator.py:8316-8330`.

### Minor · T1 shares the fold restriction

§4 · `plan.md:177` · High confidence

`oracle5.py` ran `probes/oracle.py` with seed 3. Maximum gaps were 0 for held, 1.1759 first fold everywhere, .4392 reversed, .7270 other regimen and .2278 swapping slots 0 and 1. Swapped visits failed all 20 deletions.

`shared.py` exchanged labels 0 and 1 in both callers of `cluster_jackknife.py:461-481`. T1 passed with SEs (.1921, .2073, .2689) instead of (.1578, .2073, .2270). Restoring one caller exposed a .227794 gap. This hypothetical regression is absent today. Assert the hand split equals `folds.assignment[keep]`.

### Minor · Route and output wording

§§2a.2, 7, 9 · `plan.md:115-127,198,223` · High confidence

`paths.py`, seed 3, also reached repeated non-absorbing outcomes, four calls and SEs .0614/.1594. Add that route. Both replicate designs conflict with jackknife before the one-fold check (`estimator.py:8015-8031`). Limit “withholds” to disqualifying statuses (`cluster_jackknife.py:629-665`). `influence.py:3902-3908` shows both SEs and one interval. The default can have a different first-order variance under (d).

Scope “no vector” in `inference.md:2697-2706` to point fits, distinguish learned regimens from fitted policies and qualify “before any learner” for the split check.

## Checks with no finding

- The joint products, equal-mass expected variance factor and removal of the width guarantee are sound. The independent holding comparison and direct covariance matched exactly.
- `paths.py` matched serial deletion values for the study and two threads. Zero weight left 23 deletions. A singleton split ran four steps before refusal. Held baseline, two horizons and competing causes each worked.
- `roundtrip.py`, seed 8, reproduced the vector contrast SE .104530 after serialization, empty held state, six fresh calls and identical covariance. Source checks supported the placebo caller, preview count, point, hazard, tuned-cap and engine exclusions, and simulated-confounding replay.

## Limits

The coverage experiments simulate fold formulas. Only the default calibration and route checks used library fits for those comparisons. I did not run a process-based parallel fit, suite or registered study. Sparse checkout omitted `replicates.parquet` and `property-replicates.parquet` under both `tests/canonical/few_cluster_floor_ltmle` and `tests/canonical/mtp_tuning_extensions`, plus the former's `pilot.csv.gz`, `pilot-raw-rows.csv.gz` and `property-failure-witnesses.parquet`. I could not audit those raw records. Both tracked status checks were clean. Git warned about an inaccessible global ignore file.

## Commands

Relative names below. Python used bytecode disabled, one BLAS/OpenMP thread and absolute source roots in the order `tmle/src`, `tmle`, with `scratch/src` prepended for held.

- `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`, `git -C plans diff -U0 fd75a8923e853d5eac50bf74ac4ef0baff9fa01b HEAD -- rows/X369/plan.md`
- `Get-Content`, `Select-String`, `rg -n`, `git -C tmle ls-files -t`
- `Copy-Item tmle/src scratch/src -Recurse`, `git apply --directory=scratch plans/rows/X369/probes/held.patch`
- `& ./scratch/mass.ps1` followed by exact `mass.py`. Ran `env/Scripts/python.exe scratch/<script>` for `price.py`, `cv3.py`, `default.py`, `score.py`, `projection.py`, `convergence.py main`, `convergence.py held`, `counts.py`, `retry.py retry`, `oracle5.py`, `shared.py`, `paths.py`, `roundtrip.py`.
- `git -C plans status --short --untracked-files=no`, `git -C tmle status --short --untracked-files=no`

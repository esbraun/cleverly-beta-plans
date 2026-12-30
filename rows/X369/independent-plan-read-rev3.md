# X369 closing read of plan rev 3

Scripts and outputs: [evidence-review/rev3](evidence-review/rev3/). The report calls that folder `scratch`.

**Verdict — the hold cannot be cleared. Park X369 for the owner.**

- **First blocker, not closed.** The heavy-cluster example is excluded, but §2.3 still permits a split for which the variance limit is wrong.
- **Second blocker, closed.** The claim that held beats the default is gone throughout, including tests and docs. A separate claim about covariate selection needs narrowing.
- **1 blocker · 1 major · 3 minor.** High confidence in the calculations and code paths. Frequencies below apply to the stated designs.

## 1. Variance limit

**Blocker · §2.3 · `plan.md:66–81` · The split can couple clusters.**

Differentiating the fold ratio gives `(Aᵢ − ψᵤwᵢ)/(V mᵤ E w)`. Differentiating each training equation adds `Bᵥ Sᵥᵢ/[V(J−mᵥ)]` for every other fold. Sum these within cluster to get Lᵢ. Deletion has the opposite sign, fitted scores and empirical centring. Grand centring subtracts `(Σ L̂ᵢ)²/J` from the sum of fitted squares. With independent allocation, regular finite moments, nondegenerate variance of order 1/J and mean-square accuracy of the fitted contributions, centring and the squared remainders are negligible. Then (b) recovers Σ E Lᵢ², including within-cluster products. **It does not control cross-cluster covariance.**

In `split.py` → `split.txt` (seed 369), independent clusters have fair baseline signs W, unit mass and cluster mean W under a constant identity policy. Assign the nearest quarter of each sign to the small fold, the rest to the large fold, keeping sizes J/4 and 3J/4. The split reads only W. Both folds are representative. Treatment is randomized, the nuisance term vanishes, the policy settles and the mean expansion is exact. In a fold of size m, Lᵢ = Wᵢ/(2m). The squares sum exactly to 4/(3J), with vanishing maximum share. The deletion is (fold mean − Wᵢ)/[2(m−1)], with zero remainder.

Both fold means equal the grand mean up to O(1/J). True variance approaches 1/J while jackknife variance approaches 4/(3J) to first order. Across 50,000 draws at J=400 and 4,000, the ratios were 1.347 and 1.324, outside 10% in every draw. At J=40 the formula, main and held all gave SE .179107 (`fits.py` → `fits-main.txt`, `fits-patch.txt`).

**Smallest fix tested.** Require allocation independent of cluster measurements in (a), as in the ordinary grouped draw (`learners/crossfit.py:1364–69`). At the same unequal shares the ratios became 1.004 and .998. This failure needs a custom split, reachable through `refit(frozen_folds=...)` (`longitudinal/estimator.py:11972–12008`). It does not implicate the default split.

**No finding on the old example.** `mass.py` → `mass.txt` reproduced .6254/2.4985 for one √J mass at J=1,000,001 and 1.000/1.000 for mass 2. With k clusters of mass √(J/k) in one fold at J=1,000,000, the variance ratio’s SD was .374 for k=4 outside (b), versus .023 for k=1,000 inside. Main and held use the same arithmetic for a constant step.

**Minor · §2.3 · `plan.md:72` · The weight shortcut needs a variance scale.** With equal masses and bounded Bernoulli(1/J) outcomes, 36.45% of 50,000 samples at J=10,000 had no event (`mass.txt`). Both weight checks pass while the squared-contribution ratio tends to zero on that event. Require nondegenerate variance and training-score moment control or omit the shortcut. This sparse sequence fails (b) itself. I found no hidden exclusion of ordinary fixed-rate, regular designs. Correct treatment and censoring models, inactive bounds, smooth learners and policy stability are explicit restrictions.

## 2. Coverage at a tie

**No finding on the amended comparison.** `tables.py` → `tables.txt` reran `cv3.py` and `projection.py`. The quoted rows agree to rounding. At 100 clusters the default/main/held coverages were .8863/.9416/.9027 and .9505/.95715/.9264. The 300-cluster row and independent-covariate rows match `output-ties.txt` and `output-own-choice.txt`. Sections 1, 2a.3, 4 and 7 make no general ranking.

Holding the realized target is defensible. Rechoosing adds variation that can buy coverage but does not estimate the missing dependence. The guide plainly warns of coverage below 90%. I would also say that upgrading can narrow intervals and cost coverage, giving the library example below.

**Major · §§1, 2.4, 2a.3 · `plan.md:31,97,167–191` · A covariate-only choice can also lose coverage.**

In `choice.py` → `choice.txt` (seed family 369), each cluster supplies both arms ±W + .2E for independent standard normals W and E. Choose the positive arm when training mean W is positive. Neither outcome is read. Both values are zero. Across 20,000 five-fold samples, main/held coverage was .928/.873 at 100 clusters and .911/.868 at 300. At 100, mean SE/spread was 1.93/.73. On a 40-cluster draw the formulas matched actual main and held SEs .270838 and .208075 (`note.py` → `note-main.txt`, `note-patch.txt`).

**Smallest fix tested.** Limit the favorable claim to the examples where selection is independent of estimation error. Changing only the selector to an independent covariate gave .978/.951 and .973/.949. Warn that a cutoff on an effect modifier can couple errors even without reading outcomes. Its real-world prevalence is unknown.

At 100, folds disagreed about 47% of the time in both designs. Withholding then left .909 coverage among agreements in the linked design. Widening 25% on disagreement gave .923 there and .968 under independence. Neither alternative reliably restores nominal coverage.

## 3. Label and reason

**No finding on the label.** Of 423 registered rows, none listed jackknife and only continuous treatments listed fitted policies. Main and both patches together gave `experimental` for fitted means and contrasts under both variances. The longitudinal key uses `_support.py:3238–43,3342–58`. The citations at `plan.md:27` point to the point-fit key.

**Minor · §§1, 3.6, T8 · `plan.md:27,205,223` · The reason cannot reach every route as written.** Neither patch implements the note. I simulated the proposed key check with a marker in `note.py`. It reached the fixed sibling too, since the flag describes the whole fit. Public refits skipped it and read “This estimate was built outside a classified fit” (`longitudinal/estimator.py:9178–80,11910–18,6889–92`). Test both cases. Scope the note to classified intervals and identify affected contributors, or explicitly qualify a shared note. Say coverage *can* fall and 87–95% are selected examples, not bounds.

## 4. Declared library fits

**No finding.** `528cae5d` at 09:29 UTC is an ancestor of the first sample commit `9e18f40b` at 10:36 UTC. The declaration, generator and pre-existing held patch were unchanged. `cells.py` → `cells.txt` checked all 82 parts, seed ranges, sizes, finite values and shared errors, reference degrees of freedom and default SEs. It ran `read_library.py` with Windows glob separators normalized. All 16 rows matched `output-library-ties.txt`. All four prespecified cells passed the coverage and SE limits with zero failures. Both unrestricted laws were reported.

| Choice | Clusters | Held covered | Coverage | Monte Carlo SE |
|---|---:|---:|---:|---:|
| Covariate, same or apart | 30 | 959/1,000 | .9590 | .00627 |
| Covariate, same or apart | 100 | 575/600 | .9583 | .00816 |
| Outcome | 30 | 462/500 | .9240 | .01185 |
| Outcome | 100 | 268/300 | .8933 | .01782 |

The first two laws share draws. The modified law gave .9540 and .9433. Main’s outcome result at 100 was 96/100, MC SE .01960. On those same 100 draws held covered 87/100, a paired loss of .090 ± .0286 MC SE (`summary.txt`). The stated .960 to .893 uses different denominators.

## 5. Convergence

**No finding on the patch or warning.** The whole-result flag covers every fit and draw (`longitudinal/estimator.py:3756–58`). Returning no refit fails every estimate reading it (`inference/cluster_jackknife.py:750–60`). Seed 375 reproduced T7’s ten named failures out of 20 with a converged full fit (`short-patch.txt`). The warning accurately lists possible causes and the failure record gives the specific one.

**Minor · §§1, 3.5, T7 · `plan.md:22,204,222` · Explain the fit-wide cost and qualify “without a word.”**

- **Static alone.** No flagged refit in 300 default-targeting fits at 10 or 16 clusters, 5% or 15% events, eight rows per cluster. Sixteen already had out-of-range status (`rare.py` → `rare-main.txt`). With a deliberately tuned step bound, seed 391 had one deletion score of 3.71 × 10⁻⁹. Main SE .082199043047 became withheld. One more iteration restored .082199043169 (`edge.py` → `edge-main.txt`, `edge-patch.txt`). At bound .1 and three iterations, seed 377 instead moved from .08192 to .09110 on retry (`cap.py`, `cap-main.txt`, `cap-patch.txt`).
- **Fitted alone.** Main already rejected separated estimates. At 10 clusters with 8% events and 16 with 5%, 45/66 and 26/39 converged full fits had flagged deletions. Main withheld all 71 (`stress.py` → `stress-main.txt`).
- **Mixed fit.** With default targeting, ten clusters and 8% events, 35/50 full fits converged. Main showed 26 fixed-arm intervals. The patch lost 16, including 11 with one flagged refit. At seed 378, deletion 2 had relative score 5.34 × 10⁻¹³. The fixed arm’s SE was .03391855. Fitting it alone recovered all 16 affected SEs and deletion vectors exactly. Another 13 intervals disappeared among 15 unconverged full fits (`mixed.py` → `mixed-main.txt`, `mixed-patch.txt`, `summary.txt`).

Keep the conservative check. Explain that one regimen can suppress another’s interval and that some failures already withhold today. A tiny score can reflect separation. Numerical agreement establishes stability, not 95% coverage.

## Limits and commands

Git establishes commit order, not remote push time or actual execution time. Sample files cannot authenticate the generating executable. No requested probe was missing. The lean checkout omits `tests/canonical/few_cluster_floor_ltmle/{pilot-raw-rows.csv.gz,pilot.csv.gz,property-failure-witnesses.parquet,property-replicates.parquet,replicates.parquet}`, so I could not check full-study frequencies. I ran no suite or registered study. Both worktrees remained clean.

The command list uses repository-relative names and groups paired variants.

- `git -C {plans,tmle} rev-parse HEAD`, `git -C plans diff 9c01f7f2 ba92594b -- rows/X369/plan.md`, `git -C plans log -- rows/X369`, `git -C plans show --stat 528cae5d`, `git -C plans merge-base --is-ancestor 528cae5d 9e18f40b`, path-specific `git log`, `git diff 528cae5d HEAD`, `git ls-files -t`, `git --no-optional-locks status --short`.
- `Get-Content`, `Select-String`, `rg -n`, `Get-ChildItem`, `Group-Object` and `Measure-Object` on the specified reviews, plan, probes, source and scratch outputs.
- `Copy-Item` for the two longitudinal modules, then `git apply --directory=scratch plans/rows/X369/probes/{held,converge}.patch` in order. `patched.py` loaded the scratch copies.
- `env/Scripts/python.exe scratch/{cells,split,choice,mass,tables,summary}.py`, `rare.py 100 main`, `stress.py main`, `mixed.py {main,patch} 50`, `{fits,note,short,cap,edge}.py {main,patch}` with the same interpreter, absolute `tmle/src` and `tmle` first on `PYTHONPATH`, bytecode disabled and one numerical thread.

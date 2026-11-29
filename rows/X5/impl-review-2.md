# X5 implementation review 2 (remediation commit dceb09a on 7e586ae)

Verdict: merge after fixes. The two nits are wording only, and no re-review is needed.

Counts: 0 blockers, 0 majors, 0 minors, 2 nits.

## Verified, no finding

- **Major 1 (P_n D = 0 off the truth).** `test_the_targeted_influence_curve_is_centred_off_the_truth` runs the in-sample fits `qb`, `gb` and `hb`. It first asserts that a tilt moves (max |coef| above 1e-3), then asserts that every block and effect has |mean IC| below 1e-10.
  - I applied X1 (`tilted.q` → `view.q`) to a scratch copy of the source. The test fails on `qb`, the only one of the three fits with a moving q tilt, and that is enough.
  - X2 (`b_tilde_obs` → `b_obs`) fails it on all three fits.
  - The shipped code passes.
  - The two `_uncentred` control tests keep the mutations as standing controls.
- **Major 2 (planned_fits u count).** The u row counts `len({treated for treated, _ in blocks})`, which is 2. It matches `fit_fold`'s `sorted(set(treated_levels))`.
  - The test still fails when it should. It compares the plan against counts read from the fit's own record (`nuisance.models[j].u` and `targeting.folds_v`), and it also pins `made == 10`.
  - I reverted the u row to `times=1` in a scratch copy, and the test fails (8 against 10).
- **Major 3 (MediationData repr).** `repr=False` is set, and the repr is the inherited one line (`CausalData(n=400, family='binomial', covariates=1, P(A=1)=0.475)`). `test_summary_coverage.py` passes.
- **Minor 1 (fold dependency).** Y, M1 and M2 now change on V_0.
  - Fold 0's `du` is bitwise equal in both the pinned run and the unpinned run. u's design is (A, W) and its target is fold 0's b on T_0, so neither reads the changed rows.
  - The unpinned control moves v_0 by more than 1e-6.
  - In the u mutation, the u fitted on every row reads b at the changed M on V_0, so `assert_array_equal` fails. This is the right witness for the u half.
- **Minor 2 (damping witness, shift 4).** I fitted shifts 1 to 6 and -2 to -4 with the line search replaced by full steps (`if True:`).
  - Shifts 1, 2, 3 and -2 are solved. Shifts 4, 5, 6, -3 and -4 refuse "the q, final q score(s) were not solved" (relative score about 0.58).
  - The shipped code solves all of them, with relative scores below 2e-14.
  - So 4 is the smallest positive integer shift at which the witness can fail, as the docstring says. Taking 4 instead of the plan's 2 is correct on its merits: on this law the plan's 2 could not distinguish damped from undamped steps, and the witness exists to make that distinction.
- **Minor 3 (citations).** The IPSI gap cites Hejazi, van der Laan, Rudolph and Díaz (2023). The authors and their order match `sources.md` [2]. The identification step cites arXiv:1912.09936v2, Sections 2-4. No "Biometrika" or "Section 5" reference to [1] is left in the mediation code.
- **Minor 4 (ulp tolerance).** The test now uses `rtol=0, atol=4 * np.spacing(max |IC_total|)`. That is a few ulps at the largest |IC|, so it tolerates a reordered summation and still catches any real gap.
- **Minor 5 (scaled inner stop).**
  - On the gradient exit, the inner stop is `tol · min scale · n / (Σw · √r)`, and it implies the relative rule. The reduced gradient is `Vᵀ Xᵀ w(y-p)`, with V orthonormal and the columns in its span. So each original score satisfies |s_i| ≤ √r · max|reduced|/n ≤ tol · scale_i.
  - The fit passes `tol = min(self.tol, 1e-12)` against the bar `self.tol = 1e-10`, so the margin is 100x.
  - I compared the old and new code on 192 fits. They covered all 22 oracle error sets in-sample and cross-fitted on `with_z`, `no_z`, `three_arm` and `iie_null`, strong-q shifts 1 to 6, 30 cross-fitted GLM fits on 1,500-row resamples, and both sweep fixtures. No accepted solve changed status:
    - none was refused;
    - no converged flag, failure code or kept count changed;
    - |Δψ| ≤ 4.7e-12 and |ΔSE| ≤ 9.5e-13.
  - The worst relative score fell from 9.2e-11 (GLM seed 10, within 10% of the bar) to 6.5e-13. This removes the near-refusal that review 1 saw. See nit 2 for the one exit the guarantee does not cover.
- **Minor 6 (natural e2e).** The test is parametrized over interventional with Z and natural on `no_z`, both through `CausalStudy`. The natural case asserts the truth within 4 SE, `validate()`, the save and load round trip, and the loaded estimand's class. Both cases pass.
- **Nit 1.** The Kish docstring and the assessment interpretation now say "the g and h part" and state the left-out q/r factor. The unreachable continuous-treatment branch is removed, and ruff is clean, so no import was left unused.
- **Tests.** I ran the four mediation unit modules, the e2e test and `test_summary_coverage.py`: 80 passed in 62 s.

## Findings

### Nit 1: the `_planned_fits` docstring still says "one u regression"
`src/cleverly/estimators/mediation.py:789`: "with a confounder also `q`, `r` and one `u` regression". The code now fits one u per treated level, two per fold.

Fix: say "a `u` regression per treated level".

### Nit 2: the solve comment claims more than the Newton loop guarantees
`src/cleverly/estimators/_mediation_targeting.py:139-141` says the absolute stop "meets the relative rule". But `_newton_logistic` also returns `converged=True` on its step-size exit (`src/cleverly/fluctuation/iterative.py:1458`) without checking the gradient again. With large columns, H/W ≫ 1, so a step at or below `inner` does not imply a gradient at or below `inner`.

This has no effect on correctness, because the fit still refuses by the relative rule (`mediation.py:773`). I saw no such exit in the 937 tilts I compared.

Fix: say "on its gradient exit".

## Not run
The fast suite, the full suite and `nox -s docs` were not run (known state). The scratch mutation copies and the comparison scripts were deleted.

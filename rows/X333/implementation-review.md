# X333 implementation review: R2, R3, R5, R6

**Verdict: merge after fixes.** Fixing finding 1 changes which intervals are shown, so its test should be read again.

Diff `e5b8b2c1...e10062d3`, read against plan rev 6. Counts: 1 blocker, 3 majors, 3 minors, 0 nits.

## Verified, no finding

- **Span rule (check 10).** `refuse_unidentified_projection` against a brute-force rank on uncoded designs: five runs of 1,500 random draws
  (seeds 1 to 5; 12 to 39 rows, 2 or 3 arms, 2 or 3 levels or a continuous modifier, weights 0, missing outcomes, an intermediate, folds, `h = 0`
  on one arm, five codings). No disagreement in either direction. Strata were exercised in seeds 3 to 5 only (seeds 1 and 2 built no
  stratified data). A continuous dose was not in this comparison; it is covered by the shipped test alone.
- **Whole fits.** 150 random fits at three codings, six models by six settings: the 99 that ran at every coding agree to 1e-6. The four that
  ran at one coding only were `LinAlgError` at the others under fold targeting, which is the unbuilt R1.
- **Routes (check 11).** Read from the code: fit, refit, two-phase and case-control passes, repeats, planned fits, bootstrap, jackknife and
  replicate refits reach `_repeat_draws`; a direct `retarget` at another level has its own call. `CTMLE` and `DRTMLE` inherit it. No model
  returns at once. An `msm=` or contrast fit cannot ask for an arm mean beside its coefficients, so no unrelated estimand is refused.
- **Bootstrap (check 12), apart from finding 1.** Cluster resample and `n_jobs` 1 and 3 give the same counts; the withheld state holds in
  `summary()`, `to_frame()`, `contrast()`, `plot()` and after save and load.
- **R6 (check 13).** Both loops read rows of positive weight, by stratum block in `targeting.py`. No other alternation stops on a coefficient
  shift. `DRTMLE`'s stops on scores in the feature's units, as progress.md already says.
- **Tests run.** The new module, the three edited ones, `test_sweep_coverage.py` and `test_plotting_result_matrix.py`: 1,874 passed, no new
  exemption. Ruff check and format pass on `src`, the new test and (format) `docs`. Mypy and the docs build were not rerun.
- **Nuisances.** No learner is added, read or certified.
- **PR numbers** match plan 2a, progress.md and `evidence-build` as written there. The scripts were not rerun.

## Findings

### 1. Blocker: a stratified conditional contrast shows a bootstrap interval that R5 must withhold

`src/cleverly/estimators/_strata.py:563`. `check_stratified_projection_rank` calls `check_projection_rank` without `error=`, so it raises a
plain `DataError`. `raise type(error)` two lines below then keeps the plain class. A replicate lost there counts in `n_failed` and not in
`n_unidentified`.

State: `frame([0, 1], treated=[0, 1])` of the new test module with `S = row % 2`, `strata="S"`, `cross_fit=False`, `n_bootstrap=60`,
`contrast()`. 37 of 60 replicates are lost, all to rank rules: 12 to the whole-sample check and 25 to the stratum check. `n_unidentified` is
12, `withheld_reason` is `None`, and `cate_projection[V][S=1]` shows [0.415, 1.880]. The log ratio does the same. `msm=` with strata is right.

progress.md ("the check of the Gram matrix inside a stratum is counted for R5"), `conditional-effects.md` and `inference.md` all state the
opposite.

Fix: pass `error=_UnidentifiedProjectionError` at line 563. In a scratch copy this gives 37 of 37 and withholds both scales. Add this fit as
a test on both scales.

### 2. Major: three masks of the rule have no test that fails without them

In a scratch copy, each of these mutations of `_projection_rank.py` leaves all 39 tests of the new module passing:

| mutation | what it breaks |
| --- | --- |
| `fitted = rows.informative & ...` (drop `positive`) | rare rows of one arm that all have weight 0 count as informative, so the fit runs |
| `informative[rows] = True` (drop `h > 0` at the received arm) | rows of an arm with projection weight 0 count as informative |
| `yield design[predicted]` (drop `h > 0` at the predicted arm) | a fit is refused for an arm the projection never reads |

The shipped code is right in all three. The plan names all three in its definition of an informative and a predicted row (section 2).

Fix: (a) rare rows in both arms with weight 0 on the treated ones is refused at arm 1; (b) three arms, `h = 0` on the third, rare rows in arms 0
and 1 only, must run; (c) a design with `h = 0` where the only spanning rows are, must be refused. The mutations that drop the contrasted
pair, the observed outcome, the dose range, the level passed to the check, the `retarget` call and `n_unidentified` in
`derived_bootstrap` all fail a test, as they should.

### 3. Major: a stale statement of the stopping rule, passed by a waiver that is not true

`docs/technical-reference/point-treatment-tmle.md:1193` still says "The projection exits of an MSM test the shift in $\beta$." R6 changed that
exit. The PR body waives the page because "the new check applies only to working models", which is about R2 and does not cover R6, so
`docs_impact` passes for a wrong reason.

Fix: say that the exit tests the shift of the fitted values $\varphi^\top\beta$ over rows of positive weight, and delete the waiver.

### 4. Major, older than this diff: `coefficients()` raises `KeyError` when one coefficient withholds its interval

`src/cleverly/estimators/base.py:2178` and `:2256` build the frame from the keys of the first row, and a withheld estimate's `to_dict()` has no
`std_err`. The file is unchanged here. It fails with and without a bootstrap: `frame([0, 1], treated=[0, 1])` with `msm("log")` raises
`KeyError: 'std_err'` at both scales, as does `contrast()` at `scale="link"` and `contrast("log_ratio")` at both. `to_frame()` works.
It is the rare-feature fit this row is about, one of the surfaces R5 names, and the rules ask the row that finds a defect to fix it.

Same pattern, not run: `src/cleverly/longitudinal/estimator.py:4215`. Lines `15577` and `15801` there and `survival/result.py:1419` use the
same expression; whether their rows can differ in keys was not checked.

Fix: take the union of keys over the rows and fill with `nan` or `None`, as `to_frame()` reports them. Test a fit with one withheld coefficient.

### 5. Minor: the docs and the PR body say more than the tests check

`msm-projections.md`, "Rows that identify a point-treatment model", says the module checks "that the fits that run do not depend on the coding
of the modifier". The `CTMLE`, third-arm, dose and stratum fits that must run are only run once, and `DRTMLE` is compared at two codings
because the third moves it. The PR body says "each refusal at three codings" and "one answer at every coding"; the dose refusal is checked at one.

Fix: name the fits that are compared (pooled and additive `TMLE` fits), and say that `DRTMLE` keeps a small dependence from its own alternation.

### 6. Minor: the positive-weight filter of R6 has no test

`src/cleverly/estimators/targeting.py`, `solve_with_projection`: replacing `design[w > 0.0]` by the whole design, pooled or by stratum, leaves
the module passing. The effect is on the last round only. Fix: a weighted log-ratio fit with an extreme modifier value on a row of weight 0,
equal to the fit without that row.

### 7. Minor: two edits in `_strata.py` have no effect today

`raise type(error).from_refusal` at line 512 can be put back to `DataError` with all tests passing: in a replicate the stratum check of
`refuse_unidentified_projection` catches an `msm=` first. At line 566 it has no effect until finding 1 is fixed. Fix: keep line 566 with
finding 1, and drop the edit at 512 or say why it is there.

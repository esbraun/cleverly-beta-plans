# X366 independent plan review, second round

Copied from X366's folder, which closed on 2026-12-30. The scripts this row needs are in [probes](probes/), the rest are in this repo's history (`tools/tracker.py --closed`). The report calls that folder `scratch`.

**Amend** · 1 blocker, 2 major, 2 minor

Both round-one blockers are **closed**. Defer R7 or guard against saturated fits before implementing it. Keep R6 and correct its stated scope.

Reviewed the rev 2 amendments at `87011f67` against `3447345d` and the supplied trial patch. Library references are relative to `src/cleverly`. Scripts use `common.py` with seed 71 unless specified. Each named script is in `scratch/`.

- **Stacked learned-rule retarget — closed.** R1, `plan.md:38,171`, `estimators/tmle.py:9933–9939`. In `routes.py` both versions returned 5.95658143 (SE .10878503) pooled and 5.97272870 (.10828615) fold-targeted. Replacing zero by 1e−10 changed neither to eight decimals. In `remove.py` the independent weighted row means agreed within 1e−15.
- **Loss of the parent fit — closed.** R5, `plan.md:87,144`, `inference/bootstrap.py:1028–1055`. In `boot.py` both versions with and without 30 resamples gave 5.450525, analytic 95% interval [5.258324, 5.642725]. Main counted zero failures despite zero finite draws. Trial counted 30 failures, all 30 weightless. Removing R5 raised `RuntimeError` on 10 of 10 in `remove.py`.

## Findings

### Blocker · R7 restores an interval after the fit has used up all residual information

Sections 2.6, 3 and T5, `plan.md:93,143,174`, `estimators/tmle.py:12101–12106`, `inference/_projection_leverage.py:1657–1698`. High confidence for this design.

`sim.py` uses five fixed folds, a two-term identity MSM, constant nuisance fits, balanced arms and independent uniform errors of variance 1, seeds 12 onward. The true arm difference is 1. Main withholds with `few_deciding_units_plugin`. Trial supplies an experimental `sparse_arm_plugin` interval even when each occupied fold has one observation per arm.

Let F folds have m rows per arm, N = 2mF active rows among n = 10m, and Dᵥ be the fold arm difference. Targeting fits each cell mean. The coefficient averages Dᵥ, so its sampling variance is 2/(mF). In this design the reported variance is

`n/(n−1) × [Σᵥₐ s²ᵥₐ/(mF²) + Var_F(Dᵥ)/(N−1)]`.

The first term comes from residuals divided by √(1−1/m) for leverage, with s² the within-cell sample variance. At m = 1 the fitted residuals vanish and this term is zero. The projection residual Dᵥ minus its mean repeats on 2m rows, with pooled leverage 1/N. Its cross term with cell residuals sums to zero. This gives the second term with divisor F in Var_F. The formula matched the library within 7e−12. At m = 1, F = 2 its expectation is 10/27 against a true variance of 1.

| m | F | True variance | Simulated variance | Mean reported | 95% coverage |
|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 1 | .915 | .405 | 116/160 |
| 1 | 4 | .500 | .467 | .243 | 79/100 |
| 2 | 2 | .500 | .421 | .665 | 59/60 |
| 30 | 4 | .01667 | .01924 | .01679 | 57/60 |

`risk.py` (seed 81) found this balanced singleton pattern in 210, 27 and 0 of 10,000 random five-fold designs with 4, 8 and 20 active rows of 100. These are exposure counts before fitting. Ordinary dense fits are unlikely to encounter it.

`guard.py` kept main's withholding when every occupied block had at most two positive rows in this two-parameter example. It withheld all 260 singleton intervals and left the other 120 unchanged. Gate restoration on residual information in the relevant score directions and give saturation as the reason. The row-count guard only tests this design. If that general check is deferred, defer R7.

### Major · R6 excludes more finite results than the stopping rule allows

Sections 1, 2a and T2, `plan.md:50,119,171`, `estimators/_strata.py:798–824`, `estimators/tmle.py:9933–9939`. High confidence.

`routes.py` (seed 71) keeps both arms and both strata in a validation fold but zeros just the control rows of stratum 0. Main returns ATE (SE) 1.028161 (.121941) and 1.065877 (.117099) in the two repeats. Trial raises `DataError` both times. The exception in §1 says **every** stratum. These results fall outside it. This is a fit-contract refusal. Finiteness alone does not show a biased estimate.

`counts.py` counted splits with all margins present but a missing cell in 739, 93 and 0 of 1,000 random subsets retaining 50, 100 and 240 rows of 300. This matters for sparse stratified reuse. Keep the trial check and change the exception and T2 to **any arm in any stratum**. Restoring the cell returned .994389 and .984572, exactly the original pair to ten decimals.

### Major · T3 misses mixed failures and R5 leaves their other cause unexplained

Sections 2.5, 3 and T3, `plan.md:87,144,159–160,172`, `inference/bootstrap.py:1004–1055`. High confidence. The plan explicitly allows mixed failures. The warning and tests omit their other causes.

`cause.py` (seed 71) gives every original fold both arms. In 30 CV ATT refits, 12 have an empty fold, 28 a one-arm occupied fold and 10 both. Main raises `RuntimeError`. Trial returns −.055511 without bootstrap limits. Its warning and saved reason identify 12 empty folds and say nothing about the other 18. `mixed.py` also forced an unrelated nuisance error on every refit that reached it. With 28 empty folds and two such errors trial returned the fit, while main raised. With 30 unrelated errors both raised.

Among 300 designs per size conditioned on original arm support, mixed total loss occurred 221, 21, 0 and 0 times with 10, 16, 24 and 50 active rows. This affects sparse resampling. Keep the parent. Report other failures explicitly. `notice.py` tested the warning. Subtracting the two typed counts from total failures gave 18 here and 2 in the injected case. Preserve the first other exception type for diagnosis. Add a mixed T3 assertion. Requiring **all** failures to be R1 would pass the pure controls and lose this parent.

### Minor · R3 misstates numerical saturation

Sections 2.3 and 3, `plan.md:79,156`, `fluctuation/submodel.py:1279`. High confidence. In `paired.py`, the small share is 1.069e−300 on both versions. The other rounds to 1. Main raises late, trial correctly raises early but says the arm gets no share. Say the shares must be representable strictly inside (0,1). I did not establish ordinary incidence.

### Minor · Two T3 assertions can pass with part of the repair removed

Section 4, `plan.md:172`, `estimators/tmle.py:10936`, `inference/results.py:2523`. High confidence. In `remove.py` disabling the ATT/ATC rescue leaves 27 draws for each, still exactly equal to all 27 reference draws. Require 28, check the rescued draw at index 0 independently, then compare the other 27. Removing propagation of `n_weightless` leaves the parent checks green but changes the derived reason from 10 of 10 to `None`. Assert it after a save, reload and contrast. T5 separately catches removal of the shared ATT/ATC branch.

## Checks with no finding

**R5 display and partial loss.** `boot.py` and `mixed.py`, `inference/bootstrap.py:402–415,673–739`, `inference/influence.py:4102–4121`. The saved and reloaded parent kept `influence_curve`, experimental support and its analytic interval. The warning counted 30 of 30 and said no draw remained. Summary showed zero usable replicates. The experimental bootstrap and doubled contrast both had NaN limits and the same explicit reason. The contrast's analytic interval was [10.516649, 11.285451]. `withheld=False` describes the parent status. `withheld_reason` explains the missing bootstrap. The band helper raised `DataError` with that reason.

With 29 failures the warning counted 29, the percentile limits were NaN and the reason was absent. With 28 failures the two survivors gave [5.575861, 5.684597], doubled to [11.151723, 11.369194]. Both 95% band calls returned NaN limits because the required rank exceeded the draw count. These are experimental outputs. Among 500 subsets constructed to occupy ten folds with 12 active rows, 205, 227 and 55 left zero, one and two survivors. None of those three outcomes occurred at 24 active rows.

**R6 mechanics.** `routes.py` checked each repeat's cached nuisance separately. A zero fold and an ATT fold missing an arm failed early. Unstratified ATE with a missing arm stayed finite at 1.097634. A singleton cluster changed from 1.192130 with NaN SE to `CapabilityError`. Empty strata raised `DataError`. Repeated reweighting and returning to the original weights reproduced both original results for every route.

**R4.** `routes.py`, `mutate.py`, `trace.py`, `estimators/ctmle.py:3255–3267,3382–3411,5548,5635`. A bad second repeat and a declared bad split both stopped before the first learner. Main reached the learner. Two repeats used two checked partitions. With fresh entropy, preview and fit differed, but each checked the exact labels it used. A declared partition was reconstructed six times across preview and fit, always identically. The check covers selection folds. Nested training splits retain their separate support checks.

**R7 controls.** `proj.py`, `counts.py`, `extra.py`. With one empty fold the arm variance was .01615935 at zero, 1e−10, 1e−160 and 1e−300. Three empty folds gave .03328305. The corresponding deletion variances were .01617287 and .03345086, matching the stated finite-sample factor. Clustered fits refused an empty fold before R7. A stacked clustered retarget gave .01481127 at zero and 1e−10. The unequal-weight T5 comparison matched all six coefficients or estimates and adjusted variances to eight decimals. The skipped updates had zero iterations and zero coefficients. Summary and frame rendered.

**Other round-one answers.** `paired.py`, `plan.md:49,54,69–71,154`. ATT changed from [.325340, 1.329283] to [.329963, 1.320102] and ATC from [.311526, 1.297632] to [.314634, 1.293407]. Removing draw 0 recovered both original arrays exactly. Dropping 60 rows moved ridge 100 from .869667 to .859008. Scaling the penalty by 240/300 restored .869667. One positive row per fold gave 3 with SE 0 versus stacked SE .633512. Asking for several positive rows per fold and tracking the existing degeneracy separately is reasonable.

**Mutation checks.** No test module exists yet. In `mutate.py` and `remove.py`, removing R1, the R3 upper-bound check or R4 reached the exploding learner in T1, T4 or T6. Removing the stratum check let T2 return. T3 caught removal of the all-lost exception, with the gaps above. Main versus trial distinguished T5's missing interval. T7 matched 45 typed refusals in 240 cases and 60 successful in-sample controls. Removing the shared helper left zero of those 45 typed refusals. Assert the error class and reason, since later failures can still occur.

## Limits

No suite or registered study ran. Only `support_cases.py` and `evidence/descriptions.py` under `tests/studies` mentioned both bootstrap count and a fold setting in the same Python file. The lean checkout marked 550 parquet, 14,543 gzip, 103 JSONL and 56 CSV files absent under `tests/canonical`, including replicate and settle tables. I could not verify every historical fold or certify study neutrality. The simulations test a specific design. They do not establish general coverage or a general saturation rule.

## Commands

- PowerShell with `New-Item`, `Get-Content`, `Get-ChildItem`, `Get-Command`, `Get-Process`, `Select-Object`, `Select-String`, `ForEach-Object`, `Group-Object`, `Out-Null`, .NET file I/O and `rg`.
- `git -C plans diff 41817bd6f25176403f640e993d39499c33d699dc 87011f67 -- the plan of X366`, `git rev-parse HEAD` in both repositories, `git -C tmle ls-files -t tests/canonical`, `git -C tmle archive --format=zip -o ../scratch/base.zip HEAD src`, `python -m zipfile -e scratch/base.zip scratch/trial`, `git -C scratch/trial apply --whitespace=nowarn ../../plans/rows/X366/probes/trial.patch`.
- Supplied Python 3.13, bytecode disabled, single-thread math, source and checkout first on `PYTHONPATH`. `python -c` checked the import. Run `python -u scratch/<script>.py <mode>` with `base` then `trial` for `routes`, `boot`, `proj`, `sim`, `mixed`, `paired`, `cause`. Use `trial` for `counts`, `guard`, `mutate`, `trace`, `remove`, `extra`, `notice`. Run `python scratch/risk.py`. Run `paired` before `remove`.

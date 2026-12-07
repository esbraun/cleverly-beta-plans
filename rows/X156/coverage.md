# X156 coverage

Every item of the plan's common checklist (C1 to C7) and of T4 that falls in this row's surface
(point continuous and vector modified treatment policies, the classifier and binned density ratio
routes, the support checks), with its verdict: pass, a finding id, pending (with what it waits
for), or not applicable with the reason. Pinned cleverly-tmle commit `4e57880a`. Probes are in
[probes/](probes/) with their output in `probes/out/`; promises are numbered in
[promises.md](promises.md). Exact checks hold to 1e-12 unless stated. The smoke law (`_law.py`)
has logistic-linear outcome and ratio models, so both nuisances are correctly specified.

## C1 Promise inventory

| item | verdict |
| --- | --- |
| promises listed with a check each | pass: [promises.md](promises.md), P1 to P22 |
| tutorials `interventions` and `sequential-pricing` | pass: both run with `scripts/execute_notebook.py --check` and reproduce their stored outputs (about 4 and 12 minutes; the run logs were not kept) |
| support rows T21, T22, T-point-shift-learned-density, T-point-mtp-tuning | pass: read against the labels in C5 |

## C2 Correctness against the promise

| item | verdict |
| --- | --- |
| known truth, Monte Carlo smoke (200 reps, n = 2,000): classifier route, `Shift(0.5)`, capped shift, `Scale(1.2)` | pass (asymptotic; p01): coverage 0.955, 0.955, 0.960; SE/SD 1.03 to 1.05; every bias inside 1.3 MC SE. No alarm |
| the same on the density route (20 bins) | pass (p01): coverage 0.98, 0.96, 0.975; SE/SD 1.06 to 1.15 (slightly conservative). No alarm |
| vector treatment `JointPolicy` on (flag, dose), both routes | pass (p04): coverage 0.955 to 0.975, SE/SD 1.05 to 1.14 |
| the supported composition (Gaussian outcome, learned HistGradientBoosting density on 40 bins, cross-fitted, degree-2 outcome model, `q_bounds`): `Shift(0.5)`, capped shift, `Scale(1.2)` | pass (asymptotic; p09, 200 reps, n = 2,000): coverage 0.960, 0.960, 0.945; SE/SD 0.96, 0.98, 0.90; biases inside 1 MC SE. No alarm |
| nonzero witness for the cap mask | pass: the capped shift's truth (0.4927) differs from the uncapped one (0.5000) by 8 MC SE, and the capped estimate covers its own truth (p01) |
| oracle-nuisance identities and the TMLE vs one-step ladder | not applicable here: X145's ladder is built for the arm-indexed point TMLE; it has no MTP route. The smoke's correctly specified logistic nuisances stand in, asymptotically |
| invariances: row order, non-default index, dotted names, column order (in sample, deterministic learners) | pass (p03): exact on the classifier route; the density route's row-order difference of 4e-7 is solver tolerance (exactly 0 with `newton-cholesky`) |
| invariance: `float32` dose and covariates | pass (p10, exact): a frame with float32 columns gives the same estimate and SE as the same values in float64, on both routes. (p03's case measures input rounding only: within 8e-11 and 2e-9) |
| path agreement: same seed, `n_jobs=2`, `keep_learners`, `save`/`load`, `summary` vs `to_frame` | pass (p03, exact; the summary shows every `to_frame` estimate at its printed precision) |
| invariance under cross-fitting with keyed folds | not run (optional in findings review 1): the in-sample invariances above and the exact seed, `n_jobs` and save/load agreement under cross-fitting cover the paths |
| `max_memory_bytes` | X156-F7: refused at a point fit as "no memory guard", but the density route runs one (C6) |

## C3 Input edge cases

All in p06 unless named.

| item | verdict |
| --- | --- |
| NaN or inf in a covariate, the dose or the outcome | pass: `DataError` naming the column, before any fit |
| a constant dose; n below the fold count; an all-zero outcome | pass: `DataError` with the reason |
| tied doses and an undeclared point mass (a half-unit grid, a third at zero) | pass: `DataError` names the dose and the count and asks for `dose_atoms=` |
| a declared atom that a shift moves | pass: `CapabilityError` names the atom and the policy |
| a constant covariate | pass: dropped with a warning, estimate equal |
| float32 covariate; polars and `pyarrow.Table` inputs | pass: estimate equal; `to_frame` returns the input's frame type |
| zero weights; a negative weight | pass: runs; `DataError` |
| a bounded continuous outcome with `q_bounds` | X156-F6 when the outcome learner is a classifier (`predict` returns class labels on a few-valued outcome) |
| a dose outside a declared `Support`; a policy dose outside it | pass (p02 C17, C18) |

## C4 Errors and refusals

| item | verdict |
| --- | --- |
| a one-policy `ModifiedTreatmentPolicyEffect` | X156-F1 (fixed on cleverly-tmle branch `claude/x156-contrast-refusal`, with X157-F1) |
| a `Shift` on a binary or categorical treatment | X156-F2 (same fix) |
| two policies with one default name | X156-F3 (same fix) |
| an empty policy list | X156-F4 (same fix) |
| support refusal wording on a point fit | X156-F5 |
| `max_memory_bytes=` refusal text | X156-F7 |
| wrong inverse or derivative, a gap, a non-monotone map, `policy_kind`, a continuous randomizer, a tuned cap without `target=`, `FittedPolicy` with the population target, `ratio="classifier"` with `density_bins=`, a zero or NaN factor, overlapping pieces | pass (p02 C07 to C15, C21, C22, C24): each refused before any learner, and `planned_fits` raises the same refusal |
| X145 fuzzer observations for this row | pass: the one-Shift empty result and the late binary refusal reproduce and are F1 and F2 |
| warnings: `PositivityWarning` for a cap above the largest dose, `DataWarning` for an isolated dose cluster | pass (p02 C16, C19): each fires once, with the numbers |

## C5 Support-label honesty

| item | verdict |
| --- | --- |
| the supported composition (T-point-shift-learned-density) reads supported, and its controls (20 bins, in sample, classifier route) read experimental | pass (p08) |
| `Scale`, `Piecewise` and a declared `ModifiedPolicy` on that composition | X156-F8: they read supported, but the row's evidence covers only additive shifts |
| the default classifier route reads experimental | pass: no registered study (`mtp-density-tails` declared, not run); the summary says so |
| the density route with a binary outcome reads experimental | pass: T21, T22 and T-point-shift-learned-density cover a continuous or bounded outcome only |
| summary text agrees with the label | pass (p06) |

## C6 Scale

| item | verdict |
| --- | --- |
| R0 classifier route (100k x 100) | pass: 11.9 s, 3.2 designs above the data |
| R0 density route | chokepoint reported to X142: [audit-evidence-X156.md](../X142/audit-evidence-X156.md). Default and 40 bins are refused by the memory guard; 17 bins takes 210 s (204 s overhead) and 6.9 GB |
| R1 (CatBoost) cells | classifier route passes: 220 s, overhead 12.2 s (line 120 s), 2.07 GB and 4.6 designs. Density route at 17 bins: overhead 225 s passes its line (0.5 x 1206 s learner time), but peak 9.63 GB and 33.8 designs breach the memory line; reported to X142 ([evidence](../X142/audit-evidence-X156.md)), not refiled. Table: [scale/R1-table.md](scale/R1-table.md) |
| `planned_fits` against counted learner calls | pass: 20 planned, 20 counted on every completed cell |
| `diagnostics.learners()` cost | observation for X178: see p05 (`probes/out/p05.txt`, both routes at n = 3,000) |
| memory guard prediction against the measured peak | not run (optional): the guard admits 17 bins with a predicted design of at most half the free memory (6.3 GiB); the measured whole-process peak was 6.9 GB, so it did not let the fit die |

## C7 API consistency

| item | verdict |
| --- | --- |
| argument names and defaults (`random_state`, folds, learners, `keep_learners`) | pass: as for the point TMLE |
| `summary`, `to_frame`, `plot` | pass, except `plot()` leaves one figure open (X180/X181 own it; not refiled) |
| T4: support report agrees with the fit | pass: `diagnostics.support()` is `check_policy_support` on the fit's own policies, density and folds (`assessment.py:4173`), so they agree by construction. p07: mean ratio 1.000 and 1.004 on the classifier route, against a true 1. On the density route with a logistic hazard learner the uncapped shift reads mean ratio 1.03, max 50.6 and 10 unsupported rows, where the true ratio has maximum 5.12 and mean 1.0045 (p10). That is the parametric-hazard tail fit the user guide warns of ("A simple parametric learner can fit the narrow outer intervals poorly"), and coverage stays nominal (p01); the fit warns only of the extrapolated doses. Not a finding |
| T4: the policy map at the cap | pass (p10, exact): `Shift(0.5, cap=1.5)` moves a dose that lands on the cap and holds the next float above it; `Scale(1.2, cap=2)` likewise |
| C7: global state (NumPy RNG, warning filters, thread pools) | not run (optional) |

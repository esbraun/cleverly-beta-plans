# X138 plan A1, review 1 (plan reviewer, 2026-12-09)

Reviewed: `plan-a1.md` (draft 12-09), `probes/p08-results.md`, `p08-ltmle-3000.json`,
`p08_fit_ledger.py`, `p08_micro.py`, `p02_calibrate.py`, `plan.md` (incl. deviations), and
cleverly-tmle `claude/x138-cost` 471a051d (`_cost_check.py`, `_planned_fits.py`,
`learners/_cost.py`, `learners/library.py`, `learners/super_learner.py`,
`learners/_fitting.py`). I ran three micro checks myself (`/tmp/rev_micro.py`, `/tmp/rev2.py`,
`/tmp/rev3.py`; one thread, sklearn 1.9.1, each under 2 minutes). Their numbers are below.

**Verdict: revise.** The first cause is real, but it is not what the plan says it is. Every
default-library member fit gets `sample_weight`, ATE's fits included, so most of the design
(the weighted flag, its plumbing, grouping by weighted) aims at a distinction that does not
exist. The pilot's design inputs (baseline covariates resampled to the role's width, a balanced
synthetic outcome) also miss the very property it is meant to measure. A deterministic
recalibration, done the way the Super Learner calls its members and with a design-composition
term, looks better on the merits and cheaper. See finding 9.

## Findings

### 1. Blocking: the Super Learner passes weights on every member fit, so "weighted" is not a property of LTMLE and survival

`SuperLearner.fit` sets `weights = np.ones(n)` when `sample_weight is None`
(`super_learner.py:364-368`). It hands them to `_cross_validate` and to `fit_learner`, which
forwards them whenever the member supports `sample_weight` (`_fitting.py`, the
`if sample_weight is not None` branch). I checked this directly. I patched
`HistGradientBoostingClassifier.fit` and `RandomForestClassifier.fit` and fitted a plain
`SuperLearner()` on unweighted data. All 22 member fits received a `sample_weight` array, each
with ptp 0 (`/tmp/rev3.py`).

sklearn's histogram boosting takes the weighted-binning path for an all-ones vector too
(`/tmp/rev2.py`, 3000 x 40, one thread):

| member | none | ones | U[0.5, 3] |
| --- | --- | --- | --- |
| boosting | 0.58 s | 2.36 s | 2.17 s |
| lasso | 0.45 s | 0.47 s | 0.61 s |

p02 timed members with `learner.fit(x, y)` (`p02_calibrate.py:89`), with no weights at all. So
**the boosting model is about 4x low on every engine, ATE included.** The ATE witness passed
only because the forest dominates it (82% to 99% of p01's cost). The plan's diagnosis ("LTMLE
and survival targets fit weighted nuisances", "the calibration fitted unweighted members only")
names the right mechanism but the wrong scope. Three consequences:
- the `weighted: bool` flag on `PlanBuilder.add` and the `(member, task, weighted)` grouping
  separate nothing today: every group is weighted;
- the claim that "engines already compute `sample_weight_attempts`" is false in general. That
  helper exists only for a tuned cap's boundary learner (`longitudinal/regimen.py:1525`,
  `estimators/_tuned_policies.py:1243,1268`), so no engine knows per role whether its learner is
  weighted;
- the fix for this cause is a recalibration that calls each member exactly as the Super Learner
  does. That needs no engine plumbing.

Side note, outside A1's scope but worth recording for Eric. On one 3000 x 10 example,
boosting with `sample_weight=None` and with ones gave identical predictions (max abs difference
0.0). If that holds in general, a library change that passes `None` for uniform weights would
make boosting about 4x cheaper everywhere with no change to any number. That would need its
own bit-identity check across the suite and studies (part B or A2). If it lands, the cost
model has to follow the new call path, and only then would a real weighted flag (observation
weights, IPC weights) matter.

### 2. Blocking: the pilot design does not reproduce what drives forest cost

The forest's cost at fixed rows and width is set by how many columns have many distinct
values. Each continuous column means a sort at every split; a binary column is nearly free.
My check (`/tmp/rev_micro.py`): forest classification at 5000 x 44, logistic outcome, model
1.86 s.

| continuous share | CPU s |
| --- | --- |
| 0% | 0.95 |
| 25% | 1.98 |
| 50% | 3.34 |
| 100% | 5.10 |

That is a 5x spread on composition alone. It explains "the data" cause without any appeal to
signal. p02's harness design is mostly one-hot binary after encoding (width 106 from p = 30),
p08's micro design is half continuous, and the ATE witness matched.

The plan's pilot design takes the engine's *baseline* covariates and resamples columns up to
the role's width. For LTMLE and survival, the role designs consist of something else:
- treatment and censoring history (binary);
- time-varying covariates, which are not baseline columns at all;
- interval or node indicators;
- arm interactions.

Resampling baseline columns to width 44 copies the baseline continuous share onto columns that
are in fact binary indicators, or the other way round. So the pilot can be off by the same
factor it is trying to remove. If timing on the design stays, the pilot must use the role's
real design: the engines build those designs, and a median node or interval would do. The plan
shows no such plumbing.

### 3. Blocking: the synthetic outcome does not stand in for real targets where cost depends on the target

- **Classification forest.** Trees stop at pure nodes. Survival hazard and censoring targets
  on person-interval rows are rare events (a few percent per interval), and so are
  near-deterministic treatment nodes. A balanced logistic outcome grows much larger trees than
  these targets do, so the pilot overstates. A pseudo-outcome or iterated-regression target is
  not known before the fit at all.
- **Regression forest and boosting.** Trees grow to `min_samples_leaf` (forest) or to 31 leaves
  for 200 iterations (boosting) more or less regardless of y. Here a synthetic y is harmless.
  (Smooth fractional y at 869 x 35: boosting 0.32 s; forest 1.40 s against a 0.71 s model.)
- **Lasso.** saga's convergence, and so its cost, depends strongly on y and on conditioning
  (`max_iter=2000`, 8 penalties x 5 folds). A synthetic index says little about a real target.

The pilot claims to time "on your data", but its outcome is not the user's. At minimum, match
the prevalence of observed binary targets (treatment, censoring, event indicators are known at
plan time). Better, see finding 9.

### 4. Should-fix: the 6-minute screen is justified by the wrong number

"Worst observed miss 4.4x; margin 10x" uses a whole-fit ratio. The plan's own group ratios
reach 11.9x (boosting regression, weighted, 869 rows). I measure weighted boosting regression
at 869 x 35 at 0.89 to 0.98 s against a 0.13 s model, about 7x. A fit dominated by small-row
weighted boosting is possible, for example a survival fit with many shrinking at-risk sets. It
could exceed 10x under the current model.

The screen should be judged after the model refit (item 6), against the worst *group* residual
seen across several design families, and that residual should be stated. As written, the screen
is also justified on the very model the plan calls wrong.

### 5. Should-fix: one ratio per group at the median size assumes the ratio is flat in rows; the evidence says it is not

Unweighted boosting runs 1.8x model at 1.7k rows, 1.1x at 5k and 0.8x at 20k (p08 micro). That
is a shape error in the exponent, which the "20k cap with exponent carry" then extrapolates 5x
further to R1's 90k to 100k rows. Groups in survival span very different at-risk row counts.

Pilot at two sizes per group (and rescale exponent and level), or show from a ledger that the
within-group ratio spread is under 1.5x. Carrying beyond 20k on the exponents of an unweighted
fit is not supported until p02b refits them on the weighted call path.

### 6. Should-fix: the 5% cutoff can leave a large share unrescaled

Each group under 5% keeps ratio 1. There can be up to 11 such groups, and a group can be 7x to
12x low (finding 4), so the untouched part can carry tens of percent of the true cost. Use a
cumulative rule: rescale groups in descending order until the untouched point share is under
5%. Or, once item 6 lands, rely on the refitted model for the remainder and bound it.

### 7. Should-fix: the pilot's cost bound is wrong

The model gives a forest regression fit at 20k rows 84 s at width 106 and 210 s at width 355.
With the design factor up to 2.7x (finding 2, p08), that is 4 to 10 minutes for one group. With
up to six groups the pilot can take several minutes, not "about a minute (forest at 20k rows:
~17 s)".

State the bound from the model at the cap and the widest calibrated width, or cap the pilot by
time (stop and fall back to the model-only statement, and say so).

### 8. Should-fix: the evidence does not yet support the attribution of the two misses

- p08 ran LTMLE at 3k rows on one thread. The miss was at 10k rows with `threads_per_fit=4`.
  In p04, CPU 11,820 s against wall 6,473 s means about 1.8 busy cores out of 4: OpenMP
  spin-wait under `threads_per_fit=4` may add CPU that no single-thread model or pilot
  captures. The plan should show, with a ledger at the witness's own configuration (or at least
  10k rows on one thread plus a 4-thread boosting micro), how much of 4.4x is per-fit price and
  how much is threading.
- The survival ledger is still pending. The plan generalizes to survival before its diagnosis.
  `n_jobs=4` worker overhead, pickling and person-period widths are untested there.
- The micro test is one repeat per cell with the estimator reused and no warm-up. My repeats
  agree to within about 10%, so its conclusions stand, but the committed probe should repeat
  cells and warm up.

### 9. Should-fix (design choice): compare honestly with a deterministic recalibration; on the evidence it is better

Findings 1 and 2 make "recalibrate only" much stronger than the plan allows. Its argument, "no
per-fit model fitted on one family of designs can carry the second cause to a user's data",
holds only for a model with no term for design composition. A refit that would plausibly carry
both causes:
- calibrate each member through the call the Super Learner makes (`sample_weight` = ones; plus
  a genuinely weighted arm, if finding 1's library fix is taken);
- add small rows (1k, 2k) to the grid, where longitudinal and survival fits live;
- add a composition covariate from theory: the count of high-cardinality columns, for example
  columns with more than k distinct values, beside the width. Split search costs about
  n log n per continuous column and about n per binary one. It can be computed at plan time
  from the role's design with no fit;
- fit on several design families (harness mixed, all continuous, mostly binary, a longitudinal
  history design, rare-event person-interval rows) and report the per-family spread.

This is deterministic (no timing noise in a warning; the same data gives the same statement),
costs nothing at fit time, needs no RNG care, and keeps the declared hardware assumption
meaningful. A pilot times on the user's machine, which both overlaps with and contradicts the
SPREAD's "2x for other hardware" assumption.

It still needs one piece of plumbing, the high-cardinality column count per role, but that is a
count, not a held matrix reference. If the refit's per-family spread exceeds 1.5x, that is
evidence for a pilot, and the pilot could then be designed for the residual. The plan should
present this comparison to Eric, since his card offers "recalibrate only".

### 10. Should-fix: the checks need independence and a design that can fail

- The p04 re-run's three witnesses are now design data: they motivated the change and set the
  screen margin. Report them as a regression check, not acceptance.
- The fresh witnesses (IPSI 10k x 20, ATE 5k x 60) come from the same harness generator, so
  they do not test cause 2 across designs. Add at least:
  - one witness on a different covariate family (all continuous or high cardinality);
  - one rare-event survival or hazard witness (finding 3).
- With a pilot, the timing comes from the same machine and the same covariates as the witness,
  so the 1.5x check tests only the synthetic outcome and the median transfer, and passes almost
  by construction. Add a deliberate-mutation control that must fail:
  - pilot on the baseline covariates with the continuous share inverted, or with the weights
    dropped, on a witness where that matters;
  - or, for the recalibration, set the composition coefficient to 0.
- The planned p08 rerun checks "modelled-after-pilot within 1.5x per group". That needs a
  ledger at real per-fit sizes and designs, not at the pilot's median.

### 11. Should-fix: state the deviation from the declared failure rule

`plan.md` declared that a failed witness ships that (member, task) unpriced. A1 replaces that
fallback with a redesign. That is acceptable as Eric's choice, but the plan should say so
explicitly, and say what ships if A1's own checks fail. The same failure rule (unpriced) would
apply, not a third design.

### 12. Nit: the no-change test should cover warnings, not only RNG and estimates

Pilot fits can raise `ConvergenceWarning` (saga) and sklearn warnings. Run them under
`suppressed(Warning)` like the plan step, clone fresh estimators (never the user's objects),
and extend the no-change test to `fit_warnings` and to a warning the real fit emits after the
pilot, which must still be emitted (warning-registry once-filters).

### 13. Nit: the wording overclaims

"Timed on your covariates" is not accurate for a pilot with a synthetic outcome and resampled
columns. Say "timed on a sample of your covariates with a synthetic outcome". The warning's
text also becomes run-to-run variable near the line (timing noise). Say so in the docs, and
make the unit tests drive it with a fake clock, as planned.

## Summary

The diagnosis is correct on one point: counts and plan steps are right and per-fit prices are
low. It is wrong on scope: weights are passed everywhere, not only in LTMLE and survival. It is
incomplete on the data cause: design composition (continuous share) is a measurable 5x driver,
and the pilot's resampled baseline design reproduces it wrongly. It is also incomplete on
attribution: the OpenMP threading in the LTMLE witness and the pending survival ledger. Revise
toward a recalibration through the Super Learner's call path, with small rows and a
composition term validated across design families, or justify the pilot against that option
with evidence.

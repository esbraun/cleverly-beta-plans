# X122 part (e) plan re-review (plan-e.md rev 2)

**Verdict: amend then implement.** B2 and M1 are resolved correctly. The new screening lesson
(B1/M2) still cannot show what it claims, because the screening fits' treatment model could not
use the dropped confounder even before screening. The rev 2 table also contradicts a body that was
not edited. Fix R1 to R5 in a rev 3. Only R1 needs another look before implementation (a short
check of the chosen treatment learner and the fast-tier timing). The rest can be checked in the
implementation review.

Counts: 1 blocker, 4 majors, 2 minors, 1 nit.

Reviewed at cleverly-tmle `f1b5596c`, scikit-learn 1.9.1, `.venv/bin/python`. Scratch scripts sat
under `/tmp/claude-0/x122e/review2` and were deleted afterwards. Commands ran from the repo root
with `PYTHONPATH` set to the scratch directory. Two processes at most, and every timing below was
taken with two processes running at once on 4 vCPU.

## Resolution of the earlier findings

| finding | status |
| --- | --- |
| B1 | the claim about the screen is right (below), and the witnesses are sound and can fail. The fits it is read on cannot show the claim: R1. Seed-dependence and validity wording: R4 |
| B2 | resolved. `np.ravel(C_)[0]` is right for both layouts (check 2). No other `src/` code reads legacy `LogisticRegressionCV` attributes. Nit n1 |
| M1 | resolved in substance. Fitting the whole-sample default ensemble in the fast tier breaks no rule if the plan sets it up as the TMLE default does (m1). The 40 s claim has no source: R3 |
| M2 | resolved in form: a main-path failure-mode landmark plus an index row are allowed (`example-notebooks.md` outline, "A lesson stays on the main path ... the failure mode that the examples index names"). The row wording is seed-specific: R4 |
| M3 | adequate in size (200 draws) and in what it records, with m2 |
| M4, m1 to m4, n1 | resolved in the rev 2 table. The body still holds the old text: R2 |

### Check 1: the screen's failure mode (claim is right)

`screeners.py:10-17` and `point-treatment-tmle.md` "Covariate screening" describe a lasso on
residuals after the treatment basis, with main terms and their products with the treatment.
`nonlinear_bounded_dgp` (`synthetic.py:713-723`) puts `medication_burden` (W3) into the outcome
only through `tanh(W3 W4)`, and `age` (W4) only through that and `tanh(|W4|)`, inside an expit.
Flipping (W3, W4) to (-W3, -W4) leaves the mean unchanged and flips W3 (or W4), so with no
treatment in the picture their linear association with the outcome is exactly zero. Given the
treatment it is small but not zero, because the propensity (`0.5 W2 W3 + 0.3 1(W4>0)`,
`synthetic.py:620`) breaks that symmetry. Both are confounders.

`scr.py`: 30 draws of `navigation_data(n=1000)` plus 40 seeded noise columns, `screen_by_outcome`
on all rows (8.9 s):

```text
min 1 share keeping each program col over 30 seeds [1.0, 0.8, 0.17, 0.2] mean noise 5.4 draws with >=1 noise 0.77
min 4 share keeping each program col over 30 seeds [1.0, 0.8, 0.23, 0.23] mean noise 5.9 draws with >=1 noise 1.0
3 min 1 kept 1 prog [1, 0, 0, 0] noise 0
3 min 4 kept 4 prog [1, 0, 1, 0] noise 2
5 min 1 kept 1 prog [1, 0, 0, 0] noise 0
5 min 4 kept 4 prog [1, 0, 0, 0] noise 3
```

So the screen drops `medication_burden` and `age` on about 4 draws in 5. It also drops
`prior_utilization`, the strongest propensity term, on 1 draw in 5. On draws 3 and 5 the noise
columns come from the `min_retain=4` floor, not from the lasso. The witnesses can fail: "fewer
than 44 kept" fails a no-op screen, and "omits at least one program column" fails a screen that
keeps every confounder.

### Check 2: B2 (`b2.py`)

```text
legacy True C_ ndarray (1,) ravel0 0.02682695795279726 n_iter_ (1, 5, 8, 1) coef_ (1, 4) intercept_ (1,)
  describe ok C 0.02682695795279726 penalty deprecated l1_ratio None n_iter 14
legacy False C_ float () ravel0 0.02682695795279726 n_iter_ (5, 1, 8) coef_ (1, 4) intercept_ (1,)
  describe ok C 0.02682695795279726 penalty deprecated l1_ratio None n_iter 14
```

(The `describe ok` lines ran against the worktree's edited `_mechanism_fit.py`, which already has
the planned one-line change.) `C_`, `n_iter_` (read through `np.asarray(...).max()`), `coef_`,
`intercept_` and `classes_` all give the same values in both layouts. `git grep` over `src/`,
`tests/studies` and `scripts` for `C_`, `l1_ratio_`, `coefs_paths_`, `scores_` and `Cs_` finds only
`_mechanism_fit.py:190`. The `n_iter_` readers in `sensitivity/simulated_confounding.py:1596` and
`_simulated_confounding_survival.py:299` use their own `LogisticRegression`.
`default_library_learner` (`_support.py:771`) tests for `library is None`, so the support labels
do not move.

## Findings

### R1. blocker: the screening fits' treatment model cannot use `medication_burden`, so screened and unscreened fits do not differ on the lesson's point

Rev 2 keeps the rev 1 screening learners (3.1: "treatment = main-terms logistic"). The propensity
uses W3 only through `0.5 W2 W3` and W2 only through `-0.4 W2^2 + 0.5 W2 W3`. A main-terms
logistic sees neither term. One check on 50,000 rows, seed 3:

```text
main-terms logistic coefs {'discharge_risk': 0.489, 'prior_utilization': -0.009, 'medication_burden': -0.019, 'age': 0.101}
drop [] logloss 0.6615
drop ['medication_burden'] logloss 0.6616
drop ['medication_burden', 'age'] logloss 0.6628
```

Dropping `medication_burden` leaves this treatment model unchanged, and the unscreened model is
already wrong in the same direction. Both fits therefore rest on the outcome model alone. The
lesson's reading, that a dropped confounder leaves validity resting on the outcome model, is true
of the unscreened comparator too, and the printed estimates show it (`p2.py`, seed 7, truth
0.1629: unscreened 0.1476 (SE 0.0108), screened 0.1486 (SE 0.0096)). Read beside these fits, the
page would teach that screening changed what the fit relies on when it did not. This breaks the
comparison rules: name the mechanism before the output and show it with evidence
(`example-notebooks.md` "Comparisons").

Remediation, pick one:

- (a) Use a treatment learner that can represent the propensity in both screening fits, such as
  the page's shallow booster classifier, which captures the pairwise `W2 W3` term at depth 2. Then
  the unscreened model can be right and the screened model cannot, and the contrast is real.
  Cost (`p3.py`, seed 7): unscreened 14.9 s, screened 11.9 s, about 10 s more than the logistic
  pair. Estimates: 0.1465 (0.0103) and 0.1461 (0.0104). See R5 for the budget.
- (b) Keep the logistic, and narrow the lesson to the selection itself: what the screen keeps and
  why. Say in plain words that neither treatment model can see the curved terms, so the estimates
  cannot show the cost, and read any consequence only from a probe arm with a flexible treatment
  model.

Under either option, write the consequence reading in two branches fixed in advance and choose
between them from `summary.log`. If the screened fit's bias and coverage match the unscreened fit's
within MC error, say that here the outcome model made up for the dropped columns, and that this
depends on the outcome model being right. Otherwise name the measured bias or under-coverage. A
stronger visible failure would add an outcome model that misses `tanh(W3 W4)` (main-terms linear).
Then the reference's "biased when the outcome regression is not consistent" shows in numbers. That
is optional.

### R2. major: the rev 2 table supersedes text the body still holds, and one listed edit is missing

Only 3.2 is marked superseded. The rest of the body still says the opposite of rev 2:

- section 1 item 2 (slow-cell rule)
- section 2, the screening bullet: no "linear", although the B1 row lists section 2
- 3.1 rows: At a glance ("beside the default's"), `plan-fits` (the refused `cross_fitting=` call),
  `default-fit (declared slow)`, `weights` ("the same table for the default fit stays in the slow
  cell"), `interpret` ("the default vs declared comparison read through the probe"), the
  `screening` row (Go deeper, the old reading), and the Go deeper order
- the word-budget sentence: screening is now on the main path, so it counts toward the 2,000 words
- section 4: "kept the four program columns in every fold", "weight 1 on the lowest-risk
  candidate", and `check_refits` on "the default fit's weights"
- section 5 (default fit, 45 s per draw, 2.5 CPU-h)
- section 7 (slow-cell paragraph, "falls under the existing `docs/examples/` area")
- section 8 step 2, and section 9 question 1

An implementer or implementation reviewer who checks against the body will build or accept the old
plan. Remediation: rewrite these sections in rev 3, or list every one in the rev 2 table as
superseded together with its replacement text.

### R3. major: the default fit's cost and estimate are quoted with no printed or committed source

Rev 2 says the cost is "stated in words (about 40 s here on one core, measured, not printed)". It
also removes the default fit from the probe (the M3 row). The code-cell rule allows a number only
when a stored output prints it, or, for a number from repeated draws, when it comes from a
committed probe file listed in `UNPRINTED_DECIMALS`. Neither source exists for that number, and
wall-clock time depends on the machine. At a glance and `interpret` (R2) still promise the default
estimate.

Remediation: print the `planned_fits` counts (10 fits, 180 candidate fits). For the time, borrow
the owning page's range, "30 to 120 seconds" (`docs/user-guide/methods-learners.md:88-89`), with a
link. If the page must quote a time measured on this law, time one default fit in the probe, log
it, and list it in `UNPRINTED_DECIMALS`. Remove every mention of a default TMLE estimate from At a
glance and `interpret`.

### R4. major: the screening reading and index row state one draw's outcome as the rule, and the validity reading is not pinned

- The index row says the screen "dropped two real confounders". It does so on about 65% of draws
  (check 1). On others it keeps `age`, or drops `prior_utilization`. Write the row in general
  terms ("can drop confounders whose link to the score is curved"). Let the page name the columns
  its printed set shows.
- The callback asserts only "omits at least one program column". The reading will name specific
  columns, so assert the exact set of dropped program columns that it names. If it says noise
  passed, assert the count, and tell apart columns the lasso chose from columns the floor added:
  print `screen_by_outcome(..., min_retain=1)` too, or explain the floor. On draws 3 and 5 every
  noise column came from the floor.
- Say once that the fit screens each training set and that its sets can differ from the printed
  whole-sample set. Rev 1 said this; rev 2 dropped it.
- Say that the package default floor keeps all 44 here, so this happens only because the page sets
  `min_retain=4`.
- The validity reading has to carry the owning page's conditions in plain words
  (`point-treatment-tmle.md` "Covariate screening", lines 1262-1271): the estimate stays consistent
  only if the outcome model is; it is biased if the outcome model is not; and the printed interval
  also needs the outcome model's error to shrink faster than $1/\sqrt{n}$, which a flexible model
  such as the booster is not shown to do, so the screened fit's interval has no guarantee. Link the
  page. Because the lesson is now on the main path, `interpret` must state this caveat once. The
  robustness value refuses a screened fit (`screened` in `_mechanism_stack.py`). The page runs it
  on the declared fit only. Keep it that way.

### R5. major: the fast-tier budget is understated, and the default-floor witness costs a full fit

Rev 2 gives about 41 s. Measured cell compute at seed 7 (`p1.py` and `p2.py`, run at the same
time):

```text
declared                        7.3 s
discrete                        7.9 s
robustness                      0.0 s
assess                          0.0 s
whole-sample default SL x2      9.4 s
unscreened 44                   8.0 s
screened min4                   9.1 s
screened default floor          8.9 s
default-floor minus unscreened psi 0.0 se -1.734723475976807e-18
```

That is 50.5 s before data, plotting, printing and kernel overhead, against the 60 s limit. R1
option (a) adds about 10 s and goes over. The default-floor witness holds (identical psi, SE
difference 1.7e-18, so 1e-12 is safe), but it pays a whole fit to show what a mask shows.

Remediation: replace the default-floor fit with
`screen_by_outcome(..., min_retain=None).all()` and a printed `default_min_retain` value (cheap),
or move the equality to the probe. Measure the whole page with `scripts/execute_notebook.py`
before writing readings. If it is still near 60 s, refit the discrete ensemble from the declared
fit's folds or drop the spline candidate from it. Write the measured total into the plan.

### m1. minor: specify the whole-sample "default ensemble" as the TMLE default builds it

`SuperLearner()` alone uses `n_folds=10` (`super_learner.py:272`), and its task defaults to
regression. The TMLE default uses `CrossFitting.learner_folds=5` (`methods.py:617`). Specify
`SuperLearner(task="regression", n_folds=5, clip=(0, 1), random_state=S)` on (treatment,
covariates) for the outcome, and `SuperLearner(task="classification", n_folds=5, random_state=S)`
on the covariates for the treatment. The reading should say that these are fitted once on all rows
and that the TMLE fit refits them in each training set, so its weights differ a little. No
`thread_limit` wrapper is needed, because `SuperLearner.fit` fits each candidate through
`fit_learner` under `thread_limit()` (`_fitting.py:281`). The "explicit, cheap learners" rule is
about estimate fits, whose cost its reason quotes, so a 9 s ensemble fit outside `estimate` is
consistent with it. Say so in the plan.

### m2. minor: make the probe's configuration check mechanical and record the paired difference

"A `CONFIG` dict ... mirrored by the callback" needs a rule for comparing it. Compare each
learner's `get_params(deep=True)` (or the `repr` of each `TMLEMethod`) and the noise-column
construction (count, generator, seed offset). Include `min_retain`, folds and bounds. Have
`summarize.py` report the paired screened-minus-unscreened estimate difference (mean and SD), and
the share of draws that drop each program column, since the R1 and R4 readings come from these.
State that S lies outside 9000..9199. If R1 option (a) is chosen, the probe takes the new treatment
learner, at about 40 s per draw, which is still under 2.5 CPU-h. For the discrete picks, the
fold-averaged weight is enough: with 5 folds, each mean weight is a multiple of 0.2 and equals the
share of folds that picked that candidate.

### n1. nit: give the B2 test a value witness, and record the unreachable penalty label

The B2 row's tests check that nothing crashes. Also assert that the recorded `C` equals
`float(np.ravel(final.C_)[0])` and is one of the grid's `Cs`, so a fix that read the wrong element
or a default would fail. Note in the PR body that the new form records `penalty="deprecated"`
with `l1_ratio=None`, which `_resolved_penalty` (`_mechanism_stack.py:274`) would read as `"l2"`.
The `cv_penalty` refusal at :287 fires first, so no output moves.

## Answers to the focus questions

1. The screening claim is correct, and the witnesses are sound and can fail. A failure mode on the
   main path is allowed: it is not a refusal, it runs and prints numbers, and the index names it.
   As built, though, it cannot show its point (R1), and its reading must follow R4.
2. Fast-tier whole-sample default fits break no rule (m1). Describing the default TMLE cost without
   running it is honest only from the printed `planned_fits` counts and the owning page's 30 to
   120 s range, or from a probe log (R3). The budget is tighter than rev 2 says (R5).
3. `np.ravel(C_)[0]` is correct for both layouts, and nothing else reads legacy attributes (check 2).
4. The probe is adequate, with m2, and it changes if R1 option (a) is chosen.

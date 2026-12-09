# X131 Part B plan review 2 (plan-B.md rev 2)

**Verdict: amend then implement.**

Plans commit read: `01ed2de` (local HEAD). The brief says it was merged to plans main as `72eb119`,
but that object does not exist in this clone (`git cat-file -t 72eb119`: "Not a valid object
name"), so I could not confirm that the merge is identical. Code: cleverly-tmle `7fec4e78`, read
with `git show 7fec4e78:<path>`. The worktree holds implementation work in progress (commit
`d8d3c2fa` and uncommitted edits), and none of it was read as the reference.

This is a repeat review. I read `plan-B-review.md`, its remediation table, and
`git diff 37c149c 01ed2de -- rows/X131/plan-B.md rows/X131/scope.md`. I checked each fix and the
sections it touched. I did not re-review unchanged sections.

Counts: blocker 0, major 2, minor 6, nit 1.

## Commands run

Scratch scripts were in `/tmp/claude-0/.../scratchpad/reviewB2` and were deleted. The outputs are
quoted below. Every script ran with `.venv/bin/python` and `OMP_NUM_THREADS=1`.

- **R1, gates** (`pp.py`). Exact binomial with Wilson 95% limits, against the plan's 5 "Pass
  probabilities" and its "Interaction sizes" rule (200-fit observed rate at least 0.85, so k ≥ 170):
  ```
  size R=3000 0.05 0.9999 / 0.055 0.9931 / 0.06 0.8965 / 0.065 0.5484
  power R=1000 0.78 0.6079 / 0.80 0.9671 / 0.85 1.0000   (min passing k = 777)
  M1 R=500 0.93 0.6126 / 0.95 0.9876 / 1.0 1.0000
  M2 R=1000 0.05 1.0000 / 0.15 0.9868 / 0.17 0.6809 / 0.20 0.025 (max passing k = 175)
  family-wise size .05, power .85, M1 .95, M2 .05: 0.9742; with M1 at 1.0: 0.9989
  rule(200) pass & D gate fail: p=.75 0.0004, .78 0.0033, .80 0.0014, .82 0.00004, .85 0
  D-cell size reading "Wilson lower > 0.075" at R=1000: 2.6e-8 at 0.05, 4.3e-5 at 0.06
  Wilson 91/91 [0.959, 1.0]; normal-approx power at mean t 4.06 sd 0.85 -> 0.998;
  t 3.31/1.07 -> 0.940; 3.07/1.09 -> 0.904; t 2.5/1.0 -> 0.804
  ```
- **R2, pilot jsonl summary.** Per file: rate, mean and sd of `t`, min `t`, `permute_x` rate.
  - `fINT055a` (45 fits): survival 1.000, `t` 3.96 / 0.81, min 2.35, perm 0.000.
  - `fINT055b` (46 fits): survival 1.000, `t` 4.16 / 0.88, min 2.07, perm 0.022.
  - `fINTc` (γ = 1, 33 fits): survival `t` 5.03 / 0.95, perm 0.091.
  - `fCINTc055` (36 fits): censoring 0.944, `t` 3.07 / 1.09, perm 0.056.
  - Seeds are distinct within each file. No INT55c file exists.
- **R3, Part A F-cell observed shares** (committed `property-replicates.parquet` of
  `survival-calibration-continuous`, `record_<run>_observed_share`, min to max):
  ```
  F1 (C)  survival 0.406-0.482  censoring 0.322-0.398
  F2 (Cc) survival 0.494-0.570  censoring 0.236-0.305
  F3 (Ch) survival 0.172-0.233  censoring 0.560-0.638
  ```
- **R4, test item 3 as written** (`t3.py`). Law `C`, true curves, n = 400, 60 draws, HGB with
  `max_iter=20` and `early_stopping=False`. Both runs; the shipped split and `same_half`:
  ```
  survival  mean t 0.21 sd 0.86 degenerate 0 same_half reject 1.00
  censoring mean t -0.21 sd 0.94 degenerate 0 same_half reject 1.00
  elapsed 13.7s
  ```
- **R5, the item 4 treatment witness** (`t4.py`). `A ~ Bern(0.5)` independent of `L`, Weibull
  event with `η = 0.3L1 + 0.3L2 + 0.2A + A·L1 − 0.5(1−A)·L1`, censoring on `L2` only. The curve is
  the true reduction `S(·|L)`, the A-mixture. Survival run only:
  ```
  n 2000 reps 10: shipped 1.00 dropA 0.00 global 0.00  elapsed 12.1s
  n 1000 reps 10: shipped 1.00 dropA 0.00 global 0.00  elapsed 8.1s
  ```
- **R6, item 6 on witnesses like item 4's** (`t6.py`). The share of treated rows in the top decile
  of `D`, over five draws at n = 2000:
  ```
  P(A=1)=0.5, effect in both arms      [0.66 0.78 0.43 0.56 0.54]
  P(A=1)=0.5, effect in treated only   [0.47 0.68 0.51 0.52 0.52]
  P(A=1)=0.2, effect in treated only   [0.14 0.40 0.29 0.48 0.32]
  ```

## Findings

### 1. major: the γ = 0.55 confirmation cannot run in the design test, and its cost is not budgeted

`plan-B.md:334-338`: "The design test fits 200 replicates of each of `INT55`, `INT55c`, `CINT` and
`CINTc`". The fallback reads 200 more fits at each of 0.6, 0.7 and 0.8.

That is at least 800 fits × 4.9 s ≈ 1.1 CPU-h, and up to 3,200 fits ≈ 4.4 CPU-h if every law
falls back. Section 3 (`:260`) puts the design test in the artifact tier, and
`tests/ci-budget.json` caps a unit at 1,500 s. So the work cannot be a test.

Part A did not run its fits in a test either. Its 200 confirmation fits ran in pilot P0, a
committed run (`tests/studies/survival_calibration_continuous_pilot`). The design test only reads
P0's summary (Part A plan `:459-463`, `:538-539`; `test_survival_calibration_continuous_design.py`
docstring). The 5 budget (`:392-397`, about 29 CPU-h) also leaves the run out.

Statistically, the modified remediation is adequate (R1):
- The rule and the D gate agree. A law that passes the 200-fit rule then fails the R = 1000 power
  gate with probability at most 0.0033 (at true power 0.78).
- The plan's 91 INT55 fits (91/91, Wilson lower 0.959) already show that INT55 keeps γ = 0.55.

The gap is where the run happens and what it costs, not the 91 against 200.

**Remediation.** Make the confirmation a committed pre-declaration pilot run (P0, as in Part A)
that the design test reads and checks against the rule. Add its 1.1 to 4.4 CPU-h to the budget.
Put it in section 8 step 3, before the declaration.

### 2. major: test item 4 does not reach the arm coding, and the plan does not say where `X` is assembled

Finding 4 of review 1 asked for two things:
- the arm code tested on a string-labelled treatment;
- a witness that fails when `A` is dropped.

The fix adds item 4 (`:286-292`). It reads the true reduction curve `S(·|L)`, which is oracle
arrays, and treats "the treatment column holding the string labels" and "the `A` column dropped
(a test-only mutation of the assembly)" as reached on that path.

The plan does not settle where `X` is assembled:
- Section 3 (`:250`) gives `_pit.local_reading(before, through, time, status, grid_end, curve, X,
  regressor, seed, …)`, which takes `X` already built. It puts "the arm coding of section 1 item 1"
  in `diagnostics.py` (`:251`).
- Section 2.4 (`:222-224`) says `_pit.local_reading` "assembles `X` with the arm code, splits,
  seeds and tests, so only the record read is F-only".

On oracle arrays, the only entry point is `local_reading`, so the test never calls
`result.estimator._arms`. A string label can reach it only as an `X` the test built itself.

Consequence: an implementation that codes `A` wrongly in `diagnostics._local_reading` passes
item 4. One such defect is item 6 below: the `result.arms` fallback, which compares an integer
column with `"1"` and returns all zeros. The O cells would not see it either.

The witness itself is sound and cheap. R5 measures shipped 1.00, `A` dropped 0.00 and global 0.00,
at about 1.2 s per draw at n = 2000. The 40 draws take about 50 s, which fits the fast suite.

**Remediation.** Pick one:
- (a) `local_reading` takes the raw treatment, the arm labels and `L`, and does the coding itself.
  2.4 then holds, and the O cells and item 4 exercise the coding.
- (b) Item 4 goes through `local_calibration(result)`. Fit once on string-labelled data, then
  `dataclasses.replace` the record's four arrays with the oracle reduction curve, and apply the
  `A`-dropped mutation at the assembly in `diagnostics`.

Then fix 2.4 or section 3 so they agree. n = 1000 or 20 draws would suffice (R5).

### 3. minor: test item 6's treated-share criterion fails by design

`:302-304` requires "the top decile's treated share is above 0.8 or below 0.2 (the miss sits in
one arm)". Under the reduction `S(·|L)`, both arms deviate from the A-mixture, in opposite
directions. `D(x) = Σ(r̂ − w)^2` is blind to the sign, so the top decile holds both arms.

R6 measures 0.43 to 0.78 with the effect in both arms and 0.47 to 0.68 with the effect in the
treated arm only. Even with `P(A=1) = 0.2` and the effect in the treated arm only, it measures
0.14 to 0.48. Review 1's remediation for finding 11 proposed this criterion, so the error is that
review's.

**Remediation.** On the item 4 witness, test that the top decile's mean `|L1|` exceeds the bottom
decile's. The A×L1 miss grows with `|L1|` in both arms. Alternatively, test that the `|L1|`
column's absolute mean in the top decile is above its 80th percentile, as review 1 E6 did for the
`L1·L2` case. Drop "the miss sits in one arm".

### 4. minor: M2's stated reason is backwards

`:358-359`: M2 "fails if the regression's input stops carrying them" (the covariates). It cannot.
If the shipped path lost `X`, the permuted run would also have no `X` signal, its rate would stay
near 0.01, and M2 would pass. D1 is the cell that goes red in that case.

M2 fails, with a Wilson upper limit above 0.20 (more than 175/1000 rejections, R1), only when the
detection survives a permutation of `X`. That happens in three cases:
- D1's rejections come from a global bin-mean shift rather than from local structure (Part A's
  global test reads 0.022 on INT55, R2);
- the split leaks, which M1 already covers;
- the `permute_x` mutation does not reach the regression.

So M2 is a specificity witness: D1's power is covariate-borne, which is a real claim. It passes
with probability about 1 under a correct implementation (pilot 1/91), and it tests nothing about
the loss of `X`. The red reading at `:377` ("the control cannot see its failure") inherits the
same confusion. Review 1 finding 12 stated the same wrong reason.

**Remediation.**
- Reword `:358-359`: "M2 shows that D1's detection runs through the covariates: with the rows of
  `X` permuted it falls below the gate. A shipped path that lost `X` fails D1, not M2."
- Reword the red reading: "M2 above its gate: D1's detection is not covariate-borne, so D1 cannot
  stand as a local-power cell; a blocker".

### 5. minor: `seeded=False` for a fit with `random_state=None` is unreachable

Item 6 (`:63-66`), test item 5 (`:298`) and Q4 (`:511-513`) say that a fit with `random_state=None`
gives an unseeded reading. The code says otherwise:
- `ContinuousSurvivalTMLE.fit` resolves the seed first (`engine.py:1014`,
  `seed = self._resolved_seed()`);
- it stores `stored = self._copy(seed)` (`engine.py:1036`) as `result.estimator`;
- `_copy` sets `random_state = seed` (`engine.py:986-989`);
- the docstring says so: "`None` draws one seed per fit, which the result's stored estimator
  records" (`engine.py:541-543`).

So `result.estimator.random_state` is always an int, every reading of an engine-produced result is
seeded and reproducible, and test item 5's assertion fails.

**Remediation.**
- Remove the `random_state=None` branch.
- `seeded=False` remains only for an explicit `seed=None` path, if one is kept, or for a result
  with no estimator (see finding 6).
- Test item 5 asserts instead that a fit with `random_state=None` gives a reading reproducible
  from the result.

### 6. minor: the arm-coding fallback from `result.arms` does not match the code

The primary claim is true. `result.estimator._arms(data.treatment)[1]` (`engine.py:732-760`)
rebuilds the fit's 0/1 code:
- the stored estimator keeps `arms` and `reference` (`_copy`, `:986-991`);
- the coding is deterministic given those.

The fallback is false. "A result with no estimator codes the arms from `result.arms` the same way"
(`:33-34`) cannot work:
- `result.arms` is `arm_labels`, the arm names (`engine.py:1057`, `result.py:1599`
  `arms: tuple[str, str]`), not a map from names to levels.
- With `arms=None`, the names are `str(level)` (`:741`). A 0/1 column then gives
  `("0", "1")`, and `treatment == "1"` is false everywhere, which codes every row 0.
- With declared `arms={"treated": 1, …}`, the names carry no levels at all.

The engine always stores the estimator (`:1064`), so the fallback serves only hand-built results.
The library already refuses that case elsewhere: `truncation_curve` raises when
`result.estimator is None` (`diagnostics.py:958-962`).

**Remediation.** Withhold the test when `result.estimator is None`, with a reason ("the reading
needs the fitted estimator to code the arms"), or refuse it as `truncation_curve` does. Delete the
`result.arms` sentence. `censored_pit_configuration` needs the estimator anyway
(`_interpretation.py:679`, `continuous_survival_learners(estimator, n)`).

### 7. minor: the red F-cell reading cannot be expressed in the scope literal

`:368-371`: an F cell above its gate leaves "the rule of that run … descriptive … for the
configuration the law represents".

`check_scope_containment` (`_interpretation.py:2849-2955`) and `_share_axis_problems`
(`:2958-3010`) split the laws two ways:
- **Cc.** F2 is the only competing-risks size cell, so a red F2 must drop `competing_risks` and
  cause count 2. That can be expressed (families `{"survival"}`, causes `{1}`).
- **C and Ch.** These differ only in the observed share, a single interval read against the
  passing size cells' minimum and maximum. In Part A's draws of the same laws (R3), F1's shares
  (survival 0.406-0.482, censoring 0.322-0.398) lie strictly between F3's and F2's.

A red F1 with green F2 and F3 therefore leaves containment satisfied over a range that covers F1's
configuration. The registry would still license the configuration the red cell measured, and test
item 8 would pass.

**Remediation.** Declare the mapping now:
- F2 red: survival / `{1}`.
- F3 red: the share range is recomputed from F1 and F2.
- F1 red: the rule stays descriptive, with no row, because no share interval excludes C's
  configuration.

The power-cell readings (`:372-376`) already match the code. See "Checks with no finding".

### 8. minor: INT55 is near saturation, and INT55c was not piloted

`:442-445` say the γ = 0.55 laws are "informative but not saturated" at mean `t` 4.06. The pilot's
own numbers say otherwise (R1, R2):
- the normal-approximation power at mean `t` 4.06 and sd 0.85 is 0.998;
- the minimum `t` over 91 fits is 2.07;
- the rule only raises γ, so D1 will read about 1.0, and the 0.75 gate cannot see a defect that
  cuts `t` by 40%.

The survival run's near-gate cell will be D2. INT55c has no pilot read. Scaling INTc's
`t` = 5.03 at γ = 1 by INT's own ratio (4.06 / 8.23) gives `t` ≈ 2.5 to 2.8, power about 0.80 to
0.88. The rule then passes with probability 0.04 to about 0.75 (R1). A fallback to γ = 0.6 or 0.7
is therefore likely, which would make "the power on the `γ = 0.55` laws" (`:405-406`) and the law
name wrong.

**Remediation.**
- Say that INT55 is near saturation and that D2 is the survival run's informative cell.
- Word the scope sentence as "the power on the declared interaction sizes".
- Optionally read 40 INT55c fits in P0 first, so that the declared γ is known before the 200-fit
  confirmation.

## Nits

1. `:386-387`: "0.998 at the pilot's mutation rates" computes to 0.9989 (R1), so it should read
   0.999.

## Checks with no finding

- **Section 5 pass probabilities.** Size 0.9999 / 0.993 / 0.897, power above 0.9999 (0.967 at
  0.80), M1 0.988, M2 about 1, and the family-wise 0.974 over 12 size, 4 power and 3 mutation gates
  all reproduce (R1), apart from nit 1.
  - The six D-cell size readings routed as red (`:378`) add at most 2.6e-8 each at 0.05.
  - The budget arithmetic (F 12.3, O 5.5, D 8.2, D5 1.4, M1 0.3, M2 0.3, primary 0.8; 28.7, about
    29 CPU-h) is right, apart from finding 1.
- **Red-cell readings for power cells and the registration tuples** (`:372-376`, `:402-405`). The
  tuples name F1-F3 and D1, D2 (survival) or D3, D4 (censoring).
  - `check_scope_containment` takes the product over `outcome_families` per kind
    (`_interpretation.py:2919-2928`) and requires `causes` ⊆ the passing cells' cause counts
    (`:2989-2994`).
  - A red D1 or D3 therefore leaves only the competing-risks power cell, so the rule must narrow to
    `{"competing_risks"}` with cause count `{2}`. F2 still covers that on the size side.
  - A red D2 or D4 narrows the rule to `{"survival"}`, `{1}`. Both red leaves no passing power
    cell. These match the plan.
  - The `_share_axis_problems` extension to the local kind (`:254`) is needed, because `pit` there
    tests `== frozenset({CENSORED_PIT_KIND})` (`:2977`). The plan lists it.
- **The M2 gate's arithmetic.** It passes at true rates up to about 0.15 (0.987) and fails at
  0.20 (0.025). For what it tests, see finding 4.
- **Test item 3** (`:281-285`). It fails when its target is wrong:
  - R4: `same_half` rejects 60/60 in both runs;
  - a shipped path whose split leaked would push the mean `t` far above 0.5;
  - the correct path reads mean `t` ±0.21 against the ±0.5 window, about 4 standard errors of
    margin;
  - 13.7 s for both runs, single-threaded, which fits the fast suite.
  An unstudentized statistic would sit near 0 and pass here, but item 2's hand computation covers
  studentization.
- **Test item 4's statistics** (setting aside finding 2). The reduction witness gives exact
  `E[c|L] = w`. Shipped detection is 1.00 against 0.00 with `A` dropped (R5), so it fails when `A`
  does not reach the regression. It costs about 50 s for 40 draws at n = 2000, which fits within
  `tests/ci-budget.json`.
- **Primary arm-coding claim.** `_arms` rebuilds the fit's code from the stored estimator
  (finding 6 covers the fallback only).
- **Findings 1, 6, 7, 9, 10, 13, 15 and 16, and nits 1-4, of review 1.** The fixes are in place
  as the remediation table states:
  - item 1(a)/(b) and 2.1's last sentence;
  - 2.4's conservative argument, with the O cells on the shipped path (subject to finding 2);
  - `early_stopping=False` and the 24,000-row `n_iter_` check;
  - the evidence-pipeline files;
  - the docs pages;
  - the 60-draw item 3;
  - the plot refusals and the full `plotting` table;
  - the nuisance-standard paragraph;
  - the locators.
- **Finding 14's rule.** It is declared, and it agrees with the D gate (R1). Finding 1 covers where
  it runs.
- **scope.md.** It records the Q1 decision.

## Remediation (plan rev 3)

| finding | adopted or rejected | section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | 5 "Interaction sizes" (P0 pilot, `survival_calibration_local_pilot.py`, summary `survival_calibration_local_p0.json`); 5 budget; order of work step 3 | 200 fits each of INT55c, CINT and CINTc run in a run-only P0 pilot before the declaration, with the declared fallback to γ 0.6, 0.7, 0.8; INT55 keeps the 91/91 pilot reading |
| 2 | adopted | 1 item 1 (`_covariate_matrix(result)` in diagnostics); 4 item 4 (a) through `local_calibration` with string labels, record arrays replaced by the reduction curve and the arm dropped by patching `_covariate_matrix`; (b) 16 oracle draws at n = 1000 | |
| 3 | adopted | 4 item 6 (top minus bottom tenth of `abs_mean_L1` above 0.5) | |
| 4 | adopted | 5 M2 reason rewritten | |
| 5 | adopted | 1 item 6 (`seeded` is True for every fit, since the engine records its resolved seed); 3 (unseeded test asserts reproducibility) | |
| 6 | adopted | 1 item 1 (no `result.arms` fallback; a result with no estimator withholds) | |
| 7 | adopted | 5 red-cell reading (F2 to survival/{1}; F3 recomputes the share range; F1 descriptive) | |
| 8 | adopted | 5 laws and 5.1 readings (INT55 near saturation, D2 the informative survival cell; INT55c settled by P0) | |
| nit 1 | adopted | 5 pass probabilities (0.999) | |

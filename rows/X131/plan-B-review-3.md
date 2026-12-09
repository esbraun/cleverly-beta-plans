# X131 Part B plan review 3 (plan-B.md rev 3)

**Verdict: amend then implement.**

Plans commit read: `347a181` (rev 3; the working copy of `rows/X131/plan-B.md` is identical to it).
Code: cleverly-tmle `7fec4e78`, read with `git show 7fec4e78:<path>`. The worktree holds
implementation in progress (`d8d3c2fa`, `0168a98d`, `9bf60b86` and uncommitted edits). I read it
and ran its witness helpers to measure the plan's test thresholds, but I did not review it as the
plan.

This is a narrow repeat review. I read `plan-B-review-2.md` and its remediation table, and
`git diff 01ed2de 347a181 -- rows/X131/plan-B.md`. I checked each review-2 finding against the
table and reviewed only the sections the diff touched:
- section 1 items 1 and 6;
- section 2.4's last paragraph;
- section 4 items 4, 5 and 6;
- section 5: the laws, P0, M2, the F-cell red reading, the pass probabilities, the budget and the
  registration sentence;
- 5.1's readings;
- the order of work.

Counts: blocker 0, major 0, minor 4, nit 4.

None of the findings changes the design. Each one is a wording fix or one more declared mapping.
The P0 pilot, the item 4(a)/(b) design and the item 6 criterion are sound in substance.

## Commands run

Scratch scripts were in `/tmp/claude-0/.../scratchpad/reviewB3` and were deleted. The outputs are
quoted below. Every script ran with `/home/user/cleverly-tmle/.venv/bin/python` and
`OMP_NUM_THREADS=1`.

- **S1, P0 arithmetic** (`pp.py`). Exact binomial with Wilson 95% limits. The rule is k ≥ 170 of
  200, and the D gate is Wilson lower ≥ 0.75 at R = 1000. True power was scanned on a 0.001 grid
  from 0.70 to 0.95.
  ```
  min passing D k 777
  max joint P(rule pass & D fail) 0.0034 at p 0.783; there P(rule pass) 0.0111, P(D fail|p) 0.307
  0.75 rule 0.0004 Dfail 0.9746 joint 0.0004
  0.78 rule 0.0085 Dfail 0.3921 joint 0.0033
  0.8 rule 0.0430 Dfail 0.0329 joint 0.0014
  0.82 rule 0.1554 Dfail 0.0002 joint 0.0000
  P0 base 0.871 CPU-h   all fall back to 0.8 3.32 CPU-h
  91/91 wilson (0.9595, 1.0)
  INT55 power at mean t 4.06 (sd 0.85) cut by 40% 0.824 / 43% 0.784 / 45% 0.755 / 50% 0.675
  ```
- **S2, the item 4 and item 6 witness** (`w.py`). This used the worktree's `_treatment_draw`, which
  is the plan's witness: `L1 ~ N(0, 1)`, `A ~ Bern(0.5)`, event rate `0.5·exp(2·A·L1)`, censoring
  on `L1` only, and the reduction curve read. It ran through `_pit.local_reading`, with the arm
  column zeroed for "dropped" and `diagnostics._where` for the table. There were 30 draws per row,
  and the split seed was the draw seed.
  ```
  n 1000 default HGB: shipped t min 5.37 median 7.32 share>3 1.00; dropped t max 1.60 share<2 1.00;
                      abs_mean_L1 gap min -0.46 median 0.70 share>0.5 0.73
  n 2000 default HGB: shipped t min 8.17 median 11.13 share>3 1.00; dropped t max 2.82 share<2 0.97;
                      abs_mean_L1 gap min 0.56 median 0.90 share>0.5 1.00
  n 1000 small HGB gap min 0.20 median 1.00 share>0.5 0.97
  elapsed 67.8s
  ```
  A second run (inline) took the mean gap over item 4(b)'s 16 draws at n = 1000:
  ```
  default 16-draw mean gap 0.68 min -0.26
  small 16-draw mean gap 1.01 min 0.54
  ```
- **S3, the worktree's three tests for items 4(a), 4(b) and 6.** These ran only as a timing and
  feasibility check:
  `pytest -q tests/unit/test_local_calibration.py -k "arm_column or where_table or fit_s_code" --durations=5`.
  ```
  2.74s call  test_only_the_arm_column_shows_a_curve_that_ignores_the_arm
  2.69s call  test_the_arm_reaches_the_reading_as_the_fit_s_code
  0.12s call  test_the_where_table_puts_the_miss_where_it_grows
  3 passed, 21 deselected in 6.09s
  ```
- **S4, code read.** `check_scope_containment` and `_share_axis_problems`
  (`7fec4e78:src/cleverly/validation/_interpretation.py:2849-3010`), and Part A's
  `_CENSORED_PIT_READINGS` and `_censored_pit_rows` (`:1642-1705`). Part A's registered
  observed-share ranges are survival `(0.1725, 0.5705)` and censoring `(0.236, 0.6375)`. They equal
  the F cells' extremes in review 2 R3, so Part A took its ranges from the named F cells only.

## Review-2 findings: status

| finding | status | where |
| --- | --- | --- |
| 1 (P0 run, cost) | fixed; see findings 1 and 3, nits 2 and 3 | `:349-360`, `:423-425`, `:519-520` |
| 2 (item 4 reaches the arm coding) | fixed; see nit 1 | `:31-35`, `:225-229`, `:291-302` |
| 3 (item 6 criterion) | fixed; see finding 4 | `:313-316` |
| 4 (M2 reason) | partly fixed; see finding 2 | `:380-383`; `:404` unchanged |
| 5 (`seeded=False` unreachable) | fixed; see nit 4 | `:64-69`, `:307-309` |
| 6 (`result.arms` fallback) | fixed | `:33-35`, `:309` |
| 7 (red F cells in the scope literal) | fixed in part; see finding 3 | `:392-398` |
| 8 (INT55 saturation, INT55c) | fixed | `:340-343`, `:434`, `:470-474` |
| nit 1 (0.999) | fixed | `:414` |

## Findings

### 1. minor: the P0 guarantee is stated as a conditional probability, and the joint bound is the true one

`plan-B.md:355-357` reads: "A law that passes the rule fails its R = 1000 power gate with
probability at most 0.0033 (review 2, R1)."

The 0.0033 is a joint probability, P(rule passes and the gate fails), maximised over the true power
(S1: 0.0034 at p = 0.783 on a finer grid). The conditional probability is different. A law whose
true power is 0.78 and that passes the rule fails the gate with probability 0.39, because the gate's
1,000 fits are independent of P0's 200 (S1, `P(D fail|p)`). The rule does not make a lucky pass
safe. It makes a lucky pass rare: at p = 0.78 the rule passes 0.0085 of the time.

A law can also try up to four values of γ, and the selected one is the first to pass. So the
per-law bound is the sum over the tried values, at most about 4 × 0.0034 ≈ 0.014. In practice it
stays near 0.0034, because only a γ whose true power is near 0.78 contributes.

**Remediation.** Reword `:355-357`:
> "The chance that a law both passes the rule and then fails its R = 1000 power gate is at most
> 0.0034 at any true power (about 0.014 summed over the four γ a law can try); review 3, S1."

The section 5 pass probabilities need no change.

### 2. minor: finding 4 of review 2 is half done; M2's red reading is unchanged, and the new reason omits the global route

The new M2 paragraph (`:380-383`) says that M2 "fails only if the detection survives breaking the
link between `X` and the rows (a leak through row order or through the split)". It is right that
losing `X` fails D1, not M2.

The "only" is wrong. With `X` permuted, the per-bin regression still learns each bin's
training-half mean. So `f̄ ≈ Σ_k (c̄_k^test − w)(c̄_k^train − w)`, which is positive whenever the
fitted curve has a global bin-mass shift. A correct implementation therefore fails M2 if D1's law
carries enough global miscalibration. That is legitimate detection, not a leak. Review 2 listed it
first, and Part A's global test reads 0.022 on INT55, so this does not happen on these laws.

The remediation table also asked for the red reading to be reworded. `:404` still reads:
"*M1 below its gate, or M2 above its gate*: a blocker; the control cannot see its failure." That is
true of M1 but not of M2. M2 above its gate means D1's power is not shown to be covariate-borne. It
does not mean that a control is blind.

**Remediation.**
- `:381-382`: "it fails if D1's detection survives breaking the link between `X` and the rows:
  a leak through row order or the split, or a global bin-mass shift on INT55 that the regression's
  intercept alone can learn (Part A's global test reads 0.022 there)".
- `:404`: "*M1 below its gate*: a blocker; the split control cannot see its failure. *M2 above its
  gate*: D1's detection is not shown to be covariate-borne, so D1 cannot stand as a local-power
  cell; a blocker until diagnosed."

### 3. minor: the F-cell mapping recomputes the share range for F3 only, and the registration sentence draws the range from cells that containment does not read

`check_scope_containment` reads only the cells named in `row.study[1:]` (`_interpretation.py:2872`).
`_share_axis_problems` fails a row when the row's observed-share range passes the passing named size
cells' extremes by one step (`:3001-3010`, `EVENT_SHARE_STEP = 1e-4`). The plan's tuples
(`:430-432`) name F1-F3 and two D cells, so the share range is read against the passing F cells
alone. Three consequences follow.

- **F2 red.** `:393-394` narrows the rule to `{"survival"}`, `{1}` but keeps the range. Without F2,
  the passing size cells are F1 and F3. On review 2 R3's shares, the survival range's upper end of
  about 0.570 (F2's) then sits above F1's maximum of 0.482. The censoring range's lower end of about
  0.236 (F2's) sits below F1's minimum of 0.322. Containment fails ("observed-share range outside
  the size cells' shares"), so F2 red must also recompute the range from F1 and F3. Test item 8
  would catch the omission, but the declared mapping should be complete.
- **The registration sentence.** `:429-430` reads "`observed_share_range` from the gated F and O
  cells". The O cells are not named, so containment never reads them. O1-O3 draw the same laws on
  other seeds, so their extremes differ from F's. A range widened to take in an O cell's extreme
  can pass F's extreme by more than 1e-4 and fail containment, even when every cell is green.
  Part A took its ranges from the F cells only (S4). The same sentence also contradicts the new F3
  mapping ("from F1 and F2 alone").
- **Combinations.** The F and power-cell mappings can both fire on one rule, and the plan does not
  say how they combine. For example, F2 red narrows the survival rule to survival, and D1 red
  narrows it to competing risks.

**Remediation.**
- `:429-430`: "`observed_share_range` from the passing named F cells' observed shares (the O cells
  are not named in the tuple and do not enter it)".
- `:393-395`: "F2 red narrows that run's rule to `outcome_families={"survival"}`, `causes={1}`, and
  recomputes the observed-share range from F1 and F3; F3 red recomputes it from F1 and F2".
- Add one sentence: "Narrowings from F and power cells intersect; an empty family set leaves the
  rule descriptive."

### 4. minor: item 6's 0.5 margin holds for the small regressor or n = 2000, not for the default regressor at n = 1000, and the plan names neither

`:313-316` applies "the top decile's mean `|L1|` exceeds the bottom decile's by more than 0.5" "on
the treatment witness of item 4". Item 4 has two readings:
- (a) n = 1000 through `local_calibration`, which uses the default regressor;
- (b) n = 1000 with a small regressor.

S2 measures the gap over 30 draws:
- default regressor at n = 1000: median 0.70, minimum −0.46, and above 0.5 in only 73% of draws;
- small regressor at n = 1000: median 1.00, above 0.5 in 97% of draws;
- default regressor at n = 2000: median 0.90, minimum 0.56, above 0.5 in every draw.

A test pinned to one seed is deterministic. But on (a)'s reading, roughly one seed in four fails,
and a passing seed sits near the threshold. Floating library versions then move the gap
(CLAUDE.md: "fail only on a real change"). The criterion is sound, and the worktree's choice (the
small regressor, n = 1000) has margin. The plan should name that choice.

**Remediation.** At `:314`: "on an oracle draw of item 4(b) (n = 1000, its small regressor)". The
alternative is the mean gap over (b)'s 16 draws with the small regressor, which is 1.01 (S2) and so
has the most margin. Do not use (a)'s default-regressor reading, whose 16-draw mean gap is 0.68.

## Nits

1. `:296-297`: "its record's four arrays replaced (`dataclasses.replace`) by the reduction curve".
   The record's `grid_end` must be replaced as well. The witness evaluates the curve at the
   uncapped time, with `end = time.max()`. If the fit's own `grid_end` is kept, `contributions`
   reads a row beyond it as censored at `grid_end` with a curve value taken at another time. That
   breaks `E[c | L] = w`, and the dropped-arm control can then reject. The worktree replaces it.
   Write "four arrays and `grid_end`".
2. `:358-359`: "P0 first reads 40 `INT55c` fits, so its expected fallback is known before the
   200". The plan does not say what the 40 fits decide. Under the rule as written, the 200 fits at
   γ = 0.55 run whatever the 40 show. Say that the 40 fits decide nothing and only size the runner's
   allocation, and that they are not counted in the 200. The budget's 640 fits already assume this.
   Also say where the design test reads INT55's 91/91: as a constant, or copied into P0's JSON.
   It lies outside P0's summary.
3. `:359`: the laws are "named by role (`INT-S`, `INT-Sc`, `CINT`, `CINTc`)", but the laws list
   (`:339`), the cell table (`:370-371`) and 5.1 (`:471-473`) still say `INT55`/`INT55c`. Use one
   naming throughout. In the same paragraph, `:341-342` "cannot see a defect that cuts `t` by less
   than half" is loose. The power at the gate's edge (0.777) is reached at a cut of about 43% (S1:
   0.784 at 43%, 0.755 at 45%). Write "by less than about 40%".
4. `:68-69`: `seeded` "stays as a field for a reading whose fit carries no integer seed, which the
   engine does not produce today". By the plan's own account the field is always `True`. A result
   with no estimator withholds the test, and `seed=` is always an integer. CLAUDE.md asks that a
   field not be kept for a case that does not exist. Either drop `seeded` and the fresh-entropy
   branch, or name the reachable case and test it.

## Checks with no finding

- **P0 placement and cost.** P0 is a committed run-only pilot (`tests/studies/..._pilot.py`, with
  its summary at `..._p0.json`), run before the declaration. The design test reads it, as in Part
  A, where `tests/unit/test_survival_calibration_continuous_design.py` imports
  `survival_calibration_continuous_pilot` and reads its P0 summary. The order of work (`:519-520`)
  puts P0 in step 3, before the declaration.
  - The cost reproduces: (600 + 40) × 4.9 s = 0.87 CPU-h ("≈ 0.9"), and up to
    (3 × 4 × 200 + 40) × 4.9 s = 3.32 CPU-h ("about 3.4"; S1).
  - No new test module is added, so `tests/tiers.py` and the CI budget are unaffected.
  - `tests/studies/*.py` modules are covered by `tests/docs_map.py` as Part A's pilot is.
- **The 200-fit rule and the D gates agree.** The minimum passing D count is 777 of 1000. The
  joint failure is at most 0.0034 (finding 1 covers the wording only).
  - Exempting INT55 on 91/91 (Wilson lower 0.9595) is stronger than the rule: P(91/91 | p ≤ 0.85)
    ≤ 0.85^91 ≈ 4e-7.
  - The fallback rule (smallest γ of 0.6, 0.7, 0.8 at a rate of at least 0.85, else redesign) is
    fully specified, and the declaration records each γ.
  - The scope sentence now says "the declared interaction sizes" (`:434`).
- **Test item 4(a) reaches the arm coding through `local_calibration`, and fails if the arm is
  dropped or miscoded.** 2.4 and section 3 now agree:
  - `_covariate_matrix(result)` in `diagnostics.py` builds `X`;
  - `_pit.local_reading` takes the assembled `X`;
  - the O cells skip only the record read and the coding.

  How item 4(a) fails each wrong implementation:
  - **The arm is dropped or constant.** This includes review 2's all-zero `result.arms` failure.
    Such an `X` reads like the patched control, `t` < 2, against the required `t` > 3 (S2 at
    n = 1000: shipped minimum 5.37 over 30 draws, dropped maximum 1.60).
  - **The raw string column reaches the regressor.** The test errors in the float conversion.
  - **The rows are coded out of order.** The column carries no signal, and `t` falls to the null.
  - **The code differs from the 0/1 fit's.** The equality assertion catches it.

  A swapped 0/1 code leaves a tree's predictions unchanged, so it is not a defect of the reading.
  The equality assertion catches it anyway.
- **Test item 4(b).** At 16 draws and n = 1000, the thresholds are "more than 80%" and "at most
  25%". They agree with review 2 R5 (1.00 / 0.00 / 0.00). With 4(a), the worktree's equivalents run
  in 5.4 s (S3), under the plan's 20 s.
- **Item 6's statistic.** On the default regressor at n = 2000, the gap is above 0.5 in 30 of 30
  draws (S2). The criterion itself is right, because the reduction misses both arms more as `|L1|`
  grows. Finding 4 covers which reading it is applied to.
- **Items 1, 5 and 6 of section 1.**
  - The no-estimator withholding replaces the `result.arms` fallback.
  - Test item 5 asserts it, and asserts that a `random_state=None` fit still reproduces its
    reading.
- **The F1-red reasoning**, apart from finding 3.
  - C's shares lie between Ch's and Cc's in both runs (review 2 R3), so no single interval that
    keeps both F2 and F3 excludes C. Leaving the rule descriptive is the conservative choice.
  - A narrower row was possible: survival with F3's range alone, or competing risks with F2's range
    alone, each excludes C.
  - The plan does not have to take it, and refusing a licence is consistent with the scientific
    rules.
- **Section 5 laws and 5.1 readings** (review 2 finding 8). INT55 is stated as near saturation,
  with D2 as the survival run's informative cell, and INT55c is left to P0. The arithmetic
  reproduces: the normal-approximation power is 0.998 at t 4.06 and sd 0.85.
- **Pass probabilities** (`:409-414`). They are unchanged apart from 0.999, which reproduces
  review 2 R1.

## Remediation (plan rev 4)

| finding | adopted or rejected | section changed | note |
| --- | --- | --- | --- |
| 1 | adopted | 5 "Interaction sizes" | joint bound 0.0034, about 0.014 over four `γ` |
| 2 | adopted | 5 M2 paragraph; red-cell reading (M1 and M2 separated) | |
| 3 | adopted | 5 red-cell reading (F2 recomputes the range from F1 and F3; narrowings intersect); Registration (range from the passing named F cells only) | |
| 4 | adopted | 4 item 6 (an oracle draw of item 4(b), small regressor) | the worktree test already does this |
| nit 1 | adopted | 4 item 4(a) (`grid_end` replaced too; the arm column zeroed rather than dropped, so the where table keeps its columns) | |
| nit 2 | adopted | 5 "Interaction sizes" (the 40-fit early read removed; P0's summary copies INT55's 91/91) | |
| nit 3 | adopted | 5 laws (`INT55`/`INT55c` kept as names whatever `γ` is selected; "about 40%") | |
| nit 4 | adopted | 1 items 2 and 6; 4 item 5; 9 Q4 | `seeded` replaced by the recorded root `seed` (an integer), which passed back repeats the reading |

# X5 plan review 11 (rev 8.3, narrow repeat of review 10)

**Verdict: implement after the minor fixes.** Rev 8.3 remediates review 10 correctly. The IPSI
calibration R rule (major 1) now follows the first fix review 10 offered:
R = max(8,000, the need at the rows' c). The rule has no refusal, no τ̂ term and no 12,000
ceiling, and its cost figures recompute exactly. The changes add no blocker and no major. Two
minors and four nits remain. Under `guide/process.md` ("Repeating a review"), the loop ends once
they are fixed, with no further review.

Plan read: `rows/X5/plan.md` rev 8.3 at plans commit `2c52c9fe`, with the TRACKER and progress
commit `3e1c2df1` on top (branch `claude/project-thread-6opwy9`; see minor 2). I read it as
`git diff 6c9e408b 3e1c2df1 -- rows/X5/`, together with `plan-review-10.md` and its remediation
table, `scripts/plan/ipsi_r83.py`/`.txt`, review 10's `coverage_leg.txt` and `boundaries.txt`,
`scripts/plan/ipsi_r_size.txt`, review 9's `r8000_c.txt`, `paired_read.txt` and
`review9_state.json`, and `guide/studies.md` ("Red cells", "Sizing"). I did not re-review sections
the diff leaves unchanged, or Eric's route choice.

Counts: blocker 0, major 0, minor 2, nit 4.

## Scratch script

`rows/X5/scripts/review11/check83.py` (`check83.txt`) is closed form and exact binomial. It uses no
engine fits and took under 0.001 CPU-h. Run it with `/home/user/cleverly-tmle/.venv/bin/python`. It
checks four things:

1. the c each R covers, found by bisection;
2. the cost arithmetic of 5.4;
3. twice the SE half-width at the R the rule picks, for c from 0.572 to 5;
4. the coverage leg (exact 99% Clopper-Pearson interval inside (0.92, 0.98)) by true coverage p
   and R, per row and for k rows.

## Review 10 findings: remediation checked

| finding | verdict | check |
| --- | --- | --- |
| Major 1 (IPSI R rule) | fixed | 5.4 now reads R = max(8,000, the need at the rows' c), where the need is the smallest multiple of 400 at which the 22 rows pass with at least 0.95 at each row's max(0.572, ĉᵢ). "The R rule never refuses." The τ̂ estimator, the 12,000 ceiling, the refusal and its coordinator exit are gone (grep finds no remnant). 5.1's opening states the static R in the same form. I checked the basis figures: the SE leg at R = 8,000 passes 1.000, 0.995 and 0.894 at τ = 0.005, 0.01 and 0.015 (`ipsi_r_size.txt`, c = 0.572); 8,000 covers c ≤ 1.241 (my bisection); and the coverage leg with six rows at 0.936 passes 0.990 at 8,000 and 0.554 at 4,000 (`coverage_leg.txt`, reproduced). The costs recompute (`check83.txt`). Central: 215,300 + 8,000 = 223,300 equivalents = 155.1 h. At R_max: 255,700 = 177.6 h. Worst: 255,700 + 108,000 + 24,000 = 387,700 = 269.2 h. The largest R within 280 h is 15,600 (402,900 = 279.8 h), which covers c ≤ 2.420. `ipsi_r83.txt` matches every figure. The pilot c values on record (0.46 to 0.60 static-1, about 0.73 for fresh S iie, about 0.46 in `review9_state.json`) sit well inside 1.24, so 8,000 is the likely R. Since the rule cannot refuse, the conservative-side and spread objections of review 10 no longer apply. One residual point on the coverage leg is minor 1 below. |
| Minor 2 (arm differences) | fixed | Header result 5, 5.1, the evidence-page bullet, 5.3 and 7 now give paired differences with their SDs. They match `paired_read.txt`: S iie −0.022 (0.018) and θ(1,0) −0.029 (0.014) at n = 2000, and −0.004 (0.011), −0.004 (0.009) and −0.005 (0.011) at n = 8000. The 99% ranges of these figures reach about −0.068 and −0.065 at n = 2000 and about −0.033 at n = 8000, so "up to about 0.07 and 0.03" holds. |
| Minor 3 (reading rules at IPSI's R) | fixed, with nit 1 | The 12,000 figures match `boundaries.txt`: regions 0.9478 and 1.0878, coverage 0.9264, and readings 0.999, 0.374, 0.038 and 0.962. At 4,000 the plan gives [0.920, 0.941], which is [0.9198, 0.9407] rounded. The plan defers the regions and chances at any other R to the design test, which meets the guide's requirement that the declaration state them at its R. |
| Minor 4 (process state) | the row is fixed; the state is stale again | The `plan-review-9.md` row now cites `a44d1bcc` (PR #1072) and `85747b62` (PR #1076). See minor 2. |
| Nits 1–5 | fixed | Nit 1: [0.9200, 0.9350], 15 thousandths. Nit 2: the static R is stated in the max form, and "neither family runs at that R" is now true. Nit 3: the floor is stated as declared. Nit 4: the gated arm, 0.75 to 0.84. Nit 5: the n = 500 rung added to `root_n_rate` with `mediation_static.py:155`. |

## Findings

### 1. minor: the coverage leg is not part of the need, and its 0.99 basis is a point value at the edge of a steep curve

Locators: 5.4 `interval_calibration` (plan.md:1577-1585); `scripts/plan/ipsi_r83.py`, `family()`.

- The text says the need is where "the 22-row family passes", but `ipsi_r83.py` and the cited
  figures compute only the SE leg. The coverage leg enters only through the claim that it "passes
  with at least 0.99 at 8,000 with six rows at 0.936".
- At R = 8,000 that leg is steep just below 0.936 (`check83.txt`, part 4):

  | true coverage | one row | six rows |
  | --- | --- | --- |
  | 0.936 | 0.998 | 0.990 |
  | 0.934 | 0.986 | 0.920 |
  | 0.932 | 0.931 | 0.650 |
  | 0.930 | 0.779 | 0.224 |

  S iie's 0.936 to 0.940 rests on 3,500 draws, with a standard error of about 0.004. IPSI law S
  rows that cover 0.932 or 0.934 are within one SE of it.
- For every true coverage above 0.92, the coverage leg only rises with R. Six rows at 0.932 pass
  with 0.955 at 12,000, and six rows at 0.930 with 0.919 at 16,000. Including the leg in the need
  therefore cannot introduce a refusal, so it stays inside the chosen route.
- The consequence is a defect suspect, then a diagnosis, which is the route's normal path. That is
  why this finding is minor and not major. It is still a designed chance of a red row that the plan
  does not state.

Fix:

- Define the need over both legs: the smallest multiple of 400, at least 8,000, at which the
  22-row SE and coverage legs together pass with at least 0.95. Evaluate it at each row's
  max(0.572, ĉᵢ) and at each row's screened coverage. Cap the coverage part at the budget's
  15,600, so that a noisy screened reading near 0.928 cannot drive R past the budget.
- Or, as the lighter fix, state that the need is the SE leg only. Then have the design test
  compute and record the coverage-leg family pass at the chosen R and each row's screened coverage,
  as the designed chance of a coverage red.

### 2. minor: rev 8.3 is not on plans `main`, and the remediation text says it is not pushed

Locators: `plan-review-10.md` remediation, minor 4 row; `guide/process.md`, "One revision, one
commit on main".

- The row says rev 8.3 "is not pushed". In fact `origin/claude/project-thread-6opwy9` is at
  `3e1c2df1`, which contains `2c52c9fe`.
- Neither commit is on `main`, so this review, like review 10, pins a branch commit.

Fix: correct the row, then land rev 8.3 and this review on plans `main` through a plans PR before
implementation.

### Nits

1. **5.1, "At the run a row reads" (plan.md:986-988).** "At every R of 4,000 or more" is argued at
   c = 0.572. At R = 4,000 and c = 1.0, twice the SE half-width is 0.082, more than 0.07, so the
   sentence does not hold for every c. What does hold for every c is the following: at any R the
   rules of 5.1 and 5.4 pick, a 22-row pass of at least 0.95 forces twice the half-width to 0.064
   or less. The values at c = 1.24, 2, 3 and 5 are 0.064, 0.063, 0.064 and 0.064
   (`check83.txt`, part 3). Say "at every R the rules pick, for every row c", and give that bound.
2. **5.4 (plan.md:1590) and 5.1 (1102).** "Red with 0.96" and "red with 0.83" name the third reading
   "red". 5.1's reading names make it a defect suspect, and "red" can be confused with the
   finite-sample red. Write "a defect suspect with 0.96" and "with 0.83".
3. **5.4 Cost (plan.md:1770).** "Budget: 280 CPU-hours, which covers the worst case" no longer has
   a bound behind it, now that R has no ceiling. Write "covers the worst case at any calibration R
   up to 15,600".
4. **Appendix (plan.md:2128).** The list names `ipsi_r_size.py` as "the IPSI calibration R of 5.4
   by spread τ and c". That describes the deleted rule. The script now gives the SE-leg pass by τ,
   R and c, which is part of the basis of the rule. Also add `ipsi_r83.py` (`ipsi_r83.txt`) to the
   list.

## Not re-reviewed

Sections the rev 8.3 diff leaves unchanged, the static family's sizing and screen, and Eric's
calibration route.

## Remediation (rev 8.4)

| finding | decision | section changed | reason |
| --- | --- | --- | --- |
| Minor 1 | adopted (the first fix) | 5.4 `interval_calibration`, Cost; `scripts/plan/ipsi_r83.py` and `ipsi_r83.txt` | The need now spans both legs. It is the smallest multiple of 400, at least 8,000, at which the 22 rows' SE and coverage legs together pass with at least 0.95, at each row's max(0.572, ĉᵢ) and screened coverage. The coverage part is capped at 15,600, the R the budget covers; the SE part has no cap. The rule still never refuses. Joint needs from `ipsi_r83.txt`, for six rows (two rows) at 0.936, 0.934, 0.932 and 0.930: 8,000, 8,800, 12,000 and 15,600 (8,000, 8,000, 10,000 and 14,400). At the cap, the design test records the coverage leg's pass as the designed chance of a coverage defect suspect. The cost figures do not change: central R = 8,000, with a worst case of 269 h at 8,000 and 280 h at 15,600. |
| Minor 2 | adopted | `plan-review-10.md` remediation, minor 4 row | The row now says rev 8.3 landed on plans `main` as merge `a2e9fbb0` (PR #1079). Rev 8.4 is committed on `claude/project-thread-6opwy9` and is not pushed. |
| Nit 1 | adopted | 5.1 "At the run a row reads" | The text now reads "at every R that the rules of 5.1 and 5.4 pick, for every row c". The bound is now that twice the half-width is 0.064 or less (`check83.txt`). |
| Nit 2 | adopted | 5.1 conservative-reading bullet; 5.4 | "Red with 0.83/0.96" now reads "a defect suspect with 0.83/0.96". |
| Nit 3 | adopted | 5.4 Cost | The text now reads "covers the worst case at any calibration R up to 15,600". |
| Nit 4 | adopted | Appendix A | `ipsi_r_size.py` is now described as the SE-leg pass by τ, R and c. `ipsi_r83.py` and `ipsi_r83.txt` are added to the list. |

# X151-F18 plan review 2 (narrow: remediation and new material)

Reviewer: independent Opus plan review, 2026-12-18. Subject: `rows/X151/fixes/F18/plan.md` rev 2 at
1a7c97159d3, against `plan-review-1.md` (with its remediation table), `diagnosis.md`, probes p01 to
p03, and library main (`tests/studies/sparse_arm_support_laws.py`, `src/cleverly/utils/bounds.py`).
Scope: whether each review-1 finding is resolved in fact, and errors in the new material.

**Verdict: REVISE (narrow).** Every review-1 finding is addressed in substance, and most of the new
numbers check out (section A). The fixes needed are local. Two of them, M2 and M4, change what P04's
prototype computes and what P4 conditions on, so fold them in before P04 runs. The rest must be in
place before step 3 or step 6. None of them reopens the choice of R1.

## A. What was checked, and holds

Checked by a scratch script (under a minute; not kept) and by reading the code:

- **Re-truncation probability.** The low region has exactly 5,600 rows: 280 of 400 clusters × 20,
  with treatment drawn per row from `lo` (`sparse_arm_support_laws.draw`). So t_R ~ Binomial(5600,
  0.0065), and the auto bound is 5/(√8000 ln 8000) = 0.0062201, so t_R/N_R < bound ⇔ t_R ≤ 34.
  P = 0.3855 (Poisson 0.3860). The plan's 0.386 is right, and review 1's 45% was wrong.
- **U7 numbers.** 4000/10 = 400, 1/0.01 = 100, and 1/0.0062201 = 160.77. All are correct.
- **Constrained PAVA merge rule.** Implemented as §4.1 states and run on 300 random cases (ties,
  exponential weights, k_min 1-3). Every output was monotone and met the count in every block,
  and balance held exactly in each block. The unconstrained fit equalled sklearn's
  `IsotonicRegression` in all 300 cases, and the constrained fit equalled it in all 92 cases where
  the constraint was already met. The argument holds:
  - Merging two adjacent blocks gives a value between theirs, so the sequence stays monotone.
  - Each merge removes a block, and step 3 covers a total below k_min, so the rule terminates.
  - A block's value is its weighted mean, so α* = Σw/Σ_T w and Σ w(Aα* − 1) = 0.
  - The rule is a greedy heuristic, not the constrained least-squares optimum. Nothing in the plan
    needs the optimum, but §4.1 should not call it one (it doesn't).
- **Paired SDs.** p01's saved n = 8,000 replicates give a per-replicate SE CV of 0.092 (EY1) and
  0.088 (ATE) shipped, a median factor of 1.067, and a raw IC SE/SD of 0.80. So 0.09·√2/√600 =
  0.0052 and 0.009 at R = 200 are right, and so are §1's M6 numbers.
- **Other numbers.**
  - Ladder and cells: the auto bound is 0.00408 at n = 16,000 (> 0.00325) and 0.00953 at n = 4,000
    (< 0.013, t_R = 36.4). `scale_n32000` has lo/auto = 1.199 and t_R = 72.4.
  - Coverage at SE/SD 0.97 is 0.9427, and M1-control z ≈ 4.3.
  - The penalty-score derivation in §1 (Σ_R(ĝ − A) ≈ β̂_v/C ≈ 7, logit shift ≈ 0.2, squared
    weights × 0.67) is internally consistent.
- **Pair-propensity odds.** π/(1 − π) = g_a/g_r is correct. So is the binary ATT balance Σ_{r rows
  in L}(α*_r − 1) = N_L − t_L(r) = t_L(a). (See M1 for the invariant.)
- **Step order.** P04 → card → implementation → k_min → F5 → declaration → one registered run →
  one regeneration. This gives exactly one registered run unless a gate fails, and it resolves
  review 1 M5. See S6 on what the sequential fallback leaves unvalidated.
- **Review-1 findings resolved in the text:**
  - B1, via D7, U7 and P4 (but see M3 and M4).
  - B2, via D8 and U6 (but see M2 and M5).
  - B3: shared seeds `[18, 4, rep]`, paired ratios, and P0-P7 with numbers.
  - M1, M2, M3 (a10/a10k, P7), M4 (but see M1 here), M5 and M6.
  - Should-fix 1-9, all minors, and D7-D11.

## Blockers

None.

## Major

**M1. The multi-arm ATT pair calibration enforces the invariant on the wrong arm.**
- §4.3 and D9 calibrate π = g_a/(g_a + g_r) "by the same routine", and §4.1's routine counts
  arm-a rows per block. But the ATT weight π*/(1 − π*) falls on **reference** rows. Balance on a
  level set needs Σ_{r rows in L} π*/(1 − π*) = t_L(a), and a level set with a rows and no r rows
  cannot balance. That is the ATT's F18: reference rows are sparse where arm a is common.
- The binary ATT is right as written, because it uses arm r's own calibration, which counts r rows.
- Fix: calibrate ρ = 1 − π, that is 1(A = r) on the {a, r} subsample ranked by ĝ_r/(ĝ_a + ĝ_r).
  Put k_min on r rows and use the weight 1/ρ* − 1. Unconstrained PAVA is symmetric, so only the
  constraint changes.
- Add to U3 a case where some level set of π̂ holds a rows only. The a-counted routine must fail
  the balance there, and the r-counted one must pass.

**M2. The level-set convention is unstated, and the remediation's "correction" of review 1 depends
on it.**
- PAVA can pool adjacent blocks only on a strict violation, or also on equal values. The fitted
  values are the same either way, but the blocks the merge rule acts on are not. On U6(a)'s
  witness (2,000 rows, 20 treated ranked on top):
  - Strict pooling gives the remediation's result: one treated row at α* = 1,981, Σα*² = 3.92M.
  - Pooling equal values gives α* = 100 = N_R/t_R on every treated row, Σα*² = 200,000. That is
    exactly review 1's claim.
- vdL define level sets as the level sets of the fitted function, so equal-valued adjacent blocks
  form one level set. That is also the statistically better choice here.
- This affects three places:
  - §3's failure mode (iii), which says a separating learner concentrates weight on one treated
    row. It does so only under the strict convention.
  - The remediation note, which rejects review 1's witness.
  - U6(c)'s determinism.
- Fix:
  - In §4.1, define blocks as maximal runs of equal fitted value. Pool equal values before the merge
    step, and re-pool equal values after each merge.
  - Restate U6(a) as α* = N_R/t_R on every treated row, and add the strict-convention output as a
    mutation that must fail.
  - Rewrite (iii) to cover the case that remains: an interior separating pattern that merges a
    large control block into one treated row.
  - Correct the remediation note.
- This changes P04's R1 prototype, so fix it before P04.

**M3. D7's stated reason is false, and its option 1 consequence leaves out the main change.**
- §4.2 and D7 say α* ≤ N_L/k_min "does the auto bound's job of controlling 1/g". At k_min = 1 that
  ceiling is N_L, which can be close to n. Under the strict convention the plan's own witness puts
  1,981 on one row, against 1/auto = 161.
- Isotonic calibration depends only on ranks, so clipping raw ĝ before calibration does not bound
  any weight. It only forces the rows below the bound into one tie. That tie can also create the
  straddling case (ii) on laws whose true g is below the bound.
- Under option 1 the library's default positivity guard therefore stops being a weight bound:
  - for the ATE family's 5/(√n ln n);
  - for the ATT/ATC's fixed 0.025, which `bounds.py` justifies by the ATT IC's sensitivity to
    small 1 − g.
- The recommendation may still be best on the merits, because α* = N_L/t_L is an empirical
  frequency backed by rows, not an extrapolated 1/ĝ. But the card must say what the owner gives up.
- Fix:
  - Rewrite the D7 reason as "the weight is the inverse of an observed level-set frequency; no a
    priori ceiling remains below N_L/k_min".
  - Add to option 1's consequence: "the auto bound no longer bounds weights, for the ATE family or
    the ATT's 0.025".
  - Record max α* × (auto bound) per fit in P04 and in the study, as a reported column.
  - Name the `smooth` and low-`gmin` cells, and the ATT cells of the rerun, as the witnesses that
    removing the guard does not cost coverage or SD.
  - Say whether the forced tie applies when the user gives a numeric bound (U7 is silent on this).

**M4. P4 conditions on the wrong event, so it can fail for a reason D7 does not decide.**
- P4 splits draws by whether the region-wide t_R/N_R falls below the bound (about 39%), and
  predicts agreement within 0.02 "in the other draws". On a1, R splits into 2-7 level sets (review
  1's table). Each set's t_L/N_L scatters around 0.0065, so under calibrate-then-auto some level
  set in R falls below 0.00622 in most draws, including draws with t_R ≥ 35.
- The "other draws" clause will then likely fail on a1, and the stop rule ("P4 fails, re-ask D7")
  fires for the wrong reason.
- The same applies to D7 option 2's "about 39%", which is a floor, not an estimate.
- For a single level set the prediction is sound. The mean SE ratio given t_R ≤ 34 is 0.89-0.92
  for s = 0.7-0.9, which clears the 0.06 margin.
- Fix:
  - Condition P4 on "some level set in R has t_L/N_L below the bound", and report that event's
    share on a1 and a4.
  - Keep the region-wide split for a4.
  - In D7 option 2, write "in at least 39% of draws (more when R splits into several level sets)".

**M5. The merge rule counts weight, while D-F18-2 and D8 count rows.**
- §4.1 says a block is deficient when it holds "less than k_min **weight** of arm-a rows", and
  U6(b) tests "≥ k_min treated weight". D8 ("every level set holds a treated row") and D-F18-2
  ("treated rows") count rows. The two differ under weights:
  - In the study's `weighted` law, weights are normalized to mean 1, so a block whose only treated
    row has weight 0.3 is deficient at k_min = 1 and merges for no reason. In a two-arm scratch
    case this gave 3 blocks under the weight rule against 4 under the row rule.
  - Survey weights summing to a population satisfy k_min = 5 with one row.
  - A treated row of weight 0 would satisfy a row count, yet give Σ_T w = 0 and an infinite α*.
- Fix:
  - Count rows with A = a and w > 0 (clusters under `cluster=`), and keep the values and the
    balance in weights.
  - Add to U5/U6 a weighted case with a lone treated row of weight 0.3 at k_min = 1 (no merge) and
    one of weight 0 (merge).

## Should-fix

1. **P1's mechanistic form mixes two normalizations.**
   - B is Σ_T 1/ĝ over N_R, but the replay ratio's denominator is the true-g plug-in, t_R/g². That
     is not the balanced N_R²/t_R. They differ by (N_R g/t_R)², whose mean is about 1 + 3/36.4 ≈
     1.08 under Poisson t_R.
   - The extra factor lifts the ratio above √(1 − s + sB²) by about 0.02-0.03 at s ≈ 0.8, which,
     added to the Jensen term, can exceed the filed 0.06 upper slack.
   - Fix: define B_g = Σ_T 1/ĝ / Σ_T 1/g over R's treated rows, and file the form with B_g. Or keep
     B and take the balanced plug-in as the reference.
2. **P0's tolerance is absolute.** "Within ± 0.02 of a8's" on an SD of 0.052 allows ± 38%. State
   it as the paired ratio SD(x)/SD(a8) ∈ [0.98, 1.02].
3. **U9 does not distinguish "recalibrated" from "not calibrated".** A resample that skips
   calibration also gives α* different from the full-data α*, because ĝ is refit. Fix: assert the
   per-level-set balance of U1 on each resample's own rows. It holds only if calibration ran on the
   resample.
4. **D2's merits need the estimator, not only the SE.**
   - P7 reads SE only. Default-on moves every point estimate. Under fragmentation, or at k_min = 1
     with a high-capacity learner, the R1 estimator's SD can rise, and vdL Theorem 2 does not apply
     here because C2 fails.
   - Fix: file SD(R1)/SD(raw) and the MSE ratio on a1, a5, a7 and a10 (paired), with a bound
     (for example ≤ 1.05), together with max-α* quantiles. Put them on the D2 card next to P7.
5. **D11 interim text contradicts the plan's own prediction.**
   - The text says a propensity model "that includes covariates that do not affect treatment"
     overstates the propensity. In this law A depends on `v` alone, so W0-W5 are exactly those
     covariates.
   - P1 predicts the unpenalized W0-W5 + `v` fit (a2) at 1.01, that is, not short. Review 1 found
     the cross-fit gap mostly Jensen. The text repeats the diagnosis's p03 reading, which §1 has
     now withdrawn.
   - This text ships before P04. Fix: "A penalized propensity model (here sklearn's default L2
     penalty) overstates the propensity there; out-of-fold noise in the fitted propensity can add to
     the shortfall".
6. **k_min, F5's multiplier and the forecast.**
   - Step 4 allows k_min to be selected on today's multiplier, after which F5 re-selects. Nothing
     then re-checks k_min's rule under the new multiplier.
   - Step 6 files the forecast from the same R = 600 readings that chose "the smallest k_min that
     passes". That is a winner's-curse forecast: the coverage SE at R = 600 is 0.009, about the
     size of the margin.
   - Fix: after F5's selection, re-read the k_min rule under the final multiplier on the same
     development draws (post-processing only, so cheap). File the forecast from a held-out block
     of development seeds, or select with a margin (for example the smallest k_min whose cell
     coverage is ≥ 0.940).
7. **Card wording overclaims.**
   - D1 option 1 says the SE "is right whichever way the learner errs". Under D8 it is exact or
     conservative, except where level sets straddle (§3 ii) and up to fragmentation over-width.
     Say "the SE tracks the weights the estimator uses".
   - D8 option 1 says "into the nearer neighbour". The rule picks the neighbour with the smaller
     merge cost. Its "at least the balanced one" needs "when no level set straddles R and constant
     σ² in R".

## Minor

- **Pass probability.** At SE/SD 0.97 the per-test P is 0.931, and 0.931^14 = 0.37 (independent),
  not "near 0.5". The SE/SD ≥ 0.93 gates double the test count. Restate the numbers. The conclusion
  is unchanged: file the forecast from development readings.
- **Paired tolerances.** They assume CV 0.09 in every arm. R1 arms at k_min = 1 and a10 may have
  heavier tails. Report the measured paired SD per contrast next to each tolerance, and call a
  prediction failed only against both.
- **§7.** "A first-hand source for … the estimator's efficiency" should read "under strong
  positivity (vdL C2), which F18's law violates by design".
- **D5.** `DRTMLE` is calibrated by default with only a reported cell. Say that its own
  validation-grid rows regenerate and gate it.
- **U6(c).** Determinism under ties needs M2's convention stated first. Test the reverse input
  order as well.

## Remediation (plan rev 3, 2026-12-18)


| finding | adopted? | plan section changed | note |
| --- | --- | --- | --- |
| M1 multi-arm ATT counts the wrong arm | adopted | 4.3, U3, D9 | calibrate 1(A = r) on the {a, r} rows ranked by ĝ_r/(ĝ_a + ĝ_r), k_min on r rows, weight 1/ρ* − 1; U3 adds a case with an a-only level set |
| M2 level-set convention | adopted | 3 (iii), 4.1, U6, P04 variants, review-1 table | blocks are maximal runs of equal fitted value; equal values re-pooled after each merge. A scratch check confirms α* = 100 on every treated row of U6(a) and reversed-order determinism; strict pooling becomes a mutation. Review 1's B2 remediation note corrected |
| M3 D7's reason | adopted | 4.2, 7, U7, P04 reads, step 7, D7 | on reconsideration the pre-calibration clip is dropped as well: it bounds nothing and can create straddling. Option 1 is now "no truncation under auto; numeric bound after calibration, with no forced tie"; the card states that the ATE-family and ATT 0.025 guards stop bounding weights. Max α* × (auto bound) reported per fit; `SATT*`, `S0.01_4`, `IS_S0.03_3`, `L0.01_*` and every ATT cell are the witnesses, with a re-ask rule. Option 1 stays recommended on the merits (an observed frequency rather than an extrapolated 1/ĝ), conditional on those witnesses |
| M4 P4's event | adopted | P4, 4.2, D7 | conditioned on any level set in R below the bound, share reported; region-wide split kept for a4; "at least 39%" |
| M5 rows vs weight | adopted | 4.1, U5, U6 | count rows with A = a and w > 0 (clusters under `cluster=`); values and balance in weights; 0.3 and 0 weight cases checked by scratch script |
| S1 P1 normalization | adopted | step 1 (reads, P1) | B_g = Σ_T 1/ĝ / Σ_T 1/g; B kept for the balance reading |
| S2 P0 as ratio | adopted | P0 | |
| S3 U9 | adopted | U9 | |
| S4 D2 needs the estimator | adopted | P8, stop rules, step 2, step 4 rule, D2 | |
| S5 D11 text | adopted | 7, D11 | names the penalty and out-of-fold noise |
| S6 k_min after F5, winner's curse | adopted | step 4, step 6, pass probability | both: a 0.940 selection margin and a held-out block `[18, 6, ...]` for the forecast; D6 budget adds 3 core-hours |
| S7 card overclaims | adopted | D1, D8 | |
| minors | adopted | step 7 pass probability, step 1 tolerances, 7, D5 and 4.3, U6(c) | 0.931 per test, 0.37 over 14, about 0.34 with the SE/SD gates |

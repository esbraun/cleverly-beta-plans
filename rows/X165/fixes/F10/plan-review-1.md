# X165-F10 plan review 1

2026-12-09, Opus plan reviewer (medium effort), on plan rev 1. Scripts and CSVs are in
`/tmp/x165-f10-review/`: `comp.py` (the r04 law with the weak cell moved to A1 = 0), `comp0.py`
(the same law with that cell empty, using `LogisticRegression`), `fold.py` (where the k = 2 rows of
q01 fall across folds), and `lev.py` (leverage counts on the doc example). All of them ran on
4a095621.

**Verdict: revise.** The diagnosis is correct, and a learner-free refusal floor is the right
instrument. But the count the plan defines (rows with `phi_f != 0`) measures the wrong set of
rows. It misses a weak or empty complement cell. That gap is already in F1, so a coefficient that
is not identified at all currently reads `supported` with no warning. K = 10 is also larger than
the evidence supports.

## Findings

1. **Blocking: the count must be taken on the cells that identify a coefficient, not on
   `phi_f != 0`.** With features {1, A1} at node 2, the intercept is identified by the A1 = 0 rows
   and `psi_int + psi_A1` by the A1 = 1 rows. The intercept's `phi != 0` set is every row, so its
   count is the overall minority count. I moved r04's weak cell to A1 = 0
   (`ex(0.5 L2 + c (1 - A1))`):
   - c = 6.4, 400 reps, `GLM`. The intercept count is about 346 and the A1 count about 344, so
     neither F1 nor the planned floor fires. In the A1 = 0 cell, k is 0 in 24 reps (all crash),
     1-2 in 188 (73 fit, coverage 0.75, SD 0.67, SE 0.47) and 3-5 in 171 (coverage 0.90). That is
     the F10 failure, and the plan's rule cannot see it.
   - c = 8, cell empty (k = 0), `LogisticRegression` (`comp0.py`). 8 of 8 draws fit.
     `blip[A2:1:intercept]` is 4 to 7 (truth 0.5) with SE about 4. The smallest standardized
     eigenvalue is about 1.5e-4, above the floor. The identification ratios are 0.72 and 1.41, so
     there is no `PositivityWarning`. Every row reads `supported`. The coefficient is not
     identified, so this is the F1 failure class surviving #1090. Report it against F1 as well.

   Change: in the saturated discrete case (an intercept plus binary or categorical features and
   their products), count per level of A_t on each joint pattern of the node's discrete factors,
   and take the minimum. Patterns that never occur in the data are dropped. For a non-saturated
   discrete design, such as additive A1 + B with an empty (1, 1) cell (identified through
   additivity), take the learner-free information matrix
   `M_l = Σ_cells φ_c φ_cᵀ · n_{c,l}(n_c - n_{c,l})/n_c` and use `k_eff = 1 / max_c φ_cᵀ M_l⁻¹ φ_c`.
   In the saturated case this is about the minimum cell count when the cell is lopsided. The plan should choose one form
   and justify it. Add witnesses for the complement cell (weak and empty, with both `GLM` and
   `LogisticRegression`), and an additive law with an empty joint cell that must *not* refuse.
   Recompute the registered laws' minimum count under the new definition. The "37 on SP at
   n = 500" figure used `phi_f != 0` and no longer applies.

2. **Major: K = 10 is not "the smallest round floor above the band where q01 covers".** Per-k
   readings from the CSVs:
   - k = 2: 0.57 (c = 5) and 0.70 (c = 6.4)
   - k = 3: 0.86 (51 fits) and 0.74 (19)
   - k = 4: 0.92 (65)
   - k = 5: 0.94 (47)
   - k = 6-9: 0.88-1.00, SE/SD near 1

   On this law coverage recovers from about 5 or 6. At c = 4, K = 10 refuses 101 of 300 fits whose
   coverage is 0.97. Refusing more always passes a coverage study, so the guide's no-gaming rule
   cuts the other way here: K must be the *smallest* value that passes. Change: carry candidates
   {5, 6, 8, 10}. The study reads the bands [K/2, K) and [K, 2K) for each candidate and fixes K
   as the smallest candidate whose [K, 2K) band passes on every law. Reading [K/2, K) shows where
   the boundary actually is. The plan should state the expected refusal rate at the chosen K on a
   moderately weak law.

3. **Major: answers to the open questions.**
   - **Q1 (refuse or warn).** Refuse. Below about 5 rows, no CLT reference is justified. A warning
     or an `experimental` label still prints an interval with a coverage claim, and labels are
     key-level today, so a per-fit downgrade would need new machinery. The regimen contrasts load
     on the thin coefficient (the always-treat regimen sets A1 = 1), so per-estimate suppression
     would hide most of the fit anyway. Refusal is also the same rule as F1 with m raised from 1
     to K. That only holds once the count is defined correctly (finding 1).
   - **Q2 (scale K).** Do not scale K with n. k is the information. Coverage tracks k across c at
     fixed n, and a floor tied to n would refuse well-identified fits on large data. Do not scale
     with the number of columns either, provided the count is per identifying cell or `k_eff`
     (finding 1): leverage and the normal-reference failure are properties of each coefficient's
     cell. Scaling with p would only patch the wrong count. Do test the fold count. The doc example
     uses `n_folds=2`, where training folds hold about k/2 of the minority rows. Make
     `n_folds ∈ {2, 10}` a study factor; 10 is the default.
   - **Q3 (continuous features).** There is no safe learner-free analogue. I tried
     `1 / max leverage` of the feature design on each level's rows on the doc example
     (`make_longitudinal(n=300)`, features {1, W1} and {1, W1, A1}). It reads 9.1 to 22 over five
     seeds and falls below 10 at node 2 in three of them. That is tail leverage of a normal W1, not
     a positivity failure, and the registered example covers. A Kish or leverage count would
     refuse the doc example. Keep the ratio warning and the "unverified" doc note. When cells are
     formed, continuous factors are left out.

4. **Major: the variance arm should test the strongest alternative, not HC3.** HC3 with a normal
   reference cannot fix small k, because at k = 1 the leverage is 1. The credible alternative for a
   binary regressor with few rows at one level is HC2 with Bell-McCaffrey degrees of freedom
   (Imbens and Kolesár 2016), or simply t with k - 1 df. The library already has a precedent: the
   few-cluster `J - 2` t reference. The plan's argument that a correction "would not fix the
   k ≤ 2 normal-reference failure" does not apply to a t reference. Change: make the diagnostic arm
   HC2 + BM-df, or t with `k_eff - 1` df, read on the [K/2, K) band. Say why it is not adopted:
   there is no theory for cross-fitted g-estimation with estimated nuisances, it changes registered
   SEs, and t references drop the bands (`has_t_reference`). A comparator does not replace that
   theory.

5. **Major: study design against the guide.**
   - "A study record holds one n for all rows." Make n = 500 and n = 2,000 two records, or
     justify otherwise.
   - k is random, so readings by band are post-hoc and the reps per band are unequal. Tune c per
     (law, n) so that k concentrates in the target band. Size each band to the guide's
     calibration rule (SE-ratio 99% interval inside [0.93, 1.07]; about 2,400 kept fits for 0.95
     pass probability), counted on *fits*, not on reps. Refused and crashed reps reduce the
     effective count.
   - q01's SE is heavy-tailed at small k (k = 2: mean SE 0.39, median 0.22), so the bootstrap
     SE-ratio interval will be wide. Pilot it before the declaration.
   - Add an in-sample (`n_folds=1`) `GLM` arm. The floor applies to in-sample fits, where the
     out-of-fold ±1 residual mechanism is absent, and nothing yet shows that coverage above K holds
     there.
   - The K = 1 control is too easy: it shows the defect, not the floor. Replace it with the
     [K/2, K) band reading from finding 2. That reading must fall below the coverage floor for some
     candidate K, or K is not where the boundary lies.
   - Add the complement-cell law and the additive law from finding 1 to the four laws.

6. **Minor: the fold diagnosis checks out. The witness needs a concrete mechanism.**
   - In q01, all 133 reps with k = 1 fail. That is deterministic, since the fold that holds the
     one row leaves its training fold empty. At k = 2, 16 of 92 fail (expected about 0.2).
   - `fold.py`: none of the 46 successful k = 2 fits at c = 6.4 has both rows in one fold.
   - `comp.py` records the exception: `DataError` "information matrix is singular". q01 catches
     every exception without recording it. Add the exception type to the probe so the evidence
     table is exact.
   - `fit()` takes no split. Only `refit(frozen_folds=...)` does, and at k = K = 10 a seed search
     would need about 2e6 draws. State that the witness uses `refit` with a frozen split, and make
     sure the fold check runs on the refit path. Otherwise the mutation control cannot be built.
   - Count in training folds the same cells as finding 1.
   - Note that `learner_folds` (inner CV) can still separate inside the learner. That is the
     learner's concern, so say so rather than claim the crash path is gone.

7. **Minor: weights.** The count uses `w > 0` but not the size of w. Under strongly unequal known
   weights, a cell of 10 rows can carry the mass of one. Either use a weighted effective count
   (`(Σw)² / Σw²` within the cell) or document that the floor counts rows. Add one witness either
   way.

8. **Minor: over-refusal checks to add.**
   - The doc example (n = 300, two folds). The A1 × A2 cells are 40 or more on seeds 0-4, so it
     is safe under the cell count at K ≤ 10. The plan should state this.
   - The model-based-over-time tutorial and every registered `structural-nested-mean` law, under
     the corrected count.
   - Keep the plan's rule: if any registered law falls within 2K, stop and return to review.

9. **Nit: the evidence table.** Merging "3-5" hides the gradient (0.74/0.86 at k = 3 against 0.94
   at k = 5). Show k = 2, 3, 4, 5 and 6-10 separately, with MCSEs.

10. **Nit: message.** "a blip coefficient needs at least 10" should name the cell, for example
    "rows with A1 = 0 at level 0", now that cells and not features are counted.

## Items for memory or follow-up

- New finding candidate, against #1090 / F1: with blip features {1, A1}, an empty complement cell
  (no A1 = 0 row at some level) is neither refused nor warned, and the intercept reads `supported`
  (`comp0.py`, `LogisticRegression`, c = 8). The F1 per-feature count cannot see it, and neither
  can the per-column ratio.

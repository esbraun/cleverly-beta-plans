# X165-F10 plan review 2

2026-12-09, Opus plan reviewer (medium effort), on plan rev 2. Code read on
`claude/project-thread-295nza` (ad7acacc). Scratch: `/tmp/x165-f10-review2/keff.py` evaluates
`k_eff` on hand-built cell tables.

**Verdict: ready with changes.** Review 1's items are resolved in substance, not just relabelled.
The count is now per identifying cell, with one form. K is a candidate set that the study picks
from. The open questions are answered, the variance arm is a t reference, and the fold witness uses
`refit`. `k_eff` is the right learner-free measure for the lopsided cells that the evidence covers.
What remains is mostly the study. As written, it cannot fit its below-K bands. Its sizing quotes a
per-cell R under a family-wise rule. Its compute is unbounded. And no law tests what `k_eff` means
for a small balanced cell. There are also two factual slips about F1 and the fold check.

## Findings

1. **Major: the [K/2, K) bands cannot be fitted with the floor on.** The floor refuses
   `k_eff < K` by construction, so every rep in that band is refused. The plan never says how the
   study fits them. Change: add a private study hook that turns the floor off (not a keyword: the
   plan already rejects a tunable floor), record `k_eff` for every rep, and assign bands from the
   recorded value. Keep the training-fold check and F1's rule on in every arm.

2. **Major: the sizing contradicts the rule it cites.** "About 2,400 kept fits for 0.95 pass
   probability" is the guide's per-cell figure. Each candidate has 5 laws × 5 arms [K, 2K) cells per
   record, and the plan reads them family-wise. A family of 25 cells needs a per-cell pass
   probability near 0.998, so R is well above 2,400. Change: apply the arm-pooled predictive rule
   (smallest multiple of 400 with family-wise pass probability ≥ 0.95) to the [K, 2K) cells after
   the SE-ratio pilot. Size the [K/2, K) cells only to show failure (a few hundred kept fits, with a
   power statement in the design test), not to the calibration rule.

3. **Major: compute is unbounded. Make the K search sequential.** With 4 candidates, 2 bands,
   5 laws, 2 n and 5 arms at R ≥ 2,400 kept fits, the study is millions of fits before the refusal
   and crash overhead. A flexible learner at n = 2,000 with 10 folds costs seconds per fit. Change:
   test K = 5 first and move to the next candidate only on failure. Share draws between bands that
   coincide (K = 5's [5, 10) is K = 10's [K/2, K)). Put the pilot's CPU-hour estimate in the declaration.

4. **Major: "smallest K that passes" is not gaming in the refusal direction, but it has two leaks.**
   (a) Taking the smallest of four tested candidates raises the chance of a false pass at a small
   K. Require that every larger candidate's [K, 2K) cells also pass, or test sequentially as in
   finding 3 and declare the designed false-pass chance at a true coverage of 0.92. (b) Because c is
   tuned per band, mass near 2K makes a band easier to pass. Require at least half of each band's
   kept fits in [K, 1.5K), and report coverage at the lowest integer `k_eff` separately. Also define
   "below the coverage floor" in the boundary rule exactly (for example, the upper end of the exact
   99% coverage interval below 0.95). Drop "or the next smaller candidate", which lets K = 6 stand
   on K = 5's band.

5. **Major: `k_eff` reads a small balanced cell like a lopsided one, and no law tests this.** The
   measure is right where the evidence lies. On my tables it gives 2.97 for 3 of 300 minority rows
   (saturated), 2.99 for the complement law, 80 for the additive law with an empty (1, 1) cell
   (thick elsewhere, so no refusal), 34 when that cell occurs but is determined, 3.98 for a
   three-level node with a reference of 4, and 5.98 for two thin non-reference levels of 6. Maxing
   over occurring cells is right. It is invariant to recoding the features, unlike the diagonal of
   `J^{-1}`, which reads 61 against 80 on the additive law depending on the coding. Its unit is
   `(1/n_{c,l} + 1/n_{c,0})^{-1}`, though. A 6/6 cell then reads 3.0, the same as a 3/300 cell,
   while q01's minority count would read 6. Every study law is lopsided, so K gets calibrated on
   `k ≈ k_eff` and then applied to balanced cells, where it refuses at twice the minority count.
   Small product-feature or three-level cells at n = 500 are where this happens. Change: either add
   a small balanced-cell law (a product feature with cells of about 2K rows split near 50/50) to the
   study, or state in the plan and the docs that the floor is conservative there by up to a factor
   of 2.

6. **Minor: two factual errors.** (a) F1 does not raise `DataError`. `_refuse_unsupported_levels`
   and `_refuse_unidentified_cells` raise `_invalid`, which is
   `CapabilityError(INVALID_DECLARATION)`. Choose one type for "k_eff = 0" (F1) and
   "0 < k_eff < K" (here), and for the training-fold check, and give the reason. `DataError` fits
   better, but that is F1's call too. Note that the model check (`_refit`, around line 2687) rewraps
   only `DataError` from later splits. (b) "At k_eff ≥ K it almost never fires" is false at
   `n_folds=2`. With k = 5 identifying rows, all of them land in one fold with probability
   2·(1/2)^5 ≈ 6%. Change the sentence, report the training-fold refusal rate per arm, and note that
   the kept fits at `n_folds=2` exclude those clumped splits.

7. **Minor: the training-fold check is necessary, not sufficient, for the crash.** `GLM` separates
   on the propensity's history design, not on the blip cells. With an intercept-only blip at node 2
   and A2 determined on A1 = 1 rows, the single cell varies, every check passes, and the `GLM`
   learner still crashes. Change "the refusal replaces the separation crash" to "replaces it when
   the separating rows are a blip cell's". Add a witness that this other case still raises the
   learner's error, so the claim's scope is pinned.

8. **Minor: name the flexible learner.** The guide says a bare `HistGradientBoostingClassifier`
   propensity is miscalibrated below n = 10,000, and both records are below it. A failure on that
   arm would then read as a floor failure. Change: name a learner calibrated at these n (for
   example `LogisticRegression` with a spline basis, or a tuned `SuperLearner`) in the declaration.

9. **Minor: compute the registered laws' `k_eff` now.** Whether the registered cells are rerun
   depends on whether any law comes within 2K of the largest candidate (20). That is a pre-declaration
   fact, not an implementation check. Change: put the minimum `k_eff` per registered law and n in
   the plan, as review 1 asked ("37 on SP" no longer applies).

10. **Minor: the evidence sentence overstates q01.** q01 catches every exception and records none,
    so "every failed fit is a GLM separation DataError" rests on `comp.py`, not on q01. Change: add
    the exception type to q01 and rerun one c, or cite `comp.py` for the claim.

11. **Minor: refit paths.** The floor and the training-fold check also run inside refits on
    subsets or placebo panels (`_level_placebo`, `_learner_assessment`, the model check's further
    splits). Change: list the SNMM refit callers and test that one refusal there names its refit.

12. **Nit: witnesses.** The additive "must not refuse" witness should cover both the empty (1, 1)
    cell and the occurring-but-determined one. F1's rule admits the second, and its `k_eff` is about
    a third of the thick cells' value. Add a coefficient witness too. `psi_A1` differences two cells,
    so its own rows' worth can be about half the smaller cell's. Say in the TR-S row that K floors
    the cell contrasts.

13. **Nit: message.** "carry about 2 rows' worth of contrast at level 0" mixes the unit with the
    level. Suggested: "at node 2 (A2), the rows with A1 = 0 hold about 2 rows' worth of information
    on the contrast of level 1 against level 0; each cell needs at least K". Keep the
    no-fold-advice rule.

## For memory or follow-up

- F1 raises `CapabilityError(INVALID_DECLARATION)`, not `DataError`, for the count and cell rules
  (code, ad7acacc). The F10 plan states the opposite.

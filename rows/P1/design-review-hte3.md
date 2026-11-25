# P1 PR 4b: design review of the hte3 comparison (with the pilot)

Reviewer verdict: APPROVE WITH CHANGES, at `claude/p1-pr4b` 850ca330 (pilot committed). The
changes are in 005b1dad.

- Sizing: `design_numbers()` recomputed from the pilot CSV. R = 100 per reading cell (the
  minimum allowed), 20 for M1 and M2; family pass 1.000; the tightest cells (E8, C6) still pass
  at 0.90 with paired SD 2.6x and 3.3x their planning SD. M1 (hte3 2.77, SD 0.39, margin log 3)
  and M2 (1.56, SD 0.35, margin log 1.5) cannot pass at 20.
- Margins and readings: constants in `ep_hte3.py`, matching plan 4.3, computed in code.
- Seeds: `hte3_pilot`, `hte3_smoke` unique and disjoint; redraws bit-identical to the parents.
- Deviations 1-8 of the implementer accepted (hte3's adaptive truncation emulated; Sieve 2.1
  quantile scaling without sqrt 2; redraws from the parents' property stream; evidence-page
  sections instead of a new page; SD factor 1.30).
- Finding 1 (blocking, fixed): the plan's 1e-6 per-point R-against-emulation tolerance cannot
  hold (hte3 calls glmnet at lambda 1e-8 with the default thresh 1e-7). **This loosens the
  plan's 1e-6**, declared before the smoke: per replicate, |log ISE gap| <= 1e-3 and RMS curve
  gap / sqrt(ISE oracle) <= 1e-2; the maximum per-point gap is reported. Emulation agreement is
  a reading in `comparison.csv`, not a blocking test; an exceedance goes to the 4.1 diagnosis.
  A smoke that uses more than 10% of a gate re-declares it before the declaration commit. A
  truncation-off mutation witness exceeds both gates on C6.
- Findings 2-6 (fixed): truncation extremes compared at 1e-10; runner integrity checks are
  `study_fatal_error`; failed replicates counted, never refilled, a cell over 5% failed becomes
  "reported"; M2 sized on its own hte3 pilot row; smoke re-costs and stops above 3x the pilot's
  Python time; glmnet warnings counted and an empty coefficient vector is fatal.
- Cost: Python phase about 10 CPU-h, R phase 0.5-2 CPU-h, smoke 0.5; under 25 CPU-h even at
  half speed, inside the 45 ceiling.

## Re-declared agreement gates after the R smoke (review of 9f1e08ee)

The R smoke (0112674c, 2 replicates per cell, laptop, exit 0) broke the 1e-10 cutoff gate
(worst 1.055e-8) and used 54% (log-ISE) and 30.5% (RMS) of the other two. Under the
pre-declared 10% rule the gates were re-declared before the declaration commit: log-ISE 0.01,
RMS 0.05, cutoff 2e-7. **These loosen the earlier gates 10x, 5x and 2000x, before any declared
run.** An independent Opus review (APPROVE WITH CHANGES) confirmed:

- **Cutoff rests on numerical precision, not on the observed gap.** hte3 at eac64673
  (`R/utils.R:1175,1184`) calls `optim(method="Brent")` with no `control`, so `optimize` runs at
  `tol = reltol = sqrt(eps)` ~ 1.49e-8; two runs that diverge in the last bits can end up to
  about 4 t2 ~ 1e-7 apart, so 2e-7 is 2x the worst case (same-basin condition stated). The
  smoke's gaps split into ~1e-13 (identical Brent paths) and ~1e-8 (diverged paths), as the
  argument predicts.
- **RMS rests mostly on precision**: glmnet's default `thresh = 1e-7` (hte3 sets none,
  `Lrnr_cate_EP.R:30,80`, `Lrnr_crr_EP.R:108`), as a scale estimate under near-orthogonal
  columns (conditioning kappa named); the smoke is 4-8x below the predicted scale.
- **Log-ISE is a materiality bound** (4.5% of the smallest margin, log 1.25), not a precision
  bound. Pre-declared diagnosis: a log-ISE exceedance with RMS inside its gate is first refit at
  glmnet `thresh = 1e-12` to separate solver tolerance from an emulation fault.
- The C6 truncation-off witness exceeds both curve gates 4-14x; agreement is a reading only and
  cannot flip a non-inferiority reading (readings use hte3's R output).
- Budget: the 3x-pilot STOP is replaced by a 45 local CPU-h projection. The contended smoke
  projects 73.4 CPU-h (Python 70.1, R 3.3, at ~2x oversubscription); 35-40 uncontended is an
  assumption guarded by the in-run projection (elapsed / completed share, recost-weighted).
- Declaration commit `2d5b4b49` (REPLICATES 100 per reading cell, 20 for M1/M2; REPORTED
  empty). The per-cell kappa is 2.3-5.3 except E5 (27), where the RMS scale estimate's worst
  case (0.07) is above the 0.05 gate; an RMS or log-ISE exceedance is first refit at glmnet
  `thresh = 1e-12` (pre-declared), so a solver-tolerance exceedance cannot force a rerun.

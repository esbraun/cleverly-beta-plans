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

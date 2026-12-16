# X160 scale evidence for X136

X160 (`rank_exposures`, `rank_exposures_plan`, `targeting_curve`, `assess_score`), X145 harness,
routes `external-review/library-audit-2026-12-06/evidence/X136/X160-scale/x160_routes.py` (`rank`, `curve`; specs and records in
[X160-scale](X160-scale/)), n = 100,000, p = 100, binary outcome for the ranking and continuous
for the curve, pin cleverly-tmle `6547af18`.

- R0 (L0), 5 cells: [table.md](X160-scale/records/table.md) (built by
  `external-review/library-audit-2026-12-06/evidence/X136/X160-scale/table.py`, since `harness table` leaves these routes' wall blank).
- R1 (CatBoost), 4 cells: [R1-table.md](X160-scale/records/R1-table.md).
- After the X160-F2 fix (cleverly-tmle #1114, #1123, #1127, pin `04d99a5e`), R0 kept fits at
  100 candidates peak 2.83 GB after `validate()` and 3.00 GB after `assess()`, against out of
  memory before; 20 candidates peak 1.50 GB, against 6.57 GB. Records:
  [F2-table.md](X160-scale/records/F2-table.md) (pass 1, including R1),
  [F2b-table.md](X160-scale/records/F2b-table.md) (pass 2),
  [F2c-table.md](X160-scale/records/F2c-table.md) (pass 3, which passed every line
  of fix plan Rev 4). Each candidate keeps its own answer cache: after `assess()` about 4.1 MB per candidate
  at n = 100,000 (0.41 GB at 100 candidates), unbudgeted by default, kept by Eric's decision
  (2026-12-10) and stated in the ranking guide (cleverly-tmle #1131).

Chokepoints in X136's scope:

- **Exposure ranking keeps a full data and fit per candidate at `keep_fits=True`: worse than
  scoped.** X136 scoped about 2 X per candidate. Each candidate's design also carries the other
  m - 1 candidates as covariates (`adjust_for_other_candidates=True`, the default), so the kept
  designs cost n x m x (p + m), quadratic in m. R0: 20 candidates peak 6.57 GB (20.9 designs above
  the data) against 0.97 GB with `keep_fits=False`; 100 candidates stopped by the 13.98 GB memory
  budget 25 s into the fit, after the pre-pass, against 1.34 GB with `keep_fits=False`. At
  n = 20,000, p = 20, doubling m multiplies the default's memory by 2.7 to 3.1 (`p08`). Two
  retentions: the pre-pass at `exposure_ranking.py:1186` and the kept `TMLEResult.data` at
  `:1231`. Audit finding [X160-F2](../../findings/X160-F2.md)
  (blocker); its fix candidates match X136's "release candidate data by default, share one
  covariate matrix".
- **Per-candidate design copies dominate the wall at cheap learners: reproduced.** With
  `keep_fits=False`, library overhead is about 90% of the wall at L0: 121 s of 138 s at 20
  candidates, 759 s of 842 s at 100 (7.6 s per candidate). The `rank_exposures_plan` pre-pass,
  which prepares every design and drops it, takes 21 s and 126 s. Overhead per candidate rises
  from 6.1 s to 7.6 s as the design widens from p + 20 to p + 100 columns, consistent with copies
  of an n x (p + m) design per fold. The R0 cells were not profiled; a small `p19` profile
  (n = 20,000, 30 covariates) shows the non-learner time in design gathering
  (`causal_data._gather`, `_nuisance._design_rows`) and hashing. Below every section 4 line at R0 (not an audit
  finding), but it is X136's copy chokepoint, multiplied by the candidate count.
- Targeting curve: 26 s, peak 0.92 GB (1.2 designs above the data), no chokepoint.
- Saved size: neither `TargetingCurve` nor `ExposureRankingResult` has a `save` at the pin
  (findings review, 2026-12-09), so there is no saved artifact to measure.

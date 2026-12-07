# X137 Longitudinal history designs and pooled stacks at wide p

Priority row from the 2026-12-03 wide-feature scaling review (Eric: 1M rows x several hundred
features; [review summary](../../external-review/scaling-review-2026-12-03/README.md)). Evidence: [longitudinal.md](../../external-review/scaling-review-2026-12-03/longitudinal.md) C1, C2, C3, C7, C8, C9, C10; [survival.md](../../external-review/scaling-review-2026-12-03/survival.md) C-7. Figures at 1e6 x 500
are extrapolations from small single-thread benchmarks or source arithmetic, as labelled there.

## Chokepoints found

- LTMLE, SDR, IPSI, hazard LTMLE with later covariates, MSM and learned regimens hold 7-8 copies of the widest history design at R = 2 regimens, about 1.1 more per extra regimen (13.7 at R = 8): about 29 GB at R = 2 and 56 GB at R = 8 at 1e6 x 500. Four to five are per-regimen designs held live at each mechanism node; histories are rebuilt per (fold, regimen, node) with a double copy from `nan_to_num` (38-42% of fit time with cheap learners).
- Sequential g-computation and IPW: about 10.5 copies; IPW retains 2 x sum_t H_t columns of stacked scores recomputed per regimen although they do not depend on it; no memory guard.
- Parametric g-formula holds every stacked model's n x P_m projection at once (`gformula.py:2545`), growing with the number of time-varying covariates.
- `hazard_pooling="pooled"` / pooled censoring stacks R+1 designs of n x T rows (26 copies at T = 4, 51 at T = 8).
- `from_long_panel` `_unit_level` (`panel.py:385`) loops in Python over every row per baseline column (about 2 h at p0 = 300, T = 3).
- Deep LTMLE joint learner pads every token to the widest block plus R counterfactual copies (`joint.py:204`): one float64 token array is 36 GB at T = 2 (source arithmetic; torch not installed in the review box).
- Hazard one-step walk time grows about T^3.9 (about 37 min at 1e6, T = 5).
- Discrete-time survival hazard routes (LTMLE hazard, SurvivalDRTMLE) hold about 11 copies (about 45 GB).

## Candidate fixes (to assess)

- Build histories once per fold as views or index arrays; build the per-regimen counterfactual columns on demand (RowDesign for histories); drop the `nan_to_num` double copy.
- Compute IPW stacked scores once, not per regimen; add the memory guard to sequential baselines.
- Stream the g-formula projections per model.
- Pooled stacks: index-based stacking or blocked fits for GLM-type learners.
- Vectorise `_unit_level` with grouped reductions.
- Joint learner: pack tokens per block width, share counterfactual inputs.
- Profile the hazard walk step count in T.

## Parts

- Part 1 (X168-F5, survival fit memory): `plan-survival-memory.md`. Pooled stacks by index, one
  shared history copy, the hazard walk's working set, and the guard's pooled stack count.
- Part 2 (F5 residuals (a) and (c)): per-node result records and the hazard walk's flat
  n x T set, which after part 1 is the whole node-wise peak (about 11 designs at 100k x 100, 49
  to 56 at p = 20), and row-blocked single-fold pooled prediction, shipped
  only if a same-environment A/B on the shipped learners is bit-identical.
- Later: LTMLE histories at R = 8, sequential baselines, g-formula, panel ingestion, Deep LTMLE.

## First steps

1. Assess: confirm each diagnosis against current main with a bounded large cell or an
   allocation bound, and split exact (analysis-preserving) fixes from analysis changes, which are
   user choices.
2. Write the fix plan as a comparison plan under the
   [review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
   (baseline, fixtures, equivalence witnesses, improvement threshold, affected studies), then the
   usual plan review.
3. Group natural fixes into few PRs (Eric 2026-11-26).

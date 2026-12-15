# X165-F1 plan review 1

2026-12-09, a fresh Opus subagent (review model), on plan rev 1. It prototyped the check by
patching `_check_positivity` in memory (scripts copied to `probes/`). Verdict: one blocker, two
majors; rev 2 needed.

- **B1** The rev 1 denominator (marginal variance on the feature's own rows) is exactly zero in the
  target case (A2 is constant where A1 = 1), so r = inf and the check never refuses. Remedy: the
  marginal variance of the coding over all rows of the node. Corrected r(A1) on p03d at n = 4,000:
  9.0e-5 (logistic), 2.1e-7 (HGB); three-level 7e-5 / 1-2e-7.
- **M2** A floor on r separates learners, not designs: deterministic support gives r from 2.3e-3
  (logistic, n = 500) down to 7.6e-8 (HGB, n = 8,000), while a weak but positive law (0.999) gives
  median 2.9e-4 (logistic) and 8.6e-7 (HGB, 13 of 20 below 1e-4). No r floor is valid for every
  learner. Remedy: a pre-learner count rule as the primary refusal (each level of A_t, the
  reference included, observed at least once among rows with phi_f != 0 and w > 0); r only as a
  weak-identification warning at `positivity_margin`. Count(A2 = 0 | A1 = 1) = 0 in all 40
  deterministic draws, 0 to 2 in the weak-0.999 draws (a zero there is empirically unidentified).
  GLM fits then get the refusal instead of the separation crash.
- **M3** Reference level absent on a feature's support (three levels, A1 = 1 implies A2 in {1, 2}):
  the direction psi_{1,A1} + psi_{2,A1} is unidentified, per-column r reads 1.0, the standardized
  eigenvalue 0.0089, a rotation-invariant generalized eigenvalue 3.5e-2. Only the count including
  the reference catches it: a third witness.
- **Study**: corrected min r at n = 2,000 over 10 seeds is 0.56 (SP) to 0.98, min count 160 on SP
  (37 at n = 500): no law near either floor; `study moved: none` stands.
- Minors: use `PositivityWarning`; state the label behaviour under the warning; test in-sample
  fits; same weights in counts and r, w = 0 rows excluded; call the numerator the squared
  out-of-fold residual; a mutation control asserting the rev 1 denominator gives inf; docs point
  the refusal at the count rule and the warning at r; the 0.999 warning witness uses
  LogisticRegression (GLM converges in 2 of 20 draws).

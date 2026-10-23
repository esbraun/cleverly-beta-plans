# X83 drtmle-foldwise: diagnosis of the red `double_robustness/ate__spline_reduced` row (2026-10-23)

Declared run (cleverly-tmle 67021895): 2,800 replicates, standardized bias 0.239 (99% interval crosses 0.25), coverage 0.936, SE ratio 0.987. Every other row passed. Policy: no replications added; the red row stands as a published finding.

## Measurement

Fresh seeds `stream_seed(STUDY, "x83_diag", "spline_reduced", r)`, treatment_correct paper law, n = 3,000, 59 paired replicates, every arm on one draw. SD units: the linear foldwise fit's SD (0.0176). Scripts and CSVs: `reviews/x83/diag/`.

| arm | paired shift vs linear foldwise (SD) |
| --- | --- |
| 5-knot spline, foldwise | +0.215 ± 0.056 |
| 5-knot spline, pooled | +0.423 ± 0.058 |
| 12-knot spline, foldwise | +0.185 ± 0.052 |
| spline on qr and gr2, GLM gr1 | +0.229 ± 0.057 |
| GLM qr and gr2, spline gr1 | −0.009 ± 0.033 |
| spline on qr only | +0.004 ± 0.042 |
| spline on gr2 only | +0.319 ± 0.057 |

At n = 1,000 (153 replicates) the qr+gr2 spline shift is +0.218 ± 0.033 SD, so it does not shrink in SD units.

## Reading

- Not the foldwise construction: pooled shows the same shift plus the known leak (pooled − foldwise = +0.209 ± 0.049).
- Not sieve misspecification: qr's L2 error is about 3e-3 against an SD of 0.21, and 12 knots do not help.
- The shift sits in gr2, which cleverly fits with `reduced_outcome_learner` (`REDUCED_FAMILY_SPECS`, reduced.py). On this law the main-effects outcome GLM makes Qn(a, W) near constant, so gr2's design is near degenerate and a flexible learner fits noise in a regression whose target is near 0.
- The sizing posterior pooled this cell with the TC regime; a cell that changes the reduced learner does not share the regime's bias. Lesson: size such a cell from its own pilot.
- Fits that reach `max_outer` but close at tolerance report converged and no failure; spline arms reached the cap on 7–10% of draws.

## Follow-up

F38 (reserved here): learner routing for the DR-TMLE gr2 reduced regression (a separate slot or the treatment-side learner; check R drtmle's `glm_gr`/`SL_gr` routing), and a complexity-adaptive reduced-learner cell in a later declaration, sized from its own pilot.

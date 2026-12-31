Guarded DR-TMLE projections use weighted orthonormal targets. Reduced learners nonlinear in the target can change the estimate, curve and uncertainty. Linear reductions cancel up to rounding. No support label or interval policy changes.

The saturated constant column comparison in test_reduced_projection.py uses 1e-12 absolute tolerance after the round trip. The constant learner in test_drtmle_projection_once.py predicts 0.2 per standardized target. The test now undoes the centering and scaling by hand.

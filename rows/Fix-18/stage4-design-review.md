# Fix-18 Stage 4 design review (Rev 1, Opus medium, 2026-11-28)

Verdict: revise. 1 blocker, 6 major, 1 minor, 1 nit. The Stage 3 diagnosis mostly holds.

1. **Blocker: no check measures whether the ratio is fixed.** Every gate reads the curve, the SE
   or coverage, and an over-dispersed ratio inflates the r²-weighted curve and passes them. The
   screen already shows overshoot (stack + quad 1.109 on draw 0; quad alone 1.13 to 1.15). Gate
   on Var(R_n)/V and abs(mean R_n)/SD (Stage 1b's correct classifier 0.020; Stage 3 0.073);
   record and gate the band A2 in [3.5, 4.4) fitted-versus-true ratio per draw; add an
   overshoot branch.
2. **Major: no positive control at n = 8,000.** Add `OracleLogOdds("scale at 2")` with correct
   outcomes on Stage 3's seeds and set thresholds relative to it (Stage 1b's correct-ratio curve
   sits at 1.03, not 1.00). Mutation control: the reading script on Stage 3's rows must return
   the fail branch.
3. **Major: the third branch's conclusion contradicts the Stage 1b/2 two-by-two**, which shows the
   ratio binds. No move means this candidate fails; Stage 2b only if the band's ratio error falls
   while the curve stays low.
4. **Major: reword part of the Stage 3 reading.** "The remainder has mostly gone" is wrong
   (Var(R_n)/V 0.073, 2Cov -0.095): with a correct parametric Q and a persistent ratio error,
   √n R_n stays of order one, the estimator's influence function is not D0, and its spread at the
   bound is a cancellation. "Near efficient" overstates (1.01, bootstrap SE 0.07). Two probe
   draws are thin; record the band per draw and check no band ratio is clipped by `G_BOUNDS`.
5. **Major: joint pass probability about 0.87 to 0.90 under a working remedy**, about 0.83 if true
   coverage is 0.945; the coverage gate measures almost nothing (baseline 0.928 vs 0.930). Use
   99% intervals, report coverage or gate it at the 99% binomial bound, aim for ≥ 0.95. Run 4c on
   Stage 1b's seeds and declare its target. The 0.08 rule is about 10 paired SE and 40% of the gap.
6. **Major: the remedy is law-matched.** The quadratic log-odds argument is exact for the normal
   location-scale law tested, so the evidence is circular for a default change. Before any
   default change add a second law (non-Gaussian dose, nonlinear heteroscedastic mean, wider
   history). Prefer the targeted basis {a, a², a·h, a²·h, h} with step columns over full
   `PolynomialFeatures(2)` (O(p²)). Add one generic flexible arm (HGB with smaller leaves, or dose
   splines by history). Record Riesz-loss direct ratio estimation as the next candidate, and why
   variance-only fixes (bootstrap) were rejected.
7. **Major: no "classifier-route library only" scope exists.** `ratio=None` resolves through
   `resolve_learner` to the same default ensemble as every binary propensity. The code PR must add
   a route-specific default at the `classifier_ratio` callers in `longitudinal/sequential.py`,
   and decide on the point-treatment classifier route (`interventions/policy.py:4574`, `:4668`),
   whose gated cells would then need regenerating. Registered study: `mtp-density-tails`
   longitudinal cells, `longitudinal-mtp` default-route cells, and a cell on the second law. Unit
   witness: on a scale policy the curve variance differs with the candidate; on `up` within a
   declared tolerance.
8. **Minor: the screen's Super Learner had `random_state=0`**, so inner folds differ from Stage 3.
   Build the arm with the default's settings and no explicit seed.
9. **Nit:** cost figures check out.

## Re-review of Rev 2 (Opus medium, 2026-11-28)

Verdict: revise, no blocker, 2 major, 3 minor; answered in place in plan.md and summarize4.py.

1. Major: the oracle arms were never checked; gate each (check 0) and stop if one fails. Done.
2. Major: overshoot above the cap (band A2 in [4.4, 5.5)) went unrecorded; report it, let branch
   B fire on it, and pair check 6 with Stage 1b by draw. Done.
3. Minor: branch C read the remainder only; now stated in the plan.
4. Minor: branch A must combine 4a, 4b and check 6 in one line; done, and the joint pass
   probability is stated over them (reviewer's estimate about 0.95).
5. Minor: report the SE ratio's paired difference from the oracle's. Done.
Deferring the second law to the default-change study is accepted if that cell is gated and
includes `up`; the plan now says so. `summarize4.py` was smoke-tested on synthetic arm files.

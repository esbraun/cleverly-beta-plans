# Fix-18 Stage 4 check-1 feasibility review (Opus medium, 2026-11-28)

Verdict: revise check 1 and check 6 into a declared rate check, then take the targeted
second-order candidate to the default-change registered study. At n = 2,000 the remainder is
invisible in everything a user receives (bias, RMSE, efficiency, SE ratio, coverage match the
oracle); the check as written asks a learned ratio for the oracle's parametric accuracy.

1. **Attainability.** The remainder share tracks the node-2 ratio MSE: Var(R)/V over mean MSE is
   1.3 to 1.6 for the learned arms (4b 1.56, 4c 1.25, 4a 1.33, 4d 1.29), about 2.8 for the
   oracles. Per draw in 4b, n R²/var(D0) on ratio MSE has slope 1.23 and intercept 0.019 (the
   oracle's 0.021), so the excess is all ratio error. Passing 0.041 at 2,000 needs mean MSE
   0.026 to 0.033; the candidate has 0.056 and its best quartile reads 0.046. The "+0.02" margin
   was sized from Monte Carlo precision, not from finite-n accuracy, and a fixed additive margin
   bites hardest at the small n.
2. **User impact at 2,000: none detectable.** 4b bias/SD +0.017, RMSE 0.00933, n V/var(D0) 0.943,
   SE ratio 1.043, coverage 0.940; oracle 4g +0.043, 0.00937, 0.950, 1.044, 0.943. 4c -0.042,
   0.00950, 0.962, 1.023, 0.953; Stage 1b -0.050, 0.00935, 0.930, 1.049, 0.958. Net remainder
   contribution (Var + 2Cov)/V minus the oracle's: 4b -0.007 (99% -0.073, +0.054); 4c minus
   Stage 1b +0.032 (99% -0.024, +0.086).
3. **The remainder vanishes.** 4b to 4a share falls 3.77× (99% 2.69 to 5.45) for 4× n; the default
   stack (Stage 2 to 3) 1.57× (1.11 to 2.30). At 8,000 the candidate passes the original check.
4. **Justified revision (not gaming).** Keep check 1 at the largest n; add a rate condition
   (share at n/4 at least 2× the share at n); at the small n gate the net (Var + 2Cov)/V ≤ paired
   oracle's + 0.03 with checks 3 and 4; same form for check 6. Declare it in the default-change
   study plan before it runs, and require mutation controls to fail it (Stage 2/3: shrink 1.57;
   4f). Caveat: 4c's +0.032 sits just over +0.03, so decide that margin on evidence and say so.
5. **Not (c).** The candidate's error is mostly variance; a cross-validated ridge C is the only
   plausible cheap improvement (optional side probe). Spline sieve and Riesz loss did no better.
6. **Not (d).** The candidate fixes the defect at both sizes.
7. **Flag:** on `up` in 4c, n V/var(D0) 1.134 and n SE²/var(D0) 1.273 (honest interval, about 13%
   above the bound). The registered study should read `up`'s efficiency, not only its SE ratio.

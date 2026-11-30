# S1 design review (Opus), 2026-11-29

Verdict: **PROCEED WITH CHANGES**. Part C's screen can run under the staged order; part B's go
cannot be read on K as written. The reviewer edited nothing and spent about 6.5 CPU-minutes on an
oracle-and-controls script (40 draws, replicates 1000 to 1039, every law but M, at 2,000 and 8,000;
no arm was fitted, and the draws are not the confirmation block).

1. **Cost and staging.** Part C's go is a conjunction, so failing K and J at 8,000 decides it.
   Read the controls on the staged cells first (r^1.2 fails go C, the positive control passes it).
   At 591 CPU-s a draw, 120 draws of A0 plus the fixed sieve cost about 20 CPU-h. The A1 run
   contains A0, so A0 is not refitted on those cells. Part B on A0 elsewhere adds about 14 CPU-h,
   for about 33 CPU-h in total. The declared smoke (two draws per law and size) was not run; only
   K was priced.
2. **Part B's rule.**
   - Dividing by the sample truth E_n[r²S] biases the one-step Q upward, because the plug-in
     shares that denominator row by row and the bracket does not. Divide by the population θ
     (2·10⁶ draws). The oracle on K at 2,000 then moves from 1.39 to 0.95.
   - K is unreadable at any feasible R. The oracle one-step SD at 8,000 is about 0.97 a draw
     (median 1.11, 10th percentile 0.25), so the SE of the median at R = 80 is about 0.13, more
     than the 0.10 margin. About 750 draws are needed. The oracle control passes on K only
     because the noise is that large; it is informative on L, O, P, B and G (SD 0.03 to 0.10).
   - The expected failure is stated before the run: the one-step shortfall is about the relative
     MSE, 0.25 on K and 0.11 on J, against a 0.10 margin. Part B's go is expected to fail on K
     and to be borderline on J. A failure stops part B; S2 then does not run for it, and S3's
     claim 2 is moot. That is Eric's decision.
   - Optional: a noise-free in-sample reading Q* = E_n[r̂²S] + 2(E_n[r r̂ Ŝ] − E_n[r̂²Ŝ]) over
     E_n[r²S] (SD 0.09 on K at 8,000). Gating on it would change the rule.
3. **The r^0.8 control** passes on every law except that L's plug-in gap (0.11 to 0.12) barely
   clears 0.10. Declare it on K and J only, or use r^0.7.
4. **Law O.** The widening is acceptable. It was driven by the oracle (ratio max 51, oracle
   plug-in 0.65), not by an arm comparison. Original: SD 0.8 exp(0.4 sin(2π w3)). New:
   SD 1.2 exp(0.3 sin(2π w3)). The one A0 row at the original spec (replicate 1000, selection
   block) was discarded unread. O stays out of span but is now a weaker witness (oracle SD 0.10
   at 8,000).
5. **Driver.**
   - A single shipped fit equals a separate Super Learner per library: same folds, seeds,
     independent inner columns, the arm's own risks into `_combine`, and the same clipping.
   - Fixed since: a failed member is refused, not silently dropped, and Ŝ is the shipped
     `_fit_variance_regression` with Poisson loss.
   - The positive control is exactly 0.25 a draw, so it tests the plumbing only.

**R.** It cannot be sized from the smoke as declared. From `perdraw.csv` the paired log-ratio SD of
stack-plus-sieve over the stack is 0.04 to 0.07, so R = 40 on every cell, K included, gives power
near 1 against a true ratio of 0.70. Part B on K cannot be sized (about 750 draws). J needs the
paired A0 spread after the fixes.

Put to Eric (card, 2026-11-29): drop part B and pilot part C on K and J at 8,000 (recommended);
run the staged screen as declared; or skip the screen and go to the law H pilot.

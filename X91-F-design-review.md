# Review: X91-F-design.md (rev 1)

Checked against the audit (3.3, 8, 9), X91-sources.md 6a, 6a.1 and 6a.2 (plans #513), LINEAR-REMAINDER-AUDIT.md, X91-B-design.md and cleverly-tmle `57024984`. The order map (3) is correct: `from_time_to_event` puts a censoring at $g_j$ at node $j+1$, with a tied event first. Code citations resolve. Eq. (9) is now in 6a.2, so the 4.3 blocker is lifted. $H_A, H_R \propto e_L$ (with $u, v$) and $H_L$ from $e_R, e_A, d, b, q$ match the note's pairing.

## HIGH

**H1. Declared mechanisms are fluctuated, so row 2 is not exact (6, 4.4, check 9, gated L-known).** With $h$ wrong, $e_L \ne 0$, so $\varepsilon_A, \varepsilon_R = O_P(n^{-1/2})$ move $\tilde g$ off the declared truth. The $\varepsilon_R H_R(m)$ error mixes nodes and is not a function of $C_g(t)$. The term dropped in 6a.1 item 5 is then $O_P(n^{-1/2})$ and missing from the curve. Scenario: L-known fails its SE-ratio gate, and "valid for declared $g_A$, $G$" in the docs has no derivation. Fix: hold declared factors fixed (a Departure; item 10 says the source is silent). Then $\pi = \pi_0$, the remainder is zero, and the reported curve is $D$ (with $D_L$), not $D - D_A - D_R$. Otherwise, derive the fluctuated case.

## MEDIUM

**M1. Eq. (9) details (4.2, 11.1, 12).** The $d, b$ pairs need $k \le t \le \tau$, not $t < k$: $H_L$ reads $B_k(t-1)$ and $D_k(t)$. 6a.2 does not define $U, V, B, D$, so add a [confirm]. Replace 11.1 with: check 4 pins the corrected statement, and `references.md` records the Theorem 2 (i)/(ii) swap as a second source defect.

**M2. Unbounded denominators (4.4, 5).** $H_L$ divides by $q$, $D_t(t)$, $B_t(t-1)$, $B_k$, $D_k$, and $H_R$ by $U_t(k), V_t(k)$. At a small bandwidth the Gaussian NW fit underflows to 0, $H_L$ becomes infinite and Newton fails. Fix: bound them, as a stated Departure, and count the bound's hits in `DriftRecord`.

**M3. Check 1 fails at `rtol=1e-8`.** `solve_per_horizon` stops on the relative score after a joint secant Newton over regimens. The drift loop stops on $|\varepsilon|$ after a per-arm logistic MLE. The two paths reach roots of $P_n D = 0$ that differ by $O_P(1/n)$. Fix: under `guard=()`, call `solve_per_horizon` and assert `rtol=0`.

**M4. Smoother (5, check 10).** (a) When IQR is 0 but sd is positive (mass points, finite unit laws), $h_0 = 0$. Fall back to sd and floor at the bin width. (b) A stable sort sums tied indices in row order, which breaks permutation invariance at `rtol=0`. Use `lexsort((y, x))`. (c) At $h = 0.25 h_0$ the binning error is $O((\Delta/h)^2) \approx 10^{-2}$, so the `1e-6` brute-force check fails. Compare against exact binned LOO. (d) 6a records a kernel example, not this kernel or the CV bandwidth. Drop "it is the source's".

**M5. P-a gate (10).** Law P is a reconstruction (its $K$, $\tau$ and $U$ mapping are [confirm]). The paper shows coverage only in a figure, and $\ell_1$ with inner CV at $n = 4{,}900$ is costly. Report P-a, and gate L-both and L-known (after H1) with a numeric bias margin.

## LOW

- L1: the public value is `targeting="iterative"` (`estimator.py:1457`), and the `LTMLE` default is `DEFAULT_LTMLE_G_BOUNDS`.
- L2 (1): the refusals omit `curve()` (part B runs it), `q_bounds`, `density_bins`, `ratio` and `pseudo_learner`/`competing_learner`.
- L3 (1): "both arm estimators are asymptotically linear" holds only in the holding rows of the case table.
- L4 (7): mark "row 12 absorbed" as 6a.1 note (d) [derivation].
- L5 (check 5a): name a law where $W$ enters $g_A$ and $g_R$ through one scalar, so a level-set-preserving $\Delta$ exists at every $t$.
- L6 (10): seeds are integer constants, so pick unused ones. The must-fail cells need a predicted term/SD of at least 2 at $n = 16{,}000$, not the "not detected" escape.
- L7 (2, 8): say whether `RegimenFit.cumulative` holds $\hat g$ or $\tilde g$. The hook must still return a `replay_recipe`. The branches are otherwise separate from part B.

Sound: stopping and cap, Sec 5.1 cross-fitting, single reduction fit, option A, check 5 as drift witness.

**Verdict: ready after fixes.** H1 needs the hold-fixed departure or a derivation. M1 to M3 come before coding.

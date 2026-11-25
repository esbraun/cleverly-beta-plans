# X6 plan review (e): rev 6, part (e)

**Verdict: implement after fixes.** Fix B1 and B2 in the plan before E1's code starts. Fix B3 before
E2's declaration; it does not hold E1. Blocking 3, should-fix 9, note 9.

Reviewer: independent plan review, 2026-11-25. Plan read: `rows/X6/plan.md` rev 6 at `2e8a934` (Rev 6
changes, 2.5, 3.5, 4.5, 5 preface, 5.7, 7.5, 8.10-8.12). Code: detached worktree of cleverly-tmle
`origin/main` = `a5d13ce6`, the commit the plan cites. Sources: `rows/X6/sources.md` §2 and X70's
`rows/X70/sources.md` §2, recovered from plans commit `b63dffa` (X70 closed in `86ae5a9`). Both are
first-hand readings by the local research thread. To me every paper locator is **relayed**, and I
checked locators only against those two files.

## Verified claims

| claim | verdict |
| --- | --- |
| X70 panel order `W, L_1, A_1, C_1, Y_1, ...` (`longitudinal/data.py:23`); hazard reads `history_design(time, include_current=True)` (`hazard.py:1400`, `:1590`); risk set uncensored through k, event-free before k (`hazard.py:1293-1294`); continuation conditions on `(H_k, A_k=a, C_k=1, Y_k=0)` (`hazard_backward.py:21`) | correct |
| shift map: `(L_k, A_k)` at k-1, `C_k` at k-1/2, `Y_k` at k reproduces X70's order under death, visit, censoring | correct; the censoring model at k-1/2 reads `A_k`, as X70's `include_current` does |
| X70 regrouped EIF with `kappa^l = 1{l=j} - M_k` (`hazard_backward.py:27-38`); counting-process identity (`:40-50`); one backward pass (`:971-1082`); cross-fit stitching (`:73-77`, `:1197`, `:1564`); slots (`:477-509`, `hazard.py:1577-1592`) | correct |
| baseline anchors: `conditional_risk` 201-221, `_direction` 380-412, `tilt_jumps` 415-444, `_metric` 447-458, `default_cutoff` 579-593, `_multinomial_moment` 600-632 (`_targeting.py`); `bound_jumps` 1007-1050, `JUMP_BOUND` 67, `run_walk` 622 (`_chunked.py`); tie shift `engine.py:1473-1475`; floor `engine.py:925-929`; refusals `engine.py:1361-1381`; `_risk_sets` `cox.py:108-117` | correct |
| the multinomial-cell projection equals the paper's sequential (death, then visit) projection | correct in total: both are `E[Y | cell] - E[Y]` for the saturated cell |
| competing-cause coefficient conditions on survival through u | correct (2.5; X6 sources §2(i)) |
| one backward pass solves every node's score with node-specific fluctuations | correct (finding N1) |
| "the visit term vanishes" on law (M) and the reductions hold term by term | **wrong under the stated guard** (S1) |
| T-e5 equals `ContinuousSurvivalTMLE` to 1e-10 | **not as specified** (S3) |

## Blocking

**B1. The tilt direction on rows that deviate at visit k is unspecified, and the written weight gives
the factual tilt, which is not doubly robust.** 3.5.3 defines `h_k(u)` with the indicators
`1{A_i(s_m) = d}` for every m ≤ k and `S_c(u^- | observed history)`. 3.5.6 uses `h_k(u) c_e(u)` as the
tilt direction. A row of node k that deviates at visit k then gets direction 0, so its slot curve,
the hazards at `A(s_k) = d`, stays at the initial fit. Its `Z_k(s_k)` still feeds node k-1's soft
label. The targeted segment-k hazard is then not a function of the slot design. The DR telescoping
`E_0[h_{k-1} Z_k] = E_0[h_{k-1} 1{A=d}/g_0 Z_k]` needs `Z_k` to be free of the observed `A(s_k)`, so
the bias `E_0[h_{k-1} P(A(s_k) != d)(Z_k^untilted - Z_k^tilted)]` remains when Q is wrong. This is the
`concrete` defect the baseline engine guards against: `tilt="factual"` "exists for the mutation
control that shows that form is not doubly robust" (`_targeting.py:554-556`, `engine.py:471-472`; plan
2.6, P3). X70 avoids it with a weighted loss in which the slot tilt is a function of `(H_k, a)` and
`h_k` enters only the loss weight ("A weighted walk's covariate is kappa alone: its ratio sits in the loss weight", `hazard.py:3030-3031`; `hazard_backward.py:678-690`). T-e16's mutation ("keep their
exits") tests the opposite error. **Fix:** state that node k tilts every row's slot curve with the
slot weight `prod_{m<k}[1{A=d}/pi]_m / pi(d | s_k) / S_c(u^- | slot history)`. Censoring after visit k
reads `A(s_k)`, so `S_c` is evaluated at the slot. The indicator at visit k enters the score only,
through which factual exits count. Add T-e16b: on PL with `NoL` intensities and the right mechanism,
mutate to the factual direction; the estimate must miss the truth by more than 1e-3.

**B2. No exact law has random visits at two or more nodes, or two possible visit times.** PL has one
post-baseline visit time, time 1. Law (M) has several nodes, but its visits are certain. Three
components therefore have no nonzero witness. First, the dependence of `Zbar_{k+1}(u) =
F^nu_j(tau | u, O_k)` on the counterfactual visit time u. Second, the binned soft outcome chained
through two random-visit continuations (node 2 to 1 to 0). Third, the visit index k ≥ 2 on a random
schedule. T-e9's mutation ("Zbar read only at the observed next visit") fails on PL only because
non-visitors get no value. An evaluation at the wrong u, or a bin-start error relative to u, cannot
show where only one u exists. CLAUDE.md requires a nonzero witness for a counterfactual block that
can vanish. **Fix:** add law PL2: visits possible at times 1 and 2 (random, depending on L), deaths
at 1, 2 and 3, targets 2 and 3, binary L, at most binary W, quarter-multiple probabilities, about
2^16 to 2^18 rows. Rerun T-e1, T-e2a/b, T-e9 and T-e16b on it, and add a mutation that evaluates the
continuation at `s_k` in place of u. If the row count is too large, give the engine a private
row-weight seam for tests only, as X70 passes support points weighted by mass
(`test_hazard_time_varying_multinode.py:3-4`).

**B3 (E2 only). `outcome_correct` is gated, but its "correct" side is not correct, so it is red by
design.** The cell relies on DR through Q, and Q includes the continuation `nu_k`. That is the
regime's binned incidence after a visit, which integrates future visits and L transitions. The
default member is main-terms or L1 logistic, and 5.7 itself says the library holds the continuation
"approximately". With the treatment and censoring models omitting L, the remainder is
`O(G error) x O(nu error)`, not second order. Rytgaard et al. show only the Q-misspecified side
(Table 2; X70 sources §2, first-hand, relayed to me). The declared reading ("red in `outcome_correct`
points at the initial slot values") would send a designed bias to code diagnosis. **Fix:** make
`outcome_correct` reported with the pilot's bias stated, and leave slot-value repair to T-e8 on the
exact law. Or design a law whose continuation the library holds exactly. Either way, re-derive the
72/60 row count and the family sizing.

## Should-fix

**S1. The `S_k = 0` guard breaks the per-term claims and T-e2a's control, and visit-jump clipping
can reach it where the data contradict it.** Exit projection with a certain exit:
`sum_e (m_e - z)(1_e - p_e) = sum_e m_e(1_e - p_e) - z(sum_e 1_e - 1)`. The total is free of z only
for a row that exits. With the guard's `z = 0`, the death coefficient is `1{l=j}` and the visit term
is `-Zbar sum_l (dN_l - dLambda_l)`, which is not zero. Check (scratch `guard.py`, causes at
0.25/0.25, Zbar = 0.4): a death-1 cell gives deaths (0.75, 0), visit -0.20, total 0.55. With
`z = Zbar` it gives deaths (0.45, 0.10), visit 0, total 0.55. The X70 total is 0.55 in both cases.
T-e3's totals agree, but 3.5.4's and 3.5.5's "visit term vanishes / `c_{d_l} = 1{l=j} - M_k`" and
T-e2a's control ("certain visits, where the mutation passes") hold only with `z = Zbar`. Clipping a
fitted visit jump to exactly 1 (3.5.4) gives `S_k = 0` at cells where some row shows no exit. That
row's score is `z - sum_e m_e p_e`, arbitrary, and its tilt log-likelihood is minus infinity.
**Fix:** set the guard to `Z_k(u) = v^p_v(u)`. Allow a jump of exactly 1 only where every at-risk row
of the cell visited. Otherwise bound it at `1 - JUMP_BOUND` with the death-jump warning and label.

**S2. The Markov window is a model restriction the plan never states.** `x_k = (W, L(s_k), A(s_k),
A(s_{k-1}), k, s_k)` makes every intensity, the treatment model and the continuation depend on the
history only through that window. The paper indexes by the full `O_k` (display (17), relayed). X70
records the same choice as a "statistical-model restriction" (`markov_restriction`,
`longitudinal/data.py:248-269`). With longer-memory confounding both sides are wrong at once.
**Fix:** record the restriction text on the fit and in the docs. Say that `time_varying` can carry
user-built summaries (lags, cumulative treatment). State that the treatment design excludes
`A(s_k)` itself. In T-e3, run X70 with `markov_order=0`, whose window `W, L_t, A_{t-1}` (+`A_t`) is
`x_k` (`data.py:3530-3533`). Also give both engines matching weight floors and held-cell handling:
at n = 2,000 `g_bounds="auto"` is 0.0147, and law (M)'s never-treat cells reach about 0.017. Without
these, 1e-9 is not attainable.

**S3. T-e5 cannot hold to 1e-10 as written.** The baseline walks both arms jointly, with one
covariance metric and one max-standardized stop over every target (`_direction` returns
`(2, J, n, M)`; `standardized`, `_targeting.py:507-521`). Part (e) runs one pass per regime with
cutoff `s_n/N` and whole-curve `sigma` from the initial pass. With Cox learners the walks stop at
different points, O(cutoff). The baseline's default variance is also `"switched"` (`engine.py:551`).
**Fix:** use saturated learners, so no walk moves, with `variance="influence_curve"` for 1e-10. Or
compare the untargeted plug-in and the IC at fixed hazards, plus estimates within the stopping
tolerance.

**S4. Folds must be by unit.** Segments and visits of one unit are correlated rows. The outer
cross-fitting and `select_hazard`'s inner partial-likelihood CV (`learner_folds`) must keep a unit's
rows in one fold. **Fix:** say so in 3.5.3. Add a test that a unit's rows share a fold, with a
row-level-fold mutation.

**S5. The primary family is sized at coverage 0.94, but IC-only rows at day 10 are the likely red.**
Part (a) measured the IC at 0.916 to 0.923 at the baseline's sparse gated rows (8.1). Part (e) keeps
the IC, with heavier-tailed weights. Primary coverage clause, 99% Clopper-Pearson, R = 2,400
(scratch `cov.py`): a row passes with 0.786 at coverage 0.92, 0.958 at 0.925, 0.996 at 0.93 and
1.000 at 0.94. Twelve rows at 0.925 pass together with 0.59. **Fix:** compute the family pass from
the pilot's per-row plug-in coverage and SE ratio, as the guide's sizing rule asks. Declare in
advance what happens if the day-10 rows read below 0.93: a later first target, or the sparse-row
floor. Put one calibration-rule reading at the sparsest gated row (cause 2, day 10). It can be
reported if the family product at R = 2,400 cannot carry it.

**S6. Part (e) needs its own support floors, and its own calibration expectation.** 3.5.7 says
"(a1)'s `variance_rel_sd` floor labels sparse rows". `MEASURED_REL_SD = 0.2458`, `MEASURED_N = 500`
and the 0.40 share floor (`result.py:47-73`) were read where the S interval served sparse cells. They
do not transfer to an IC-only interval. 3.5.9 already says "read from the gated rows". Make it a new
constant from E2's floors file, and say it can only certify the range E2's rows reach. Under a
misspecified continuation with a correct G (`day_cf`, `cont_cf`), the IC variance is conservative,
so an SE ratio above 1 at the calibration row is expected. Declare that direction in the red-cell
readings, so a high ratio is not read as a defect.

**S7. The refusal table has gaps.** (a) `_fit_propensity` is binary (`engine.py:372-405`), and 8.6
lists "more arms" as refused in the baseline. Refuse a treatment with more than two levels
(`IMPLEMENTATION_GAP`), or plan a multinomial model. (b) A node with rows but no followers' visits
cannot fit `nu`: raise a `DataError`, not an extrapolated fit. (c) C11 and C12 test only baseline
followers. Under "always" with `A(s)` sticky but switching, full-regime followers near day 30 can be
few. Add a label or warning on the follower count at the last node.

**S8. `plug_in_control` must be shown to discriminate before the declaration.** "If the pilot's bias
is below that, the reading says the law does not separate them" leaves a control that may be unable
to fail. **Fix:** compute the omit-L plug-in limit on one large simulated draw (truth-side, no study
fit). Tune L's coefficients before the declaration so the day-30 bias is at least 0.5 SD, and state
the control's power.

**S9. Exact-law detection under wrong Q needs a stopping tolerance below the detection margin.** At
n ≈ 2^17, `default_cutoff` is about 2.3e-4. T-e2 and T-e6's "fails by more than 1e-6" needs the
tests to set `tol` well below that. Say so in 4.5.

## Notes

**N1 (Q3). One pass with cutoff `s_n/N` is a valid replacement for §7.3's iteration.** Node k's score
reads segment k's hazards, `nu_k` (node k's own epsilon), `Z_{k+1}` (final) and `h_k` (G, never
fluctuated). No earlier walk touches these, and `P_n(Z_0 - psi) = 0`, so
`P_n D* = sum_k P_n D_k <= N (s_n/N)`. It needs node-specific epsilons, G held fixed, and `N`
counted per regime before the pass. A cheaper sufficient rule: stop node k when the running total
`|sum_{m>=k} P_n D_m| / sigma <= s_n`. Theorem 2 needs only the total (X70 sources §2, relayed). The
baseline standardizes by the current sigma (`_targeting.py:520`); the plan's initial sigma is fine
but differs, so say which.

**N2 (Q4). "IC variance only" is right.** The covariate term's predictable variation needs the law of
`L(s)` at a visit, which §5 avoids (relayed). A squared-residual regression has no source.

**N3.** Under a rule, a covariate-only visit (no treatment change possible) that the rule says to
treat is a structural positivity violation. Say rules are evaluated at decision visits only, or
refuse.

**N4.** In `ltmle_daily`, X70's main-terms mechanism cannot hold `A_t = A_{t-1}` on non-visit days,
which needs a visit × previous-treatment interaction. The paired reading then mixes engine and
nuisance differences. Give X70 that interaction, and time a 30-node X70 fit in E1's smoke; 30 s is
unmeasured.

**N5.** The `cont_cf` cost may be low. Node rows times a grid of about 3,500 times three exits, plus a
`nu` array over every row × u × 8 cells per regime, is about 5 to 15 times the baseline's per-step
cells. The 200 CPU-h hold covers it. The memory estimate (1.5 GB) should come from
`longitudinal_peak_bytes` in E1's smoke.

**N6.** T-e12's three-node fixture depends on walk residual signs. Test the stopping logic on a stub
node problem too.

**N7.** "A before `N^c`" rests on list order in S3.2 (relayed). It is estimand-neutral, as the plan
says; it is consistent with X70's `include_current` for censoring.

**N8.** C7's text cites "future work" for stochastic policies. X70 fits known policies on the grid
(`q_{r,k}`, `hazard_backward.py:16-18`). Keep the refusal as an implementation gap, not a theory
gap.

**N9.** The section 5 preface makes "below 0.99" a pass condition, but `Margins.over_coverage_ceiling`
is "Reported only" (`tests/studies/evidence/registry.py:42-43`). This predates rev 6; align it.

## Questions 1 to 7 in brief

1. **Estimand and identification.** Well defined: static regimes and rules at every visit, the visit
   process left natural, censoring removed, identified under Assumptions 1 and 2 and CAR. The docs
   should say the estimand includes the visit process as it would run under the regime. Refusals:
   S7, N3, and the S2 restriction.
2. **EIF.** The EIF matches display (19) with `N^v` for the monitoring pair. The covariate term
   `h_k(s_{k+1}^-)(Z_{k+1} - Zbar_{k+1})` has the right weight timing, and the competing coefficient
   is right. Merging `N^a` and `N^l` into one marked process is a reparametrization. The shift map is
   right. The 1e-9 agreement holds in total under S2's conditions. Per term it holds only after S1.
   Tilt: B1.
3. **Targeting.** Valid (N1).
4. **Variance.** Right (N2). It implies E2's own floors and sparse-row sizing (S5, S6).
5. **Test gaps.** B1 (factual tilt), B2 (u-dependence, multi-node random visits), S1 (T-e2a
   control), S3, S4, S9. Weight timing on the covariate term and non-followers' covariate term are
   caught by T-e1's IC check if PL's `A(1)` depends on `L(1)`. Name them in T-e1 and T-e16.
6. **Study.** Pilot, at-target calibration sizing (0.977 per row, 0.954 per pair at R = 2,400,
   checked against the section 5 table), seeds and red-cell readings follow `guide/studies.md`.
   Fixes: B3, S5, S6, S8. The budget is plausible with the 200 CPU-h hold (N4, N5).
7. **PR split and owner questions.** Agree with 8.10 (rules: §2.2 defines them, and X70 fits known
   rules), noting that the rule regime adds one backward pass per fit (compute, not draws). Agree
   with 8.11 (E1 experimental first, as PR D): labels say what is unmeasured, and the golden tests
   pin the shared `_chunked.py` refactor. Agree with 8.12 (local, ahead of the bootstrap runs), after
   E1's smoke measures the `cont_cf` and X70 30-node per-fit times.

## Re-check of rev 7

Narrow follow-up at plans `f65260c` (rev 7), 2026-11-25, on the five points the coordinator named.
I read the Rev 7 table, 3.5.2, 3.5.3, 3.5.5, 3.5.6, 4.5 and 5.7. No code was needed.

**Verdict: implement after fixes.** One blocking item (R7-1) must be settled in the plan before E1's
code starts. B1, B2, B3 and S1 are resolved.

1. **B1 is fixed.** The slot weight $\tilde h_k$ (3.5.3) is the product of the indicators for
   $m < k$, $1/\pi(d_r(s_k) \mid \mathcal F_{s_k})$ and $1/S_c(u^- \mid \bar O_k, A(s_k) = d_r)$. It is
   free of the observed $A(s_k)$, and the indicator at visit k enters only the score weight $h_k$.
   That is the baseline's all-unit form and is equivalent to X70's loss-weight form. T-e16b on PL and
   PL2 under `NoL` Q and the right mechanism is the right detection setup.
2. **B2 is fixed.** On PL2 a visit at u = 2 comes after the deaths at 2, so $F_j(2 \mid u = 2) = 0$
   while $F_j(2 \mid u = 1) > 0$. The continuation's dependence on u is therefore large, and T-e9 (b)
   and (c) can see it. T-e9b (the untargeted link) and T-e9c (node 2 on a random schedule) have
   nonzero witnesses under `NoL` learners. Note: at node 0, mutation (b) evaluates
   $\nu_0$ at $s_0 = 0$, an empty saturated cell, so it fails by an error, not by a numeric miss. Run
   (b) at node 1 as well, where $s_1 = 1$ against u = 2 is a numeric miss. Having certain visits where
   L = 1 also exercises the guard on a random schedule.
3. **B3's choice is sound.** `outcome_correct` is reported with its pilot bias, it starts no
   diagnosis (5.7), and slot-value repair rests on the exact-law T-e8. `mechanism_correct` stays
   gated, which is the side the paper's Table 2 shows.
4. **S1 is fixed.** The guard $Z_k(u) = v^p_v(u)$ makes the per-term reductions and T-e2a's control
   hold, and T-e2d is its mutation. Note on the visit-jump bound: with cross-fitting, judge "every row
   at risk visits" on the pooled pass's full-sample rows, per fitted row and time. A stitched
   held-out prediction can reach one where the fold's training rows all visited.
5. **R7-1 (blocking): $K_r$ is not a model restriction when read from the data, and C15 as written
   fires on most cross-fitted fits with random visits.**
   - *Target.* A bound K fixed in advance is a model restriction: at most K visits before
     $\tau$. Where the law breaks it, the fit estimates a different functional (a world where visits
     stop after K). Read as the full-sample maximum among followers, $K_r$ instead truncates the
     estimator. The target is unchanged, and the truncation's bias is at most
     $P^{G_r}(N_v > K_r)$, which is $O_P(1/n)$ under the bounded weights, so it is $o(n^{-1/2})$. On a
     scheduled design $K_r$ equals the true bound with probability tending to one. So do not record
     it as a model restriction. Record it as a truncation, with the weighted share of followers it
     cuts.
   - *Operation.* With visits that follow a Poisson-like process (law CT, about 3 a unit), the
     maximum visit count among followers is usually reached by a single unit. In the outer fold that
     holds that unit out, no training follower shows visit $K_r$. Node $K_r - 1$ then raises C15
     ("Use fewer folds"). The default cross-fitted fit would refuse on most `cont_cf` and `day_cf`
     draws, and fewer folds do not fix it.
   - *Fix.* Choose the cap $K^*$ as the largest k at which every outer training fold holds at least
     m followers' visits k + 1 (m declared, e.g. 5). At node $K^*$, do not set the visit intensity to
     zero, because followers there still visit and the score would face a probability-zero exit, as
     in S1. Instead ignore later visits: merge the rows after visit $K^*$ into segment $K^*$, so the
     history stops updating. Record the weighted share of followers with more than $K^*$ visits,
     label a fit experimental when that share is above what E2 measured, and keep C15 for a cap
     below 1. Add a test on a draw where one unit holds the maximum, showing that the cross-fitted
     fit runs and reports the share.

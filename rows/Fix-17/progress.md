# Fix-17 progress

One dated entry per step, newest last.

- 2026-11-15: row opened.

## State at pause (2026-11-15 00:50Z, usage stop)

Defect confirmed. `CoxHazard.fit` (`src/cleverly/survival/cox.py`, main b2cc2573, line ~212)
accepts a step-halving trial whose log partial likelihood is `+inf`: with the global shift
`max(eta)`, a risk set whose members all underflow gives `s0 = 0`, `log(0) = -inf`, loglik `+inf`.
`nan` is already rejected; `+inf` is not. Reproduction (n = 400, `time` = rank of `-L1`, every
row an event, so L1 orders the events perfectly): `CoxHazard("main")` ends with the L1 coefficient
196.7 and cumulative hazards up to 3e235. With only the `np.isfinite(value)` check added, the fit
still stalls near coefficient 118 with score 1.5 and hazards up to 9e140: the global-shift sums
lose precision before they underflow, so rejecting non-finite values alone is not enough.
A separated binary arm (no events in A = 1) converges by the score tolerance at coefficient -28,
`converged_ = True`, no warning: the extended-MLE limit (hazard about 0), harmless, but unreported.

Next steps (plan not yet written):

1. Build on X106 K8 (`claude/x106-part-k8`, ea6aaa2e), which splits `_loglik_parts` into
   `_loglik_terms` / `_loglik` for memory and keeps results bitwise. Fix-17's code PR waits for
   K8 to merge, or rebases on it; tell the K8 thread (cmsg_01SGEzGjUnRawkmyRzYxJfL9LB6w8XKXdHKq9UMDmZv9b3).
2. Plan (`rows/Fix-17/plan.md`), candidate design, all bitwise for fits that never leave the
   resolved range (every registered fit so far, to be checked):
   - a trial counts as rejected when its value is non-finite or its standardized linear predictor
     leaves a resolved bound (`|eta| <= ~0.4 log(finfo.max)`, so `exp(+-eta)`, their n-fold sums
     and ratios stay normal doubles, and the fit's unshifted baseline `exp(Zs @ beta)` cannot
     overflow);
   - when a full Newton step is rejected for that reason (not for a lower likelihood), the
     coefficients run to a monotone-likelihood boundary: stop at the last resolved fit, warn;
   - report monotone likelihood also at score-tolerance convergence, using the infinite-coefficient
     test of `survival::coxph.fit` (Therneau; source read at
     raw.githubusercontent.com/therneau/survival/master/R/coxph.fit.R lines 106-119: flag
     coefficient j when the final Newton step `|u V|_j > eps` and `> sqrt(eps) |beta_j|`,
     eps = 1e-9); new attribute (e.g. `monotone_likelihood_`) plus a ConvergenceWarning naming
     the coefficients and the remedy (`penalty=` > 0, or `StratifiedNelsonAalen`).
   - Update `test_a_newton_step_that_fails_every_halving_is_not_taken` (it injects `nan`, add a
     `+inf` witness) and add the perfect-ordering and no-events-arm witnesses
     (RuntimeWarning is an error under pytest, so the overshoot path also raises there now).
3. Opus medium plan review, implement, implementation review, targeted tests
   (`tests/unit/test_continuous_survival.py`, `test_cox_blocks.py` after K8), cleverly-tmle PR.
4. Studies: decide result-neutrality by instrumenting the Cox fits of the continuous-survival
   studies' laws (count trials that hit the new rejection); if none, declare result-neutral in
   `tests/canonical/provenance-revisions.md`; otherwise follow the study rules. Tell X6
   (cmsg_01SGEzGjUnRawkmyRzYxJfL9HkphEkRHZ51pe3pjKrUhJu) before the PR.

Code so far: the one-line `np.isfinite(value)` guard on cleverly-tmle branch
`claude/project-thread-hpktcg` (not a complete fix).
- 2026-11-18: resumed. Plan rev 1, Opus review REVISE (stop rule wrong on heavy-tailed regular data); rev 2 adopted all ten findings; implemented; implementation review FIX (no blockers), three majors fixed (spread bound, docstring, K8 overlap), rev 2.1. Impact measured (`impact.md`): gated rows neutral, positivity_4k reported cell changes; X6 restarts its regeneration after Fix-17 merges. cleverly-tmle PR #699 (CI).

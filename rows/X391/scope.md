# X391 scope

Opened on 2026-12-30 from the third plan attempt of [X381](../X381/decision.md). Seen at cleverly-tmle `3e2fe8ff`.

**Problem.** The curve of a log-ratio calibration in `assess_score` divides by the Jacobian $P_n[\varphi\varphi^\top e(1-e)(\bar Q^*_t+\bar Q^*_r)]$. With wrong outcome regressions this does not converge to the true Jacobian, so the standard error is inconsistent, even with known treatment probabilities. The page `docs/technical-reference/conditional-effects.md:489-490` says that any outcome regression will do there. The point estimate is not affected.

**Size.** [jac.py](../X381/probes/third/jac.py): 150 random laws of six cells, known probabilities, constant outcome regressions. Reported over true spread: median 1.000, 5% to 95% range .983 to 1.025, extremes .922 and 1.226. It is off by more than 5% in 4% of the laws.

**Where.** `effect_curves.py:2561` (the assessment) and `effect_modification.py:825` (`_newton_log_ratio`, the log-CRR projection). The difference scale has the Gram matrix there and is right.

**Possible repair.** Put the AIPW scores $D_t + D_r$ in place of $\bar Q^*_t+\bar Q^*_r$. Their mean is right when either nuisance is right. To check first: these weights can be negative, so a small sample may give a matrix that is not positive definite. The leverage correction reads the same Jacobian.

**Severity.** S4. No `supported` interval rests on it. The log ratio with known probabilities reads `experimental` for both the assessment and the projection, and with estimated probabilities the documented condition asks for both nuisances to converge, where the Jacobian is consistent. X381 corrects the sentence on the page.

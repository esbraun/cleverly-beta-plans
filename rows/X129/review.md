# X129 assessment review 1 (Opus, medium)

Reviewed rev 1 of `assessment.md` against cleverly-tmle main `69f2ff1e7`. Verdict: revise. All
findings adopted in rev 2.

Confirmed: 416 rows, 16 pinned, 53 family-keyed, 17 in-sample `known`, 4 `parametric`, 7
cross-fitted `known` signatures, 1 booster signature; cross-fitted RF and MLP and in-sample RF fits
of the README ATE read `supported`; G42 and G56 pins are certificates.

1. Blocker. The few-cluster gate was misdescribed (only `T11.stacked` and `G07` keep a cross-fitted
   adaptive label, default library only; every other `t`-tier row reads experimental; the tier runs
   from each family's floor, not 20). It is a regime gate with no theory, so removing it goes too
   far. Adopted: kind 4, gate kept; widening offered and recommended against.
2. Major. `learned` plus 40 bins would cover the default booster, measured at about 4 times the SE,
   and fixing 40 is a certificate. Adopted: default out of `learned`; key the bin rule.
3. Major. The in-sample density rationale was wrong (the EIF accounts for estimating the density;
   the miss is the empirical-process remainder), and the `known` / `parametric` split is a
   certificate. Adopted: Donsker split.
4. Major. B2 used exact class as "not Donsker"; 217 rows are in-sample; the `q_bounds` refusal
   forces unbounded outcomes in-sample. Adopted: `nuisance_family` plus a Donsker marker; churn and
   `q_bounds` interaction stated.
5. Major. X94 C's joint path is estimator code, not a learner. Adopted: kind 3, key kept, reduced S-c.
6. Major. Fix-18's leakage came from a wrapper that hid `groups`, the kind users write. Adopted:
   learner-contract guard.
7. Major. Tool soundness: product rate condition; raw risk slope does not estimate the L2 rate;
   balance on f(W) checks nothing; plasmode resampling flatters memorizers and unconditional
   residuals drop heteroscedasticity; missing full-refit bootstrap SE check. Adopted.
8. Minor. Inventory gaps (`adaptive_baseline_plugin`, SNMM at `n_folds=1`, jackknife, OVB limits,
   G42 `regression` pin; 29 not 30; longitudinal plasmode truth is Monte Carlo past
   `MAX_BRANCHES`). Adopted.
9. Minor. Missing rows: X54 (l), R1 flexible arms, S-b bias and MLP SE note into limits, rule for
   library-shipped non-default learners. Adopted.
10. Minor. Recommendation follows only with 1 to 5 fixed. Adopted.

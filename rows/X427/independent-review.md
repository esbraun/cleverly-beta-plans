# X427 build: independent review

Commit `529c41f9` on main `3fc04a60`, 2027-01-02. [Build report](build-report.md).

**Verdict: clear.** 0 blockers, 0 majors, 0 minors. No change was made in the review.

- **The rule.** The code is the reviewed plan. It leaves out the per-fold half of the cap rule, which the second reading allowed, and the docstring says both things that reading asked for.
- **Own check.** [direct_vs_fit.py](independent-build-review/direct_vs_fit.py) compares a direct call with a fresh fit at the same bounds, on laws with missing outcomes, with weights, clusters, folds and one-step targeting: 144 of 144 agree on estimate, interval, status and label.
- **Mutations.** Three of the builder's were rerun (cap, partner, conditional bound) and fail. Two new ones fail: dropping the call's nuisance bound, and dropping the fluctuations from the count. Dropping the call's level passes every test, and rightly: the classification already refuses a level other than .05, so no label moves ([level.py](independent-build-review/level.py)).
- **Tests.** In a full checkout: static tier 12,510 pass; the changed modules and the red-cell ledger 951 pass; the sensitivity-limit, missing-outcome DR-TMLE and repeated-fit modules 475 pass and 1 is an expected failure. The seven laptop failures do not recur. They came from absent study files.
- **Changed expectations.** Each existing test that moved had read the uncorrected value from the public call. None was loosened.
- **Registered keys.** The builder's run executed existing unit tests that draw registered keys. CI draws the same keys on every pull request, and nothing was selected on them. No consequence.
- **Studies.** No rerun. `canonical_ctmle_derivative.paired_tmle` is the only study caller whose intervals move. No verdict reads them, and the ledger row says so.

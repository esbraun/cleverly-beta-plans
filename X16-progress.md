# X16 progress (cloud session lw2yu2)

Branch: cleverly-tmle `claude/project-thread-lw2yu2` (from main 287a1fb5). Plans branch of the same name.

## Linear-remainder check (orchestrator note, plan end)

Recorded from `PLAN-SCREEN-LINEAR-REMAINDER.md` section X16: no shipped interval is exposed. The
empty-`learners` fit is the ordinary TMLE (product remainder). `lasso` and `learners` withhold
intervals (`working_mechanism_plugin`). Action: the F18 reopening sentence (plan checklist 9).

## Log

- 2026-10-12: claimed; plan rev 2.1.
- 2026-10-12: implementation, docs, roadmap (X30 row, F18 reopening, X22 part (i), F29) pushed.
- 2026-10-12: R witness fixture run locally (queue item 3, 9c733724). Two exact compares failed on parsing, not on the package: pandas' default parser misreads 17-digit values by up to 1.7e-13, and R's write.csv prints 15 digits. Fixed at b13695a (round-trip parser; compare accepted positions). 17/17 pass.
- 2026-10-12: X30 found an `_mle` stall (residual 1.14e-10; the line search took tied shrunken steps). Fixed at 94930c0 (keep the full Newton step when the rise is within 64 ulps and the KKT residual falls), with a witness that fails without the fix.
- 2026-10-12: Opus high implementation review: 0 blocking, 8 should-fix, 15 nits (`reviews/x16/impl-review.md`). Remediated at 42b2e8a..7f19a0d. Notable: SF6 showed `plugin_std_error**2` equals R `var.psi` (relative gap 2.1e-8), not "up to n/(n-1)"; the message now says equality. SF5 raised the scikit-learn floor to 1.8 (the lambda_CV recipe fits L2 on 1.7). NIT 13 and 14 skipped (no seed collision today; X22 part (i) is correct, this plan's "(h)" is stale).
- 2026-10-12: mutation controls (plan 3.3), 16 mutations serially from hash-verified backups: all caught (`reviews/x16/mutations.md`). Three weak witnesses strengthened at f8b439b: the stop rule now fails unit tests and W2 (was R fixture only); W7 now catches validation rows reaching inner-fold fits (probe M14b survived before); the fit-level short-circuit test now fails without the short circuit. M16 fails by a constructor ValueError rather than a `generated_design_plugin` status (plan expectation differs; still caught).
- 2026-10-12: study declared at 7f19a0d (lambdas.csv committed; r_folds.csv.gz via queue item 9).
- 2026-10-14: Pre-queue Opus high design review: needs replanning (B1 primary law degenerate, B2 outcome-correct DR blind). reviews/x16/design-review.md. Item 9 stays held.
- 2026-10-14: Plan rev 2.2 written (Opus high): new primary and DR laws calibrated (reviews/x16/replan-sims/), R replay gates, disposition of B1-N3. Next: implement, then pre-queue design review.
- 2026-10-14: Implementation of rev 2.2 at d3c0ff0. Pre-queue design review 2: not ready (B1 learners clip flag, S1 replay gate unenforced). reviews/x16/design-review-2.md. Merging main and porting the driver contract in parallel.
- 2026-10-15: Design review 3 (verification) ready to queue; stand-ins measured (52b27f33). Python-studies gate: Python phases claimed for cloud; R comparison held for a follow-up PR.

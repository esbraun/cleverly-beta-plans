You finish one planned statistical change to `cleverly`, a Python library for targeted maximum likelihood estimation. The build of row X359 is complete but for two decisions, which are made below. Another model will review the finished change.

- Library worktree: `tmle`, branch `codex/x359`, at 75e8b766. BASE is fcae02df915bfdb07c1e94d8c87d6d709453331f. Read its CLAUDE.md first.
- Plans: `plans/rows/X359/` at 41cc7dc8 (`plan.md` rev 5, `build-report.md`, `evidence/build/`). You may change `plan.md`, the report and that evidence folder, nothing else in plans. In the plan name no agent or model.
- Shell only. No network, app or connector. Do not commit or push. At most 3 processes. Git, read only: no `git ls-tree -l`, no `git log -p` or `git diff` across `tests/canonical` without a path. Leave scratch files where they are.

**Decision 1, when a column of the extra equations is zero (2026-12-30).** A column is compared with the size its terms have before anything cancels, and not only with itself. For a column that is a fitted reduced regression of term j over a probability, that size is the weighted root mean square of the same expression with the fitted regression replaced by the size of its target when no residual cancels: `|φ_j|` times the unit scale of the residual (1 for the scaled outcome in (9) and for the treatment residual in (10)), over the same denominator. A column is zero, and drops out before scaling, when its root mean square is at most 1e-12 of that size.

Why it is safe: a dropped column leaves a score of at most 1e-12 of its natural size times the root mean square of the residual, which is about `1e-12 √n` standard errors. That is the argument the plan has for the 1e-9 cut on the directions, and it is a thousand times stricter. Why it is needed: a regression that is zero in the law is 1e-16 to 1e-15 of that size in floating point, and scaling to unit length turns this noise into directions.

- Write the derivation out in section 2 of the plan (rev 6) with the exact size for each kind of column as the code forms it. Check it: if the natural size of a column is something else than said here, use the right one and say so. It must not depend on the unit or the sign of a term, and a term whose origin lies far away must not make a real column look small: test the modifier at 0 ± 1 and at 98.2 ± 0.9, and a term multiplied by 1e-6 and 1e6.
- `span_basis` gets the sizes as an argument. No option for a user.
- The four exact-law tests must pass unchanged. New tests: a column of pure rounding noise beside a real one, all columns noise (the solve does nothing and says so), a real column at 1e-6 of its natural size is kept, zero-weight rows, three arms. Mutation: the test of size left out.
- Every fit where no column is dropped by this test must stay equal bit for bit to 75e8b766. Run `compare.py`, `bits.py` and the 66 new tests again, and the smoke of each study group: the row counts and the runner brief must not change, or say what did.

**Decision 2.** The two refusals on BASE stay: `simulated_confounding` for a projection coefficient and `cluster_variance="jackknife"` for this fit. Correct the sentence in section 2a.2 of the plan.

**One text point.** Section 2 of the plan and the docs page ask that a vanishing change of the shared coefficients moves a cross-fitted `Q_r` by a vanishing amount in `L_2`. That is too weak. `plans/rows/X356/plan.md` rev 5, section 2, has the condition to state (the display and the paragraph on the shared coefficients); the file is on plans main, and a copy is named in the local facts. State it in the plan and in `conditional-effects.md` in one short paragraph. No code, label or study changes for it.

Then: ruff, mypy, the static tier, and the test files you selected before that touch `_span.py` or its callers. Rerun only what failed or what the change touches. Update the report: replace the open questions by the decisions, with the numbers of the exact laws before and after, and keep the note that both the measure of 2a.4 and this zero test were settled after numbers had been seen.

If the zero test cannot meet the four tests without dropping a real column in one of your own trials, stop and report with the numbers.

End with a report in Markdown: open questions; departures; files changed; the tests with their mutations; the comparison with 75e8b766 and BASE; commands with their last lines; what you could not check.

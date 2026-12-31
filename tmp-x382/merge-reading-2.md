Read one repair in `cleverly`, a Python library for targeted maximum likelihood estimation: `git diff f6d78641..ef7968fa` in the library worktree `tmle`, that commit only. It answers `plans/rows/X382/merge-reading.md` (its scripts lie beside it): rows of weight 0 changed which cells round to the same order at nine digits, a group was lost, and the interval was too narrow (.119 to .228 against .017 to .693). The repair multiplies the order in `boundary_loadings` by a factor.

Shell only. No network, app or connector. Change nothing in the worktree; scratch goes to `plans/rows/X382/evidence/merge-reading-2/`. Do not commit or push. At most 3 processes. Finish within 30 minutes.

Do this:
1. `witness.py` and `trial.py` of the first reading: the fit with zero rows must equal the fit after their deletion, for estimate, standard error, interval, status and label.
2. Derive the factor yourself: does the order now depend only on rows with positive weight, for every caller of `boundary_loadings` (iterated means, hazards, cuts by cluster, several nodes, folds, modified policies, contrasts)? Attack it with fresh cases: weights of very different size, all weights scaled by 17, zero rows in one arm or one fold only, whole clusters of weight zero, ties that are real, orders just beside a rounding edge.
3. Without zero weights every result must equal f6d78641 byte for byte; try at least 20 fits.
4. The new test must fail without the repair, for the right reason. The minor on the shared solve that ignores weights: is it closed? Is the text on a visit without events and a horizon without events right?
5. The cutoff at 39.5 effective clusters was left as it is on purpose, with the reason in `rows/X382/row.md`: say only if that reason is wrong.

End with a report `plans/rows/X382/merge-reading-2.md`, in Markdown, naming no agent, model or local path: may it merge or not, findings by weight, each with a script that shows it, and what you could not check.

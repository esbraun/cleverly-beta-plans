# Batch J independent review

| # | severity | row | finding | state |
| --- | --- | --- | --- | --- |
| 1 | major | X269 | The default printed summary of a contrast still gives the interval the original, untransformed target | fixed in the patch, with a test that fails without it |
| 2 | minor | X193 | The adaptive TMLE technical page still says that study S6 is declared under `reporting`; its manifest and module say `gated` | fixed in the patch |
| 3 | minor | X193 | The heading of the selective fixture README still names run 2 as the accepted run; the exception now pins the rerun | fixed in the patch |

The review covers head `6709cdb0a98` against merge base `9055fced`. All six row findings were real on the merge base. Four rows are complete as submitted. X269 and X193 are complete with the patch.

## Findings

**1. The contrast summary (major, X269).** The branch replaces the support reason, so `to_frame()`, the forest plot note and the last section of the full summary are correct. The first note of `summary()` does not read that reason. It reads the plain sentence of the inference status. For a doubled effect it still says "The interval is valid for the effect within the model the fit selected. It is valid for the trial effect itself only if that model is rich enough". That is the statement the row was opened to remove, and it is in the output a user reads first. The full summary contradicts itself, because its two sections name different targets. The patch gives a contrast its own plain sentences, chosen from the support reason in the function that already does this for sparse arms. The summary of the original estimate is unchanged.

**2. The S6 policy (minor, X193).** The sentence predates the batch, but it is on a page that the batch reconciles, 15 lines below an edited paragraph.

**3. The README heading (minor, X193).** The body of the same file now describes the rerun correctly.

## Row by row

- **X192.** The inventory was `passed` for any learner and is now `completed`. In the printed assessment it moves from Checks to Results. The overall result, attention list, omissions and `validation.passed` are the same on the fits compared, and the overlap warning still surfaces. The guide, the tutorial and its callback agree with the output.
- **X193.** The numbers changed on the pages match the committed tables: gated coverage 0.9325 to 0.9550 over 16 scenarios, K2 0.9536 and 0.0175, K3 0.9325 and 0.5311, K5 0.0225, and S6 coverage 0.94375 with a bias endpoint of 0.03657 against a margin of 0.03557. All nine artifact hashes in each of the two run logs match the committed files.
- **X201.** The automatic combiner meant NNLS at `c6f9e51c` and `cc_ls` at `65a9ed7f`. The seeding statement and the resume key statement are also correct. The line in `provenance-revisions.md` is right, no manifest changed, and the provenance tests pass.
- **X250.** The dispatcher uses `atmle` on the trial axis and `tmle` on every other. On a trial, an explicit `tmle` is refused.
- **X269.** The replacement drops no qualifier, label or evidence that the shared contrast sets for this family. It also holds with a transform and after a pickle round trip. Ratios are still refused.
- **X292.** The note is true in the code. Recorded grids were 100 points for every inner fold, then a final path of 1 or 100 points, and a single path of length 1 when the largest penalty is zero. "At most" is therefore correct. The parallel routes pass the same grids.

## Checks

- **Numerical results.** Four fits (cross-validated, pooled, pooled with poor overlap, and missing outcomes) and four contrasts of each were compared on base and branch. Every estimate, standard error, interval, p-value, status and support label is identical to the last bit, and the ratio refusal is unchanged. The patch does not change them either.
- **Mutations.** Restoring the base version of the assessment module fails 1 test, of the result module 5, and of the study configuration 2. Restoring the submitted source under the patched test fails 2.
- **Tests.** The four changed test modules pass (259 tests). With the patch, a wider set of adaptive TMLE, summary, status, plotting and documentation tests passes (14,442 tests). The trial tutorial tests pass on the submitted branch.
- **Not verdicts.** Three tests in the red-cell modules fail in the lean checkout. Each stops on a study file of another study that is not on disk.
- **Tools.** Ruff, the type checker on the changed source files and the docs impact check pass with the patch. The strict documentation build passed on the submitted branch and was not repeated with the patch.
- **Not run.** The full fast suite was not run, because it needs a full checkout. No study was rerun.

## Recommendation

Apply the patch, then open the pull request. Nothing else needs to change before that.

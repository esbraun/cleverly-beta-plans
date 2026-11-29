# Implementation review: X6 (d) bootstrap registration

Verdict: merge after fixes (no blocker; the fixes are text only).

Counts: blocker 0, major 0, minor 2, nit 2.

Scope: `git diff 0b8a6d058..HEAD` (6abb7d40f, b6dda6b00) plus the working-tree edits to
`docs/user-guide/inference.md` and, which appeared during the review, the new section
"Main merged into `continuous-survival-bootstrap` after its run" in
`tests/canonical/provenance-revisions.md` (uncommitted).

## Verified, no finding

1. **Gaming check.** The hook removed in 51aaecbb5 returned
   `audits(scientific_failures(artifacts), missing={})`, and `scientific_failures` read only the
   gated calibration rows. Once #744 made calibration a reading (`calibration.csv` has `meets_rule`
   and no `gated`/`passed`), that hook could only ever return an empty audit, which is exactly what
   the restored `account_failures` returns, as `continuous_survival_bootstrap_cross_fitted.py:163`
   does. `failures.hook_accounting` (failures.py:1255) reads a module with `extra_artifacts` and no
   `account_failures` as NOT_ACCOUNTABLE whatever its tables hold, so the red row named no
   reading. The four extra tables (calibration, early-time, paired-wald, targeting-readings) carry no
   `passed` column. `regenerate.py:2679` adds `scientific_failures` gates only when the module has
   that function (it does not). The lost fits still gate through `truth_accounting`: all 48
   performance rows (12 estimands × bias, coverage, SE ratio, failure bound) read `failed = 2`,
   `dropped_replications = 2`, worst-case imputation filled and `within bound`, gate passed. The
   restoration is the declared intent, not a mask.
2. **Recount.** The committed `failure-accounting.csv` is the run's file with its last (hook) line
   dropped, byte for byte (diff of `git show 0b8a6d058:` minus last line). The old file hashes to
   `d4a785b1…` as in `run.log`; the new one to `45b6c03b…` as in the manifest. Every other artifact
   matches `run.log`'s sha256. `test_the_failure_accounting_is_recomputed_from_the_rows_and_records[continuous-survival-bootstrap]`
   passes.
3. **Tests.** `test_a_lost_fit_counts_against_the_bound_only` passes for both records; its
   `SimpleNamespace(extra_artifacts=…)` control drops `account_failures` and asserts the one red
   NOT_ACCOUNTABLE row, so it fails without the hook. `test_method_evidence.py -k
   continuous-survival-bootstrap`: 48 passed, 15 skipped. Support-row exemption tests (4) and the
   asymmetric/interval audit-screen tests (199) pass.
4. **Doc numbers** (scripted against the committed CSVs). Evidence page: 3,198 fits; coverage 0.942
   to 0.952; SE ratio 0.975 to 1.006; max standardized bias 0.028 at `cif_regimen[control, cause1 @
   t=2.32]`; percentile coverage intervals 0.930 to 0.961; BCa 12/12, coverage 0.943 to 0.951;
   Wald 11/12 with 0.957 (0.927 to 0.990); control 0.829 to 0.855, upper ends 0.857 to 0.885;
   paired SE ratio 0.985 to 1.030, all within margin; coverage difference -0.0034 to +0.0091,
   lowest lower limit -0.0095, three above zero; first quartile 0.926–0.951 / 0.931–0.950 /
   0.928–0.964 / 0.964–1.010, treated cause 2 at 0.926 / 0.928 / 0.950; jump bound 572 fits, 0.70
   refits per fit, none in an original fit; failures 9 and 34 of 500; bound 32; pilot 3 of 80,000
   and 1.2 to 3.1 rows (pilot-diagnosis.md:213, :263); 384,382 s. All correct except the one in
   the minor finding below. `continuous-time-survival.md` 345–367 and the Evidence paragraph near
   809, the index row, roadmap X6 (d), `inference.md` ("94% to 95%", from 0.9415–0.9522) and
   notebook cell 31 match. Label statements hold: `continuous_bootstrap_support`
   (`src/cleverly/survival/result.py:563`) is unchanged by the diff and returns experimental for
   every kind.
5. **Provenance-revisions rows.** The three "Study module edits after a run" rows carry the
   manifest hash and the current file hash of each module exactly. The merge edits to
   `canonical_stratified_incremental_msm.py` (an `anchor` string) and `tests/discrete_law.py` (a new
   natural-course branch) are result-neutral for this study. The recount section follows the
   continuous-time-longitudinal precedent.
6. **Pattern.** Scanned all 179 records of `registered()`: none has a hook (`scientific_failures`,
   `extra_artifacts`, `reference_artifacts`) with a committed `failures.csv` and no
   `account_failures`, and no committed `failure-accounting.csv` holds a NOT_ACCOUNTABLE row.
   No finding.
8. **Docs impact.** `python -m tests.docs_impact --worktree` with a minimal body: PASS, one routed
   page (`technical-reference/index.md`, ok). Advisory pages (`evidence.md`,
   `scope-and-refusals.md`, `capabilities.md`, `reading-output.md`) hold no stale claim about the
   continuous-time bootstrap (grep for "not run", "wait", "planned").
9. **Merge of main after the run.** `f43bf6af..0b8a6d058` changes `src/cleverly/survival/` (cox.py,
   engine.py, result.py, data.py, _memory.py) and the default learner library (lasso
   `l1_ratio`), none of which the manifest hashes, so no table row is due. The new working-tree
   section (provenance-revisions.md:1053) records the adequate witness: replicates 0 and 27 refit
   through the study's own draw and `fit_with` at `f43bf6af` and at the merge, identical bootstrap
   draws hash and failure records, bit-identical rows, and replicate 0 within 3e-16 of the
   committed Windows rows. One replicate with 500 refits exercises every changed fit-path module
   (Cox libraries, treatment learner, walk, bootstrap) at the study's configuration; replicate 27
   also exercises the failure path. HEAD after the merge changes `src/` only in
   `_support_rows.py` (an exemption string), so the merge witness covers HEAD. No finding,
   provided that section is committed with the PR.

## Findings

### minor 1: one percentile SE-ratio limit misprinted

`docs/technical-reference/method-evidence/continuous-survival-bootstrap.md:68`. "SE-ratio
intervals from 0.944 to 1.040". `calibration.csv` (variant `percentile`, role `positive`) has
min `se_ratio_ci_lower` = 0.943451, which rounds to 0.943. The 0.944 looks taken from the BCa row
(0.944577, which itself rounds to 0.945). Fix: write 0.943.

### minor 2: "The registered study" in the dropdown now reads as the continuous-time study

`docs/user-guide/inference.md:518`. The new paragraph just above (510–515) introduces the
continuous-time bootstrap study. The dropdown that follows opens "The registered study covers an
in-sample, single-cause survival fit on the wide layout … on finite binary laws at n = 1000". It
means the discrete-time LTMLE bootstrap study, but a data scientist reading in order will take it
for the study just named, which has two causes and exact times. Fix: name it ("The registered
study of the discrete-time bootstrap covers …") or link its page there.

### nit 1: overlong source lines

`docs/technical-reference/continuous-time-survival.md:356` ("The study reports, with no verdict
that stops the run, …") and the fourth new source line of notebook cell 31 run well past the
page's wrap width. Rewrap.

### nit 2: the red-cell route mentions a red calibration row

`docs/technical-reference/method-evidence/continuous-survival-bootstrap.md` (Red-cell route): "a
red primary or calibration row is read against `paired-wald.csv`". A calibration row cannot be
red. The driver docstring says "a calibration row that misses the rule". Use that wording.

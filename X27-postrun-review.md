# X27 post-run review (commits 50af4f5a..5d57680d)

Reviewer: follow-up review agent, 2026-10-04. Worktree `cleverly-tmle-beta-x27`, branch
`agent/beta-x27` at 5d57680d (= origin). PR #266 is MERGEABLE. At review time lint, typecheck,
docs, package and minimal-install had passed, and tests (3.11/3.12/3.13) were still pending.
I made no edits and no commits.

Scope: 47622ca5 (roadmap), 240b0d1f + 00d43889 (probe, rung swap), a949e649 (run + page +
document.py + None->NaN), 6a0eb146 / 463eb85d (merges), 5d57680d (ledger row + gate extension).

## Verdict

No blocking defect. The run is a valid declared run, and its artifacts verify. One medium finding:
the ledger row and the gate extension conflict with the documented hash policy. The other findings
are low.

## What I verified

| check | result |
| --- | --- |
| manifest `cleverly_commit` | 00d43889, the rung-swap commit, so the run came after both design commits |
| `study_module_sha256` and `reference_sha256` vs the `00d43889` blobs | all 27 entries equal the run-commit bytes |
| the same hashes vs HEAD | all equal except `crossfit_longitudinal_msm_properties.py` (05c1e168 -> 5d6414df), which is the declared post-run edit |
| `sha256` of the six artifacts | all match the working tree. Blob bytes equal working-tree bytes. `git ls-files --eol` shows i/lf w/lf for text and -text for .gz |
| None->NaN result-neutrality | I recomputed `summarize_properties` from the committed `property-replicates.csv.gz` (`float_precision="round_trip"`) with the 00d43889 module and with the HEAD module. Both give byte-identical CSVs, and both equal the committed `properties.csv` (b55c7ce2). Without round_trip, both give 233bcd8d. The judgement is true |
| ledger row hashes | recorded = manifest = run blob. Current = HEAD LF blob = working tree |
| counts | truth 4/4, paired 2/2, properties 37/37. `properties.csv` has 39 rows: 37 gated plus 2 `diagnostic` `in_sample_agreement` rows, which `claims._diagnostic` excludes from the count |
| grid row numbers | worst standardized bias 0.0696 (\|-0.069601\|), lowest coverage 0.9375, margin share 0.0314, tree coverage 0.9504/0.5490, in-sample distances 0.0287/0.0335. Each matches summary.csv, equivalence.csv or properties.csv |
| grid/index vs main | the grid gains exactly one row (55 -> 56 table lines). method-evidence/index gains one toctree entry. technical-reference/index, evidence.md, msm-projections.md and the ordinary MSM page each change only to link the new page |
| merges | `git show --cc` shows no hand-edited resolution hunks for 6a0eb146 or 463eb85d. natural-extension-verdicts keeps main's rows (f)-(k), points (f) at the new part (l) and adds (l). No `X27` reference remains in docs/src/tests. Branch is level with origin/main (nothing in HEAD..origin/main) |
| Linux exact pins | no new float literal pin in the X27 tests. `float(coefficients[1]) == properties.LOGIT_TRUTH` predates 50af4f5a, and `LOGIT_TRUTH` is computed at import from the same function, not a Windows literal. Truths use rtol=1e-12 |
| tests (`-n 4`) | test_method_evidence + test_study_provenance + design test, filtered to this study/provenance/grid: 703 passed, 56 skipped. test_documentation_prose + test_documentation_links + the design test: 1806 passed |

## Rung swap (240b0d1f, 00d43889): legitimate before the verdict

- Order: the probe and drop came at 23:14, the swap at 23:15 and the run at HEAD 00d43889. Both
  probes counted failures only, and no estimate was read. The drop follows the declared rule.
- The swap was not in the declared rule. Its stated reason is mechanical: the shared rate rows need
  three sizes. n = 1,000 is the real lower rung of `canonical-ltmle-crossfit`
  (`ltmle_crossfit_properties.RATE_SIZES = (1_000, 2_000, 8_000)`). I accept it as a pre-verdict
  design change. The page states the n = 500 gap as a limit.
- The n = 1,000 probe covered streams 0 to 1,999, which include run streams 0 to 699, so it also
  guarantees the run cannot fail there.
- Cost: the log-n span of the rate fit drops from log 16 to log 8, so the slope intervals widen.
  Both still pass: empirical-sd slopes are -0.567..-0.466 and -0.570..-0.469.

## Findings

| # | severity | finding | suggested action |
| --- | --- | --- | --- |
| 1 | medium | **Ledger row and gate extension (5d57680d) contradict the documented hash policy.** `method-benchmarking.md` L247 and L264 state "`study_module_sha256` ... gates no hash" and "Python module hashes are not gated". The ledger header (`provenance-revisions.md` L1-26) describes reference sources only, and CLAUDE.md says no test gates the module hashes. The extension does not weaken any existing gate. The ratchet still holds: a row fails once no manifest records its hash, and fails if the file moves again. But it creates an opt-in gate on one Python module. Any later refactor of `crossfit_longitudinal_msm_properties.py` will now fail the fast tier until someone edits the row. That holds for no other study module, and no doc describes this row type. Side note: the `{**reference, **study_module}` merge would let a study-module record of a reference source (this manifest lists the Dockerfile and R files in both groups) keep a stale reference row alive. That is harmless today, because one run writes equal hashes to both groups. | Prefer reverting both the row and the extension. The None->NaN edit needs no declaration under the stated policy, and the fast tier's recompute already proves it neutral. Otherwise, document the row type in the ledger header and in method-benchmarking "what makes a study stale", and build `recorded` as a set union per group rather than a dict merge. |
| 2 | low | `FAILURE_PROBE_2000` and `FAILURE_PROBE_N1000` in `tests/unit/test_crossfit_longitudinal_msm_design.py` are never asserted. The commit says "The design test pins both probes", but nothing reads them. X8's sibling test asserts its probe record against the study module. Also, `FAILURE_PROBE_2000` is built from the current `FIT_SETS`, so it lists `root_n_and_efficiency/n_1000: 0` as part of the declared probe. That rung was probed separately, and `FAILURE_PROBE_N1000` records it again. | Build the dict from the declared pre-swap fit-set list, or drop the n_1000 key. Add an assertion such as `"root_n_and_efficiency/n_500" not in FIT_SET keys` and `RATE_SIZES == (1_000, 2_000, 8_000)` tied to the record. Or reword the comment to "records" rather than "pins". |
| 3 | low | The grid row's property cell says "37/37 cells pass: ... a simultaneous band, and a reported in-sample distance". The in-sample rows are not among the 37. The sibling row with fold-policy diagnostics says "Three fold-policy rows are reported rather than gated, and are counted separately". | Move it to its own sentence: "Two in-sample distance rows are reported rather than gated." |
| 4 | low | `docs/technical-reference/index.md` MSM row reads "gated [point](...) [ordinary longitudinal](...) and [cross-fitted longitudinal](...) studies". A comma is missing after the point link. | Add the comma. |
| 5 | low | `msm-projections.md` L346 was not rewrapped (about 130 characters), and its colon list is hard to parse: "fixed projections: identity-link in sample, and identity-link and logit-link calibration under cross-fitting". | Rewrap. Consider a two-row table or two sentences. |
| 6 | low | Test docstring (design test, ~L22): "Before the run, a fit set with any failure is dropped before the run" says "before the run" twice. In the properties module docstring, the line "The rule dropped that fit set before the run.  A rate needs three sizes, so the n = 1,000 rung of" is over the 100-column wrap. | Cosmetic. |
| 7 | low | Page `in_sample_agreement` measured cell renders the coverage as "inside the cross-fitted interval 1". The "what was tested" cell embeds the raw identifier `mean_abs_difference_over_se`. | Optional: render as a proportion such as "1.0000" or "800/800", and use plain words. |
| 8 | info | Inherited: the `root_n_and_efficiency` control rule ("coverage interval lies below nominal or clears the declared floor") fails only when the interval is both below 0.90 and above 0.95, so it is close to vacuous. The swap to n = 1,000 makes it more so. This is the same design as `longitudinal-msm` and `canonical-ltmle-crossfit`, not an X27 defect. Two of the 37 cells are of this kind. | None for this PR. Possibly a roadmap note. |
| 9 | info | The manifest records `cleverly_worktree_clean: false`. That is common (46 of 56 manifests). | None. |
| 10 | info | 47622ca5 adds a bullet to the F1 acceptance section of `docs/roadmap.md`, and F1 is running in parallel. If the F1 branch edits that section, merge order matters. | The later PR merges origin/main first. |

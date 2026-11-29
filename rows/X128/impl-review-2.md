# X128 implementation review 2 (repeat, narrow)

Diff: `git -C /home/user/tmle-x128 diff fc6f5ec d8c6a11` (1 commit, 15 files). Checked against the
remediation tables of `impl-review.md` and `docs-review.md` and `.claude/rules/documentation.md`.
Read-only; no tests, ruff or `tests.prose` were run.

## Verdict: merge

Every adopted finding is fixed, both rejections are reasonable, and the fixes add no defect.

## Adopted findings

- impl 1 / docs 3: `docs/user-guide/rank-exposures.md:84-87` carries the suggested sentence
  verbatim ("Some causal-inference tools, such as R's `tmle3_vim` and `varimpact`, ..."). "The TMLE
  literature" is gone. The paragraph has five sentences.
- impl 2: `_exposure_ranking_summary` (`exposure_ranking.py:615, 648`),
  `_exposure_ranking_replayability` (`assessment.py:2307, 2398`), `ranking_assessment`,
  `_exposure_ranking_frame` and `_exposure_ranking` (`_capability_sweep_support.py`), `ranking()`
  (`test_support_surfaces.py:103, 119`) and the `test_ctmle.py:1228-1231` local are all renamed. A
  grep of the whole tree (excluding `.git`, `.pytest_cache`) finds no use of any old helper name.
  An unanchored `importance` grep over `src`, `tests/unit` and `docs` now finds only the kept study
  identity, "feature-importance"/"permutation importance" prose, the `tmle3_vim`/`varimpact`
  sentence, and the unrelated "importance-weighted" in `test_datasets_schedules.py:6`.
- impl 3 / docs 1, 2, 7: X104 row (`roadmap-delivered.md:33`), `technical-reference/index.md:62`,
  `scope-and-refusals.md:157`, `evidence.md:577` (code-id form) and the
  `test_estimated_weight_status.py:178` comment all use the new name.
- impl 4 / docs 5: module summary "by the evidence for a causal effect of each", function summary
  "rank them by adjusted p-value", and the Returns entry states the sort, which matches
  `order = sorted(..., key=adjusted[index])` (`exposure_ranking.py:1265`). Numpydoc form intact.
- impl 5 / docs 4: `validation-methods.md:854, 3319`, `assessment.py:1632, 4251, 5615` and the two
  test comments now read "An". No "a exposure" remains. Docs review 4 also proposed "keeps no
  estimator" in `test_planned_fits_refit.py:149`; the fix rightly kept "keep", because the subject
  is compound.
- impl 6: `ExposureRanking*` now sit after `ExplicitAdjustmentProvider`
  (`test_estimator_contract.py:134-136`), in order.
- docs 6: the evidence-page sentence (`method-evidence/variable-importance.md:521-523`) is accurate
  (the study ran under the old name) and leaves the paragraph at five sentences; the
  parenthetical at `validation-methods.md:4380` is in place.

## Rejections

- impl 7 (single backticks in the support notes): reasonable. The docs review asked for that form,
  and it marks the slug as an identifier.
- impl 8 (notebook stream chunking): reasonable. The text is identical and no action was proposed.

## Findings

1. Nit: `src/cleverly/exposure_ranking.py:1154`, "One entry per candidate and contrast". An entry
   holds one target parameter (`ExposureRankingEntry.parameter`, "Estimand alias"), and the
   extended summary allows level estimands, which are not contrasts. "One entry per candidate and
   target parameter" would be exact. Optional.
2. Nit: `docs/technical-reference/validation-methods.md:4380` is now 151 characters of unwrapped
   prose. Other prose lines on the page exceed 100, so no rule fails. Rewrap it if you touch the
   paragraph again.

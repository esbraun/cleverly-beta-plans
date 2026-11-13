# Fix-8 registration review (abf5eb1, 21afb26, d13f18e)

Reviewer: implementation review, medium effort. Branch `claude/project-thread-vd8dst` at
`d13f18e`, read in a fresh worktree (`git diff 51c8758..d13f18e`). No code changed, nothing
pushed.

## Verdict

**Mergeable. No must-fix findings.** Three should-fix items. None needs a study rerun before
merge. One of them (S2) is better done at the next regeneration of `option-stopping-ltmle`.

Tests run in the worktree (own venv, Python 3.13, `.[dev]`):

- `tests/unit/test_study_provenance.py tests/unit/test_option_*.py tests/unit/test_support_rows.py tests/unit/test_rule_widened_interval.py`: 1213 passed.
- `tests/unit/test_method_evidence.py -k option`: 416 passed, 81 skipped. Every skip is a "declares no comparator / no exact-limit control / point-only" skip.
- `tests/unit/test_method_evidence.py -k "share_their_samples or reuse_a_law"` (every registered study): 140 passed.

## Must-fix

None.

## Should-fix

### S1. The two L4 ledger rows are hash-backed declarations, not "result-neutral" ones. Record the hashes

`tests/canonical/provenance-revisions.md:139-140` (`option-stopping-ltmle`:
`tests/studies/canonical_point_survival.py`, `tests/studies/point_survival_properties.py`).

These two modules feed the committed rows. The L4 law comes from `canonical_point_survival.py`.
The L4 necessity fits use `InterceptOnly` hazards from `point_survival_properties.py`, reached
through `point_survival_hazard_properties.py:88,158`. So they are not result-neutral in the
sense of `docs/development/method-benchmarking.md:471` ("a helper moved into a new module"). Under
the letter of the table at `method-benchmarking.md:468-471`, an omitted module that a result
reads is result-determining, and that route means listing it and regenerating.

The repository already accepts a second route for exactly this case.
`method-benchmarking.md:473-475` says to "record the hash of a file that git shows unchanged since
the run and declare it in the same ledger". The `ep-assessment` row at
`provenance-revisions.md:129` applies it to a result-reading module and records the sha256. I
checked the facts the declaration rests on:

- Both manifests record `cleverly_commit` 51c8758 with `cleverly_worktree_clean: true`.
- `git diff 51c8758 d13f18e` is empty for both files.
- sha256 at 51c8758 and at HEAD: `point_survival_properties.py`
  `fe1988fbdb87a39c4d91174fd1474ff62bff677e504502dee46dba36649c711f`, `canonical_point_survival.py`
  `dedd35c5ee735ee4ebf8a93acb090bf921d5890ae568ad838dc8892146f077ee`. The
  `point-treatment-survival` manifest (`tests/canonical/point_survival/manifest.json:1652,1663`)
  records the same two hashes.

So the declaration is valid in substance. As written, though, it does not survive a later edit.
Python module hashes are not gated, so once either file changes, "byte-identical to 51c8758" can
no longer be checked from the row itself.

**Fix.** Rewrite both judgements in the `ep-assessment` form:

> result-determining, unchanged since the run: … The manifest records the run at commit
> `51c8758` on a clean worktree, whose copy of the module has the sha256 `<hash>` of the file on
> disk (and of the copy the `point-treatment-survival` manifest records). The manifest records
> no hash for it.

Drop the "result-neutral:" prefix on these two rows only. At the next regeneration of
`option-stopping-ltmle`, add both modules to its `StudyRecord.modules` so these rows leave the
ledger. A one-line note in `tests/canonical/option_stopping_ltmle/regenerate.py` would make that
step hard to miss. Optionally, have `method-benchmarking.md:473` say that the hash route also
covers a newly found omission of a module that has not changed since the run, since that is now
how the ledger is used twice.

**Rerun:** no.

The other ledger rows added in 21afb26 and d13f18e (`option-stopping-point` ×9,
`option-stopping-ltmle` `canonical_tmle.py` and `point_study_helpers.py`, `option-patience` ×2,
`option-markov-order` `fractional_glm.py`) are genuine "no function of this module runs"
judgements. They match the existing `fractional_glm.py` rows, and I accept them as written.

### S2. The `option-stopping-ltmle` L4 same-draw exception covers a necessity pair that has no reason to share draws

`tests/unit/test_method_evidence.py:1926-1936`.

I computed the streams from `declared_cells()`:

| study | stream | gated families on it |
| --- | --- | --- |
| option-stopping-point | binary, continuous | `interval_calibration`, `residual_witness` |
| option-stopping-point | LN | `residual_necessity` (own stream) |
| option-stopping-ltmle | L3 | `interval_calibration`, `residual_witness` |
| option-stopping-ltmle | L4 | `interval_calibration`, `residual_necessity`, `residual_witness` |
| option-patience | lc1 | `patience_bias`, `patience_witness` |
| option-patience | lc3 | `greedy_late_confounder`, `late_confounder_stop`, `ordered_late_confounder`, `ordered_whole_path` |
| option-ratio-trim | LE | `trim_necessity`, `trim_point` |

The witness/calibration pairing is justified. The witness exists to show that the fits the
calibration cell measures are fits on which the rule binds, so it has to read those fits.

The L4 necessity pair is different. It refits the draws with other nuisances (`InterceptOnly`
hazards, `CellProbabilities`, `CellMeans`) and every threshold times 8. Its claim (the plain
interval fails and the widened one holds where the rule binds hard) does not depend on the
calibration cell's fits. The point study puts the same claim on its own law LN. The comment "so
that the rule binds hard on data the calibration cells also read" gives a rationale that no
verdict uses. What the sharing actually does is make the calibration verdict and the necessity
verdict dependent. Plan §3.2 (`rows/Fix-8/plan.md:810`) does not ask for shared draws.

This does not block merge. Both verdicts pass with wide margins: the necessity plain interval is
0.863 to 0.884 and the widened one 0.974 to 0.983. No page or row reads the two jointly.

**Fix now (no rerun).** Rewrite the comment to say what is true: the L4 necessity cells were run
on the calibration stream, and no claim reads the two jointly. Do not present the sharing as a
design need.

**Fix later (rerun of the L4 necessity family only).** At the next regeneration, give
`residual_necessity` (and its `necessity_reference` diagnostics) its own `stream_seed` label, and
shrink the exception to `{interval_calibration, residual_witness}`.

**Is the check still meaningful?** Yes, for every study. `SAME_DRAW_FAMILIES` is keyed by slug,
and the check compares the whole family set on a `(law, seed)` stream by equality
(`test_method_evidence.py:2533-2541`). An exception therefore admits exactly the listed
combination in exactly that study. A third gated family added to any of these streams, or any
collision in another study, still fails. The option-patience LC3 set (four families) is the
widest. It is a real paired design: ordered control against the ordered whole path, the stop share
that explains the control, and greedy patient against greedy whole on the same draw. The
ratio-trim pair is the trimmed fit against the untrimmed one on the same draw. Both are justified.

**Rerun:** not before merge. Moving L4 necessity onto its own stream needs a rerun of that family.

### S3. Dead `conditions` handling left in the support-case probe

`tests/studies/support_cases.py:172`: `settings.pop("conditions", None)` in `at_longitudinal`.
`classify_longitudinal_fit` lost its `conditions` parameter
(`src/cleverly/_support.py:1712-1724`), and its only caller
(`src/cleverly/longitudinal/estimator.py:5189`) no longer passes it. The pop now silently swallows
a keyword that would otherwise surface as a `TypeError` if a caller reintroduced it.

**Fix:** delete the line. (`at_point` keeps `conditions`, which is correct:
`classify_point_fit` still takes it for `patience_conditions`.)

**Rerun:** no.

## Notes

### N1. D and E share `SEED`/`RESAMPLING_SEED` 20267641/20267642. Not a merge blocker

`tests/studies/canonical_option_treatment_adjustment.py:66`,
`tests/studies/canonical_option_ratio_trim.py:56`.

- **Primary replicates.** `replicate_seed` spawns on `(scenario index, replicate)`, and both
  studies have one scenario at index 0 (LDA, LE). So replicate k of each draws from the same
  integer seed, on different laws (point versus longitudinal). The samples are dependent, not
  identical.
- **Property cells.** These hash distinct labels (`property_sample`/`lda_*`, `ldb_*` against
  `property_sample`/`le`), so their streams are disjoint.
- **Repository rules.** The rule is `method-benchmarking.md:688-691` ("`replicate_seed` applied to
  this study's own record"). Both studies satisfy it. The plans guide's "distinct named seed
  streams" (`guide/studies.md:97`) is broken in letter only. No claim, page or grid row compares
  D with E.
- **Disclosure.** The collision is pinned and explained in both design tests
  (`tests/unit/test_option_ratio_trim_design.py:91-98,113-122`,
  `tests/unit/test_option_treatment_adjustment_design.py:69-75,90-99`) and stated on both evidence
  pages (`option-ratio-trim.md:113`, `option-treatment-adjustment.md:106`).

**Fixing it needs a rerun** of one study. Changing `SEED` alone re-draws that study's primary
block. Changing `RESAMPLING_SEED` also re-draws its property cells. Recommendation: accept now,
and give `option-ratio-trim` fresh seeds at its next regeneration.

**Cheap guard (no rerun).**
`test_the_registered_studies_do_not_share_their_samples` (`test_method_evidence.py:2504`) only
compares studies that share a scenario name, so it cannot see this class of collision. Add a
registry-wide test that study seeds are unique, with an explicit allowlist holding this one pair.

### N2. G57 pins no learner. Not a defect

Learner pins appear only where the claim depends on a parametric class: G29 (parametric
g-formula, `_support_rows.py:4627-4671`) and G56 (the trim removes double robustness, so a
correct linear outcome regression is part of the claim). G57's claim is the ordinary
double-robust interval under the Markov restriction, like G01. Its limit states the measured
learners ("linear outcome regressions and logistic mechanisms"). Pinning would be a support-row
change only and would need no rerun, but I do not recommend it.

### N3. Support rows against verdicts: consistent

| row | number in limit | committed value |
| --- | --- | --- |
| T52 one-step witness shares | 0.854 / 0.303 / 0.999 / 0.751 | 0.85365 / 0.30298 / 0.99878 / 0.75079 |
| T52 Newton max residual | 1e-10 (binary), 0.0014 (continuous) SE | 8.67e-11, 0.001367 |
| T52 necessity (`_RULE_INTERVAL_LIMIT`) | plain 0.837, widened 0.977 | 0.83658, 0.97731 |
| G55 witness | 0.816 / 0.248 | 0.81647 / 0.24808 |
| G55 Newton max residual | 1.3e-7 SE | 1.2528e-7 |
| G55 L4 necessity | 0.874 / 0.979 | 0.87352 / 0.97882 |
| T54 | 1.88 SD at n = 16,000; SE ratio 0.91, coverage 0.925 | -1.87502; 0.90998, 0.92542 |
| G56 | 1.92 / 2.47 SD; SE ratio 0.56 to 0.58; coverage 0.72 to 0.74 | 1.9234 / 2.4730; 0.5564 to 0.5836; 0.7225 to 0.7381 |
| G57 | 1.32 SD at order 0 | 1.3172 |
| C12.greedy | 85% stopped on LC1; 98% identical on LC3 | 0.8456; 0.9825 |
| C01/C12 greedy limit | 0.42 SD | `reported_estimate/lc3_greedy_whole` 0.4165 |

Every gated cell named in T52, G55, T53, T54, G56, G57 and C12.greedy has `passed=True`.

`collaborative-tmle.md` "Patience" quotes 71%, 3.32, 1.35, 0.020 and 98%, which match
`option_patience/properties.csv` (0.7075, 3.3159, 1.3513, 0.0197, 0.9825). The
selector-based C-TMLE page records the LC3 greedy limit.

Minor wording points (no rerun):

- C12.greedy licenses every `patience` value but was measured at 1 (LC1) and 2 (LC3). Consider
  naming the measured values in its limit (`_support_rows.py:3239-3243`).
- `C02.greedy` (multi-arm greedy, `_support_rows.py:1943`) does not carry
  `GREEDY_LATE_CONFOUNDER_LIMIT`, though the mechanism is the same. That is optional, since no
  multi-arm law measured it.

### N4. Removed names: nothing left dangling

- `OPTION_STUDIES_ROADMAP` survives only as a local constant in
  `tests/unit/test_option_support.py:28`, which asserts that no condition names X76. That use is
  intentional. There are no `src/` or docs references.
- `stopping_conditions`, `outcome_by_arm`/`treatment_adjustment` conditions: no references.
- `classify_longitudinal_fit(conditions=…)`: no caller passes it. The `test_longitudinal_repeats.py:842` wrapper
  forwards `**kwargs`. The only leftover is S3.

### N5. Names, anchors and docs

- The seven slugs match their evidence page files and H1s.
- Every new `#anchor` in the diff resolves to a heading: `#patience`, `#markov-order`,
  `#ratio-trimming`, `#stopping-rules-step-bound-and-best-iterate`,
  `#per-arm-outcome-regression`, `#treatment-mechanism-covariates`,
  `#targeting-and-fitting-options`, and the per-page `#theory-properties`, `#limitations` and
  `#accuracy-against-known-truth`.
- `scope-and-refusals.md` and `evidence.md` describe rows T52/G55/T53/T54/C12.greedy/G56/G57
  consistently with `_support_rows.py`.
- Cosmetic: two source lines were left unwrapped (`docs/technical-reference/evidence.md:421`,
  `scope-and-refusals.md:362`). Rewrap them if `python -m tests.prose` or the reader review
  touches those paragraphs.

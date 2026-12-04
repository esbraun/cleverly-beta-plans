# X132 Part A: implementation review 4 (registration and docs, pre-PR)

Scope: `git diff 713d356e88..HEAD` on `claude/project-thread-nzzhpp`, plus the conflict
resolutions of merge 713d356e88 in `docs/roadmap.md`,
`docs/technical-reference/scope-and-refusals.md`, `tests/unit/test_refusal_codes.py` and
`docs/examples/point-treatment-tmle.ipynb`. Artifacts: `tests/canonical/inverse_weight_calibration/`.

## Verdict: fix first

Finding 1 fails the required `property-differential` CI check on this PR. Finding 2 is a
merge-resolution error that leaves a stale, contradictory refusal row. Both are small. The rest
are low-severity fixes or notes. Nothing reads a red result as green: every exemption is either
backed by a named test that fails under mutation or by a row-by-row recomputation.

## What I ran

- `pytest -q -n 4 tests/unit/test_method_evidence.py -k "inverse_weight or inverse-weight"`:
  58 passed, 15 skipped. One "skip" is the full verdict test (see note A).
- Mutations, each restored with `git checkout`, tree clean afterwards:
  - `properties.csv` S1 `rejection_rate` 0.08 (count 1,280 of 16,000, above the 0.075 ceiling),
    `passed` left True: the new block fails with `S1 publishes passed=True against its own rule`.
  - D1 `rejection_rate` 0.5 (below the 0.80 floor): fails the same way.
  - `gates.csv` B1 `high` 1.08 (outside the band): fails the same way.
  - S3c (control, `above` rule) `rejection_rate` 0.07: fails the same way.
  - one committed `truth` in `property-replicates.parquet` set to 0.06: the
    `TRUTH_BOUND_ELSEWHERE` stand-in `test_every_committed_property_truth_is_declared` fails.
- beta_quantile switch: the new `upper_bound`/`lower_bound` match every `low`/`high` in `gates.csv`
  exactly (max diff 0.0). The old `_beta_quantile` and `cleverly.utils.quantiles.beta_quantile`
  agree bit for bit for every k in 0..R at R in {300, 1000, 2000, 3200, 5000, 16000, 21200, 40000},
  for both bounds. Every gated verdict is unchanged.
- `tests/canonical/property_differential.py -k inverse-weight-calibration` (the CI job's cases
  for this subject): 64 passed, 1 failed (finding 1). The cases include
  `test_the_perturbations_reach_a_threshold`, which passed.
- `test_method_evidence.py -k differential` (the bookkeeping): 6 passed.

## Findings

### 1. High: the property differential fails, because the study has no clause-binding witnesses

- Where: `tests/canonical/clause-bindings.csv` (no `inverse-weight-calibration` rows) and
  `tests/canonical/property_differential.py:113`.
- Failure: once the study commits property rows it becomes a differential subject by slug.
  `test_each_clause_a_subject_uses_has_its_own_binding_witness[inverse-weight-calibration]`
  fails with five unbound clauses: `balance` B1 band, `balance`/`inverse_weight` ceiling, and
  `balance`/`inverse_weight` floor. The synthetic subject
  `tests.studies.inverse_weight_calibration_properties` fails the same test with the same five
  clauses. It has failed since 37333e242e added it, but main never ran it. The PR touches
  `tests/studies/`, so the `property-differential` job runs and turns red. No fast-tier test
  catches this.
- Fix: remove `tests.studies.inverse_weight_calibration_properties` from `SYNTHETIC_MODULES`. It
  is committed now, and the module docstring at lines 101-110 lists only uncommitted modules and
  SDR, so the entry is stale. Keeping it also runs the study through the differential twice. Then
  run
  `python -m tests.canonical.property_differential --bindings DIR --subjects inverse-weight-calibration`
  and `--write DIR`, and commit the new `clause-bindings.csv` rows. Re-run the
  `test_each_clause...` case for the subject.

### 2. Medium: the merge kept both versions of the `diagnostics.learners()` refusal row

- Where: `docs/technical-reference/scope-and-refusals.md:190-191`.
- Failure: main rewrote the row to add replicate-weight designs (line 190). The branch's insertion
  of the inverse-weight row next to it caused a conflict, and the resolution kept the branch's old
  copy too (line 191). The merge base and main each have one such row; HEAD has two. Line 191 says
  the refusal covers "the sampling designs and the families" with no mention of replicate weights,
  which contradicts line 190 and the code. No test flagged it.
- Fix: delete line 191 and keep main's row and the new inverse-weight row.

### 3. Low: B1's interval in the prose is misquoted

- Where: `docs/technical-reference/method-evidence/inverse-weight-calibration.md:118`.
- Failure: the page says "99% interval 1.0000 to 1.0291". `gates.csv` B1 `low` is 0.99970, which
  prints as 0.9997. The interval therefore does not exclude ratios below 1, as "1.0000" suggests.
  The evidence tests check tables only, not this prose.
- Fix: "99% interval 0.9997 to 1.0291".

### 4. Low: the grid row's sample size undercounts the smallest gated cells

- Where: `docs/technical-reference/method-evidence/validation-grid.md:217`, the size column:
  "2,000 to 40,000 fits per gated cell".
- Failure: D1 and B3 are gated at 1,000 fits (S4 at 3,200), so the lower end is wrong. The column
  is hand-written and no test checks it.
- Fix: "1,000 to 40,000 fits per gated cell".

### 5. Low: the shared allow-list entries are generic family names, and the recompute block keys on the slug

- Where: `tests/unit/test_method_evidence.py:2857-2861` (`"inverse_weight"`, `"balance"` in
  `ENDPOINT_GATED_PROPERTIES`) and `:1592`
  (`if weights.any() and study.slug == "inverse-weight-calibration":`). The same applies to
  `tests/studies/evidence/document.py:1249` (the renderer branch, with `cell == "B1"` hard-coded).
- Failure: `ENDPOINT_GATED_PROPERTIES` is global. A later study that declares a `balance` family,
  a plausible name, passes the classification check as endpoint-gated. The `and study.slug == ...`
  guard then skips every row check, so its verdicts go unchecked without any failure. Its table
  would also render through this study's `measured()` branch. Today no other study uses either
  name, so nothing is affected.
- Fix: make the block fail loudly instead of skipping. For example,
  `if weights.any(): assert study.slug == "inverse-weight-calibration", f"{study.slug} reuses ...; give it its own per-row rule"`,
  then the recompute. Alternatively, rename the families to something study-specific. A matching
  assert, or a `study`-keyed check, in the renderer would pin that branch too.

### 6. Low: the table's printed interval is not the bound the gate reads

- Where: `tests/studies/evidence/document.py:1249-1260`.
- Failure: a rate cell prints the two-sided 99% interval from `properties.csv` (S1: 0.0455 to
  0.0545). The gate reads the one-sided 99% bound in `gates.csv` (S1 upper 0.0540), and the "what
  must hold" column says "rejection upper bound at or below 0.075". The printed upper end is always
  at or above the gated one. A cell just inside its ceiling could therefore print an upper end
  above the ceiling next to "pass", which reads as a red result shown green, although the verdict
  is correct. Current margins are wide (the closest is S4: 0.0624 against 0.075), so no row reads
  wrong today. B1 prints only the ratio and not the bootstrap interval its gate reads.
- Fix: print the gated bound from `gates.csv` (`low`/`high` by rule). For B1, print
  `SE ratio 1.0141, 99% bootstrap interval 0.9997 to 1.0291`. Alternatively, label the printed
  interval "two-sided 99%" so it cannot be mistaken for the gate. Regenerate the generated block
  afterwards.

### 7. Low: the numpydoc ignore is outside the rule's stated use

- Where: `src/cleverly/validation/nuisance.py:1121-1123`.
- Assessment: `.claude/rules/docstrings.md` reserves the inline `# numpydoc ignore=PR01` for "a
  synthetic signature [that] produces a finding nobody can fix". This finding can be fixed. PR01
  is also suppressed for any public keyword added later, so the exemption can go stale silently.
  Documenting the underscored keywords in the public docstring would publish private seams, so the
  ignore is better than that. The clean fix is a private implementation
  `_nuisance_diagnostics(result, *, weight_reading=True, weight_seed=None, weight_draws=None)`,
  with the public `nuisance_diagnostics(result)` delegating to it. The four internal callers
  (`_learner_assessment.py:900-901`, `_weight_calibration.py:1573`,
  `calibration_slope_warning.py:367`) and two unit tests move to the private function. This is
  acceptable as a follow-up if the PR needs to go out; with the comment it is not misleading.

### 8. Nit: wording and roles

- `inverse-weight-calibration.md:110`: "as the theory predicts for an efficient correctly specified
  model" is offered with no source. The Limitations table itself says a learned score's size is
  "measured, not guaranteed". Prefer "conservative, as expected on a fitted score" or cite the
  result.
- S3c, M1 and B2N__control are controls but publish `role = positive`. The page shows "positive"
  next to "control: ...", and the result prose says "every control failed as declared" while their
  result column says "pass". The new recompute block checks their rule, so nothing is ungated.
  The comment at `test_method_evidence.py:2857` ("its gated-to-fail controls") is accurate only in
  the sense that the control must reject. Consider one sentence in "Theory properties" saying that
  a control's row passes when the mutated statistic fails as declared.

## Checked and fine

- `UNCOMMITTED_MODULES` removal: required now that rows are committed (the
  `UNCOMMITTED_MODULES <= SYNTHETIC_MODULES` assertion still holds). See finding 1 for the
  matching `SYNTHETIC_MODULES` entry that should go too.
- `ENDPOINT_GATED_PROPERTIES` and the recompute block: needed, because without them the families
  are unclassified. The block recomputes every gated rate cell from its own count with the
  declared `passes()`, recomputes B1 from `gates.csv` against `RATIO_BAND`, requires the
  diagnostic role on every reading, and raises KeyError on an undeclared cell. All four mutations
  fail it. The fast tier separately recomputes the summary from the replicate rows. Note A: on a
  passing study this test always ends in `pytest.skip("study declares no cross-fit overfitting
  cells")` at line 2491, so a green run of it shows as "skipped". This is pre-existing and affects
  every study without overfitting cells.
- `STREAM_SEEDED_STUDIES`: pinned by `test_a_stream_seeded_study_names_a_seed_test_that_exists`,
  and the named test checks that every declared seed of the run, pilot, smoke and primary phases
  is distinct (it passes).
- `TRUTH_BOUND_ELSEWHERE`: the named test exists, passes, and fails under a one-row truth mutation.
  Like every other entry in that map, its test path is not checked for existence; that is
  pre-existing.
- Evidence page numbers: every prose rate matches `gates.csv` and `properties.csv` at 4 dp (S1
  0.0499, S3 0.0473, S4 0.0525, S2 0.0165, S1N 0.0138, S3c 0.1920, F1 0.0025, D1 0.9970, M1 2,000 of
  2,000, B2 0.0436, B2C 0.0477 and 0.0504, B2N 0.0466, 0.0516 and 0.0472, B2L 0.0260, B1 1.0141, B3
  0.9110, control 0.9842, C5 0.0033 and 0.0067, C3__rule 0.0120), except finding 3. "19 gated" and
  "twelve readings" are correct. The primary row (bias 0.0063 SD, coverage 0.9310, SE ratio 0.9698
  on 1,000 x 2,000) matches `summary.csv`. The `validation-methods.md` and `evidence.md` additions
  quote the same values correctly.
- Limitations are honest. They state that there is no comparator and that the evidence is Python
  property evidence, that a learned score's size is measured rather than guaranteed, that balance
  on finitely many functions is a necessary condition only, that groups are pooled across folds,
  the many-covariate and flexible-learner caveats, and the Part B/C families. No page says the tool
  certifies a learner; the page, `evidence.md` and the roadmap each say a reading is a finding or
  nothing.
- Roadmap: the readiness row and the X132 section now say Part A ships, link the study and give
  19 gated cells (correct). The merged X130 and X131 rows and sections from main are intact.
- `tests/unit/test_refusal_codes.py`: both `BUILTIN_ALLOWED` entries (main's `cox.py` one and the
  branch's `nuisance.py` one) are kept. Correct.
- `point-treatment-tmle.ipynb`: re-executed during the merge. The only output change from main is
  the calibration-slope interval label 97.5% to 98.8%, which is the expected consequence of the
  family growing from 2 to 4 members (1 - 0.05/4). A stream output split in two, and timestamps and
  recorded digests moved; those digests are never asserted equal.
- Release notes: added and then reverted, because 0.2.10 is tagged. The upgrade note (calibration
  family 2 to 4 on a binary fit, critical value 2.2414 to 2.4977; 3 to 6 with missingness) must be
  carried in the PR body for the next release's notes, which the X132 definition of done requires.

## Remediation

| finding | fix | commit |
| --- | --- | --- |
| 1 | `tests.studies.inverse_weight_calibration_properties` removed from `SYNTHETIC_MODULES`; `--bindings` search for the subject (5 of 5 clauses bound, 446 s); its five rows inserted in place in `clause-bindings.csv` (`--write` rewrites the whole file and needs every subject's search, so the rows were added without reordering the rest). `property_differential.py -k inverse-weight-calibration`: 70 passed | `a0a9b012ef` |
| 2 | the stale pre-main `learners()` row deleted; main's row and the inverse-weight row stay | `e35d97b18e` |
| 3 | prose reads "99% bootstrap interval 0.9997 to 1.0291"; the generated table now prints the same interval from `gates.csv`, so the freshness of the rendered block checks it | `87ed90bdfb` |
| 4 | grid row: "1,000 to 40,000 fits per gated cell" | `87ed90bdfb` |
| 5 | the verdict block asserts the slug when either family appears (fails loudly for another study); `measured()` raises for the two family names, and only this study's table reaches `_iwc_measured` | `87ed90bdfb` |
| 6 | the table prints the count, the rate and the gated bound from `gates.csv`: the one-sided 99% upper bound for a ceiling, the lower bound for a floor or `above`, B1's 99% bootstrap interval; readings print a labelled two-sided interval | `87ed90bdfb` |
| 7 | private `_nuisance_diagnostics(result, *, weight_reading, weight_seed, weight_draws)` with documented parameters; public `nuisance_diagnostics(result)` delegates; callers in `_learner_assessment.py`, `_weight_calibration.py`, `tests/studies/calibration_slope_warning.py` and two unit tests moved; numpydoc ignore removed | `be01de6d86` |
| 8 | "as the theory predicts" replaced by "conservative as expected on a fitted score"; "Theory properties" explains that S3c, M1 and `B2N__control` publish role `positive` and pass when the mutated statistic rejects above its floor | `87ed90bdfb` |

Checks after the fixes: `test_method_evidence.py -k "inverse_weight or inverse-weight or differential"` 64 passed, 15 skipped; `test_weight_calibration`, `test_learner_assessment`, `test_documentation_api`, the design test, `test_calibration_slope_rule`, `test_study_provenance`, `test_docs_map`, prose, links, refusal codes, balance bands: 7,922 passed; `nox -s docs -- -E` passes; `docs_impact` PASS; ruff and mypy (changed `src/cleverly/validation/` modules) clean.

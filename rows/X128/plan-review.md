# X128 plan review (rev 1)

**Verdict: amend then implement.**

Plan read: `rows/X128/plan.md` rev 1 (2026-11-29); the plans folder is not a git repository, so
no plans commit applies. Code: cleverly-tmle `main` @ 3adb64f (branch
`claude/project-thread-4ap9ln`, clean). No repository file was edited.

Counts: blocker 0, major 4, minor 6, nit 2.

The rename is sound. The names, the no-alias decision and the study keep-list are right, and
renaming the record's name and anchor cannot move a result. Four steps the plan leaves out would
each fail the fast suite. Two more would quietly break study keys during the mechanical pass.

## Verified plan claims

| claim | verdict |
| --- | --- |
| `cleverly.variable_importance` is the function, not the module (`__init__.py:127-132` binds the function over the submodule) | true |
| `__init__.py:127-132, 169, 219-226`; `assessment.py:364, 2306`; `_summary/vocabulary.py:3711`; `_support_rows.py:7405-7408`; `estimators/tmle.py:1335, 1476, 4352, 4490`; `datasets/discharge_practices.py:262, 304`; `plotting/_diagnostics.py:1032-1040`; `plotting/_confounding.py:1415`; `_importance_assessment.py:42` (`_FAMILY`) | true, each opened |
| the manifest's `study` field is not compared with the record; `configuration` is compared only on replicates, n, seed, policy, margins, accepted failure, reference scenarios and bounds (`test_method_evidence.py:565-594`) | true |
| seeds do not depend on the record's name, anchor or document (`tests/studies/evidence/seeds.py:26-80` uses `seed`, `resampling_seed`, scenario order and labels) | true, so the name and anchor change is result-neutral |
| study-module hashes are not gated; only `reference_sha256` is (`test_method_evidence.py:541-564`) | true |
| `test_study_provenance.py` checks that the module list is complete, by path; keeping the study module filenames keeps it passing | true. Renaming them would fail `test_the_manifest_names_every_study_specific_module`, so keeping them is necessary |
| clause-binding keys at `tests/canonical/clause-bindings.csv:2142-2159` (subjects `variable-importance` and `tests.studies.variable_importance_properties`) | true. `test_each_binding_witness_names_what_exists` (`test_method_evidence.py:5193`) needs the subjects to resolve, so the slug and properties module must stay |
| implementation label `cleverly-variable-importance` is written in hashed `summary.csv` / `performance-tests.csv` | true, so it must stay |
| other manifests record `src/cleverly/variable_importance.py` (`tmle3/manifest.json:629`, 28 manifests; `seed-repair-plan.json:5695`), and no fast test compares those with the tree | true. `band_rerun.operation_record` and `seed_repair.source_files` read the tree only at run time |
| `test_each_study_page_is_titled_by_its_record_name` compares the page title with `name` casefolded (`test_method_evidence.py:4473-4484`); `_section` derives the anchor from the `# ` heading (`document.py:1266-1279`) | true. The new title gives `exposure-ranking-with-step-down-max-t-adjustment` |
| `_capability_sweep_support.py:3648-3949`, `test_plotting_result_matrix.py:1582-1629`, `test_sweep_coverage.py:147` hold the sweep kinds | true. No committed artifact holds a kind name (grep of `variable_importance_no_fits`/`method:variable_importance` finds only those three files) |
| "every evidence page is named by its slug" | **false** (see N1) |

## Naming (check 1)

The names fit the package conventions. `ExposureRankingResult` and `ExposureRankingEntry` match
`*Result` (`EffectCurveResult`, `DoseResponseResult`, `TMLEResult`). `ExposureRankingFacts`
matches `SummaryFacts` (`_summary/__init__.py:251`) and `MethodFacts`
(`estimators/_method_summary.py:69`). The noun module `exposure_ranking` matches `dose_response`,
`effect_curves` and `targeting_curves`. `rank_exposures` / `rank_exposures_plan` keeps the run
and plan names adjacent. The family key `exposure_ranking` and the title "Exposure ranking"
follow the sentence-case nouns in `vocabulary.py`.

Open questions:
1. Keep `ExposureRankingResult`; a bare `ExposureRanking` would be the only result class without
   the suffix.
2. Do not rename the slug now. The slug is the key in hashed rows (`asymmetric-audit-screen.csv:175`,
   `interval-audit-screen.csv:175`, `clause-bindings.csv`), in the support evidence tuple
   (`tutorial_semantics/ranking_exposures.py:159`) and in the manifest.

The no-alias decision follows CLAUDE.md "Compatibility" exactly.

## Findings

### M1 (major). The notebook plan breaks the execution stamp; re-execute instead of hand-editing outputs

Evidence: `test_every_notebook_has_an_internally_consistent_execution_artifact`
(`tests/unit/test_documentation_runtime.py:454-489`) asserts that `cleverly_execution.gated`
equals `notebook_execution_stamp(...)`. Its `gated` half is `code_source_sha256` (every code-cell
source) plus `execution_payload_sha256` (every output) (`tests/notebooks.py:222-242, 279-282`).
The notebook's `identify`, `estimate` and `chain` code cells call `variable_importance` /
`variable_importance_plan`, and the `estimate` output prints `Variable importance`. Editing a code
cell or an output therefore fails the gate, whatever the edit. Recomputing the digest by hand is
the "re-stamp of a saved artifact" that CLAUDE.md forbids, and `contributing.md:110-114` names the
repair: "Edit a code cell and the gated half fails until you run the command again."
`_assert_stored_text_reproduces` (`test_documentation_runtime.py:1003-1030`) also compares fresh
output with stored output in the fast tier. Markdown cells are not in the stamp, so link and prose
edits there are free.

Fix:
1. Edit the code and markdown cells.
2. Run `python scripts/execute_notebook.py docs/examples/ranking-exposures.ipynb --check`. The
   only moved non-image output should be the summary title line. If numbers moved because library
   versions float, update the prose that quotes them.
3. Run `python scripts/execute_notebook.py docs/examples/ranking-exposures.ipynb`. The tutorial
   runs offline (`contributing.md:102-103`), and the recorded version 0.2.9 equals `_version.py`.
4. Run `pytest -q tests/unit/test_documentation_runtime.py -k ranking` and the same command with
   `-m slow`.

Drop "re-centred as the renderer centres it" and "re-executed only if".

### M2 (major). Changing `IMPLEMENTATIONS` text requires re-rendering the evidence page's generated table

Evidence: `descriptions.implementation()` (`descriptions.py:5240`) feeds the implementation column
of `accuracy_table` (`document.py:192-210`). That table is a generated block on
`method-evidence/variable-importance.md`: 144 rows carry
`` `cleverly` `variable_importance` with the step-down max-T adjustment: ... ``.
`test_the_published_table_is_the_one_its_results_render` (`test_method_evidence.py:3881-3896`)
fails once `IMPLEMENTATIONS["cleverly-variable-importance"]` (`descriptions.py:13181-13184`)
changes and the page does not.

Fix: in section 3 or 7, add `python -m tests.studies.evidence.document --slug variable-importance`
after the `descriptions.py` edit. This command rewrites the page from committed artifacts. It is
not a study rerun and touches no artifact or hash. It also runs `red_cells.report()` and
`navigation.report()` (`document.py:1384-1391`); check that their diff is empty or limited to
this study.

### M3 (major). The validation-grid row is keyed by the record name and must be renamed and moved

Evidence:
- `test_every_registered_study_has_a_row_and_every_row_a_study` (`test_method_evidence.py:3413-3420`)
  and every `_grid()[study.name]` lookup (3430-3620) match the row's "method in `cleverly`" cell
  exactly against `StudyRecord.name`.
- The row is `validation-grid.md:188`, "variable importance with step-down max-T adjustment".
- `_placement_findings` rule 6 (`test_method_evidence.py:4524-4577`, run by
  `test_every_page_is_placed_once_and_the_grid_agrees`, 4618) requires casefold order within a
  family. In "Intervals, bands and the bootstrap" (lines 182-188), "exposure ranking ..." belongs
  between "default simultaneous bands ..." (183) and "full-refit bootstrap ..." (184).
- The plan lists `validation-grid.md` only as a page for names.
- The targeted run `test_method_evidence.py -k "variable-importance or title"` selects neither
  unparametrized test.

Fix: rename the cell to the new `name` exactly and move the row to after line 183. Run all of
`tests/unit/test_method_evidence.py`; it is part of the fast suite. Also update the record name
quoted in the notebook's `method-evidence` markdown table (`ranking-exposures.ipynb:941`). No
test checks it, but it should match.

### M4 (major). The replacement patterns in section 3 catch the study keys the plan keeps

Evidence:
- The step-3 pattern `.variable_importance import` matches
  `from tests.studies.variable_importance import STUDY as VARIABLE_IMPORTANCE`
  (`tests/studies/evidence/registry.py:843`).
- The bare-name pass then rewrites the kept module and path strings:
  - `tests/studies/variable_importance.py:883-885` (`MODULES`) and 1045-1046 (`runner_module`,
    `properties_module`);
  - `tests/canonical/property_differential.py:107`;
  - `test_method_evidence.py:5025`;
  - `tests/docs_map.py:618` (`tests/studies/variable_importance*.py`);
  - `from tests.studies import variable_importance as study` (`test_variable_importance_design.py:21`);
  - `tests/canonical/variable_importance/regenerate.py:32-37`;
  - `PILOT_PATH` (`variable_importance.py:123, 150`).
- A rewrite of `MODULES` or `runner_module` fails `test_study_provenance.py`. A rewrite under
  `tests/canonical/` changes committed bytes.

"Every remaining hit is checked" runs after the damage is done.

Fix:
1. Limit module-path rewrites to `cleverly.variable_importance` and to the relative imports
   `from .variable_importance` / `from ..variable_importance` inside `src/`.
2. Give the bare-name pass a negative lookbehind for `studies.`, `studies/`, `canonical/` and
   `"cleverly-`.
3. Exclude `tests/canonical/**` from every pass.
4. Leave `tests/studies/variable_importance.py:304`
   (`from cleverly.variable_importance import _bh_adjust`) to the `cleverly.` rule, which must
   rewrite it.
5. List the expected residue (slug, label, folder, study module paths, clause subjects, pilot
   CSVs, `regenerate.py`) before the pass, and diff against that list after it.

### m1 (minor). Renamed test files are cited by path in docs and comments

Evidence:
- Docs cite the old paths: `scope-and-refusals.md:641`; `validation-methods.md:4318, 4325, 4407,
  4420, 4427`; `evidence.md:577`; `method-evidence/variable-importance.md:63`.
  `test_documentation_links.py::test_every_cited_repository_path_in_the_docs_exists` (499-516)
  fails on each one that is left.
- Two comments cite `test_variable_importance_design.py` and no test checks them:
  `test_method_evidence.py:2931` (a split string, so `TEST_REFERENCE` misses it) and
  `descriptions.py:13117`.

Fix: rename the method tests (`test_variable_importance.py`, `_max_t`, `_plan`, `_retention`) and
update every citation. Keep `test_variable_importance_design.py` named after the study, as
`test_option_stopping_*_design.py` are; it tests the `variable-importance` study's design and sits
with the kept study modules. Then lines 2931, 13117 and page line 63 stay valid. Add
`test_documentation_links.py` to the targeted runs.

### m2 (minor). The page list misses some links that the rename of the page and the section breaks

Evidence:
- `roadmap-delivered.md:16` (X114) links `user-guide/variable-importance.md`; `:33` (X104) links
  `validation-methods.md#variable-importance`. The plan names only the X125 entry.
- `validation-methods.md:856` is an internal `#variable-importance` link.
- `inference.md:986` links the section, with the link text "variable importance".
- `topics/estimands.md:24` is a toctree entry `</user-guide/variable-importance>`, which `-W`
  turns into an error.

Fix: list these explicitly. Rewrite every `#variable-importance` fragment, using
`grep -rn "#variable-importance\b"`, and every `variable-importance.md` link that is not under
`method-evidence/`.

### m3 (minor). The residual grep misses the spaced and capitalised forms and the "importance" helpers

Evidence: step 3 greps `variable_importance` / `variable-importance` only. It misses:
- the spaced and capitalised forms "Variable importance" / "variable importance":
  `validation-methods.md:4301` heading, `inference.md:986`, `_capability_sweep_support.py:3646`,
  the `test_documentation_capability_map.py:9` docstring, the evidence page title;
- private helpers left out of the table: `_importance_summary`, `_importance_replayability`
  (`assessment.py:2307`), `_importance_frame` / `_importance` / `fit_variable_importance*`
  (`_capability_sweep_support.py:1603-1652`), the summary-fixture cases `"importance"` and
  `read_importance` (`summary_fixtures/point_methods.py:351-440`,
  `_point_readers.py:465`).

Fix: run the residual check as
`grep -rIn -i "variable.importance\|\bimportance" --exclude-dir=.git`. Add the helper renames to
the table or state that they are left as they are.

### m4 (minor). The framing paragraph duplicates existing text and makes an unsourced claim

Evidence: the user guide already says "This is not a predictive feature-importance score, such
as a random forest's. A candidate can predict the outcome well and still have no effect on it"
(`variable-importance.md:82-84`). The notebook's `protocol-reading` cell says "Each row is a
causal effect, not a predictive feature importance". A new paragraph "near the top" would repeat
both. "Older TMLE literature calls this target 'variable importance'" is a claim about sources
with no source. `.claude/rules/documentation.md:37` requires evidence for each material claim, and
`docs/references.md` has no variable-importance entry.

Fix: expand and move the existing paragraph to the top rather than adding a second one. Either
drop the literature sentence or cite van der Laan (2006), "Statistical inference for variable
importance" (Int. J. Biostat.) after reading it, and add it to `references.md`.

### m5 (minor). User-visible support text still prints the slug

Evidence: `variable_importance.py:204, 234, 241` format `VARIABLE_IMPORTANCE_STUDY` into notes
such as "The variable-importance study measures ...". After the rename, users of
`rank_exposures` still read "variable-importance" in support notes, and possibly in the
notebook's stored output.

Fix: keep the value, because it is the study id. Render it as a code id
(``the `variable-importance` study``) or as "the exposure-ranking study (`variable-importance`)",
and say in section 1 that the slug can surface there, so the docs review does not flag it.
Update any test that matches the note text.

### m6 (minor). The targeted test list is incomplete

The plan says "the files that import any renamed name (from the grep)". Name them, because that
grep finds 18 files outside the listed ones:
- `test_adaptive_iptw_status`, `test_assessment_cache_budget`, `test_cluster_status`, `test_ctmle`,
  `test_ctmle_derivative_strategy`, `test_estimated_weight_status`, `test_few_cluster_reference`,
  `test_fold_policy_rules`;
- `test_inference_status_reach`, `test_known_mechanism_weights`, `test_known_score_att`,
  `test_outcome_adaptive_status`, `test_planned_fits_refit`, `test_point_vector_treatment`;
- `test_rule_and_intervention_declarations`, `test_selector_path_inference_reach`,
  `_inference_status_support.py`, `summary_fixtures/point_methods.py`.

Also add:
- `test_documentation_links.py` (m1, m2);
- `test_documentation_api.py`: `test_every_root_export_is_in_the_python_api`,
  `test_the_categorised_pages_and_the_object_index_agree`;
- `test_docs_map.py`: `PUBLISHED` entry `variable_importance` at `docs_map.py:123`, the area at
  614-626, and `TRACKED` read via `git ls-files`, so `git mv` before running;
- `test_docs_impact.py`;
- all of `test_method_evidence.py` (M3);
- `test_documentation_runtime.py -k ranking`, with and without `-m slow` (M1).

The `property-differential` CI job runs on any `src/cleverly/` change
(`test_method_evidence.py:5180`). Expect it to run and stay neutral.

### N1 (nit). The reason given for keeping the evidence page file name is wrong

Evidence: `small_sample_wald.py` (slug `small-sample-wald`) publishes `small-sample-wald-intervals.md`,
and `asymmetric_wald.py` publishes `asymmetric-wald-intervals.md`. `StudyRecord.document` is not
in the manifest. The page stem is checked only for placement in `method-evidence/index.md`.

Fix: keep the file name, but give the true reason: it sits next to the kept slug, and links stay
stable. Do not claim a convention that requires it.

### N2 (nit). The negative half of the export test adds nothing

Evidence: `test_every_root_export_is_in_the_python_api` and
`test_the_object_index_is_an_importable_documented_public_contract` (`test_documentation_api.py:278, 341`)
already require every root export to be documented and importable. A `hasattr(cleverly, old)`
list keeps the removed names in the tree for good and adds residue that the step-3 grep has to
whitelist.

Fix: assert only the new exports, or rely on the existing API tests. If an absence check is
wanted, assert `set(cleverly.__all__)` contains no name matching `importance`, without listing
the old names.

## Remediation (plan rev 2)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 7 | notebook re-executed by `scripts/execute_notebook.py` on a committed tree |
| M2 | adopted | 1 | evidence page re-rendered by `tests.studies.evidence.document --slug variable-importance` |
| M3 | adopted | 1, 4 | grid row renamed and moved; all of `test_method_evidence.py` in the targeted run |
| M4 | adopted | 3 | narrowed module-path rules, protected tokens, lookbehind, `tests/canonical/**` excluded |
| m1 | adopted | 1 | method tests renamed with their citations; the design test keeps the study's name |
| m2 | adopted | 7 | X114, X104, `validation-methods.md:856`, `inference.md:986`, the estimands toctree |
| m3 | adopted | 1, 3 | helper renames added; residual grep widened |
| m4 | adopted | 7 | existing paragraph expanded; the claim names only the R functions the evidence page cites |
| m5 | adopted | 1 | support notes print the slug as a code id |
| m6 | adopted | 4 | targeted list named in full |
| N1 | adopted | 1 | true reason given |
| N2 | adopted | 4 | the export test is dropped; the existing API tests cover the exports |

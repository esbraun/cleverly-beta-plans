# Implementation review: X112 PR f0 (positional support keys for declared node mechanisms)

Branch `claude/x112-f0-support-keys`, commit `1cd02a403`, worktree `/home/user/wt-x112-f0`,
diff against `origin/main` `02e5581b0`. Checked against `plan-cg.md` section f0 and
`plan-cg-review.md` blocking items 1 to 3. The branch was not edited.

## Verdict: approve. Nothing blocks.

All three blocking items from the plan review are resolved, every row that keyed by name has
been migrated, and the tests include a nonzero witness or a mutation control for each part of the
new key. No committed study verdict or artifact can move. The non-blocking items below are about
how strong the tests are and about wording.

## What I ran

- Targeted tests, `-n 8`: `test_known_node_support_keys`, `test_support_rows` (this includes the
  `support_cases.CASES` parametrization at `test_support_rows.py:190`, so every study case lands on
  its row), `test_long_horizon_support`, `test_known_mechanism_weights_longitudinal`,
  `test_support_key`, `test_plotting_core`, `test_known_node_mechanisms`,
  `test_sdr_known_mechanisms`, `test_sequential_baselines_declared`,
  `test_adaptive_nuisance_support`, `test_hazard_time_varying`, the three hazard `*_study_design`
  files, `test_summary_contract`, `test_support_review_fixes`, `test_support_measurement` and
  `test_longitudinal_repeats`. Result: **4887 passed, 2 skipped** (the committed-pilot skips).
- `test_documentation_prose.py`: 25 passed. `test_documentation_runtime.py -k sequential_offers`:
  9 passed.
- `ruff check` and `ruff format --check` on the changed files: clean. `mypy` on
  `_support.py` and `longitudinal/estimator.py`: clean.
- Probe `scratchpad/nb.py`: re-runs the `sequential-offers` notebook fit. Probe
  `scratchpad/grid.py`: the `survival-dr-tmle` known fit on a grid of 2, 4, ..., 10.

## Blocking-item check (plan review)

1. **Second reader of `key.qualifiers`: resolved.** `longitudinal_key` now passes the name-based
   `known_factors` to `_longitudinal_nuisance_learners` (`src/cleverly/_support.py:1450-1453`) and
   builds the key from `known_nodes` (`:1408`). `TestNuisanceLearners`
   (`tests/unit/test_known_node_support_keys.py:250-291`) has the requested witness: on a clustered
   `t`-tier declared fit, an unused `RandomForestClassifier` adds no `adaptive_nuisance`. Its control
   is the same learner on an estimated fit, which does add it. Passing `key.qualifiers` again would
   fail this test. The other name-based reader, the jackknife preflight
   (`longitudinal/estimator.py:5775`), still uses `_known_factors` correctly.
2. **Tests pin each part of the key: resolved.** The fit-level controls are the partial
   declaration (`test_retention_declared_at_one_node_only_leaves_the_row`) and the by-name mutation
   (`_keyed_by_name` monkeypatches `estimator_module._known_nodes`, which is the symbol the call site
   at `estimator.py:6495` reads, so the patch takes effect). The row-level changed-axis cases are in
   `test_support_rows.py:440-457`: a partial declaration, no node index, no role, and retention
   moved to node 2 for both `G45` rows. A role swap also fails the partial test, because it puts
   `known_censoring@2` in the key. A 0-based index fails both rename witnesses. The tests that
   asserted names were updated (`test_support_rows.py:440,444`,
   `test_known_mechanism_weights_longitudinal.py:603-612`, `test_long_horizon_support.py:66`,
   `test_plotting_core.py:987-994`).
3. **Censoring position comes from the loop index: resolved.** `_known_declarations`
   (`estimator.py:1759-1775`) records `(role, time, column)` inside the node loop, and both
   `_known_factors` and `_known_nodes` read from it, so the two cannot drift apart.
   `config.known_factors` keeps column names, which the summary reads
   (`longitudinal/_summary.py:119,168,970,1054`). No generated name is parsed.

## Correctness of node indexing (checked)

- **Survival, held treatment.** For nodes after the first, `is_held_node` is true, so the key holds
  only `known_treatment@1`. Censoring at node `k` is `censoring_names[k-1]` = `time>=g_k`
  (`longitudinal/data.py:1688`). The study declares its retention keyed by `g = 1..4`, which is
  `time>=2..5`, so the key is `known_censoring@2..@5` and `G51.declared` matches it
  (`_support_rows.py:6590-6596`).
- **Grid not equal to node.** The probe on grid 2, 4, ..., 10 gives `known_factors = ('A',
  'time>=4', ..., 'time>=10')` and qualifiers `known_treatment@1, known_censoring@2..@5`. The fit
  reads `supported`, row `G51.declared`. The key therefore reads the node and not the grid value.
- **`LongPanel`.** The test at `test_known_node_support_keys.py:149-203` shows that a long-panel
  declaration (`"treated@t"` names) now reaches `G21`, with the same psi to 1e-9.
- **Long-horizon rows.** `_long_horizon_rows` now emits `known_treatment@k` and
  `known_censoring@k`, and only censoring for learned rows (`_support_rows.py:6254,6266`).
  `test_long_horizon_support` reads `known_treatment@1` to tell learned rows apart.
- **Multi-cause and separable.** `separable_first_cause_N` is unchanged and was already
  positional. Competing data share the same `censoring_names`, so they need no special case.
- **Tilted (`"sample"`) declarations** still drop out of both lists, because they share
  `divided_*_at`. `test_w10` pins this: the sample fit holds `known_censoring@2` and not
  `known_treatment@1`.

## Migrated rows (checked all of them)

`G21` (`_support_rows.py:5014-5023`), `G33.known` (`:5197`), `G45.mean_model` and
`G45.hazard_model` (`:5449,5465`), the long-horizon declared family (`:6266`) and `G51.declared`
(`:6590`). A grep of every `qualifiers=` in `_long_rows` and the code after it finds no remaining
column-name token. Every other long row holds only `separable_first_cause_2`,
`tilted_mechanism`, or nothing. Point rows are unaffected.

## Remaining consumers of `key.qualifiers`

- `_support.py:464-465` (match), `:514`, `:1755` (reason text) and `:1925-1931` (adaptive cells)
  are all name-agnostic.
- `plain_support_reason` (`_summary/_estimates.py:103-109`) maps any unregistered qualifier to
  `SUPPORT_KNOWN_FACTORS`, so summaries and plot notes print "which treatment and censoring
  mechanisms are declared known" and never `known_treatment@k`. `test_plotting_core.py:986-998`
  pins this.
- Docs: no page quotes name qualifiers or `differing on qualifiers (...)`.
  `survival-node-bounds.md:225,381` and `longitudinal-tmle.md:1845` stay accurate.

## Could a committed verdict or artifact move? No.

Verdicts are recomputed from committed cells, and no row's `cells` changed. No committed artifact
stores a support key or qualifiers. The `"A1"` hits under `tests/canonical` are column names in
fixture data. Each study's own case still lands on its row, because the `CASES` parametrization
passes. Only labels of user fits move, from `experimental` to `supported`, when a fit matches a row
in everything but column names. That is the intended change.

## Non-blocking

1. **The survival witness cannot tell node from grid.** The comment at
   `test_known_node_support_keys.py:235` says "the key reads the node, not the grid", but the study
   grid is 1..5 (`survival_dr_tmle_law.py:44-46`). Node k therefore has grid value k, and an
   implementation that parsed `time>=g` would pass. The rename witness does catch a key by full
   name, but not one parsed from the grid. Suggestion: add the scaled-grid case, with time × 2,
   grid `2*g`, declaration keyed `2*g` and `horizons=[10.0]`. My probe shows it reads
   `known_censoring@2..@5`, `supported`, `G51.declared`. Assert `known_censoring@4` is absent at
   the `followup>=4` node, or that the set equals `{@2..@5}`. That makes the witness nonzero.
2. **Wording in the `sequential-offers.ipynb` prose (cell at `:812-815`).** The new claim is
   correct. The probe shows the nearest row is `G46.tmle.categorical_k3`
   (`long-horizon-categorical-ltmle`), which differs only on `known_censoring@1..@3`. Before f0
   the nearest row differed on name tokens. But "the nearest one also has three offer levels over
   three weeks and logged offer chances" describes a simulated categorical study as if it were
   about offers. Suggest: "The nearest one also has three treatment levels at three time points
   with the treatment chances given, but it was also given each person's chance of staying in the
   data, which this analysis estimates from who kept tracking consent." The label stays
   `experimental`.
3. **Raw `support.reason` strings now show the ids.** The `support_reason` columns
   (`survival/diagnostics.py:513`, `sensitivity/positivity.py:1712`, `survival/result.py:2010`,
   `effect_curves.py:1448`) and `inference/results.py:1627` show `known_censoring@1 and ...` where
   they used to show the user's own column names. These strings already carry internal ids such as
   row ids and axis names, and the new form says more than a list of the user's columns did, so I
   see no regression. It is worth knowing if someone later wants plain words in those columns.
4. **A call-site swap is not caught.** `TestNuisanceLearners` calls `longitudinal_key` directly.
   A regression at `estimator.py:6494-6495` that passed `_known_nodes` as `known_factors` would
   bring back the adaptive-learner bug without failing any test. The rename witnesses have no
   clusters, so they miss it too. Optional: run the same witness through `LTMLE(...).fit(data)`
   and read `result.config.support_key`.
5. **Optional doc sentence.** No technical-reference page says that the longitudinal key names
   declared factors by role and node and so ignores column names. One clause in
   `longitudinal-tmle.md` "Known node mechanisms" (near `:1845`) would give a statistician the
   rule. It is not required, since no page states the opposite.
6. **Docstrings** (`_support.py:363-373,1345-1351,2333-2336`, `_support_rows.py:4449-4452`,
   `estimator.py:1759-1789`) use `name : type` numpydoc form, one entry each. No compatibility
   code was added, and this matches the CLAUDE.md rule.

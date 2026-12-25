# X330 plan review (rev 1)

Reviewed 2026-12-25 against cleverly-tmle `36e56a91`. `R` is `src/cleverly/_support_rows.py`. Family and table claims were
computed by evaluating the module. No full suite was run and no repository file was changed.

## Findings

### 1. Blocker: the plan's rule for the two projection studies fails a committed test

Section 4 changes the module lists of `tests/studies/projection_evidence.py:873` and `projection_methods.py:724`, and says
the recorded manifests keep the old path. `tests/unit/test_method_evidence.py:761` requires
`set(manifest["study_module_sha256"]) == set(study.modules)`, so a changed list with an unchanged manifest fails. Leaving
the list unchanged fails too: line 763 requires every listed module to exist, and `R` is gone. Both studies hold the path
under `study_module_sha256` today, and they are the only two that do. (The other 17 manifests that name the path hold it under
`composite.*.source_sha256`, which this test does not read.) The existing `study | source | judgement` ledger does not
help, because `test_study_provenance.py` reads only imports inside `tests/`.

Fix: decide the route in the plan. The one that keeps the manifests true is a small declared table in
`tests/canonical/provenance-revisions.md` (recorded path, current paths, `result-neutral:` judgement). The test maps the
manifest keys through it before it compares, and fails on a stale entry. The module lists then name the package's files.
Do not rewrite a hash, and do not regenerate either study.

### 2. Major: the second import-time refusal is false of today's tables

Section 3 refuses a public mapping in a family module whose name is not in the list. `PROJECTION_BAND_CELLS` (R:4872) is
public, is keyed by row id (`T49`, `T50`), belongs to `_projection.py` by the module table, and is not in the list. The
import would raise at once.

The other two refusals hold today. All 459 row ids are unique. Every key of the 20 listed tables, of `STUDIED_DESIGNS` and of
`PROJECTION_BAND_CELLS` names a built row. No table literal repeats a key.

Fix: add `PROJECTION_BAND_CELLS` to the list. State that `SHORTFALLS` and `RESTRICTED_CALIBRATIONS` are keyed by a tuple
whose first item is the row id. State that a table's own duplicate key is out of the join's sight, since a dict literal
drops it before the join.

### 3. Major: `STUDIED_DESIGNS` is a row-keyed table left outside the families

`_limits.py` holds `STUDIED_DESIGNS` (R:10638), which has literal entries for `T11.in_sample` and `T12` beside
`LONGITUDINAL_DESIGNS`. A change to those rows then edits two files, and no refusal covers an entry for a row that does not
exist. Scope item 1 asks for one file per family.

Fix: make `STUDIED_DESIGNS` a family table, with `_assemble.py` joining `LONGITUDINAL_DESIGNS`, or state the exception and
apply the third refusal to it.

### 4. Major: section 5 expects the wrong label when an entry is removed

The plan says the `STUDIED_*` tables stay closed, and that one test per table removes the entry and expects `experimental`.
Three of them are open. A row absent from `STUDIED_POLICY_MAPS` or `STUDIED_TUNERS` "is unrestricted" (comments at R:3641 and R:3698;
`_support.py:5525` and `:5892` return no reason for `None`), and `STUDIED_SHIFT_PAIRS` is read the same way
(`_support.py:5630`). I removed the `T21` entry of `STUDIED_POLICY_MAPS` and a `Scale(1.2)` fit moved from `experimental` to
`supported`. `test_policy_map_label.py:288` already pins that direction as a control.

This matters beyond the test: for these tables a lost entry widens a label, which is the S1 fault the scope names. The
written tests would fail, or be bent to pass.

Fix: split the tables into those that license (removal reads `experimental`) and those that restrict (removal reads
`supported`). For the restricting ones, test that every row that needs an entry has one. `test_policy_map_label.py:748` does
this for policy maps. `STUDIED_TUNERS` has the equality at `test_measured_targets.py:377`. Correct the sentence that says
the default stays closed.

### 5. Major: the carry-over check of section 6 fails once main has moved

Step 1 dumps the branch on the last main commit before the split. Step 2 merges main, and step 4 requires equal dumps. Any
registry change that merged after the split is in the second dump and not in the first, so the check fails for a correct
carry-over. The first waiting branch passes; later ones do not. A person then has to judge the difference by eye, which is
how an edit gets lost.

Fix: step 2 merges the split's own merge commit, not main. Compare the dumps there. Then merge main as usual.

On real branches the rest of the procedure works. PR 1321 adds two `EXEMPT_STUDIES` entries (15 lines) and no row change, so
they go to `_exempt.py`. `codex/x316-risks` edits text inside `_survival_dr_tmle_rows` (47 lines), which goes to
`_survival.py`.

### 6. Major: the dump is not defined closely enough to be compared byte for byte

- Table order changes. The entries of nine tables are not grouped by family today (`SHORTFALLS`, `MEASURED_LIMITS`,
  `BAND_CELLS`, `STUDIED_POLICY_MAPS`, `CLUSTER_LIMITS`, `STUDIED_G_BOUNDS`, `STUDIED_PLANS`, `STUDIED_DESIGNS` and the
  targets), and `CLUSTER_COUNTS` has the keys of `CLUSTER_LIMITS`. Joining by family reorders them. A dump in table order then
  differs, and a dump that sorts must not also sort rows, `limits`, `cells` or `evidence`, whose order is shown to users or
  decides the nearest row.
- `kinds`, `family` and measured bands are frozensets. Their printed order changes with the hash seed of each process.
- "Each function's output" has no meaning for functions with arguments, such as `point_ratio_study`, `long_row` and
  `measured_shifts`.

Fix: write these rules in section 4. Mapping keys and set members are sorted. Every tuple and the row order are kept. The
type of each mapping is written, because `POINT_RATIOS` must stay a plain dict (`test_point_contrast_support.py:459` patches
it with `setitem`). Functions are called on a named set of arguments: `point_ratio_study` over every row, ratio kind and arm
pair. Run it under two hash seeds.

### 7. Major: the audit table of section 5 is wrong or incomplete in five rows

- `LEARNED_RULE_DESIGN` is not "membership only". `test_design_width_studies.py:284` requires equality with the studies'
  sizes and learner width, so both directions fail already.
- Point `STUDIED_DESIGNS` is partly the same. The `equal_clusters` pair of `T11.in_sample` is an equality
  (`test_design_width_studies.py:225`). Only the 40-cluster pair is membership (`test_in_sample_design_width_design.py:244`).
- `POLICY_CELLS`: "`passed` is never read" is false for 12 of its 14 cells. `tests/end_of_study_targets.py:220` places them, and
  `test_a_red_check_supports_a_target_only_where_the_row_states_its_shortfall` reads their verdicts. The two
  `policy_calibration/p4_*__option` cells are unread. The "no" in the last column is right.
- `RESTRICTED_CALIBRATIONS`: `passed` is read for in-sample rows (`longitudinal_width_counts.py:196` to `:203`), and
  `test_every_licensed_interval_is_counted` fails if none is left. The `G12.nodes4` entries are unread.
- `POINT_RATIOS`: `test_point_ratio_evidence.py` matches each entry to a committed positive cell or primary row, not only to a
  hand list. It reads the coverage and leaves `passed` out on purpose ("Some measured intervals carry calibration
  limitations"). A new check that requires `passed` would contradict that decision.

`STUDIED_TUNERS` is marked "yes", but its `G41.sdr` entry is compared with a literal in the test
(`test_measured_targets.py:369`).

Fix: correct the table, and say for `POINT_RATIOS` that a red cell needs a stated limit rather than a pass.

### 8. Major: the scope a row states in its own key is not in the audit

The section lists only side tables. A label is also widened by the row's `kinds`, family and key options (tilt ratio, bin
count, treatment levels, draw count), and by `targets=None`: 242 of the 251 point rows declare no targets. The audit's first
line reads "targets: yes, yes", which is true of the 9 point rows and the longitudinal rows that declare them. The
acceptance says a scope added on one side only fails a test, without an exception.

Fix: add a line for row keys and one for undeclared targets. State what catches each today (`test_support_rows.py` requires
one case per row and per study, and does not check a widened option), and either add a check or record the gap as its own
row, as the scope allows.

### 9. Minor: `_long_rows` cannot become one builder per family

Section 2 says it is cut "into one builder per family". Its rows come in 14 family runs, because `ltmle` has four, and `mtp`,
`survival`, `ipsi` and `sdr` have two each. One builder per family would reorder rows, which section 2 calls behaviour. The
cut itself is possible: every statement holds rows of one family.

Fix: say one builder per run, 14 in all, three of which exist already in part as `_gformula_rows`, `_structural_rows` and
`_continuous_dose_rows`.

### 10. Minor: the acceptance's kept test is dropped without a scope change

The scope asks for a committed snapshot or an equivalent test over the full registry that fails when one entry is altered. The
plan runs a dump once and keeps neither. The reason is sound, but the acceptance is then not met as written.

Fix: amend the scope line to say that the comparison is one-time and rerun by the review, with the two dump digests recorded
in the pull request.

### 11. Minor: a surviving `_support_rows.py` would be ignored in silence

If a merge keeps the deleted file, Python imports the package and never the module (checked on a small example), so the
branch's edits vanish without an error. Only the manual dump shows it.

Fix: `test_support_registry_layout.py` asserts that `src/cleverly/_support_rows.py` does not exist.

### 12. Minor: the plan omits CI tiers, the closing step and one agreement

- `tests/unit/test_support_scope_sources.py` imports study code, so it must join a list in `tests/tiers.py`
  (`test_test_tiers.py` fails otherwise) and stay in `tests/ci-budget.json`. The scope's acceptance names the tier lists.
- The scope asks the closing plans pull request to set batches C, K and L back to `free`. Section 7 stops at part B.
- The scope asks for the merge order with X314 and X316. The row log holds X314's. X316's branch edits `R` today, and the
  plan names only PRs 1318 and 1321.

Fix: add the three to sections 4, 5 and 7.

### 13. Minor: several names have no module

The table gives no home to the names that more than one module or test reads: `shift_description`, `measured_shifts`,
`_SHIFT_PAIR_LIMITS`, `_POLICY_MAP_LIMITS`, the `T21_*` constants, `POLICY_STUDY`, `T_BAND_STUDY`, `DEFAULT_BAND_DRAWS`,
`_x33_options`, `_rule_newton_limit` and `_RULE_LABELS` (read by a `T` builder and a `G` builder), and the text constants that
four `STUDIED_PLANS` entries share across families. Tests or studies import `_LONG_BAND`, `_LONG_WALD`,
`_with_shortfalls`, `_SHIFT_PAIR_LIMITS`, `_POLICY_MAP_LIMITS` and `_REPLICATE_CELLS`.

Fix: name a home for each. Put a shared constant in `_build.py` rather than copying its text.

### 14. Minor: comments and patches

- The identity check cannot see a lost comment, and many entries carry their only provenance there. Compare the multiset of
  comment lines before and after, apart from the comments the split repeats.
- "`monkeypatch.setattr` still works" holds for readers outside the package. A function inside it, such as
  `point_ratio_study`, reads its own module's name, so a `setattr` on the package would do nothing. No current test does
  this. Say so in the package docstring.

### 15. Nit: citations

`R` has 234 top-level names, not 224. `longitudinal/estimator.py:157` imports `DESIGN_WIDTH_LIMIT` at module level, not
inside a function. `estimators/base.py:1561` is a further call-time reader.

## What was checked and holds

- **Family assignment.** Every one of the 459 rows gets exactly one module: `tmle` 117, `ltmle` 45, `ctmle` 39, `survival` 35,
  `mtp` 32, `adaptive_iptw` 28, `projection` 24, `drtmle` 21, `hazard` 20, `sampling` 19, `sdr` 17, `long_horizon` 17,
  `ipsi` 15, `structural` 15, `gformula` 10, `riesz` 5. Every builder except `_long_rows` builds rows of one family. Some rows run
  another engine than their module's name (`D10.tmle_*`, `G43`, `G44.law_i`, `G44.law_d.sdr`, `G56.sdr.*`), which is harmless
  because the listing is by id.
- **Imports.** `_support.py` reads the registry only inside functions, so the package adds no cycle while no family module
  imports `_assemble.py`.
- **Scans.** The tests that walk `src/cleverly` use `rglob`, and the only entry keyed by the old path is
  `test_refusal_codes.py:397`. The new import-time errors must avoid that test's refusal words, or be reviewed there.
- **Packaging.** The wheel takes `src/cleverly` whole. The docs map needs `_support_rows/*` in place of the file.

## Verdict

**Not ready. Revise, then start.** The split is sound and its family assignment is complete. Finding 1 must be settled
before part A is built, together with findings 2, 3, 5 and 6, which change the script and the dump. Findings 4, 7 and 8 must
be settled before part B is built, and do not hold part A.

## Remediation (plan rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted another way: `_support_rows.py` stays as the file that joins the families, and the families are in a new package beside it. No recorded path changes | 2, 3 |
| 2 | adopted: `PROJECTION_BAND_CELLS` is a family table | 3 |
| 3 | adopted: the two point entries of `STUDIED_DESIGNS` are in `_tmle.py` | 3 |
| 4 | adopted | 5 |
| 5 | adopted | 6, carry-over.md |
| 6 | adopted: sets sorted, tables by key, functions by source, builders by the rows they build | 4 |
| 7 | adopted | 5 |
| 8 | adopted | 5 |
| 9 | adopted | 2 |
| 10 | adopted: no snapshot, digests in the pull request. The scope allows an equivalent test | 4 |
| 11 | no longer applies, since the file stays | 2 |
| 12 | adopted | 5, 7 |
| 13 | adopted: a rule in place of a list | 3 |
| 14 | adopted: comments are listed separately, and the functions that read joined tables stay with them | 2, 4 |
| 15 | adopted | 2 |

# X330 independent plan review (rev 2)

2026-12-25. Plan rev 2, `carry-over.md` and `scope.md`, against cleverly-tmle base `36e56a91` and part A at `d93337d63`.
The findings were formed before `plan-review.md` was opened. All edits ran in a scratch worktree, now removed.
The full suite was not run.

## Verdicts

- **Part A: ready to merge after small fixes.** No blocker or major. Fix findings 4 to 7 in the same pull request.
- **Part B: revise before it is built.** Findings 1 to 3 are major.

## Findings

### 1. Major (part B): the last gap-table row needs the hand list that the plan forbids

Section 5 places "each positive passing calibration cell of a cited study" on a row "or lists it with a reason", and says no
check reads "a new hand list of results". No `properties.csv` of the 235 registered studies has an estimand, target or row
column, only a free-form `cell` name. By a loose name match, 485 of 1,207 passing positive `interval_calibration` cells, in
68 studies, are named by no row that cites their study. Leaving out the 64 studies that
`test_measured_target_inventory.py` already places, 224 cells in 39 studies remain on point rows. Names such as
`hajek_d2_policy__correctly_specified` do not give a target.

Fix: choose a feasible scope. Either (a) read the target and row from each study's own declaration, and name the studies
where that works, or (b) admit a placement list like `CELLS` and `REPEATED`, with its size. Gaps that remain go to
their own row.

### 2. Major (part B): `kind_families` and the other scope fields of a row are not named, and four rows are unguarded

The gap row says "kinds, families, key options". A row also states scope in `kind_families` (11 rows),
`stacked_score_learners` (4), `derivative_target` (5), `wald_estimands` (2) and `band_requirement` (1). I set
`kind_families=()` on `T26.binary`, `T26.three_arm`, `C11.binary` and `C11.k_arms` together. That licenses the band or the
derived ratio for families the row leaves out today. All 2,260 tests of the 31 support, bootstrap and Riesz modules that name
these rows or a bootstrap still passed. By grep, only `test_support_review_fixes.py:282` (one row) and
`test_long_horizon_support.py:204` (the `G46` rows) read the field. This is the S1 fault the scope names.

Fix: add a line for each field. For `kind_families`, derive the families from the band and ratio cells the row cites, in
both directions, with these four rows as the mutation.

### 3. Major (part B): the split into closed and open tables is wrong

- "The tables of text (`SHORTFALLS`, ...) explain a label and never widen one" is false of `SHORTFALLS`. A listed kind reads
  `experimental` (`_support.py:4541`), so a lost entry widens the label. It is guarded: removing each of three entries in turn
  (`T16.logit_binary` wald, `T30` band, `G08.in_sample` band) failed `test_support_dispositions.py`.
- "For every other table a missing entry reads `experimental`" is also false of longitudinal `TARGETS`: a missing entry
  gives `targets=None`, which checks nothing. It is guarded: removing `G11` failed the inventory test.
- `STUDIED_POLICY_MAPS`, `STUDIED_TUNERS` and `STUDIED_SHIFT_PAIRS` are open, but a lost entry already fails
  (`test_policy_map_label.py:748` and `:327`, `test_measured_targets.py:377`). The "table or list" check exists there as
  `EXEMPT`. What is missing is that `EXEMPT` is prose, not read from the cases.

"One test per table shows it" would therefore fail for two tables, or be bent to pass.

Fix: list the restricting tables (these five and `kind_families`), name the existing guard of each, and build only what is missing.

### 4. Minor (part A): a family module can state a restriction that nothing reads

Each edit below imported without an error and passed all 24 layout tests:

| edit | result |
| --- | --- |
| `TARGETS = {"T01.binary": ()}` in `_tmle.py` | ignored: `_with_targets` reads longitudinal rows only, so the row stays unrestricted |
| `STUDIED_PLANS` for a point row | ignored |
| `_SHORTFALLS` or `Shortfalls` in place of `SHORTFALLS` | ignored: `_check_families` reads public upper-case names only |
| `STUDIED_DESIGNS` for `G14.survival` in `_survival.py` | overridden by `LONGITUDINAL_DESIGNS` |
| `SHORTFALLS` with the kind `"Wald"` | attached, and matches no kind |

Most of these were possible before, but sixteen modules that look alike make them easier. The first is the likely one: an
author narrows a point row and the label stays wide.

Fix: refuse `TARGETS`, `MEASURED_BANDS` and `STUDIED_PLANS` entries of a point row, a `STUDIED_DESIGNS` key that
`LONGITUDINAL_DESIGNS` holds, an unknown kind, and any module-level mapping keyed by registered row ids whose name is not in
`FAMILY_TABLES`.

### 5. Minor (part A): the kept test does not meet the acceptance line as written

The scope asks for a snapshot or an equivalent test that "fails when one entry is altered". With one limit digit and one
target visit altered in `_sdr.py` and a row added, all 24 layout tests pass. The dump is that test, but it runs once and lives
in the plans repository. The reason for no snapshot is sound.

Fix: amend the scope line to a one-time comparison with recorded digests. Do not say that the layout test is the equivalent.

### 6. Minor: `carry-over.md` leaves out some edits

The table has no line for what stays in `_support_rows.py` (`_with_shortfalls`, `_POLICY_MAP_LIMITS`, `point_ratio_study`,
`FAMILY_TABLES`), for `_limits.py` or `_theory.py`, or for a family that has only one of `_measured_targets` and
`_end_of_study_targets` (`_mtp.py`, `_hazard.py`), where a new function must also join `TARGETS`. The comment list on stderr
differs because of the split itself (section rules, rewrapped lines, one comment now three times), so it is of little use for the branch's own comments.

Fix: add the three lines, and tell the reader to check the comment lines of `mine.diff` instead.

### 7. Minor (part A): two studies will no longer record the rows they read

`projection_methods.py:724` and `projection_evidence.py:873` list `_support_rows.py` as a module of the run. After the split
that file holds no projection row, so a later run would hash a file that says nothing of them. No test fails, and the old
manifests stay true.

Fix: record it as a step of the next run of either study. Do not change a list or manifest now.

### 8. Minor (part B): the `T21` constants are not tied to their study

`T21_PRIMARY_BINS`, `T21_PROPERTY_BINS` and `T21_PROPERTY_SHIFT` (`_tmle.py:1932` to `:1938`) are measured scope. No test names
them; `test_policy_map_label.py` repeats 20 and 320 as literals.

Fix: add a line that reads them from the shift study's configuration.

### 9. Nit

- `case_labels.py` prints the row, label, nearest row, conditions and width, not the reason the scope names. `_support.py` is
  unchanged and the registries are equal, so the reason cannot differ. Say so, or print it.
- Section 7 frees batches C, K and L after part A. The scope gives that to the closing plans pull request. Name which one closes.
- Section 5 says 242 point rows declare no targets, which is right. 17 longitudinal rows also declare none, and the inventory
  test pins them. Say so.

## What was checked and holds

- **Identity.** The dumps of the base and of `d93337d63` are equal (sha256 `5a9a425f...`). `build.sh` run again on the base
  reproduces the committed package exactly.
- **A newer main.** `build.sh` on the registries of PRs 1318 and 1321 gives dumps equal to theirs, so section 7's rerun works.
- **Carry-over of PR 1321**, with part A as `SPLIT`: the one conflict was `_support_rows.py`, its two `EXEMPT_STUDIES` entries
  went to `_exempt.py`, the dumps were equal and the 24 layout tests passed.
- **Carry-over of an invented edit** (target of `G24.competing`, limit of `G23.in_sample`, new row `G69` with a builder and a
  target): equal dumps. Leaving the builder out of the ordered list was caught.
- **Cluster tables.** Without its entry, `T12` matches no fit that has the cluster options, so that table is closed. Removing
  the entry failed 7 tests.
- **Tests run on part A.** Provenance, layout, dispositions and rows: 1,020 passed.

## Acceptance lines

| line | met by the plan |
| --- | --- |
| rows equal before and after, by a test that fails on one altered entry | equal: yes. Kept test: no (finding 5) |
| every support case has the same label and reason | yes (finding 9) |
| a scope added on one side fails, one mutation each way | not yet (findings 1 to 3) |
| docs map, docs and tiers | part A yes; part B names its tier entry |
| no study reruns | yes |
| closing pull request frees C, K and L | order differs (finding 9) |

## What would change or end the row

- A dump that differs after the rerun on main, or a merge past 2026-12-27 16:35 UTC, sends part A back to a new rerun and review.
- If finding 1 has no feasible scope, part B closes with the checks that read declarations, and each remaining gap gets a row.
- A part B check that finds a scope no study measured opens its own row. It does not change X330.

## Against `plan-review.md`

Read after the findings above. Its blocker is resolved by keeping the path. Findings 1, 2, 4 and 8 here are new. Finding 3
corrects the plan's answer to its finding 4, and finding 5 repeats its finding 10.

## Remediation (plan rev 3)

| finding | answer |
| --- | --- |
| 1 | adopted: the check is limited to studies whose declaration gives the target, and the rest is named as left out |
| 2 | adopted: `kind_families` joins the table |
| 3 | adopted: the five tables and their guards are named |
| 4 | adopted in the code at `f13512fc9`: the import refuses each of these, and a test covers a misspelt shortfall kind |
| 5 | adopted: the scope asks for the dump and its digest |
| 6 | adopted. The comment list stays on stderr |
| 7 | adopted: noted in progress.md for the next run of either study |
| 8 | adopted in part B |
| 9 | the reason text is a function of the row and the key, which are equal. Batches C, K and L wait for the split only |

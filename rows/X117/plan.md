# X117 plan: technical reference evidence pages, navigation and a nuisance-learner page

Rev 2, 2026-11-26. Base: cleverly-tmle `origin/main` at `8baf7bb6624575cb9cdc7189bae19e77adceb501`
(after #811 and #812). Between rev 1's base `04640cd76` and this one, the only change under
`docs/technical-reference/`, `tests/studies/` and `tests/canonical/provenance-revisions.md` is
`longitudinal-tmle.md` (#812), so every other `file:line` from rev 1 still holds. Paths are
relative to the cleverly-tmle root unless they start with `rows/`. Rev 2 answers
`rows/X117/plan-review.md`. "Response to review" at the end maps each finding to its change.

Inputs: `rows/X117/scope.md`, `rows/X117/reviews/tr-evidence-coverage.md` (12 findings, written
at `d30703e`), `rows/X117/plan-review.md`, cleverly-tmle `CLAUDE.md`,
`docs/development/writing-for-readers.md`, `docs/development/pull-requests.md` ("Bring the docs
up to date"), `docs/development/contributing.md` ("Write documentation"), `guide/process.md`.

This is a docs-and-test row. No study runs, no estimator changes and no result is regenerated.
Sections 2 (theory), 5 (studies) and 6 (plots and assessment) of the planning template do not
apply and are left out. The reader of every page touched here except `docs/development/` is the
statistician of `writing-for-readers.md`: terms of art, formulas and comparison tables stay, and
the machine-writing tells and rules R5, R10, R13 and R14 apply.

## 0. How the re-check was done

The counts come from scripts against the registry and the pages, not from reading. They are a
snapshot at `8baf7bb66`. They move when a branch registers a study (`claude/x6-part-e2` will add a
176th), so the PR bodies quote them as a snapshot and every planned test is set-based, never a
count.

- `registered()` (`tests/studies/evidence/registry.py`): 175 studies (171 at `d30703e`).
- `docs/technical-reference/method-evidence/`: 179 `.md` files = 175 study pages + `index`,
  `validation-grid`, `how-to-read`, `red-cells`. No orphan.
- One toctree in `method-evidence/index.md:27-206`, 178 entries, registry order, no caption.
- `_on_the_grid()` (`tests/unit/test_method_evidence.py:77-79`) is false for 5 studies:
  `learned-rule-cvtmle-boundary`, `survival-ctmle`, `continuous-survival-variance`,
  `adaptive-tmle-trial`, `adaptive-tmle-selective`. The grid has 170 rows = 175 - 5.
- The matrix (`docs/technical-reference/index.md`) links 147 of 175 study pages; 28 are unlinked.
- The H1 of 46 study pages differs from `StudyRecord.name`, case-folded. For all 46 the current
  `anchor` is the slug of the current H1, so each needs an `anchor=` edit.
- Records with `pending_reference`: `mtp-pricing-censored` (lmtp), `longitudinal-incremental`
  (npcausal), `adaptive-iptw` (drtmle).

## 1. Findings re-check

Status at `8baf7bb66`: 11 still true (TR-EV-04 partly fixed), 0 fixed, 0 wrong. Inside TR-EV-04
one guess of the review is wrong (the provenance declaration route); see its row. TR-EV-11 is
X125's.

| id | status | evidence | part, PR |
| --- | --- | --- | --- |
| TR-EV-01 | still true | `method-evidence/index.md:19-23` names four off-grid studies; there are five, the fifth being `continuous-survival-variance` (`GATED_OFF_GRID`, `test_method_evidence.py:91-110`). `validation-grid.md:203-206` names only the learned-rule boundary study | (a), PR 1 |
| TR-EV-02 | still true | `ordinary-end-of-study-longitudinal-tmle.md:186` cites `tests/e2e/test_ltmle_targeting_slow.py`, which does not exist. The same row claims that an unfluctuated plug-in "still clears both acceptance gates" on the three static estimands. That missing test was its only evidence: no committed artifact holds plug-in rows (`tests/canonical/ltmle/replicates.parquet` has `cleverly` and `ltmle` rows only), and `canonical_ltmle.untargeted` and `untargeted_estimands` (`tests/studies/canonical_ltmle.py:270-312`) have no caller (grep). The `targeting_necessity` cells are computed by a different function, `tests/studies/ltmle_properties.py:230` | (a), PR 1 |
| TR-EV-03 | still true | `point-treatment-survival.md:273` calls the node-bounds `survtmle` comparison pending; the record has `reference="survtmle"` and the page publishes passing paired rows (`survival-node-bounds.md:43-49`). The grid's node-bounds limitations cell repeats "comparator runs pending" (`validation-grid.md:158`) | (a), PR 1 |
| TR-EV-04 | still true, partly fixed | Fixed since `d30703e`: the `randomized-pilot.ipynb` sentence (commit `54c463174`). Already worded as "its own record" beside the pairing study: `technical-reference/adaptive-iptw.md:340-344`, `technical-reference/index.md:55`. Still contradictory: `method-evidence/adaptive-iptw.md:15-18,22,61,363`. The record keeps `pending_reference="drtmle"` by the decision in the comment at `tests/studies/canonical_adaptive_iptw.py:60-64` (commit `cc6136b65`). **Wrong guess in the review:** a record edit cannot be declared as result-neutral, because `comparator_findings` (`tests/studies/evidence/manifest.py:410-470`) fails when the record says no pending comparator and the manifest says pending, so clearing it needs a regeneration. The grid cell and section must keep `PENDING_LABEL` while the record is pending (`test_method_evidence.py:3491-3500,3851-3859`) | (b), PR 1; no record change |
| TR-EV-05 | still true | Pending comparators the record does not declare: eliminated-events lmtp (`eliminated-competing-events.md:13,198`, `validation-grid.md:135`; owner X91, `docs/roadmap.md:1879-1881`), grf (`targeting-curves.md:15,217`, `validation-grid.md:100`, `index.md:36`; owner X92, `roadmap.md:1981`), hte3 EP (`ep-cate.md:20,307`, `ep-crr.md:20,233`, `validation-grid.md:95-96`), R `atmle` pairing (`adaptive-tmle-trial.md:20,216`, `adaptive-tmle-selective.md:18,143`, `index.md:56`; declared in `tests/studies/adaptive_tmle_trial.py:48-51`). No page lists them all | (b), PR 1 |
| TR-EV-06 | still true, and wider | Full sweep in part (c) below: 41 files, 75 regex hits at `8baf7bb66`. #812 already removed the three `longitudinal-tmle.md` plans-repository citations | (c), PR 1 |
| TR-EV-07 | still true | 46 H1s differ from the record name. The three classes: "Canonical" for the study's subject (`canonical-point-treatment-tmle.md:1`, `canonical-dr-tmle.md:1`); "RM18" in a title, record name and grid cell (`dr-tmle-foldwise-n1500.md:1`, `tests/studies/drtmle_foldwise_n1500.py:211`, `validation-grid.md:63`); dataset or abbreviation titles ("MTP pricing", "MTP tuning", "MTP boundaries", "MTP policy variance", "Point survival hazard", "Point survival curve", "Point survival curve crossfit", "Survival node bounds", "Adaptive IPTW", "Projection evidence", "Projection methods") | (c), PR 1 |
| TR-EV-08 | still true, 10 pages | "Status of this page" opens `boundary-node-ltmle.md:10`, `few-cluster-adaptive-learners.md:10`, `few-cluster-floor-cross-fitted-ltmle.md:10`, `few-cluster-floor-tmle.md:10`, `few-cluster-fold-variance.md:9`, `mtp-boundaries.md:10`, `mtp-policy-variance.md:13`, `mtp-pricing.md:11`, `mtp-tuning.md:9`, `vector-modified-treatment-policies.md:11`. The same class in another form: `omitted-variable-bound-plugin-standard-error.md:19` ("**Status: run.** The declared run finished at commit ...") | (c), PR 1 |
| TR-EV-09 | still true | flat toctree, `:maxdepth: 2`, no caption; no family column (`GRID_COLUMNS`, `test_method_evidence.py:3209-3218`); no test reads toctree placement | (d), PR 2 |
| TR-EV-10 | still true, 28 pages | the 28 unlinked pages are listed in rev 1's table and are unchanged; row 2 "ATT and ATC" (`index.md:21`) links no study | (a), PR 1 |
| TR-EV-11 | still true | owned by X125 (`docs/roadmap.md:757`) | X125 |
| TR-EV-12 | still true | no learner page; facts are scattered over `cv-tmle.md:705-713`, `point-treatment-tmle.md:1235`, `longitudinal-tmle.md` (density route), `continuous-time-survival.md:53-77`, `conditional-effects.md:219`, `point-treatment-tmle.md:1724` | (e), PR 3 |

## 2. Scope by part

### How PR 1 and PR 2 keep merges cheap

Two branches will add a study or rewrite the row's lines while PR 1 and PR 2 are open (section 4).
The row is built so that a new study needs only lines of its own:

- **Lists that the registry decides are generated.** The off-grid list (part a) and the
  record-declared pending comparators (part b) are generated blocks
  (`<!-- generated: off-grid-studies -->`, `<!-- generated: pending-comparators -->`), filled from
  `registered()` by a new module `tests/studies/evidence/navigation.py`, modelled on
  `tests/studies/evidence/red_cells.py` (`rendered()`, `published()`, `fill()`,
  `red_cells.py:1597-1720`). `python -m tests.studies.evidence.document`, which registration
  already runs (`method-benchmarking.md:712-714`), calls `navigation.fill()`, so a new off-grid or
  pending study fills the blocks with no hand edit. A test compares `rendered()` with `published()`,
  as `tests/unit/test_red_cell_ledger.py` does for the ledger. `navigation.py` is imported by no
  study, so `test_study_provenance.py`'s module lists do not change.
- **Hand lists are sorted.** Inside each family toctree, entries are alphabetical by file name;
  inside each family, grid rows are alphabetical by the case-folded method name. Two branches
  that each add a study insert at different lines, and git merges them without a conflict unless
  they are neighbours. The family test enforces the sort.
- **A new study touches exactly three hand lines:** its toctree line, its grid row (already
  required, now with a family cell), and its matrix link (required by the new matrix test).
  Section 4 says who adds them for `continuous-time-longitudinal`.

### Part (a): index and matrix hygiene (TR-EV-01, 02, 03, 10)

- `method-evidence/index.md:15-23`: replace the counting sentences with a fixed lead sentence,
  "These studies declare neither, so each has a page and no grid row:", followed by the generated
  block `off-grid-studies`. Each rendered line is the study link and its reason: no property cell
  and no comparator, and for a study in `GATED_OFF_GRID` the publication policy. The test reads the
  block between its sentinels, which separates it from the index's other links (the reading
  table and the toctree).
- `validation-grid.md:203-206`: replace "The learned-rule boundary study has neither" with a link
  to that list.
- Test `test_the_off_grid_list_is_fresh` in `tests/unit/test_method_evidence.py`: the published
  block equals `navigation.rendered()["off-grid-studies"]`, and its set of linked pages equals
  `{page of s : not _on_the_grid(s)}`. Mutation control on a copy of the page: delete one line,
  and add an on-grid study's line. Both must fail.
- TR-EV-02, `ordinary-end-of-study-longitudinal-tmle.md:186`: no artifact supports the plug-in
  claim, so the row is cut back to what the committed cells show. New text: "The paired
  comparisons compare two targeted fits, so they are not a targeting witness. The targeting
  evidence in this row is the `targeting_necessity` family: on the static and the dynamic plan, the
  identical fit with every fluctuation step removed has a bias interval outside the equivalence
  margin, and the targeted fit has one inside it." The numbers stay in the generated property
  table (`:91-94`) and the measured-values table (`:146-149`); the row quotes none.
- `tests/studies/canonical_ltmle.py`: delete `untargeted` and `untargeted_estimands`
  (`:270-312`), which nothing calls, and in the docstring of `regimen_initials` (`:314-322`)
  replace the reference to `untargeted_estimands` with the rule itself ("contrast names are parsed
  as `ate_regimen[left vs right]`"). This module is in the module lists of several studies. The
  edit is declared in the ledger section below (M1).
- Other docstrings that cite missing test modules, fixed by hand because they are ungated test
  files: `tests/e2e/test_ltmle.py:716`, `tests/e2e/test_ctmle.py:9`,
  `tests/unit/test_parallel_invariance.py:12` (`test_coverage_slow.py`). Each names the registered
  study that makes the claim instead (`weighted-ltmle` for the first, the C-TMLE selector studies
  for the second) or drops the clause. `tests/canonical/parametric_gformula_study/run_pygformula.py:16`
  also cites a missing path, but its sha256 is gated by
  `test_parametric_gformula_comparator.py::test_the_committed_run_record_matches_the_committed_files`
  with no ledger route, so it is **not touched**; it is corrected at that comparison's next run.
- Path guard, `test_every_cited_repository_path_in_the_docs_exists` in
  `tests/unit/test_documentation_links.py`. Scope: the reader-facing pages only (`DOCUMENTS`, the
  same set `test_every_relative_link_resolves` reads), never docstrings, so no gated reference
  source is in scope. Pattern: a backticked path that starts `tests/` or `src/cleverly/` and ends
  in an extension from the closed list `.py .R .csv .md .json .parquet .gz .txt .toml .yml .yaml
  .ipynb`, followed by a backtick, a colon, a closing parenthesis or a space; a `:line` or `::Name`
  suffix is stripped. A candidate containing `<`, `>`, `*`, `{`, `}` or `...` is a placeholder and
  is skipped; a dotted name such as `tests/parallel.available_cores()` has no listed extension and
  is not matched. Exemption, by exact string: `docs/references.md` citing
  `tests/testthat/test-double-robustness.R` ("a path inside the external R package the entry
  cites"). On `8baf7bb66` the pattern matches 1,978 citations and finds exactly the TR-EV-02 path
  missing. Negative controls: `checked > 1500`, and a mutation on a copy that changes one cited path
  to a missing file must be reported.
- TR-EV-03, `point-treatment-survival.md:273`: "`survtmle`'s `bounds=` | paired in the
  [node-bounds study](survival-node-bounds.md), whose comparison with R `survtmle` 1.1.1 passes".
  `validation-grid.md:158`: replace "comparator runs pending" with "the comparator is `survtmle`
  1.1.1 with a per-arm workaround", so the cell keeps "six declared limits", matching the six rows
  of `survival-node-bounds.md` "Limits" (`test_the_limitations_cell_counts_what_the_page_declares`,
  `test_method_evidence.py:3400`).
- TR-EV-10, the matrix: add the 28 links to their rows with policy labels
  (`test_the_implementation_matrix_names_each_study_s_publication_policy`,
  `test_method_evidence.py:4180`). Row 1 gains the ordinary, multi-arm, stratified and
  stratified-MSM studies; row 2 gains `canonical-point-treatment-tmle` and `known-score-att`. Keep
  each mutation target of `test_the_matrix_policy_check_fails_on_a_mutated_label` (`:4207-4232`)
  occurring once.
- Test `test_the_matrix_links_every_registered_study`: every registered study page is linked from
  the matrix's evidence column. It reuses the link reader of `_matrix_policy_findings`
  (`:4148-4178`), so labels and links share one parser. Mutation control: a copy with one link
  removed.

### Part (b): pending-comparator accounting (TR-EV-04, 05)

- `method-evidence/how-to-read.md`, new section "Comparators that are declared and have not run",
  before "Terms". Two tables, same columns (study, comparator and pin, owner, what the study rests
  on meanwhile):
  - "Declared in the record": the generated block `pending-comparators`, one row per record with
    `pending_reference`, rendered from the record (`pending_reference`, the reference pin from the
    manifest's `comparator.metadata`, `publication_policy`). Rows at `8baf7bb66`:
    `mtp-pricing-censored`, `longitudinal-incremental`, `adaptive-iptw`. The adaptive-IPTW row
    renders a fixed note from a small mapping in `navigation.py` (`PAIRED_ELSEWHERE`, slug to the
    pairing study's slug, with a test that the target is registered with that reference): "ran in
    [adaptive-iptw-pairing](adaptive-iptw-pairing.md)".
  - "Declared on the page or in a separate record": typed, because no registry field holds them.
    Rows: `eliminated-competing-events` (lmtp, X91), `targeting-curves` (grf, X92), `ep-cate` and
    `ep-crr` (hte3, none named), `adaptive-tmle-trial` and `adaptive-tmle-selective` (R `atmle`,
    none named). "None named" links [Comparisons](../../roadmap.md#comparisons). If
    `claude/p1-pr4b` merges first, the hte3 rows cite its `tests/studies/ep_hte3.py` declaration
    (see section 4).
  One sentence says that the record's `pending_reference` is what the grid label "Python property
  evidence, with comparator runs pending" reads, and that a page-declared comparator carries no
  label.
- Test `test_the_pending_comparator_block_is_fresh`: the published block equals the rendering, and
  every record with `pending_reference` has a row. Mutation control: a copy with one row removed.
  The typed table is not gated (decision Q2).
- Links: from `validation-grid.md:208-209` and from the reading table of `method-evidence/index.md`.
- TR-EV-04 prose, `method-evidence/adaptive-iptw.md`: keep `PENDING_LABEL` where the tests require
  it (`:61`, grid `:159`), and in the same sentence say that the label is this study's record and
  that the comparison ran in the [pairing study](adaptive-iptw-pairing.md), where every key with an
  agreement verdict passes. `:22` becomes "The R column states the design the pairing study ran."
  `:339,363,383`: "declared" where the sentence is about the record, with the pairing link.
- No record or manifest change.

### Part (c): reader-facing wording (TR-EV-06, 07, 08)

**TR-EV-06, the sweep.** Regex over `docs/technical-reference/**/*.md` at `8baf7bb66`:

```text
cleverly-beta-plans|plans repo|[Pp]lan X[0-9]+|X[0-9]+[a-z]? plan\b|X[0-9]+(-[A-Z0-9]+)?-plan\.md|
P[0-9] plan|plan amendment|amendments? rev|repo owner|owner.s decision|
owner (decided|chose|amended|accepted|set)|decided on|decision E[0-9]|design review|\bTRACKER\b|
_x[0-9]+/|named exception on 20
```

It finds 75 hits in 41 files. Sites to rewrite (line numbers at `8baf7bb66`):

| page | lines | kind |
| --- | --- | --- |
| `adaptive-tmle.md` | 433-434, 522 | owner and date of an accepted exception |
| `conditional-effects.md` | 1079, 1153 | "plan amendment rev 2.4" |
| `validation-methods.md` | 3685, 3702 | "X82 plan 5.5.1" |
| `method-evidence/adaptive-tmle-selective.md` | 15, 68 | owner and date |
| `method-evidence/adaptive-tmle-trial.md` | 92 | "the design review read" |
| `method-evidence/c-tmle-candidate-sequences.md` | 187, 204 | "design review S3" |
| `method-evidence/conditional-projection.md`, `projection-compositions.md` | 30-31 | "the P1 plan" |
| `method-evidence/dr-tmle-foldwise.md` | 165 | plans-repo path as evidence |
| `method-evidence/ep-assessment.md`, `ep-cate.md`, `ep-crr.md` | 26-27, 52; 40; 38 | "the plan (section ... amendments rev ...)" |
| `method-evidence/evalue-limit-coverage.md`, `ovb-limit-coverage.md`, `marginal-bound-limit-coverage.md` | 24, 123; 35; 28 | `X82-*-plan.md` rev in the plans repository |
| `method-evidence/hazard-mtp.md`, `hazard-multinode.md`, `hazard-time-varying.md` | 45, 286, 364; 40, 298, 342; 45, 93, 349, 428 | plan X70, owner's decision |
| `method-evidence/learned-regimen-ltmle.md`, `learned-rule-arms.md`, `-compositions.md`, `-contrast.md`, `-contrast-comparators.md`, `-in-sample.md`, `-intermediate.md`, `-optimal-compositions.md`, `-optimal-value.md`, `-split-mean.md`, `-stacked.md` | 40; 57-58; 54; 55-56; 55; 47; 44; 72; 62, 156, 268; 41; 53 | "the X11 plan", "decision E2" |
| `method-evidence/long-horizon-sequentially-doubly-robust-estimation.md` | 551, 647 | "the owner chose" |
| `method-evidence/omitted-variable-bound-plugin-standard-error.md` | 19, 508, 522 | X26 plan, owner and date, plans-repo path |
| `method-evidence/outcome-adaptive-per-arm-c-tmle-parametric.md`, `-parametric-crossfit.md`, `-parametric-extensions.md` | 205, 209; 214, 218; 261, 269, 271, 429 | "the X58 plan, section", "design review" |
| `method-evidence/red-cells.md` | 25 | owner and date (typed prose above the first generated block at `:115`) |
| `method-evidence/refuter-calibration-band.md`, `-continuous-survival.md`, `-longitudinal.md`, `-point.md` | 35-36; 34, 37; 42; 43 | "The X82/X101 plan fixed", owner amended |
| `method-evidence/score-assessment.md` | 49 | "the design review's rev 2.2" |

One hit is a false positive and stays: `continuous-time-survival.md:264` ("the study ... decided on
five fresh laws", a study deciding, not a person). Outside the row:
`docs/examples/interventions.ipynb:1554` ("the project's plans repository") is a data-scientist
notebook; it goes to the notebook row's owner (X119) by message.

Rewrite rule: state what the study fixed before its run and why (cells, sizes, seeds, the red-cell
route, the reason for a floor or a size), and drop the plan id, revision and section, the
plans-repo name and path, the design-review label, and the person and date of a decision. Where a
plans-repo file was evidence (`dr-tmle-foldwise.md:165`, `omitted-variable-bound-plugin-standard-error.md:522`),
state what the diagnosis found and that its record is not in this repository, or drop the claim if
the page does not need it. "Accepted by a named exception" stays, because the exception is
`ACCEPTED_BY_EXCEPTION` in `tests/studies/evidence/red_cells.py`.

The weaker "the plan's ..." phrases (`hazard-multinode.md:46`, `clustered-unequal-cv-tmle.md:15`,
`learned-rule-ep.md:71`, `observational-missing-data-dr-tmle.md:196`,
`omitted-variable-bound-standard-error.md:58,134`, `projection-evidence.md:29`,
`categorical-incremental.md:151`, `conditional-effects.md:962,1082`, and the "Deviations from the
plan" headings): the phrase is acceptable when it means the study's own declaration, recorded in
its module and record, and not when it points at a private document. These do the former. Where
PR 1 already edits the paragraph, it writes "the declaration" for clarity; the others stay and the
guard does not match them.

**Guard**, `test_no_technical_reference_page_cites_the_private_plans` in
`tests/unit/test_documentation_links.py`: no page under `docs/technical-reference/` matches

```text
cleverly-beta-plans|plans repo|[Pp]lan X[0-9]+|\bX[0-9]+[a-z]? plan\b|X[0-9]+(-[A-Z0-9]+)?-plan\.md|
\bP[0-9] plan\b|plan amendment|amendments? rev|repo owner|owner.s decision|
\bthe owner (decided|chose|amended)|decision E[0-9]|design review|\bTRACKER\b
```

case-sensitive as written. The failure names the file, line and match. Negative controls: the
pattern matches at least once on a copy of each of three fixed phrases ("The X11 plan fixed",
"in the plans repository", "the owner chose") written into a temporary page, and a clean copy of a
real page passes. The roadmap and development pages are out of its scope; they may name plans.

**TR-EV-07, titles.** Rule: a study page's H1 is its record's `name` in sentence case. Change the
H1 of the 46 differing pages and the record's `anchor=` to the new slug in each study module
(`pipe_table(section=...)` matches the H1 by anchor, `tests/documents.py:144-168`). File names stay.
Where the record name itself is internal, change it too:
`tests/studies/drtmle_foldwise_n1500.py:211` becomes "DR-TMLE fold-wise default on the binary
complete-data law at 1,500 observations", with its H1, its `anchor`
(`dr-tmle-fold-wise-default-on-the-binary-complete-data-law-at-1500-observations`) and the grid
cell `validation-grid.md:63`: a 47th H1 and anchor change. The `mtp-*` titles take their record
names, which spell out the policy. `mtp-pricing`'s record name "boundary-binding price plans over
follow-up lengths" stays; renaming it would regenerate `red-cells.md` (`red_cells.py:1471`) for a
small gain. Also update the hard-coded anchor in
`tests/unit/test_ctmle_oat_per_arm_strata_missing_study_design.py:46` (the record name ends
"(point estimates)", so the anchor gains `-point-estimates`). No other unit test asserts an anchor
of these records (grep `anchor ==` in `tests/unit`).

Test `test_each_study_page_is_titled_by_its_record_name`: the first `# ` heading, case-folded,
equals `study.name` case-folded. Mutation control: a copy with one H1 changed.

**TR-EV-08.** On the 10 pages, delete the "Status of this page" sentence and keep, in the first
paragraph, the publication policy and whether a comparator exists. On
`omitted-variable-bound-plugin-standard-error.md:19`, drop "**Status: run.**" and the commit
narration; the committed-run commit stays in the reproduction section.

**Ledger rows for the study-module edits (M1).** `tests/canonical/provenance-revisions.md` keeps
a record of result-neutral edits to modules whose hashes a manifest recorded, even though no test
gates them ("Study module edits after a run", `:176-183`; precedent for a renamed record:
"Registration edits after the `mtp-pricing-censored` run (X77)", `:660-666`). PR 1 adds:

1. A section "Title, anchor and docstring edits of X117" listing the 48 modules PR 1 edits: the
   47 record modules (46 `anchor=` edits plus `drtmle_foldwise_n1500.py`'s `name` and `anchor`)
   and `canonical_ltmle.py` (the deleted unused functions and the docstring). Judgement:
   "result-neutral: `anchor` follows the retitled page heading, the record `name` of
   `drtmle-foldwise-n1500` drops an internal label, and `canonical_ltmle.py` loses two functions
   that nothing calls and a docstring sentence. `manifest.py:343-397` writes `name` as `study` and
   never writes `anchor`; `comparator_findings` reads neither; no draw, fit, seed, cell or verdict
   reads any of them, so a regeneration would write the same rows."
2. The `current` column of the four rows whose current hash is a module PR 1 edits: `:271` and
   `:274` (`tests/studies/band_t_reference.py`), `:275` (`tests/studies/band_t_reference_held_out.py`),
   `:301` (`tests/studies/canonical_hazard_time_varying.py`). Each takes the file's post-edit
   sha256, and its judgement gains "and X117's anchor edit". Other rows naming these modules
   already carry an older `current` than the file (checked by script); they predate this row and
   are left as they are.
3. A row in "Descriptive manifest text" (`:158-174`): study `drtmle-foldwise-n1500`, field
   `study`, the manifest says "DR-TMLE fold-wise default on the RM18 binary draws", the module now
   says the new name; result-neutral, no computation reads it.

The checks of section 1's "wrong guess" also confirm none of this forces a regeneration: the only
Python reference sources in `reference_sha256` are the EconML and zEpid runners,
`harness_fixture/smoke.py` lists R inputs only, the band-rerun, seed-repair and targeted-refit
records that name these modules already hold older hashes, and `red-cells.md` has no
`drtmle-foldwise-n1500` row.

### Part (d): navigation by family (TR-EV-09)

**Source of the family.** The captioned toctrees of `method-evidence/index.md`. No `family` field
on `StudyRecord`. The grid's family cell is checked against the toctree that holds the page.

**index.md.** One uncaptioned toctree with `validation-grid`, `how-to-read`, `red-cells`, then one
toctree per family with `:caption:` and `:maxdepth: 1`, entries alphabetical. Captions in this
order, all 175 pages placed once (counts at `8baf7bb66`):

| order | family (caption) | pages |
| --- | --- | --- |
| 1 | Point-treatment TMLE [15] | ordinary, weighted, learned-weighted, multi-arm, stratified, stratified identity MSM, missing-outcome (3), CDE, point MSM, deterministic regimes, known mechanism, known-score ATT, known mechanism with sample weights |
| 2 | Cross-fitting and CV-TMLE [8] | stacked, fold-evaluated, fold-evaluated strata, fold-targeted, repeated (point and longitudinal), stacked missing-outcome (2) |
| 3 | Clustered data [9] | `clustered-*`, `few-cluster-*` |
| 4 | Collaborative TMLE [11] | selector, outcome-adaptive and per-arm C-TMLE, sequences, derivative |
| 5 | DR-TMLE [12] | `canonical-dr-tmle`, multi-arm, stratified, missing-outcome (3), known mechanism, fold-wise (4), one inconsistent nuisance |
| 6 | Adaptive IPTW and adaptive TMLE [4] | `adaptive-iptw`, `adaptive-iptw-pairing`, `adaptive-tmle-trial`, `adaptive-tmle-selective` |
| 7 | Policies, incremental interventions and dose-response [18] | stochastic regimes, point and longitudinal MTPs, `mtp-*`, density tails, vector MTP, incremental (point, stratified, longitudinal, dropout, categorical), dose-response (2) |
| 8 | Learned rules, conditional effects and scores [27] | `learned-rule-*`, `learned-regimen-ltmle`, projections (4), EP (3), targeting curves, score assessment (2) |
| 9 | Longitudinal TMLE, SDR and baselines [21] | end-of-study (ordinary, weighted, categorical, stochastic, cross-fitted x3), SDR, longitudinal MSM (2), known node mechanisms, sequential baselines, structural nested mean, parametric g-formula, repeated outcomes (3), long horizon (3), boundary node |
| 10 | Survival and competing risks [24] | point-treatment survival pages, survival-curve and competing-risk LTMLE (4), `hazard-*`, continuous-time (4), eliminated and separable effects, survival C-TMLE and DR-TMLE, node bounds |
| 11 | Targeting and fitting options [8] | `option-*`, `isotonic-binding` |
| 12 | Intervals, bands and the bootstrap [6] | small-sample and asymmetric Wald, default bands, band t reference (2), full-refit bootstrap |
| 13 | Sensitivity, refutation and diagnostics [12] | bound standard errors and limit coverage (5), missingness tilt, calibration-slope warning, refuters (5) |

**Placement rule**, the one this table follows, added to `method-benchmarking.md` "Adding a method
row" as a step. The first that applies wins:

1. a study whose subject is a cross-cutting option goes to that option's family: clusters (3),
   cross-fitting variants (2), fitting options (11), intervals (12), sensitivity, refutation and
   diagnostics (13);
2. a time-to-event outcome goes to Survival (10), whatever the estimator (so survival C-TMLE and
   survival DR-TMLE are there);
3. a conditional-effect, learned-rule, projection or score target goes to family 8, whatever the
   estimator (so `projection-methods` is there);
4. an estimator family goes to its own: collaborative (4), DR-TMLE (5), adaptive (6);
5. a policy, incremental or dose-response intervention goes to family 7;
6. treatment over time goes to family 9;
7. otherwise point treatment (1).

The test fixes only that each page is placed once; it does not encode the rule.

**Grid.** A first column `family`; rows grouped in caption order and alphabetical inside a
family. `GRID_COLUMNS` (`test_method_evidence.py:3209`) gains `"family"` first; `_grid()` still
keys rows by the method cell. The grid script reads `cells[0]` twice: the row label for the
"Studies" sidebar and row ids (`docs/_static/custom.js:365`), and the popover's `aria-label`
(`custom.js:286`). Both read the cell under the header `method in cleverly`, found from the
`headers` array (`custom.js:165-167`). The bold rule `td:first-child`
(`docs/_static/custom.css:150`) moves to that column. Update `validation-grid.md:3-6` and
`method-benchmarking.md:696-697` ("the name the validation grid's first cell must carry" becomes
the method cell), and the registry docstrings `registry.py:124` ("The name the documentation
grid's first cell must carry") and `registry.py:591` ("in documentation-grid order", which becomes
"in registration order"). Those docstrings live in `tests/studies/evidence/`, whose hashes are not
gated and which no study's results read.

**Test** `TestTheStudyPagesArePlacedByFamily`:

1. The first toctree holds exactly `validation-grid`, `how-to-read`, `red-cells`, with no caption.
2. Every other toctree has a non-empty, unique `:caption:`.
3. Each registered study's page is in exactly one captioned toctree, and every captioned entry is a
   registered study page.
4. Each grid row's `family` cell equals the caption of the toctree holding its page.
5. Families appear in caption order, each in one contiguous block of rows.
6. Entries inside a toctree are alphabetical; rows inside a family are alphabetical by the
   case-folded method name.

Mutation controls on copies: a page listed twice, a page left out, a toctree with no caption, a
row with another family, a family split in two blocks, two entries out of order. Each must fail.

**Sidebar.** Sphinx renders toctree captions on the page that holds the toctree. Whether the pydata
primary sidebar shows them for toctrees nested under `technical-reference/index.md` is checked in
the built site. If the sidebar stays flat, the PR says so and claims grouping on the index page and
in the grid only.

### Part (e): the nuisance-learner page (TR-EV-12)

**File and place.** `docs/technical-reference/nuisance-learners.md`, "Nuisance learners", in the
`technical-reference/index.md` toctree right after `cv-tmle`. A matrix row "Nuisance learners"
with the `src/cleverly/learners/` modules, external provenance (R `SuperLearner` method names, the
`glmnet` objective, R `glm`, R `tmle` `prescreenW.g`) and labelled evidence links. A row in
`docs/README.md` "The record documents" (`README.md:51-70`), not in the examples-contract table at
`:16`, which would commit the row to a tutorial. A row in `docs/development/example-notebooks.md`
"Worked examples by method family" (`:362-412`), whose rule requires one for each new matrix
family: "Nuisance learners | every tutorial fits one; `cross-fitting` passes a declared
`SuperLearner` library" (the implementer confirms the tutorial names). The page joins the
`"nuisance learners"` area's `pages` in `tests/docs_map.py:291-296`. In `docs/roadmap.md`, X94's
evidence column may link the page.

**Content.** The page owns what no other page states and links the sections that own the rest.

1. *What a learner is asked for.* Any scikit-learn estimator with `fit` and `predict` or
   `predict_proba`; names are refused (`library.py:_validate_learner`,
   `tests/unit/test_learner_object_contract.py`). Seeding of unseeded candidates
   (`super_learner.py:356-362`; `tests/unit/test_learner_seeding.py`). Rows each fit sees: link
   [CV-TMLE](cv-tmle.md).
2. *The default when no learner is given.* `resolve_learner` builds
   `SuperLearner(task, n_folds=5, clip=(0.0, 1.0), random_state=..., n_jobs=1)` over
   `default_library(task)` (`super_learner.py:815-855`). Cross-fitting is on by default at ten
   outer folds (`cv-tmle.md:17`).
3. *Super Learner.* Construction (`super_learner.py:1-36,330-420`): inner folds stratified on a
   binary target and grouped by cluster codes; out-of-fold predictions; risk by squared error or
   log-likelihood with predictions clipped to `[1e-9, 1 - 1e-9]`; meta-learners `cc_ls`,
   `nnloglik`, `nnls` (R's normalized heuristic), `discrete`; `auto` is `nnloglik` for a binary
   target and `cc_ls` otherwise; fallbacks `cc_ls` to `discrete` and `nnloglik` to `cc_ls`; failing
   candidates dropped with a warning, all failing raises `DataError`; more than two classes fitted
   one-vs-rest and normalized. Theory: the oracle result for the simplex minimizer under a bounded
   loss (van der Laan, Polley and Hubbard 2007; Polley 2010, Theorem 1, squared error). It does not
   cover `nnls`, the one-vs-rest normalization, or the stratified and grouped inner split
   (`cv-tmle.md:705-713`, linked). When `nnloglik` falls back to `cc_ls` on a binary target, the
   fit minimizes squared error, so the oracle statement for that fit is the squared-error one.
4. *The default library.* `library.py:default_library`: histogram gradient boosting (200
   iterations, rate 0.05, 15 leaves, 20 per leaf, no early stopping), a random forest (300 trees,
   10 per leaf), and an L1 logistic regression over eight penalties with 5-fold log-loss selection
   (classification) or `LassoCV` (regression), each after standardization. A table of the three by
   task. The settings are fixed defaults, not tuned to any law.
5. *Parametric learners whose score the package stacks.* `GLM` (`glm.py:1-31`), linking
   [sequential baselines](sequential-baselines.md) and [parametric g-formula](parametric-gformula.md);
   `ParametricOutcome` and `ParametricMechanism` (`parametric.py:1-17`), linking
   [collaborative TMLE](collaborative-tmle.md); the L1 logistic path (`_l1_logistic.py:1-37`), used
   by `strategy="lasso"`.
6. *Learners built from classifiers.* Binned density and classifier density ratio: two sentences
   each and links to the owning sections (`longitudinal-tmle.md` "The density route";
   [modified treatment policies](point-treatment-tmle.md#modified-treatment-policies)). Owned here:
   the `1 - 1e-12` guard is a division guard, not a truncation (`density_ratio.py`), and folds
   split units, never stacked rows.
7. *The covariate screen, hazard learners, rule learners, the EP learner*: one sentence each and a
   link ([covariate screening](point-treatment-tmle.md#covariate-screening),
   [hazard learners](continuous-time-survival.md#hazard-learners), the rule-learner and EP sections).
8. *The checks that exist.* A table: check, what it establishes, test or study. Unit tests cited
   as `tests/...py::Name` where a class exists, so `test_every_named_test_exists` gates the name:
   `test_learners.py::TestSuperLearner`, `test_learners.py::TestLibrary`,
   `test_super_learner_refit_and_simplex.py::TestTheSimplexLeastSquaresMetaLearner`,
   `test_super_learner_refit_and_simplex.py::TestARefitReplacesTheEarlierFit`; modules where the
   claim spans classes: `test_l1_solver.py` (agreement with a frozen copy of the replaced solver in
   `TestContract`, mutation controls in `TestInvariants` and `TestLineSearch`), `test_glm.py`,
   `test_parametric_learners.py`, `test_learner_seeding.py`, `test_density.py`,
   `test_density_reconstruction.py`, `test_density_bins_consistency.py`,
   `test_density_ratio_vector.py`, `test_outcome_screen.py`, `test_crossfit_leakage.py`. Studies
   with a learner as the varied input: [few-cluster default library](method-evidence/few-cluster-adaptive-learners.md),
   [density tails](method-evidence/mtp-density-tails.md),
   [learned weighted point-treatment TMLE](method-evidence/learned-weighted-point-treatment-tmle.md),
   [rule learners](method-evidence/learned-rule-learners.md). The deterministic
   [nuisance model quality](validation-methods.md) report makes no repeated-sampling claim.
9. *What none of them establishes.* Once each, in the strongest true form:
   (i) no check shows a learner meets the rate the influence-curve interval needs on a user's law,
   that the product of the outcome and treatment errors is $o_P(n^{-1/2})$; the interval assumes
   it. (ii) A fit that is not cross-fitted also needs the nuisance estimators to lie in a Donsker
   class, which a data-adaptive learner need not satisfy; cross-fitting removes that condition
   (`cv-tmle.md:5-16`) and is the default. The package marks such an in-sample fit experimental by
   this rule only when it is clustered on the $t$ tier, where `adaptive_nuisance_shortfall`
   (`src/cleverly/_support.py:1895-1933`) applies; see [few clusters](inference.md#few-clusters).
   An unclustered in-sample fit keeps its support row's label, so the condition is the reader's to
   check. (iii) No oracle result covers `nnls`, the one-vs-rest normalization or the stratified and
   grouped inner split. (iv) The convergence rate of the corrected density reading is the package's
   own argument, measured by the witnesses and the density-tails study, not a published theorem
   (`density.py` module docstring). (v) The studies measure an estimator on their laws with their
   learners and do not certify a learner. Only on the clustered $t$ tier does the label read the
   learner: a data-adaptive learner other than the default library, or one outside the cluster
   counts `few-cluster-adaptive-learners` measured, makes the estimate experimental
   (`_support.py:779-790`, `ADAPTIVE_UNMEASURED_REASON`). Close with double robustness in exact
   form: the point estimate is consistent when either model is; the interval needs the rate
   condition.

Citations go to `docs/references.md` (Polley 2010 at `:228`; Díaz Muñoz and van der Laan 2011 at
`:715`; the screening sources). The page has no runnable example.

## 3. Files touched

| PR | file | change |
| --- | --- | --- |
| 1 | `method-evidence/index.md` | off-grid lead sentence and generated block; link to the pending section |
| 1 | `method-evidence/validation-grid.md` | `:63` new name, `:158` limits, `:203-209` off-grid and pending sentences |
| 1 | `method-evidence/how-to-read.md` | pending-comparator section with a generated and a typed table |
| 1 | study pages under `method-evidence/` (about 75) | TR-EV-02, 03, 04, 06, 07 (47 H1s), 08 |
| 1 | `technical-reference/{index,adaptive-tmle,conditional-effects,validation-methods}.md` | 28 matrix links; TR-EV-06 sites |
| 1 | `docs/development/method-benchmarking.md` | the off-grid and pending blocks fill from `document`; the H1 rule |
| 1 | `tests/studies/evidence/navigation.py` (new), `tests/studies/evidence/document.py` | the two blocks; `main` calls `navigation.fill()` |
| 1 | 47 record modules under `tests/studies/`; `tests/studies/canonical_ltmle.py` | `anchor=`, one `name`; dead functions and a docstring |
| 1 | `tests/e2e/test_ltmle.py`, `tests/e2e/test_ctmle.py`, `tests/unit/test_parallel_invariance.py` | docstrings citing a missing module |
| 1 | `tests/unit/test_ctmle_oat_per_arm_strata_missing_study_design.py:46` | anchor |
| 1 | `tests/canonical/provenance-revisions.md` | new section, four `current` hashes, one descriptive-text row |
| 1 | `tests/unit/test_method_evidence.py` | off-grid, pending, matrix completeness and H1 tests |
| 1 | `tests/unit/test_documentation_links.py` | docs path guard; private-plans guard |
| 1 | `tests/prose-report.md` | ledger refresh |
| 2 | `method-evidence/index.md`, `validation-grid.md` | captioned toctrees; family column, rows sorted |
| 2 | `docs/_static/custom.js`, `docs/_static/custom.css` | label and bold column by header |
| 2 | `docs/development/method-benchmarking.md`, `tests/studies/evidence/registry.py` | placement step, method-cell wording, two docstrings |
| 2 | `tests/unit/test_method_evidence.py` | `GRID_COLUMNS`; `TestTheStudyPagesArePlacedByFamily` |
| 2 | `tests/prose-report.md` | ledger refresh |
| 3 | `technical-reference/nuisance-learners.md` (new), `technical-reference/index.md` | page; toctree entry and matrix row |
| 3 | `docs/README.md`, `docs/development/example-notebooks.md`, `tests/docs_map.py` | record-documents row; family row; map entry |
| 3 | `docs/roadmap.md`, `docs/roadmap-delivered.md` | X117 delivered; X94 link |
| 3 | `tests/prose-report.md` | ledger refresh |

No file under `src/cleverly/` changes. `tests/unit/test_documentation_*.py` and
`tests/docs_map.py` are see-only areas (`docs_map.py:670,708-712`); `tests/studies/` and
`tests/unit/test_method_evidence.py` are outside the map's scope (`docs_map.py:60-80`).

## 4. PRs, order and live branches

Three PRs. PR 1 holds parts (a), (b), (c) as three commits, one per part, for review.

Live branches at `8baf7bb66` (`git branch -r`, `git diff --stat origin/main...<branch>`):

- `claude/p1-pr4b` (6 commits, 2026-11-25, "ep-hte3: declare the comparison"): edits
  `method-evidence/ep-cate.md`, `ep-crr.md`, `validation-grid.md` (the two EP rows),
  `conditional-effects.md`, `provenance-revisions.md`, `method-benchmarking.md`. It keeps hte3 as a
  declared, not registered, comparison (`tests/studies/ep_hte3.py`), so ep-cate and ep-crr stay in
  the typed pending table with a new citation. It overlaps PR 1's TR-EV-05 rows, TR-EV-06 sites
  `ep-cate.md:40`, `ep-crr.md:38`, `conditional-effects.md:1079,1153`, the grid and the ledger.
- `claude/x6-part-e2` (31 commits, active 2026-11-26): adds
  `method-evidence/continuous-time-longitudinal.md`, `technical-reference/continuous-time-longitudinal.md`,
  a matrix row in `technical-reference/index.md`, a toctree line and a roadmap edit. At
  registration it is a 176th study and needs a family toctree line, a grid row in family order and
  a matrix link.
- Open PR #813 (`claude/x112-g-remaining`): roadmap, delivered page, three user-guide pages; it
  meets PR 3's roadmap edit only.

Order and how each collision stays cheap:

1. **Before PR 1**, message the P1 PR 4b and X6 threads with the files and this order.
2. **PR 1** merges first among this row's PRs. If `p1-pr4b` merges before it, PR 1 syncs and takes
   pr4b's text for the EP lines; if after, pr4b syncs over PR 1's hand edits on a few lines of four
   files. The ledger edits are separate sections and table rows, so they merge without conflict.
   `x6-part-e2`, if it lands first, adds a study that PR 1's new tests hold to the H1 rule and the
   matrix link: x6's own row already adds both; if not, PR 1's sync adds the link line.
3. **PR 2** after PR 1, and preferably after `x6-part-e2` registers. If PR 2 goes first, the X6
   branch adds one toctree line in "Survival and competing risks" and one grid row with that family
   cell, at their alphabetical places; the family test tells it where.
4. **PR 3** is the row's last merge. It edits the matrix after PR 1, carries the X117 roadmap
   removal, syncs past #813, and rechecks that the anchors it links
   (`point-treatment-tmle.md#covariate-screening`, `#modified-treatment-policies`,
   `continuous-time-survival.md#hazard-learners`, `inference.md#few-clusters`) still resolve, which
   the link test also does.

Each PR follows `guide/process.md`: implementation review on the branch, docs review (step 6),
then the PR. No study runs.

## 5. Checks per PR

All commands from the cleverly-tmle root with `.venv/bin/python`.

| check | PR 1 | PR 2 | PR 3 |
| --- | --- | --- | --- |
| `python -m tests.prose`, judge each finding, `python -m tests.prose --update`, `accepted: <reason>` in `tests/prose-report.md` | yes | yes | yes |
| `python -m tests.studies.evidence.document` leaves the tree unchanged after the edits (the generated blocks are fresh) | yes | yes | no |
| `nox -s docs` (Sphinx `-W --keep-going`) | yes | yes; inspect the index captions, the family column, the "Studies" sidebar labels, row ids, popover labels and whether the primary sidebar groups | yes |
| `pytest -q tests/unit/test_documentation_links.py` (links, heading anchors, named tests, both new guards) | yes | yes | yes |
| `pytest -q tests/unit/test_method_evidence.py tests/unit/test_red_cell_ledger.py` | yes | yes | yes |
| `pytest -q tests/unit/test_documentation_prose.py tests/unit/test_docs_map.py` | yes | yes | yes |
| `pytest -q tests/unit/test_study_provenance.py tests/unit/test_comparator_pending.py tests/unit/test_ltmle_method_study.py tests/unit/test_ctmle_oat_per_arm_strata_missing_study_design.py` | yes | no | no |
| `pytest -q tests/unit/test_roadmap_layout.py` | no | no | yes |
| `ruff format .`, `ruff check .`, `mypy` | yes | yes | yes |
| fast suite `pytest -q -n auto --dist loadgroup` | yes | yes | yes |
| `git fetch origin main`, then `python -m tests.docs_impact --worktree --body-file body.md`, with a true `Docs-waiver:` only where nothing is needed | yes | yes | yes |
| reader review | no (statistician and contributor pages) | no | no; the statistician persona review needs the maintainer's go |

## 6. Decisions

Taken as recommended in rev 1 and kept, with rev 2's changes:

- **Q1.** Keep the adaptive-IPTW `pending_reference`; fix the prose. No record change.
- **Q2.** Gate the record-declared pending comparators (now a generated block); leave the
  page-declared table ungated.
- **Q3.** Fix the TR-EV-06 class on the method pages in PR 1. The X116 threads have merged
  (#808 to #810, #812), and #812 removed the `longitudinal-tmle.md` sites, so no coordination with
  X116 remains. The `interventions.ipynb` site goes to X119.
- **Q4.** No roadmap owners for the comparators with none.
- **Q5.** All H1s follow the record names (now 47 changes, with the renamed record).
- **Q6.** Family as the grid's first column.
- **Q7.** No page-specific test for the learner page.

## 7. Open questions

- **O1. `claude/p1-pr4b` ordering.** If it is not ready within PR 1's review cycle, should PR 1
  wait? *Recommendation:* no. PR 1 merges when green; the overlap is a few lines in four files, and
  whichever merges second resolves them.
- **O2. Placement of `continuous-time-longitudinal`.** *Recommendation:* "Survival and competing
  risks" by rule 2, placed by whichever of PR 2 and `x6-part-e2` merges second.

## Response to review

Every finding is accepted. Where the plan chose among the review's options, the choice is noted.

| finding | change in rev 2 |
| --- | --- |
| B1 | Option 1: the path guard reads the docs pages only, with a closed extension list, placeholder skips, one exact-string exemption, a count floor of 1,500 (1,978 matches at `8baf7bb66`) and a mutation copy. Scanned on main: it finds only the TR-EV-02 path. `run_pygformula.py` is not touched; the three ungated test docstrings are fixed by hand |
| M1 | Ledger section for the 48 modules, the four stale `current` hashes (`:271,274,275,301`) and a descriptive-text row for the RM18 manifest string. The rev 1 sentence that called the ledger reference-only is gone |
| M2 | Sweep rerun on `8baf7bb66` with the wider regex: 75 hits in 41 files, listed by page; the rule for "the plan's ..."; the `longitudinal-tmle.md` sites removed (fixed by #812); the notebook site sent to X119; a guard test with negative controls |
| M3 | The plug-in claim is cut to what the `targeting_necessity` cells show. The unused `untargeted` and `untargeted_estimands` are deleted rather than given a docstring, and the deletion is in the ledger section |
| M4 | Item 9 (ii) and (v) state the experimental label's actual condition: clustered fits on the $t$ tier only (`_support.py:779-790,1895-1933`), with the Donsker condition stated as theory and cross-fitting as the default |
| M5 | Section 4 records both branches and #813, the order, and how each collision stays cheap: generated blocks for registry-decided lists, sorted hand lists, three hand lines per new study. X116 coordination is removed from the decisions |
| minor 1 | both `cells[0]` reads (`custom.js:286,365`) |
| minor 2 | `registry.py:124,591` docstrings in PR 2 |
| minor 3 | the hard-coded anchor test added |
| minor 4 | node-bounds limits cell keeps "six" |
| minor 5 | RM18 rename counted as the 47th H1 and anchor change, with a cleaner anchor |
| minor 6 | "The record documents" table, and the example-notebooks family row |
| minor 7 | placement rule rewritten to the rule the table follows, with the caption order explicit |
| minor 8 | sidebar caption check in PR 2, with the fallback wording |
| minor 9 | fixed lead sentence and generated-block sentinels delimit the list |
| minor 10 | the default `resolve_learner` ensemble and the `nnloglik` fallback's loss |
| minor 11 | `test_l1_solver.py` cited as a module for its mutation controls |
| minor 12 | Q3 rewritten against current main |
| minor 13 | counts presented as a snapshot; all tests set-based |

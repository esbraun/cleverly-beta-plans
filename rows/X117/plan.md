# X117 plan: technical reference evidence pages, navigation and a nuisance-learner page

Rev 1, 2026-11-26. Base: cleverly-tmle `origin/main` at `04640cd767dc7cf9d4656fff684227efb214b81b`
(after #810). Every `file:line` below is at that commit. Paths are relative to the cleverly-tmle
root unless they start with `rows/`.

Inputs: `rows/X117/scope.md`, `rows/X117/reviews/tr-evidence-coverage.md` (12 findings, written
at `d30703e`), cleverly-tmle `CLAUDE.md`, `docs/development/writing-for-readers.md`,
`docs/development/pull-requests.md` ("Bring the docs up to date"),
`docs/development/contributing.md` ("Write documentation"), `guide/process.md`.

This is a docs-and-test row. No study runs, no estimator changes and no result is regenerated.
Sections 2 (theory), 5 (studies) and 6 (plots and assessment) of the planning template do not
apply and are left out. The reader of every page touched here except `docs/development/` is the
statistician of `writing-for-readers.md`: terms of art, formulas and comparison tables stay, and
the machine-writing tells and rules R5, R10, R13 and R14 apply.

## 0. How the re-check was done

The counts below come from scripts against the registry, not from reading. The scripts are short
and the implementer reruns them before each PR:

- `registered()` from `tests/studies/evidence/registry.py`: **175** studies (171 at `d30703e`).
- `docs/technical-reference/method-evidence/`: 179 `.md` files = 175 study pages + `index`,
  `validation-grid`, `how-to-read`, `red-cells`. Every study `document` is one of them; no orphan.
- The one toctree in `method-evidence/index.md:27-206` has **178** entries (3 reading pages + 175
  studies), in registry order, with no caption.
- `_on_the_grid()` (`tests/unit/test_method_evidence.py:77-79`) is false for **5** studies:
  `learned-rule-cvtmle-boundary`, `survival-ctmle`, `continuous-survival-variance`,
  `adaptive-tmle-trial`, `adaptive-tmle-selective`. The grid table has **170** rows = 175 - 5, and
  its links reach 170 distinct study pages.
- Matrix (`docs/technical-reference/index.md`): links reach 147 of 175 study pages; **28** are not
  linked (30 at `d30703e`).
- H1 of each study page against `StudyRecord.name`, case-folded: **46** differ (44 at `d30703e`).
- Records with `pending_reference`: `mtp-pricing-censored` (lmtp), `longitudinal-incremental`
  (npcausal), `adaptive-iptw` (drtmle). Unchanged.

## 1. Findings re-check

Status: **still true** (the finding holds at `04640cd76`), **fixed**, or **wrong**. Result: 11
still true (TR-EV-04 partly fixed), 0 fixed, 0 wrong. One sub-claim inside TR-EV-04 (the record
edit as a provenance declaration) is wrong; see its row. TR-EV-11 is X125's and is not planned
here.

| id | status | evidence at `04640cd76` | part, PR |
| --- | --- | --- | --- |
| TR-EV-01 | still true | `method-evidence/index.md:19-23` names four off-grid studies ("the third and fourth such studies"); the script finds five, the fifth being `continuous-survival-variance` (`GATED_OFF_GRID`, `test_method_evidence.py:91-110`). The same staleness, not in the review: `validation-grid.md:203-206` names only the learned-rule boundary study as off the grid | (a), PR 1 |
| TR-EV-02 | still true | `ordinary-end-of-study-longitudinal-tmle.md:186` cites `tests/e2e/test_ltmle_targeting_slow.py`; `ls tests/e2e` has no such file, and the docstring at `tests/studies/canonical_ltmle.py:281` cites it too. No test calls `canonical_ltmle.untargeted` (grep). A scan of all backticked `tests/...` paths in `docs/` (1,899 hits) finds only this one missing, plus `docs/references.md:2071`, which cites a path inside an external R package and is correct | (a), PR 1 |
| TR-EV-03 | still true | `point-treatment-survival.md:273`: "`survtmle`'s `bounds=` is not paired ... its runs are pending". The `survival-node-bounds` record has `reference="survtmle"` and its page publishes passing paired rows (`survival-node-bounds.md:43-49`). Also stale, not in the review: the grid's limitations cell for node bounds says "comparator runs pending" (`validation-grid.md:158`), while that page's own limits table does not | (a), PR 1 |
| TR-EV-04 | still true, partly fixed | Fixed since `d30703e`: the `randomized-pilot.ipynb` sentence (commit `54c463174`; `git show d30703e:...` has "is pending", HEAD has none). Already worded as "its own record" with the pairing study beside it: `technical-reference/adaptive-iptw.md:340-344`, `technical-reference/index.md:55`. Still contradictory on the study page: `method-evidence/adaptive-iptw.md:15-18`, `:22` ("the declared design of the pending comparator runs"), `:61`, `:363`. The record keeps `pending_reference="drtmle"` by design: the comment at `tests/studies/canonical_adaptive_iptw.py:60-64` (commit `cc6136b65`, after `d30703e`) says the band-rerun manifest froze the declaration and the next result-determining regeneration clears it. **Wrong sub-claim:** the review guessed the record edit could be declared in `tests/canonical/provenance-revisions.md`. That file covers reference-source hashes only (`provenance-revisions.md:1-27`), and `comparator_findings` (`tests/studies/evidence/manifest.py:410-470`) fails when the record says no pending comparator and the manifest says pending. Clearing the record therefore needs a regeneration, which `CLAUDE.md` forbids for a result-neutral change. The grid cell and the page section must also keep `PENDING_LABEL` while the record is pending (`test_method_evidence.py:3491-3500`, `:3851-3859`) | (b), PR 1; no record change (Q1) |
| TR-EV-05 | still true | Pages call comparators pending where the record declares none: `eliminated-competing-events.md:13,198` and `validation-grid.md:135` (lmtp, record `reference=None`); `targeting-curves.md:15,217`, `validation-grid.md:100`, `technical-reference/index.md:36` (grf); `ep-cate.md:20,307`, `ep-crr.md:20,233`, `validation-grid.md:95-96` (hte3, not in the review); `adaptive-tmle-trial.md:20,216`, `adaptive-tmle-selective.md:18,143`, `technical-reference/index.md:56` (R `atmle` pairing record declared in `tests/studies/adaptive_tmle_trial.py:48-51`, not registered). Roadmap owners: X91 for the eliminated-events lmtp runs (`docs/roadmap.md:1879-1881`), X92 for grf (`docs/roadmap.md:1981`); none for the others. No page lists them all | (b), PR 1 |
| TR-EV-06 | still true, and wider | The review's sites are all present: `hazard-time-varying.md:45,93,349,428`, `hazard-multinode.md:40,298,342`, `hazard-mtp.md:45,286,364`, `omitted-variable-bound-plugin-standard-error.md:522`, `dr-tmle-foldwise.md:165`, `adaptive-tmle-selective.md:15,68`. A regex sweep (`cleverly-beta-plans`, `plans repository`, `plan X\d+`, `X\d+(-[A-Z]+)?-plan.md`, `plan amendment`, `owner's decision`, `repo owner`, `decided on`, `on 20\d\d-\d\d-\d\d`) adds: `evalue-limit-coverage.md:24,123`, `ovb-limit-coverage.md:35`, `marginal-bound-limit-coverage.md:28`, `refuter-calibration-band.md:35`, `refuter-calibration-continuous-survival.md:37`, `ep-cate.md:40`, `ep-crr.md:38`, `ep-assessment.md:26-27,52`, `long-horizon-sequentially-doubly-robust-estimation.md:551`, `omitted-variable-bound-plugin-standard-error.md:508`, `red-cells.md:25`. Outside `method-evidence/`, on method pages: `longitudinal-tmle.md:3559,3615,3672` (`design-review-*.md` "in the plans repository"), `conditional-effects.md:1079,1153` ("plan amendment rev 2.4"), `adaptive-tmle.md:433-434` ("The repo owner accepted ... on 2026-11-10") | (c), PR 1 (method pages: Q3) |
| TR-EV-07 | still true | 46 of 175 H1s differ from the record name. The three classes hold: (a) `canonical-point-treatment-tmle.md:1` "Canonical point-treatment TMLE" (record "ordinary point-treatment TMLE"), `canonical-dr-tmle.md:1` "Canonical DR-TMLE" (record "DR-TMLE for binary complete data"); (b) `dr-tmle-foldwise-n1500.md:1` and the record name at `tests/studies/drtmle_foldwise_n1500.py:211` both say "on the RM18 binary draws", and the grid row repeats it (`validation-grid.md:63`); (c) "MTP pricing", "MTP tuning", "MTP boundaries", "MTP policy variance", "Point survival hazard", "Point survival curve", "Point survival curve crossfit", "Survival node bounds", "Adaptive IPTW", "Projection evidence", "Projection methods". The "Option ..." titles now name the method and are fine. `RM18` in body text (13 pages) names a delivered roadmap item linked at a commit; it stays | (c), PR 1 |
| TR-EV-08 | still true, 10 pages | `**Status of this page.**` opens `boundary-node-ltmle.md:10`, `few-cluster-adaptive-learners.md:10` (new since the review), `few-cluster-floor-cross-fitted-ltmle.md:10`, `few-cluster-floor-tmle.md:10`, `few-cluster-fold-variance.md:9`, `mtp-boundaries.md:10`, `mtp-policy-variance.md:13`, `mtp-pricing.md:11`, `mtp-tuning.md:9`, `vector-modified-treatment-policies.md:11` | (c), PR 1 |
| TR-EV-09 | still true | One flat toctree of 178 entries (`method-evidence/index.md:27-206`), `:maxdepth: 2`, no caption; the grid has no family column (`GRID_COLUMNS`, `test_method_evidence.py:3209-3218`). No test checks toctree placement (grep `toctree` in `tests/unit`: only `test_documentation_api.py`, about API stubs) | (d), PR 2 |
| TR-EV-10 | still true, 28 pages | Matrix row 1 (`index.md:20`) links the weighted and learned-weighted studies only; row 2 "ATT and ATC" (`index.md:21`) links no study. Unlinked: `asymmetric-wald-intervals`, `band-t-reference`, `band-t-reference-held-out`, `boundary-node-ltmle`, `canonical-point-treatment-tmle`, `clustered-cross-fitted-longitudinal-tmle`, `cross-fitted-competing-risk-longitudinal-tmle`, `cross-fitted-survival-curve-longitudinal-tmle`, `cross-fitted-weighted-end-of-study-longitudinal-tmle`, `default-simultaneous-bands`, `few-cluster-adaptive-learners`, `few-cluster-cross-fitted-longitudinal-tmle`, `few-cluster-floor-cross-fitted-ltmle`, `few-cluster-floor-tmle`, `few-cluster-fold-variance`, `full-refit-bootstrap-and-derived-contrasts`, `missingness-tilt`, `multi-arm-dr-tmle`, `ordinary-multi-arm-tmle`, `ordinary-weighted-end-of-study-longitudinal-tmle`, `outcome-adaptive-multi-arm-c-tmle`, `refuter-sampled`, `selector-based-multi-arm-c-tmle`, `small-sample-wald-intervals`, `stratified-dr-tmle`, `stratified-incremental-msm`, `stratified-msm-identity`, `stratified-point-treatment-tmle` | (a), PR 1 |
| TR-EV-11 | still true | no study, page or roadmap mention before X125; X125 owns it (`docs/roadmap.md:757`) | X125, not here |
| TR-EV-12 | still true | No technical-reference page is about the learners. Learner facts are scattered: Super Learner inner split (`cv-tmle.md:705-713`), covariate screening (`point-treatment-tmle.md:1235`), binned density (`longitudinal-tmle.md:791-826`), hazard learners (`continuous-time-survival.md:53-77`), EP learner (`conditional-effects.md:219`), rule learners (`point-treatment-tmle.md:1724`) | (e), PR 3 |

## 2. Scope by part

### Part (a): index and matrix hygiene (TR-EV-01, 02, 03, 10)

- `docs/technical-reference/method-evidence/index.md:15-23`. Replace the counting sentences with
  one sentence and a list: "These studies declare neither, so each has a page and no grid row:"
  followed by the five links, each with a clause on why (no property cell and no comparator; for
  the two adaptive TMLE studies, the R `atmle` pairing record is declared and not run). No count.
- `validation-grid.md:203-206`. Replace "The learned-rule boundary study has neither" with a link
  to that list in the index, so the grid does not repeat it.
- New test in `tests/unit/test_method_evidence.py`, beside
  `test_a_gated_off_grid_exception_is_still_one`: `test_the_index_lists_every_off_grid_study`.
  It reads the list's links from `method-evidence/index.md` and requires the set of linked pages
  to equal `{page of s for s in STUDIES if not _on_the_grid(s)}`. Mutation control on a copy
  (pattern of `test_the_matrix_policy_check_fails_on_a_mutated_label`): delete one link, add an
  on-grid study's link; each must fail.
- `ordinary-end-of-study-longitudinal-tmle.md:186`. Delete "`tests/e2e/test_ltmle_targeting_slow.py`
  asserts exactly which estimands survive, so the limitation is measured on every run". Keep "The
  targeting evidence in this row is the dynamic plan and the `targeting_necessity` cells". In the
  docstring at `tests/studies/canonical_ltmle.py:277-283`, replace the sentence that names the
  missing file with what the function is for (the untargeted plug-in that the `targeting_necessity`
  cells compare against, `canonical_ltmle.py:138-141`). That module's hash in the manifest is not
  gated (`CLAUDE.md`, "Tests and tooling"), so no provenance declaration is needed.
- Guard for the class of TR-EV-02: extend `tests/unit/test_documentation_links.py` with
  `test_every_cited_repository_path_exists`: every backticked `tests/<path>.<ext>` or
  `src/cleverly/<path>` in `DOCUMENTS` and in the docstrings of `SOURCES` must exist, with an
  explicit exemption map `{"docs/references.md": "cites paths inside external packages"}`. The
  count assertion (`checked > 1000`) is the negative control, as in
  `test_every_named_test_exists` (`test_documentation_links.py:419-450`).
- `point-treatment-survival.md:273`. Rewrite the row: "`survtmle`'s `bounds=` | paired in the
  [node-bounds study](survival-node-bounds.md), whose comparison with R `survtmle` 1.1.1 passes".
  `validation-grid.md:158` limitations cell: drop "comparator runs pending" and keep the other five
  limits, matching `survival-node-bounds.md` "Limits"; the cell then counts five declared limits
  or keeps six by naming the `survtmle` workaround, which is the page's first limit. The limits
  count test (`LIMIT_WORDS`, `test_method_evidence.py:3235`) checks the word against the page.
- `docs/technical-reference/index.md`, the matrix (TR-EV-10). Add the 28 links to their rows,
  each with its policy label (`test_the_implementation_matrix_names_each_study_s_publication_policy`,
  `test_method_evidence.py:4180`, fails an unlabelled registered link). Row 1 gains the ordinary
  (`canonical-point-treatment-tmle`), multi-arm, stratified and stratified-MSM studies; row 2 gains
  `canonical-point-treatment-tmle` (its grid row validates ATT and ATC) and `known-score-att`
  (already on row 3; a second link is fine). The DR-TMLE, collaborative, longitudinal, survival,
  cluster, interval and refutation rows take the rest. Keep each of the four mutation targets of
  `test_the_matrix_policy_check_fails_on_a_mutated_label` (`:4207-4232`) occurring exactly once.
- New test `test_the_matrix_links_every_registered_study`: every registered study page is linked
  from the matrix's evidence column at least once. With a mutation control on a copy (remove one
  link). This keeps TR-EV-10 from coming back with the next study.

### Part (b): pending-comparator accounting (TR-EV-04, 05)

- One list, in `docs/technical-reference/method-evidence/how-to-read.md`, new section
  `## Comparators that are declared and have not run`, placed before "Terms". Columns: study (link),
  declared comparator and pin, where it is declared (the record's `pending_reference`, or the page
  and a separate record), roadmap owner, what the study rests on meanwhile. Rows at `04640cd76`:

  | study | comparator | declared in | owner |
  | --- | --- | --- | --- |
  | `mtp-pricing-censored` | R `lmtp` 1.5.4 | record (`pending_reference`) | none named |
  | `longitudinal-incremental` | R `npcausal` 0.1.0 `ipsi()` at `56a5ac11` | record | none named |
  | `adaptive-iptw` | R `drtmle` 1.1.2 `adaptive_iptw` | record; ran in the registered `adaptive-iptw-pairing` study | done in the pairing study |
  | `eliminated-competing-events` | R `lmtp` with a composite censoring column | page; record `reference=None` | X91 |
  | `targeting-curves` | R `grf` `rank_average_treatment_effect` | page; record `reference=None` | X92 |
  | `ep-cate`, `ep-crr` | hte3 `Lrnr_cate_EP`, `Lrnr_crr_EP` at `eac64673` | page; record `reference=None` | none named |
  | `adaptive-tmle-trial`, `adaptive-tmle-selective` | R `atmle` at `8452808` | `COMPARATOR` in `tests/studies/adaptive_tmle_trial.py`, a separate unregistered pairing record | none named |

  "None named" links [Comparisons](roadmap.md#comparisons): a comparator run never blocks a
  method. The section says in one sentence that the record's `pending_reference` is what the grid
  label "Python property evidence, with comparator runs pending" reads, and a comparator declared
  only on a page carries no label.
- New test `test_every_pending_comparator_is_listed` in `test_method_evidence.py`: every record
  with `pending_reference` has a row whose study link is its page and whose comparator cell names
  the `pending_reference`; every row's study link is a registered page. The page-declared rows
  cannot be derived from the registry and are not gated (Q2). Mutation control: remove one record
  row from a copy.
- Link the section from `validation-grid.md:208-209` and from `method-evidence/index.md`'s reading
  table.
- TR-EV-04 prose, `method-evidence/adaptive-iptw.md`: keep the label where the tests require it
  (`:61` section, grid cell `:159`), and in the same sentence say that the label is this study's
  record and that the comparison ran in the [pairing study](adaptive-iptw-pairing.md), where every
  key with an agreement verdict passes. `:22` becomes "The R column states the design the
  [pairing study](adaptive-iptw-pairing.md) ran." `:339`, `:363`, `:383`: say "declared" rather
  than "pending" where the sentence is about the record, and point to the pairing study.
  `technical-reference/adaptive-iptw.md:340-344` and `index.md:55` already say this; leave them.
- No record or manifest change (Q1).

### Part (c): reader-facing wording (TR-EV-06, 07, 08)

- TR-EV-06. At each site in the re-check table, state the declared rule in the page's own words
  (what the study fixed before the run and why: cells, sizes, seeds, the red-cell route, the
  reason a floor or a size was chosen), and drop the plan id, the plans-repo name and path, and
  the decision date and person. "Declared before the run" is the fact a statistician needs; who
  decided and when is project history. Where the page uses the plans-repo file as evidence
  (`dr-tmle-foldwise.md:165`, `omitted-variable-bound-plugin-standard-error.md:522`,
  `longitudinal-tmle.md:3559,3615,3672`), say what the diagnosis found and that it is not in this
  repository, or drop the claim if it is not needed; never cite a path a reader cannot open.
  `red-cells.md:25` is typed prose above the first `<!-- generated: ... -->` sentinel (`:115`), so
  it is edited by hand: "accepted by a named exception" stays, the person and date go.
- TR-EV-07. Rule: the H1 of a study page is its record's `name` in sentence case. Change the H1 of
  the 46 pages that differ, and the record's `anchor` to the new H1's slug in each study module
  (`pipe_table(section=...)` and `_section` match the H1 by its anchor,
  `tests/documents.py:144-168`). File names stay, so links to the files hold; run the link test to
  catch any `#old-anchor` fragment. Where the record name itself is internal or a dataset label,
  change the record name and its grid cell too: `drtmle_foldwise_n1500.py:211` becomes
  "DR-TMLE fold-wise default at n = 1,500 on the binary paper law" (`validation-grid.md:63`; this
  study holds no red-cell row, so `red-cells.md` is not regenerated). Spell out MTP in the four
  `mtp-*` titles by taking the record names ("modified treatment policies at declared
  boundaries", "tuned caps and their population and fold-average targets", "policy-weighted
  variance for heavy density ratios"). `mtp-pricing`'s record name "boundary-binding price plans
  over follow-up lengths" stays as the title; renaming it would need `red-cells.md` regenerated
  (`red_cells.py:1471`) for a small gain. The manifest's `study` string keeps the old name, which
  no test reads, and describes the run.
- New test `test_each_study_page_is_titled_by_its_record_name`: the page's first `# ` heading,
  case-folded, equals `study.name` case-folded. Mutation control: a copy with one H1 changed.
- TR-EV-08. On the 10 pages, delete the "Status of this page" sentence. Keep, in the first
  paragraph, the publication policy and whether a comparator exists (which the page already
  states in that paragraph), and drop hand-typed counts that the generated blocks carry.

### Part (d): navigation by family (TR-EV-09)

**Source of the family.** The captioned toctrees in `method-evidence/index.md` are the one source.
No `family` field is added to `StudyRecord`: a field would put a documentation grouping into every
study module and would not remove the need to check the toctree. The grid's family cell is
checked against the toctree that holds the study's page.

**index.md.** One uncaptioned toctree with `validation-grid`, `how-to-read`, `red-cells`, then one
toctree per family with `:caption:` and `:maxdepth: 1` (titles only; at `:maxdepth: 2` the index
expands every page's sections). The families follow the order of the technical-reference toctree.
Proposed placement, all 175 pages placed once (script in section 0; counts in brackets):

| family (caption) | pages |
| --- | --- |
| Point-treatment TMLE [15] | ordinary, weighted, learned-weighted, multi-arm, stratified, stratified identity MSM, missing-outcome (3), CDE, point MSM, deterministic regimes, known mechanism, known-score ATT, known mechanism with sample weights |
| Cross-fitting and CV-TMLE [8] | stacked, fold-evaluated, fold-evaluated strata, fold-targeted, repeated (point and longitudinal), stacked missing-outcome (2) |
| Clustered data [9] | `clustered-*`, `few-cluster-*` |
| Collaborative TMLE [11] | selector, outcome-adaptive and per-arm C-TMLE pages, sequences, derivative |
| DR-TMLE [12] | `canonical-dr-tmle`, multi-arm, stratified, missing-outcome (3), known mechanism, fold-wise (4), one inconsistent nuisance |
| Adaptive IPTW and adaptive TMLE [4] | `adaptive-iptw`, `adaptive-iptw-pairing`, `adaptive-tmle-trial`, `adaptive-tmle-selective` |
| Policies, incremental interventions and dose-response [18] | stochastic regimes, point and longitudinal MTPs, `mtp-*`, density tails, vector MTP, incremental (point, stratified, longitudinal, dropout, categorical), dose-response (2) |
| Learned rules, conditional effects and scores [27] | `learned-rule-*`, `learned-regimen-ltmle`, projections (4), EP (3), targeting curves, score assessment (2) |
| Longitudinal TMLE, SDR and baselines [21] | end-of-study (ordinary, weighted, categorical, stochastic, cross-fitted x3), SDR, longitudinal MSM (2), known node mechanisms, sequential baselines, structural nested mean, parametric g-formula, repeated outcomes (3), long horizon (3), boundary node |
| Survival and competing risks [24] | point-treatment survival pages, survival-curve and competing-risk LTMLE (4), `hazard-*`, continuous-time (4), eliminated and separable effects, survival C-TMLE and DR-TMLE, node bounds |
| Targeting and fitting options [8] | `option-*`, `isotonic-binding` |
| Intervals, bands and the bootstrap [6] | small-sample and asymmetric Wald, default bands, band t reference (2), full-refit bootstrap |
| Sensitivity analysis and refutation [12] | bound standard errors and limit coverage (5), missingness tilt, calibration-slope warning, refuters (5) |

Placement rule, written in `method-benchmarking.md` "Adding a method row" as a new step: a study
goes under its estimator's family (C-TMLE, DR-TMLE, adaptive IPTW or TMLE); otherwise under its
data structure (survival before longitudinal before point treatment); a cross-cutting family
(clusters, cross-fitting, options, intervals, sensitivity) takes a study whose subject is that
option itself. The implementer may move a page between families when the page's subject says so;
the test fixes only that each page is placed once.

**Grid.** Add a first column `family` to `validation-grid.md` and sort the 170 rows by family in
the caption order (registry order inside a family). `GRID_COLUMNS` (`test_method_evidence.py:3209`)
gains `"family"` first; `_grid()` keys rows by `method in \`cleverly\`` and is unchanged. The
grid script reads the first cell as the row's label: `docs/_static/custom.js:365`
(`row.cells[0].textContent`) feeds the "Studies" sidebar and the row ids. Change it to the cell
under the header `method in cleverly`, found from the `headers` array it already builds
(`custom.js:165-167`), and move the bold rule in `docs/_static/custom.css:150`
(`td:first-child`) to that column. Update the grid's opening paragraph (`validation-grid.md:3-6`,
"Read a row left to right") and `method-benchmarking.md:696-697` ("the name the validation grid's
first cell must carry" becomes the method cell).

**Test** `TestTheStudyPagesArePlacedByFamily` in `test_method_evidence.py`:

1. The first toctree of `method-evidence/index.md` holds exactly `validation-grid`, `how-to-read`,
   `red-cells` and has no caption.
2. Every other toctree has a non-empty `:caption:`, and no two captions repeat.
3. Each registered study's page appears in exactly one captioned toctree, and every entry of a
   captioned toctree is a registered study page.
4. For each grid row, the `family` cell equals the caption of the toctree that holds that study's
   page.
5. The grid rows are grouped: the families appear in caption order, each in one contiguous block.

Mutation controls on copies: a page listed twice, a page left out, a toctree without a caption, a
grid row with another family, two blocks of one family. Each must fail. The toctree reader is a
small regex over ```` ```{toctree} ```` fences; put it in `tests/documents.py` beside
`pipe_table` only if a second caller appears, otherwise keep it in the test module.

Sphinx already warns on a page in no toctree (and `-W` fails the build); the test adds the
"exactly once", the caption and the grid tie.

### Part (e): the nuisance-learner page (TR-EV-12)

**File and place.** `docs/technical-reference/nuisance-learners.md`, title "Nuisance learners", in
the `docs/technical-reference/index.md` toctree right after `cv-tmle` (cross-fitting decides which
rows a learner sees; the learner page follows it). Add a matrix row "Nuisance learners: Super
Learner, default library, GLM, parametric and L1 logistic learners, binned density, classifier
ratio, covariate screen", with the modules under `src/cleverly/learners/`, external provenance
(R `SuperLearner` method names, `glmnet` objective, R `glm`, R `tmle` `prescreenW.g`), and the
evidence links with policy labels. Add a row to `docs/README.md`'s source map (`README.md:26` is
the CV-TMLE row; put it after). Add the page to the `"nuisance learners"` area's `pages` in
`tests/docs_map.py:291-296`, so a learner change routes to it. In `docs/roadmap.md`, X94's
evidence column may link the page (X94 builds on it); that is the only roadmap edit besides
X117's own removal at delivery.

**Content.** The page owns what no other page states and links the sections that already own a
learner's construction, so nothing is restated in two places
([Facts a reader page borrows](writing-for-readers.md) applies to the owner pages in the same
spirit). Sections:

1. *What a learner is asked for.* The estimator-object contract: any scikit-learn estimator with
   `fit` and `predict` or `predict_proba`; names are refused (`library.py:_validate_learner`,
   `tests/unit/test_learner_object_contract.py`). Seeding: an unseeded candidate takes the
   ensemble's seed (`super_learner.py:356-362`; `tests/unit/test_learner_seeding.py`). Which rows
   each fit sees is the cross-fitting page's subject; link [CV-TMLE](cv-tmle.md).
2. *Super Learner.* Construction from `super_learner.py:1-36,170-240,330-420`: library fitted on
   inner folds (stratified on a binary target, grouped by cluster codes), out-of-fold predictions,
   risk per candidate (squared error or log-likelihood with predictions clipped to
   `[1e-9, 1 - 1e-9]`), meta-learners `cc_ls` (simplex least squares), `nnloglik`, `nnls` (R's
   normalized heuristic), `discrete`; `auto` picks `nnloglik` for a binary target and `cc_ls`
   otherwise; fallbacks `cc_ls` to `discrete` and `nnloglik` to `cc_ls`; failing candidates are
   dropped with a warning and all failing raises `DataError`; a target with more than two levels
   is fitted one-vs-rest and normalized, a modelling choice with no oracle result
   (`super_learner.py:_fit_one_vs_rest`). Theory: the oracle result for the simplex minimizer
   under bounded loss (van der Laan, Polley and Hubbard 2007; Polley 2010, Theorem 1, squared
   error), with what it does not cover: `nnls`, the one-vs-rest normalization, and the stratified
   and grouped inner split, for which the package makes no oracle claim (`cv-tmle.md:705-713`
   says this; link it, do not restate).
3. *The default library.* `library.py:default_library`: histogram gradient boosting (200
   iterations, rate 0.05, 15 leaves, 20 per leaf, no early stopping), a random forest (300 trees,
   10 per leaf), and an L1 logistic regression with eight penalties on a log grid and 5-fold
   log-loss selection (classification) or `LassoCV` (regression), each after standardization. A
   table of the three candidates by task. Say that the settings are fixed defaults, not tuned to
   any law.
4. *Parametric learners whose score the package stacks.* `GLM` (`glm.py:1-31`: unpenalized
   canonical-link MLE, binomial including the quasi-binomial fractional target, multinomial
   baseline-category, Gaussian; interactions; aliasing as R's `glm`), and where its score feeds a
   stacked interval (link [sequential baselines](sequential-baselines.md) and
   [parametric g-formula](parametric-gformula.md)). `ParametricOutcome` and `ParametricMechanism`
   (`parametric.py:1-17`: fixed feature vocabulary, Newton on equilibrated columns, refusal below
   `MIN_RECIPROCAL_CONDITION`), used by the per-arm outcome-adaptive C-TMLE; link
   [collaborative TMLE](collaborative-tmle.md). The L1 logistic path (`_l1_logistic.py:1-37`:
   the `glmnet` binomial and ungrouped multinomial objective, proximal Newton on a working set,
   KKT residual at most `1e-10`), used by `strategy="lasso"`.
5. *Learners built from classifiers.* The binned conditional density and the classifier density
   ratio: two sentences each and a link to the owning sections (`longitudinal-tmle.md` "The density
   route" and the density-grid paragraphs at `:791-826`;
   [modified treatment policies](point-treatment-tmle.md#modified-treatment-policies) for the
   classifier ratio). Own here only what those sections leave out: the ratio guard at
   `1 - 1e-12` is a division guard, not a truncation (`density_ratio.py`), and folds split units,
   never stacked rows.
6. *The covariate screen* and *hazard learners*: one sentence each and a link to
   [covariate screening](point-treatment-tmle.md#covariate-screening) and
   [hazard learners](continuous-time-survival.md#hazard-learners). Rule learners and the EP
   learner: links to their sections.
7. *The checks that exist.* A table: check, what it establishes, test or study. Unit tests cited
   as `tests/...py::Name`, so `test_every_named_test_exists` gates each name:
   `test_learners.py::TestSuperLearner` (simplex weights, discrete selection by CV risk, cluster
   integrity of the inner folds, dropped candidates),
   `test_super_learner_refit_and_simplex.py::TestTheSimplexLeastSquaresMetaLearner` (`cc_ls`
   is the simplex minimizer by brute force; normalized `nnls` is not, on a two-point law),
   `test_super_learner_refit_and_simplex.py::TestARefitReplacesTheEarlierFit`,
   `test_learners.py::TestLibrary`, `test_learner_seeding.py`, `test_glm.py` (MLE equality,
   finite-difference Jacobian and information, aliasing), `test_parametric_learners.py`,
   `test_l1_solver.py::TestContract` (against a frozen reference solver, with mutation controls),
   `test_density.py`, `test_density_reconstruction.py`, `test_density_bins_consistency.py` (tail
   error falls with `n` under the default bin count; three mutations fail it),
   `test_density_ratio_vector.py`, `test_outcome_screen.py` (witnesses with mutation controls),
   `test_crossfit_leakage.py`. Studies that measure an estimator with a learner as the varied
   input: [few-cluster intervals with the default learner library](method-evidence/few-cluster-adaptive-learners.md)
   (the default library at 10 to 40 clusters), [density tails](method-evidence/mtp-density-tails.md)
   (both density-ratio routes), [learned weighted point-treatment TMLE](method-evidence/learned-weighted-point-treatment-tmle.md)
   (learner-weight necessity), [rule learners](method-evidence/learned-rule-learners.md). The
   deterministic diagnostic [nuisance model quality](validation-methods.md) reports loss and
   calibration of a fit and makes no repeated-sampling claim.
8. *What none of them establishes.* In the strongest true form, once each: (i) no check shows that
   a learner meets the rate the influence-curve interval needs on a user's law, that the product
   of the outcome and treatment errors is $o_P(n^{-1/2})$ (each at $o_P(n^{-1/4})$ suffices); the
   interval assumes it; (ii) an in-sample fit with a data-adaptive learner also needs a Donsker
   condition, which cross-fitting removes, and such fits read experimental (link the
   [inference status table](inference.md)); (iii) no oracle result covers `nnls`, the one-vs-rest
   normalization, or the stratified and grouped inner split; (iv) the convergence rate of the
   corrected density reading is the package's own argument, measured by the witnesses and the
   density-tails study, not a published theorem (`density.py` module docstring); (v) the studies
   measure the estimator on their laws with their learners; they do not certify a learner, and a
   learner outside the measured configurations reads experimental (borrow from
   `_support_rows.py` through the study pages, do not list rows). Close with the double-robustness
   statement in its exact form: consistency of the point estimate needs one of the two models
   consistent; the interval needs the rate condition above.

Every statistical sentence cites its source, a test, a study, or the condition it needs. The
references are in `docs/references.md` ("Targeted learning, in general": Polley 2010 at `:228`;
Díaz Muñoz and van der Laan 2011 at `:715`; screening sources under
"Treatment-model covariate screening"). The page has no runnable example; it is a reference page.

## 3. Code and test files touched

| PR | file | change |
| --- | --- | --- |
| 1 | `docs/technical-reference/method-evidence/index.md` | off-grid list; link to the pending-comparator list |
| 1 | `docs/technical-reference/method-evidence/validation-grid.md` | `:63` RM18 name, `:158` limits, `:203-209` off-grid and pending sentences |
| 1 | `docs/technical-reference/method-evidence/how-to-read.md` | new section on declared comparators |
| 1 | about 55 study pages under `method-evidence/` | TR-EV-02, 03, 04, 06, 07 (46 H1s), 08 |
| 1 | `docs/technical-reference/index.md` | 28 matrix links |
| 1 | `docs/technical-reference/{longitudinal-tmle,conditional-effects,adaptive-tmle}.md` | TR-EV-06 sites, if Q3 says yes |
| 1 | `docs/development/method-benchmarking.md` | "Adding a method row": list an off-grid study in the index; title the page by the record name |
| 1 | `tests/studies/*.py` (about 46 modules) | `anchor=` to the new H1 slug; `drtmle_foldwise_n1500.py:211` name |
| 1 | `tests/studies/canonical_ltmle.py:277-283` | docstring |
| 1 | `tests/unit/test_method_evidence.py` | off-grid list, matrix completeness, pending list and H1 tests, with mutation controls |
| 1 | `tests/unit/test_documentation_links.py` | cited repository paths exist |
| 1 | `tests/prose-report.md` | ledger refresh |
| 2 | `docs/technical-reference/method-evidence/index.md` | captioned toctrees |
| 2 | `docs/technical-reference/method-evidence/validation-grid.md` | `family` column, rows grouped |
| 2 | `docs/_static/custom.js`, `docs/_static/custom.css` | row label and bold column by header |
| 2 | `docs/development/method-benchmarking.md` | placement step; "method cell" wording |
| 2 | `tests/unit/test_method_evidence.py` | `GRID_COLUMNS`; `TestTheStudyPagesArePlacedByFamily` |
| 2 | `tests/prose-report.md` | ledger refresh |
| 3 | `docs/technical-reference/nuisance-learners.md` | new page |
| 3 | `docs/technical-reference/index.md` | toctree entry, matrix row |
| 3 | `docs/README.md` | source-map row |
| 3 | `tests/docs_map.py` | the page joins the `"nuisance learners"` area |
| 3 | `docs/roadmap.md`, `docs/roadmap-delivered.md` | X117 leaves the roadmap and joins delivered; X94 links the page |
| 3 | `tests/prose-report.md` | ledger refresh |

No file under `src/cleverly/` changes, so `docs_impact` should route nothing gating. Changes to
`tests/unit/test_documentation_*.py` and `tests/docs_map.py` are see-only areas
(`docs_map.py:670`, `:708-712`). `tests/studies/` and `tests/unit/test_method_evidence.py` are
out of the map's scope (`docs_map.py:60-80`).

## 4. PRs and order

Three PRs, not five. Parts (a), (b) and (c) are each small, and all three edit the same files
(`method-evidence/index.md`, `validation-grid.md`, the adaptive and survival study pages, the
matrix, `method-benchmarking.md`). Splitting them would make three PRs conflict on the same lines.

1. **PR 1, evidence-page hygiene: parts (a), (b), (c).** First, because (d) rewrites every grid
   row and the whole index toctree: the small edits to grid cells, the RM18 grid name and the H1s
   land before the grid is reordered, and (d) places pages under their final titles.
2. **PR 2, navigation by family: part (d).** After PR 1 merges. It touches every grid row and the
   index toctree, so no other open PR should edit `validation-grid.md` or `method-evidence/index.md`
   while it is open.
3. **PR 3, the nuisance-learner page: part (e).** After PR 1, because both edit the matrix in
   `docs/technical-reference/index.md`. It may run beside PR 2: their files are disjoint except
   `tests/prose-report.md`, which the second to merge regenerates with `--update` after syncing.
   PR 3 is the row's last merge and carries the roadmap removal of X117; if PR 2 merges last
   instead, PR 2 carries it.

Each PR follows `guide/process.md`: plan review, implementation on the branch, implementation
review, docs review (step 6), then the PR. No study runs.

## 5. Checks per PR

All commands from the cleverly-tmle root with `.venv/bin/python`.

| check | PR 1 | PR 2 | PR 3 |
| --- | --- | --- | --- |
| `python -m tests.prose`, judge every finding, `python -m tests.prose --update`, `accepted: <reason>` for each kept finding in `tests/prose-report.md` | yes | yes | yes |
| `nox -s docs` (Sphinx `-W --keep-going`) | yes | yes; also open the built grid and index to see the captions, the family column, the "Studies" sidebar labels and row ids | yes |
| `pytest -q tests/unit/test_documentation_links.py` (relative links, heading anchors, named tests, the new path test) | yes | yes | yes |
| `pytest -q tests/unit/test_method_evidence.py` (grid, matrix policy labels, pending label, sections by anchor, the new tests) | yes | yes | yes (matrix) |
| `pytest -q tests/unit/test_documentation_prose.py` (ledger is judged and fresh) | yes | yes | yes |
| `pytest -q tests/unit/test_docs_map.py` | yes | yes | yes (new page reachable) |
| `pytest -q tests/unit/test_study_provenance.py tests/unit/test_comparator_pending.py` | yes (study modules touched) | no | no |
| `pytest -q tests/unit/test_roadmap_layout.py` | no | if it carries the removal | yes |
| `ruff format .`, `ruff check .`, `mypy` (pinned in the `dev` extra) | yes | yes | yes |
| fast suite `pytest -q -n auto --dist loadgroup` | yes | yes | yes |
| `git fetch origin main` then `python -m tests.docs_impact --worktree --body-file body.md`; waive with a true `Docs-waiver:` line only what needs nothing | yes | yes | yes |
| reader review | no: technical reference and contributor pages only | no | no (statistician page; the statistician persona review needs the maintainer's go, `writing-for-readers.md`) |

## 6. Open questions

**Q1. TR-EV-04: clear the adaptive-IPTW record's `pending_reference`?** The record must match its
manifest (`manifest.py:comparator_findings`), the manifest records what the run declared, and a
regeneration for a result-neutral change is against `CLAUDE.md`. *Recommendation:* keep the
record as it is, as the comment at `canonical_adaptive_iptw.py:60-64` already decides, and fix the
prose in PR 1 so every "pending" on the study page says it is the gate study's record and points
to the pairing study's passing comparison. The record clears at the study's next
result-determining regeneration. No in-row code or record change.

**Q2. Should a test gate the page-declared pending comparators (ep-cate, ep-crr, eliminated
events, targeting curves, atmle)?** They have no registry field. A test would need a new record
field (`declared_comparator`) on five studies or a prose match. *Recommendation:* gate only the
registry half in PR 1 (every `pending_reference` is listed); leave the page-declared rows
ungated. A new record field is a registry design change outside a docs row.

**Q3. Fix the TR-EV-06 class on method pages outside `method-evidence/`**
(`longitudinal-tmle.md:3559,3615,3672`, `conditional-effects.md:1079,1153`,
`adaptive-tmle.md:433-434`)? They belong to X116's pages, and X116 is still open for its part (c)
bootstrap sentences on the continuous-time pages. *Recommendation:* yes, in PR 1. The sites are
one class of finding, X116's remaining work does not touch these lines, and a message to the X116
thread avoids a duplicate edit.

**Q4. Roadmap owners for the comparators with none (lmtp censored, npcausal, hte3 EP, atmle).**
*Recommendation:* do not open roadmap items. The roadmap says a comparator run never blocks a
method (`docs/roadmap.md:322-334`); the list says "none named" and links that rule. Open one only
if the maintainer wants those runs scheduled.

**Q5. TR-EV-07 scope: align all 46 H1s with the record names, or only the three classes the review
named?** *Recommendation:* all 46, with the H1 test. The narrow fix leaves 35 titles that can drift
again and gives the test nothing to hold. Cost: one H1 and one `anchor=` per study, no result
change.

**Q6. Family as the grid's first column, or a heading per family?** A table per family would break
`pipe_table` (it reads the first table with the header) and the grid script (one table). *Recommendation:*
a first `family` column, rows grouped, with the two small script and CSS edits in PR 2. The
alternative of a second column needs no script edit but puts the grouping behind the name a
reader scans first.

**Q7. Should the nuisance-learner page get a test of its own (for example, every class in
`cleverly.learners.__all__` named on it)?** *Recommendation:* no. `docs_impact` already fails an
added public name no page mentions, the `tests/...py::Name` citations are gated by
`test_every_named_test_exists`, and the docs-map entry routes every learner change to the page.

## Decisions (thread, 2026-11-26)

Q1 to Q7 are taken as recommended. For Q3, the X116 thread is told which method-page sites PR 1 edits.

# X117 plan review

Reviewer: independent plan review, 2026-11-26. Plan: `rows/X117/plan.md` Rev 1 with its Decisions
section. Code: cleverly-tmle `x117-plan` at `04640cd76`; `origin/main` has since moved to
`8baf7bb66` (#811, #812), and both commits are checked where they matter. Every count below comes
from scripts run with `.venv/bin/python` against the registry and the pages. No file in
cleverly-tmle was edited.

## Verdict: revise

The re-check is accurate and the shape of the row (three PRs, families from captioned toctrees, no
`family` field, no record change for TR-EV-04) is sound. One test as specified cannot pass on main
without touching a gated reference hash. Five majors need a plan change before implementation:
the ledger declarations for the in-row study-module edits, the TR-EV-06 sweep, the TR-EV-02 fix,
two claims on the nuisance-learner page, and two live branches that collide with PR 1 and PR 2.
None of them needs a redesign.

## 1. Counts re-verified

| claim | plan | mine | note |
| --- | --- | --- | --- |
| registered studies | 175 | 175 | `registered()` |
| `.md` files in `method-evidence/` | 179 | 179 | 175 study pages + 4 reading pages, no orphan |
| toctree entries | 178 | 178 | one toctree, all distinct |
| off grid | 5 | 5 | same five slugs |
| grid rows | 170 | 170 | 171 table lines incl. header; 171 distinct study links because one row links a second study |
| matrix-linked study pages / unlinked | 147 / 28 | 147 / 28 | same 28 slugs |
| H1 differs from `StudyRecord.name` (case-folded) | 46 | 46 | for all 46 the current `anchor` equals the slug of the current H1, so every one needs an `anchor=` edit |
| "**Status of this page.**" | 10 | 10 | same ten pages |
| `pending_reference` records | 3 | 3 | same three |
| family table sum | 175 | 175 | each family count checks against the toctree list |

The 46 H1 changes touch 46 distinct modules, one record each. With `drtmle_foldwise_n1500.py`
(name and anchor) and `canonical_ltmle.py` (docstring), PR 1 edits 48 study modules.

## Blockers

### B1. `test_every_cited_repository_path_exists` fails on main, and the only fix moves a gated hash

The plan scans backticked paths in `DOCUMENTS` and in the docstrings of `SOURCES`, which is every
`src/**/*.py` and `tests/**/*.py` (`test_documentation_links.py:50-55`). My scan of that set
(3,099 matches) finds dangling paths the plan's docs-only scan did not see:

- `tests/canonical/parametric_gformula_study/run_pygformula.py:16` cites
  `tests/studies/parametric_gformula_fixtures.py`, which does not exist (the module is
  `tests/canonical/parametric_gformula_study/fixtures.py`).
- `tests/e2e/test_ltmle.py:716` cites `tests/e2e/test_coverage_slow.py`, which does not exist.
- `tests/unit/test_registry.py` writes the placeholder `tests/...py`, and
  `docs/architecture-invariants.md` writes `tests/parallel.available_cores(`, a dotted name the
  `tests/<path>.<ext>` pattern reads as a file.
- 12 placeholder or glob paths (`tests/canonical/<study>/band_rerun/`,
  `tests/discrete_law*.py`, `{replicates,property-replicates}.parquet`, and others).

`run_pygformula.py` is a gated reference source. `pygformula-run.json` records its sha256
(`e51770b6...`, equal to the file today), and
`tests/unit/test_parametric_gformula_comparator.py::test_the_committed_run_record_matches_the_committed_files`
asserts strict equality with no ledger route. Correcting that docstring therefore fails the fast
tier until the pygformula comparison is rerun, which is a regeneration for a result-neutral edit.

**Fix.** Pick one:

- Scope the test to `DOCUMENTS` only (the TR-EV-02 class is a reader page citing a missing test),
  and fix the `canonical_ltmle.py` and `test_ltmle.py` docstrings by hand.
- Or keep docstrings in scope, but exempt every gated reference source by rule (any file named in
  a manifest's `reference_sha256` or a committed run record's `sources_sha256`), with the reason
  "gated reference source; corrected at its next regeneration". Then skip placeholders
  (`<`, `*`, `{`, `...`) explicitly, and match a file extension from a closed list, not `\.\w+`.

Either way, the plan has to list the extra sites and the negative control (`checked > N`) has to be
set from the scope it picks.

## Majors

### M1. The 48 module edits and the RM18 rename need ledger rows, and four existing rows go stale

The plan says no provenance declaration is needed because `study_module_sha256` is not gated. That
is true for the gate. It skips the convention the same ledger sets for these hashes. The plan also
says `provenance-revisions.md` "covers reference-source hashes only (`:1-27`)", and that is wrong:
the file has 25 sections, including the ones below.

- "Study module edits after a run" (`provenance-revisions.md:176-183`): "A result-neutral edit to
  such a module therefore fails nothing. Record the edit in the table below." Rows already
  record `anchor` edits of exactly this kind (`:271`, `:274` for `band-t-reference`).
- Four existing rows in that table carry a `current` hash equal to a module PR 1 edits today:
  `:271` and `:274` (`tests/studies/band_t_reference.py`), `:275`
  (`tests/studies/band_t_reference_held_out.py`), and `:301`
  (`tests/studies/canonical_hazard_time_varying.py`). After PR 1 those rows state a false
  `current` hash. No test parses the table, so nothing fails, which is the reason to plan it.
- "Descriptive manifest text" (`:158-167`) is where a manifest string that no computation reads
  is declared when the module corrects it. The RM18 rename makes
  `tests/canonical/drtmle_foldwise_n1500/manifest.json` `"study"` differ from `record.name`
  (`manifest.py:345` writes it). The plan says "no test reads it", which is true. It still
  belongs in that table.

None of this forces a regeneration. I checked every place an edited module's bytes or the record
fields could be read:

- `manifest.py:343-397` writes `name` as `"study"` and never writes `anchor`.
- `comparator_findings` reads neither field.
- The only Python reference sources in `reference_sha256` are the EconML and zEpid runners.
- `harness_fixture/smoke.py` `INPUTS` lists R files only.
- The band-rerun, seed-repair and targeted-refit JSONs that name these modules already record
  older hashes than the files have today, so nothing compares them with the working tree.
- `red-cells.md` holds no `dr-tmle-foldwise-n1500` row, so it is not regenerated.

**Fix.** Add to PR 1: one ledger row (or one short section, as "Registration edits after ..."
does) for the 48 module edits with the judgement "result-neutral: `anchor` renamed to the
retitled page heading / docstring only; no draw, fit, seed, cell or verdict reads it". Update the
`current` column of `:271`, `:274`, `:275` and `:301`, and add a "Descriptive manifest text" row
for the `drtmle-foldwise-n1500` `study` string. Replace the section 0 and TR-EV-04 sentences that
describe the file as reference-only.

### M2. The TR-EV-06 site list is incomplete, and the base moved under it

The plan's regex needs `plan X\d+` and misses the more common order "X11 plan". A sweep with
`X[0-9]+ plan\b|P1 plan|decision E[0-9]|design review's rev|plans repository` over `docs/` finds
these sites the plan does not list:

- `learned-regimen-ltmle.md:40`, `learned-rule-arms.md:57-58`, `learned-rule-compositions.md:54`,
  `learned-rule-contrast.md:55-56`, `learned-rule-contrast-comparators.md:55`,
  `learned-rule-in-sample.md:47`, `learned-rule-intermediate.md:44`,
  `learned-rule-optimal-compositions.md:72`, `learned-rule-optimal-value.md:62,156,268`,
  `learned-rule-split-mean.md:41`, `learned-rule-stacked.md:53` ("the X11 plan", "decision E2")
- `outcome-adaptive-per-arm-c-tmle-parametric.md:205`, `-parametric-crossfit.md:214`,
  `-parametric-extensions.md:261` ("The plan is the X58 plan, section ...")
- `refuter-calibration-longitudinal.md:42`, `refuter-calibration-point.md:43` ("The X82 plan
  fixed ..."), and on a method page, `validation-methods.md:3685,3702` ("X82 plan 5.5.1")
- `conditional-projection.md:30`, `projection-compositions.md:30` ("in the P1 plan"),
  `score-assessment.md:49` ("the design review's rev 2.2")
- `omitted-variable-bound-plugin-standard-error.md:19` ("**Status: run.** The declared run
  finished at co[mmit] ...", the TR-EV-08 class in another form)
- Weaker cases that name a private plan without an id: `hazard-multinode.md:46` ("The plan asked
  for five nodes"), `clustered-unequal-cv-tmle.md:15`, `learned-rule-ep.md:71`,
  `observational-missing-data-dr-tmle.md:196`, `omitted-variable-bound-standard-error.md:58,134`,
  `projection-evidence.md:29`, `categorical-incremental.md:151`, `conditional-effects.md:962,1082`
- `adaptive-tmle.md:522` ("accepted by named exception on 2026-11-10"), beside the `:433-434`
  site the plan has

That is about 30 more sites on about 25 pages. Separately, #812 (x116-b2, merged after the plan's
base) has already removed the three `longitudinal-tmle.md` plans-repository citations
(`:3559,3615,3672` at the base). At `8baf7bb66` that file has no hit, so those Q3 sites are gone.
`docs/examples/interventions.ipynb:1554` ("the project's plans repository") is a data-scientist
notebook outside this row and should go to its owner.

**Fix.** Rebase the plan on current main and rerun a broader sweep. Decide the rule for the weak
"the plan's ..." cases: the phrase is acceptable when it means the study's own declaration, and
not when it points at a private document. Add a guard so the class does not return: a test in
`test_documentation_links.py` or a `tests.prose` rule that fails on
`X\d+ plan|X\d+(-[A-Z]+)?-plan\.md|plans repository|P1 plan|plan amendment|repo owner`, with a
mutation control on a copy. Without it the sweep is a one-off, which the plan rejects as an
approach in TR-EV-10 and Q5.

### M3. The TR-EV-02 fix keeps an unsupported claim and writes a false docstring

- The plan keeps the limitation's claim ("A plug-in built from the same two regressions with no
  fluctuation ... still clears both acceptance gates on `ey_regimen[never]`, ... Only the two
  estimands carrying the dynamic rule separate it",
  `ordinary-end-of-study-longitudinal-tmle.md:186`). It deletes only the citation of the missing
  test, but that test was the claim's evidence. `canonical_ltmle.untargeted` is never called:
  grep finds `law.untargeted` only in other study laws and no caller of
  `tests.studies.canonical_ltmle.untargeted`.
- The proposed docstring says the function is "the untargeted plug-in that the
  `targeting_necessity` cells compare against (`canonical_ltmle.py:138-141`)". Those lines only
  declare the cell names. The cells are computed by `tests/studies/ltmle_properties.py:230`
  (`def untargeted(frame, label, configuration)`, used at `:300-306`), a different function. The
  new docstring would be false.

**Fix.** Either cite a committed artifact that shows the paired gates passing for the unfluctuated
plug-in, or cut the sentence back to what the `targeting_necessity` cells show. For the docstring,
say the function is unused, or delete it (result-neutral, never called) and record it under M1.

### M4. Two statements planned for the nuisance-learner page overclaim

Section 8 (ii) says an in-sample fit with a data-adaptive learner "read[s] experimental". Section
8 (v) says "a learner outside the measured configurations reads experimental". The code applies
both rules only to clustered fits on the `t` tier.

- `_support.adaptive_nuisance_shortfall` (`_support.py:1895-1933`) returns `None` unless
  `key.dependence == "t"`.
- `_adaptive_qualifiers` (`:779-790`) adds the qualifiers only on that tier, and the constant's
  comment says so (`:624-628`, "a clustered fit on the `t` tier").
- `inference.md:611-623` states the rule inside the few-cluster section.

An unclustered in-sample fit with the default library keeps its support row's label. The Donsker
gap is real theory (`cv-tmle.md:5-16`), but the label claim is wrong.

**Fix.** State the condition, the Donsker class or cross-fitting, as theory. State that the package
marks in-sample adaptive fits experimental only when they are clustered on the `t` tier, linking
`inference.md#clusters`. State that cross-fitting is the default (`cv-tmle.md:17`, ten outer
folds). Rewrite (v) the same way, or drop it.

### M5. Two live branches collide with PR 1 and PR 2

`git branch -r` shows no X116 branch: x116-b, -c, -d and -b2 are merged (#808 to #810, #812). The
only open PR is #813 (`claude/x112-g-remaining`: roadmap, delivered page, three user-guide
pages), which conflicts with PR 3's roadmap edit only. Two unmerged branches pushed this week hit
the row's files:

- `claude/p1-pr4b` (6 ahead, 2026-11-25, "ep-hte3: declare the comparison") edits
  `method-evidence/ep-cate.md`, `ep-crr.md`, `validation-grid.md`, `conditional-effects.md`,
  `provenance-revisions.md` and `method-benchmarking.md`. Those are the TR-EV-05 rows for hte3,
  the TR-EV-06 sites `ep-cate.md:40` and `ep-crr.md:38`, the Q3 sites in
  `conditional-effects.md`, the grid that PR 2 rewrites, and the ledger M1 adds to. When it
  registers the hte3 comparison, ep-cate and ep-crr leave the plan's page-declared pending table.
- `claude/x6-part-e2` (31 ahead, active 2026-11-26) adds
  `method-evidence/continuous-time-longitudinal.md`, a new technical-reference page, a matrix row
  in `technical-reference/index.md`, and a roadmap edit. At registration that is a 176th study.
  It needs a family caption, a grid row in the family order and a matrix link, and the PR 1 tests
  (matrix completeness, H1 rule) will hold it to all three.

X116 itself is still on the roadmap (`roadmap.md:674`). Its parts (a), (c) and (d) cover
`point-treatment-tmle.md` (the `#covariate-screening` and `#modified-treatment-policies` anchors
PR 3 links), `continuous-time-survival.md` (the `#hazard-learners` anchor PR 3 links), and the
projection and DR-TMLE pages.

**Fix.** Before PR 1, message the P1 PR 4b and X6 threads with the files and the order. Prefer
landing PR 2 after `x6-part-e2` registers its study, or have PR 2 place it. Make PR 3 the last
merge, and recheck the three anchors it links after X116's remaining parts merge.

## Minors

1. **Grid script.** `custom.js:286` also reads `cells[0]` (the popover's `aria-label`), beside
   `:365`. Both need the header lookup.
2. **Registry docstrings.** `registry.py:124` ("The name the documentation grid's first cell must
   carry") and `registry.py:591` ("in documentation-grid order") go stale under PR 2. That folder
   is free to edit.
3. **A hard-coded anchor.** `tests/unit/test_ctmle_oat_per_arm_strata_missing_study_design.py:46`
   asserts `record.anchor == "outcome-adaptive-per-arm-c-tmle-with-strata-and-missing-data"`. PR 1
   changes that anchor (the record name ends "(point estimates)"). Add it to the file list.
4. **The node-bounds limits cell has to keep "six".** `survival-node-bounds.md` "Limits" has six
   rows, and the first is the `survtmle` workaround. "five declared limits" fails
   `test_the_limitations_cell_counts_what_the_page_declares`. The plan offers "five" as an option,
   so pin it to six, naming the workaround.
5. **The RM18 rename is a 47th H1 and anchor change.** The plan names the record and grid edits
   only. "at n = 1,500" slugs to `...at-n--1500-...` in both the test slug and MyST. That works,
   but "at 1,500 observations" or "at n 1,500" reads cleaner as an anchor.
6. **`docs/README.md:26` is the wrong table.** It is the examples contract ("Every method entry
   ... has at least one tutorial, and each entry and its tutorials link to each other in both
   directions"). A row there commits PR 3 to a tutorial with links both ways. Use "The record
   documents" table, or no row. The new matrix family also triggers the rule in
   `example-notebooks.md:362-367` ("When a change adds a family ... update this table in the same
   change"), which the plan omits.
7. **The placement rule and the table disagree.** The rule puts estimator families first, but
   `survival-ctmle` and `survival-dr-tmle` sit under Survival, and `projection-methods` (DR-TMLE,
   per-arm C-TMLE) sits under Learned rules. "Follow the order of the technical-reference toctree"
   is also not the order shown: Clustered sits third, and Policies sits before Longitudinal. Write
   the rule the table follows, or move the pages. `method-benchmarking.md` should not state a rule
   the index breaks on day one.
8. **Captions may not reach the sidebar.** Sphinx renders a toctree caption for toctrees on the
   page being resolved. Nested toctrees reached from `technical-reference/index.md` usually show
   no caption in the pydata primary sidebar. Check this in the built site; the PR 2 checks row
   already says to look. If the sidebar stays flat, say so in the PR rather than claim sidebar
   grouping.
9. **The off-grid list test needs a delimiter.** `index.md` also links the grid, how-to-read,
   red-cells and the toctree. Give the list a heading or a fixed lead sentence that the test
   reads, and include it in the mutation copy.
10. **PR 3 Super Learner details to add.** The no-learner default is
    `resolve_learner` → `SuperLearner(task, n_folds=5, clip=(0.0, 1.0))` over `default_library`
    (`super_learner.py:815-855`). The `nnloglik` → `cc_ls` fallback changes the loss on a binary
    target, so the oracle statement for that fit is the squared-error one.
11. **PR 3 check citations.** `test_l1_solver.py::TestContract` compares with a frozen copy of
    the replaced solver. Its mutation controls are in other classes of the module
    (`TestInvariants` `:203`, `:299`, `TestLineSearch` `:369`), so cite the module for "with
    mutation controls", not `TestContract`.
12. **Q3 wording.** It says "X116's remaining work does not touch these lines". With #812 merged
    and X116 (d) covering the projection pages, that needs rechecking on current main (see M2 and
    M5).
13. **Hard-coded counts in the plan.** 28, 46 and 175 will drift with `x6-part-e2`. The planned
    tests are set-based, which is right, so treat the numbers as a snapshot in the PR body.

## Test design (PR 1 and PR 2)

| test | catches a real regression | mutation control | version-float risk |
| --- | --- | --- | --- |
| off-grid list equals `{s : not _on_the_grid(s)}` | yes: a sixth off-grid study | planned (drop one, add one) | none, registry and text only |
| cited repository paths exist | yes: TR-EV-02 | count floor only. Add a copy with one path mutated to a missing file | none. Fails on main as specified (B1) |
| matrix links every registered page | yes: TR-EV-10, and the coming 176th study | planned | none. Reuse `_matrix_policy_findings`' link reader so labels and links share one parser |
| every `pending_reference` listed | yes for the record half | planned | none |
| H1 equals record name | yes | planned | none |
| `TestTheStudyPagesArePlacedByFamily` | yes: once-only, captions, grid tie, contiguity | five planned controls | none |

None of the new tests reads a float from an artifact, so library drift cannot move them.

## PR grouping and order

Three PRs is the right count, and PR 1 before PR 2 is right. PR 1 is large (about 60 pages, 48
modules, the ledger and five tests). It would review more easily as one PR with three commits, one
per part, than as three PRs. Order: rebase on current main, then PR 1, coordinated with
`claude/p1-pr4b`. PR 2 follows after `claude/x6-part-e2` registers, or places the new page itself.
PR 3 comes last, carries the X117 roadmap removal, and is rebased past #813.

# X117 PR 1 implementation review

Reviewer: independent implementation review, 2026-11-26. Branch `claude/project-thread-p970c8`,
commits `369426a98` (a), `6b1fe903b` (b), `b6df7bde8` (c) on `origin/main` at `86e183396` (the
plan's base `8baf7bb66` plus #813, which touches no file of this PR). Plan: `rows/X117/plan.md`
rev 2. Draft body: `pr117-1.md` in the session scratchpad. Nothing in cleverly-tmle was edited. The
Sphinx build and the `document` dry run ran on copies under `/tmp/claude-0/docsrev/`.

## Verdict: fix then merge

The provenance work is exact, the six guards are real and pass, and they fail under their
mutations. The generated blocks are wired into `document` and gated, and Sphinx `-W` and
docs-impact pass. Two statements on statistician pages are wrong or drop a needed condition. Each
needs a one-paragraph fix and no new test.

## What was checked, and the result

| check | result |
| --- | --- |
| Ledger: every edited study module declared | all 48 modules under `tests/studies/` (46 `anchor`, `drtmle_foldwise_n1500.py` name and anchor, `canonical_ltmle.py`) are in "Title, anchor and docstring edits of X117". Each one is recorded in at least one manifest's `study_module_sha256` (1 to 48 manifests each). `evidence/document.py` and the new `evidence/navigation.py` are in no manifest |
| Ledger: `current` hashes | the four rewritten `current` cells equal the post-edit sha256 of `band_t_reference.py` (`1eb9dea7…`), `band_t_reference_held_out.py` (`2d4301e6…`) and `canonical_hazard_time_varying.py` (`1a38e66d…`). No ledger row still carries the pre-edit hash of any edited module. No `recorded` cell changed |
| Ledger: renamed record | "Descriptive manifest text" row for `drtmle-foldwise-n1500`, field `study`: correct |
| Gated files | no Dockerfile, `.R` runner, `run_pygformula.py`, `manifest.json` or lock file in the diff |
| Module edits | `git diff -U0` of the 47 record modules shows only `anchor=` lines plus the one `name`. `canonical_ltmle.py` deletes `untargeted` and `untargeted_estimands`. Grep finds no caller (the other `untargeted` hits are other modules' own functions). `ruff check` is clean, so no import was left unused |
| New tests | all 15 named tests pass, with the existing matrix-policy tests (`pytest … -v`, 15 passed). `test_documentation_links.py`, `test_docs_map.py`, `test_documentation_prose.py`, `test_red_cell_ledger.py`, `test_study_provenance.py`, `test_comparator_pending.py`, `test_ltmle_method_study.py`, `test_ctmle_oat_per_arm_strata_missing_study_design.py` and `test_documentation_api.py` all pass |
| Generated blocks | `document.main` calls `navigation.report()` after `red_cells.report()`. A full `document` run on a `git archive HEAD` copy reports "method-evidence navigation: 0 block(s) updated" and "red-cell ledger: 0 block(s) updated", and finds every retitled section by its new anchor. It also rewrote 7 numeric cells (`-0.0037` to `-0.0038` and similar) in generated tables the PR does not touch. That is half-unit rounding in this environment, not this branch |
| Off-grid list | five studies, matching `_on_the_grid`. The plan's 28 unlinked matrix pages is 30 under the test's own parser at the base. The body and the test docstring say 30, which is right |
| TR-EV-02 numbers | `targeting_necessity` rows 91-94: both untargeted controls fall outside the margin and both targeted fits fall inside it. The claim holds, but see M2 |
| Node bounds | the record has `reference="survtmle"`. `equivalence.csv` has 12 of 12 passing, and the Dockerfile asserts `survtmle` 1.1.1 |
| Pending table | the versions read from the declared Dockerfiles are right: `lmtp` 1.5.4, `npcausal` 0.1.0 and `drtmle` 1.1.2. The adaptive-iptw-pairing `equivalence.csv` holds only equivalent rows. The typed table's counts and policies match the records (eliminated 2 gated, targeting-curves 5 reporting, ep-cate 4 gated, ep-crr 3 gated). The `hte3 eac64673` and `atmle 84528088` citations match the modules |
| 17-of-200 | correct. The point and longitudinal refuter studies use `SIZE_MAX_REJECTIONS = 17` of 200. Clopper-Pearson 99% upper ends are 0.1487 at 17 and 0.1548 at 18 (midpoint 0.1517), 0.1506 at 68/600 and 0.1525 at 69/600, so 68 is the largest count under the ceiling |
| Retitles | 47 H1s changed, and the title test passes for all 175. No link targets an old anchor: the anchor test passes, and a scripted grep of old slugs finds only same-named headings on other pages (`longitudinal-tmle.md#covariates-after-baseline-on-the-hazard-path`, `conditional-effects.md#targeting-curves`). Old titles survive only in artifact READMEs, the manifest of `drtmle-foldwise-n1500` (declared) and unrelated prose |
| "Status of this page" | removed on all ten pages. Each kept its comparator and policy sentence. On the OVB plug-in page the run commit moved to the reproduction section and matches `generated_with.subject.cleverly_commit` (`7a275bae`). No evidence was lost |
| Plans sweep | the plan's wide regex over `docs/technical-reference/` now matches only the agreed false positive (`continuous-time-survival.md:264`). Remaining `X11`/`X82`/`X70` mentions are roadmap item ids, not plan citations |
| Sphinx | `sphinx-build -W --keep-going -b html` on a copy of `docs/`: exit 0, no warnings |
| docs-impact | `python -m tests.docs_impact --worktree --body-file pr117-1.md`: PASS |
| ruff | `ruff format --check tests docs`: 2,470 files already formatted. `ruff check` is clean on the changed Python files |

## Blockers

None.

## Majors

### M1. The adaptive-IPTW page now says the pairing study ran a design it did not run

`method-evidence/adaptive-iptw.md:22` now reads "The R column states the design the pairing study
ran." The R column below it contradicts the pairing page on two rows:

- datasets: "the identical rows, in the pairing study", beside 2,000 samples per known-mechanism
  cell and 400 to 3,000 per bias cell. `adaptive-iptw-pairing.md:19` says "1,000 samples for each
  scenario … drawn from this study's own seeds".
- folds: "`cvFolds = 10` with the folds that R draws and the pairing study passes to Python".
  `adaptive-iptw-pairing.md:22` says the folds are "dealt from one uniform permutation of each
  sample" in Python, and "A stub replaces drtmle's one call to `sample`, so its folds are the
  dealt ones".

The old text ("the declared design of the pending comparator runs") described an unrun
declaration, so it did not contradict the pairing page. The PR's wording, which the plan
prescribed, turns the column into a false statement about a run. The opening paragraph has the
same problem in milder form: "the study runs no R process. The comparison ran in the separate
pairing study, on its own scenarios and seeds" is right, but the next section then calls those
rows "identical".

Fix: keep the R column and replace `:22` with "The R column states the design this record
declares. The [pairing study](adaptive-iptw-pairing.md#what-was-compared) ran its own samples and
deals the folds in Python; its page states that design." Or delete the R column and link the
pairing study's table. Also change the datasets cell to stop saying "identical rows".

### M2. The rewritten TR-EV-02 row drops the condition its claim needs

`ordinary-end-of-study-longitudinal-tmle.md:186`: "on the static and the dynamic plan, the
identical fit with every fluctuation step removed has a bias interval outside the equivalence
margin, and the targeted fit has one inside it". The cells (`:91-94`) are fits whose outcome model
is misspecified: "the estimator fluctuates a misspecified outcome model, so targeting does all the
adjusting". With a correct outcome model the unfluctuated plug-in is consistent, so the sentence
read without that condition overstates the finding. CLAUDE.md requires that a condition a claim
needs stays.

Fix: "…on the static and the dynamic plan, each with a misspecified outcome model, the identical
fit with every fluctuation step removed…".

## Minors

1. **Ledger typo.** In the four rewritten "Study module edits after a run" rows, "…reads it or the
   docstring The current hash also carries…" (and "…or the anchor The current hash…") is missing
   a period. `provenance-revisions.md:272,275,276,302`.
2. **The off-grid block sends the reader into a test file for the reason.** Each gated line ends
   "for the reason `GATED_OFF_GRID` in `tests/unit/test_method_evidence.py` records". That is
   clumsy, and a statistician on the index never sees the reason. Fix: say "the reason is recorded
   in `GATED_OFF_GRID` …". Better, move `GATED_OFF_GRID` next to the registry, for example into
   `navigation.py`, which the test then imports, and render each reason's first clause.
3. **The ctmle docstring pointer overstates.** `tests/e2e/test_ctmle.py:9` says
   `canonical-ctmle-selector` measures "smaller variance when an instrument is present" in its
   `selector_necessity` cells. Those cells measure bias and the RMSE ratio against a forced empty
   path (`selector-based-point-treatment-c-tmle.md:81-82`; the empty control's bias is about 0.05,
   so the ratio is driven by bias). Fix: "…measures the RMSE gain of the selector over a forced
   empty path in its `selector_necessity` cells".
4. **Mutation controls assume a non-empty block.**
   `test_the_pending_comparator_check_fails_when_a_row_is_removed` deletes `lines[head + 3]`, and
   the off-grid drop control deletes `lines[head + 1]`. If either block ever has no data row, the
   control deletes the closing sentinel and fails with `LookupError` instead of testing anything.
   Fix: assert that the block has at least one data row before mutating.
5. **The rule is duplicated.** `navigation.on_the_grid` repeats `test_method_evidence._on_the_grid`
   word for word. The off-grid test's second check uses the duplicate as an independent witness,
   which is defensible. Say so in one comment beside `on_the_grid`, so that nobody "deduplicates"
   it into an import and loses the check.
6. **Pending table details.** (a) The "owner" cell of the adaptive-IPTW row reads "ran in
   adaptive-iptw-pairing". That is a status, not an owner, and the link text is a slug where every
   other link uses the record name. Render the pairing record's `name`, and consider a column name
   such as "owner or where it ran". (b) For `npcausal` the pin is the commit `56a5ac1` in
   `comparator.metadata`; the DESCRIPTION version 0.1.0 is weaker. Prefer the metadata commit when
   one is recorded. (c) The code hard-codes the prefix "R"; a non-R pending reference would render
   wrong. Raise when no declared `Dockerfile` asserts a version, or drop the prefix.
7. **how-to-read prose tells.** "and the table below is generated from it" narrates the page, and
   "Both use the same columns." restates what the reader can see. Cut both.
8. **Awkward rewrites.** `omitted-variable-bound-plugin-standard-error.md:507` says "It led the
   study to drop the correction before the run"; write "The study dropped the correction before
   the run." `hazard-time-varying.md:45` says "The law of `make_point_survival` was the first
   candidate for `one_cause`, and the study was expected to need its own law", which reads as
   self-contradictory; write "The first declaration used the law of `make_point_survival` for
   `one_cause`; its dropout …". At `hazard-time-varying.md:348` the rewritten line exceeds the
   page's wrap width.
9. **Test docstring scope.** `test_the_matrix_links_every_registered_study` says each page is
   reachable "from its implementation family's matrix row". The test checks any row. Say "from the
   matrix".
10. **PR body.** It says "Three test docstrings … name the registered study instead", but
    `test_parallel_invariance.py` drops the clause and names none; say "name the registered study
    or drop the clause". Its pytest paragraph also claims that `document` leaves the navigation
    blocks and the ledger unchanged. State that it leaves every page the PR touched unchanged,
    which is what plan section 5 asks. The fast suite box is still unchecked; run it before the PR.
11. **Guard narrower than the sweep.** `PRIVATE_PLAN` omits the sweep's
    `owner (accepted|set)`, `named exception on 20…` and `_x[0-9]+/`, so the person-and-date class
    can come back as "accepted … on 2026-11-10" undetected. The plan chose the narrower guard.
    Adding `\bowner (accepted|set)\b` and `_x[0-9]+/` costs nothing, and both match nothing on the
    branch now.

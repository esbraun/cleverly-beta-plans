# X69 plan review 1

Plan: `X69-plan.md` rev 1. Reviewed against cleverly-tmle main df133299, `docs/roadmap.md#x69`,
CLAUDE.md, `contributing.md#write-documentation`, `writing-for-readers.md`, TRACKER.md. Judged
under the prioritized-review scope.

**Verdict: APPROVE WITH CHANGES.** The item shape (C first, then disjoint per-area items, one
independent reviewer per PR) is sound. Eight changes are needed before C's brief goes out; none
changes the scope option.

## 1. Method list (section 3)

The roadmap scope is "every row of milestones B0 to B4 and BP". TRACKER orders 16 to 35 hold only
B0 to B5 and BD rows; the BP rows are orders 9 to 15 (with 9b, 12b, 12c, 13b, 14c), and X89 is
order 36. So item C's instruction ("rows 16 to 35 and the roadmap's removed entries") under-reads
its own table.

Changes:

- **M1 (major).** Set C's source to TRACKER orders 0d to 0g, 9 to 36 (all sub-rows), plus the
  merged PRs of each. State the rule for pre-B0 rows (merged before #296, 2026-10-14): out of
  scope unless a later row changed them.
- **M2 (major). Missing rows.**
  - X32, repeated-outcome curves for `LTMLE` (#305). The B0 merge note (row 16) names it BP. Entry:
    `longitudinal-tmle.md` (repeated-outcome section; also `evidence.md`, `scope-and-refusals.md`,
    `natural-extension-verdicts.md`), user guide `longitudinal.md`.
  - X30, C-TMLE0 (#312, #378), split from BP row X16 after B0. Entry: `collaborative-tmle.md`;
    user guide `methods-learners.md`.
  - RM45 to RM47 (#318, #322, #337), changed behaviour found by the B3 tutorials, listed beside
    RM44: RM45 `replace` on declared designs and the baseline support frame (`longitudinal-tmle.md`,
    `scope-and-refusals.md`); RM46 the DR-TMLE known-mechanism support report (`dr-tmle/`);
    RM47 `omitted_variable_bounds(benchmark=)`, `BenchmarkResult.gain_y/gain_d`, `cf_y = 1`
    (`validation-methods.md`, `api/sensitivity-validation.md`).
- **M3 (minor). Wrong mapping.** X79 `repeat_stability` is not in `validation-methods.md` (its
  only "repeat" text there is the positivity-report draw fields). It lives in
  `docs/development/method-benchmarking.md` and the two repeated-crossfit study pages. Map it to
  D (correctness) plus C's evidence-row check.
- **Minor.** X44 and X45 are B5 rows, not B0 to B4 or BP. Including them is right (shipped new
  methods with entries `structural-dynamic-effects.md`, `parametric-gformula.md`); say so, so C
  does not drop them. X82 is in nearly every technical entry and in README, quickstart and
  workflow (grep `refute`); its row should name U1 and every T item, not only
  `validation-methods.md` and the user guide. Same for X89 (`summary()` appears in README,
  quickstart, workflow and most entries). X83's foldwise default also lives in `adaptive-iptw.md`,
  `scope-and-refusals.md`, `evidence.md`, `hard-stop-review.md` and `index.md`.

Other mappings check out by grep: X38 (`longitudinal-tmle.md`, `scope-and-refusals.md`, user
guide `longitudinal.md`), X41, X21, X26, X33 (`hazard_pooling`, `node_bounds`, `ratio_trim`),
X43, X16 (`candidates=`).

## 2. Partition

- **M4 (major). Unowned reader-facing pages.** The hand-written `docs/api/*.md` pages
  (`index`, `methods`, `estimands`, `interventions`, `learners`, `datasets`, `exceptions`,
  `results-assessment`, `sensitivity-validation`, `study-design`, about 570 lines) and
  `docs/api/object-index.rst` are reader-facing sources in scope and owned by no item. They name
  X38 (`LongPanel`, `from_long_panel`), X45, X21, X82 and RM47 objects. Give them to U2
  (coverage and correctness only) or to a small item of their own. Only `docs/api/generated/` is
  generated. The method-evidence hub pages (`method-evidence/index.md`, `validation-grid.md`,
  `red-cells.md`) are also unowned: state that a missing evidence row is a coordinator note
  (it needs a registered study, which X69 does not add), not a doc edit.
- **M5 (major). Two shared files break "merge in any order without conflict".**
  - `tests/prose-report.md` is one ledger that every item's `python -m tests.prose --update`
    rewrites. Rule: before merge, rebase on main, rerun `--update`, keep existing `accepted:`
    reasons, and merge one PR at a time.
  - Anchors: "update the links in the same PR" makes an item edit another item's file. Rule:
    no heading renames or removals unless a check requires one; if one is required, the PR edits
    only the link lines in other files and says so, and the owning item rebases.
- **Minor.** Exclude `docs/development/release-notes-*.md` and `releases.md` from D. They are
  dated records; correcting them rewrites history and is churn. A wrong current claim there
  becomes a note.

## 3. Rules (section 5) against acceptance and CLAUDE.md

- Independent reviewer per changed page: met in section 4, but section 5 should say the reviewer
  reads each changed page whole (not only the diff) against all four checks, and on
  data-scientist pages also runs the persona and accuracy reviews of `writing-for-readers.md`
  when a page is rewritten whole (U1 says so; U2 must too).
- Prose ledger: met, plus M5.
- **M6 (major). Tests.** Links and prose tests are not enough. Doc pages are read by
  `test_documentation_runtime.py` (executes README, quickstart and technical-entry code blocks),
  `test_refusals.py` (`scope-and-refusals.md` table), `test_registry.py` and
  `test_support_rows.py` (`evidence.md`), `test_simulated_confounding.py`
  (`validation-methods.md`), and `test_method_evidence.py`. Rule: run the fast suite
  (`pytest -q -n auto --dist loadgroup`, the CLAUDE.md handoff gate) or at least every test file
  that names a changed page (`grep -rl <page> tests/`). Run `ruff format` over the tree when a
  Python block in Markdown changes.
- **M7 (minor). Docs build.** Leaving `nox -s docs` to CI conflicts with CLAUDE.md
  ("run `nox -s docs` before you hand off"). Eric's 2026-10-24 rule can override it, but then the
  acceptance item must be explicit: merge only with the `docs` CI job (`-W`) green, and the PR
  body records the run.
- Correctness rule "corrected or removed, never softened" and the no-code-change rule match the
  roadmap and CLAUDE.md "Scientific changes". Good.

## 4. Size and exclusions

Measured on df133299 (`wc -w`, raw): `validation-methods.md` 40.9k, `scope-and-refusals.md`
18.3k, `evidence.md` 12.6k, `natural-extension-verdicts.md` 7.0k, `hard-stop-review.md` 6.8k,
`inference.md` 6.5k, `index.md` 2.6k.

- **M8 (major). Split T3 now, not "if the author finds it too big".** T3 is about 95k words,
  more than twice any other item, and `scope-and-refusals.md` takes most of C's refusal gaps.
  Use T3a `validation-methods.md` + `inference.md` (47k) and T3b the other five (48k). T1 (31k),
  T2 (42k), T4 (44k), U2 (24k) are fine for one thread each, given that only section-3 sections
  get all four checks.
- Excluding `roadmap.md` is defensible: it describes open work, and the X69 checks are about
  shipped methods. Excluding `references.md` is defensible as a ledger, but a T item that finds
  a wrong citation should note it for the coordinator. Not rewriting study-page prose is
  defensible under the prioritized scope because the numbers are test-gated
  (`test_method_evidence.py`) and the entries' claims about studies are checked by T1 to T4; say
  in the PR bodies that the roadmap's "every reader-facing source" is met only under the
  prioritized option Eric confirms.

## 5. Other risks

- C's gap list should give each gap a file and anchor, the owning item, and the evidence, so
  author threads do not redo the inventory. A gap with no owner (evidence row, code defect) goes
  to the coordinator.
- The "all four checks only for section-3 sections, coverage and correctness elsewhere" rule
  needs C to name those sections by anchor per T item; otherwise each author judges scope
  differently and either sweeps or skips.
- Usage is near its limit. C and the T items read code and tests to check claims; tell authors
  to sample claims by risk (numbers, conditions, refusal scope) and record what they did not
  check, rather than stop half-way. Nothing in X69 runs a study, so the laptop restriction does
  not bite.
- PR-body record "sentences cut (counts)" is low value; a per-page list of claims changed with
  evidence and the reviewer's findings is enough.

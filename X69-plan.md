# X69 plan: documentation review for new and changed methods

Rev 2, 2026-10-30 (rev 1 reviewed in `reviews/x69/plan-review-1.md`, APPROVE WITH CHANGES; M1 to M8 and the minors applied), cloud thread tlozpn. Roadmap entry: `docs/roadmap.md#x69-documentation-review-for-new-and-changed-methods`
(cleverly-tmle main df133299). TRACKER row 30. Start condition holds: every B0 to B4 and BP row is
merged, and X68 merged on 2026-10-30 (#515, #516).

Scope decision: Eric's card in the X68/X69 thread (2026-10-30). This plan follows the recommended
option, the **prioritized review**, until the card is answered. Section 6 says what changes under
the other two options.

## 1. What the roadmap asks

Four checks on each page in scope:

| check | required result |
| --- | --- |
| coverage | each added or changed method has a user-guide path, a technical-reference entry, an evidence row, and its refusals |
| correctness | each technical claim agrees with the code, a test, a registered artifact, or a cited source; otherwise correct or remove it |
| clarity | the page follows the documentation procedure (`docs/development/contributing.md#write-documentation`) and `writing-for-readers.md` |
| succinctness | each sentence adds verifiable information; remove repetition, generic introductions, restated headings, closing summaries, unsupported adjectives |

Acceptance: a reviewer other than the author reads each changed page against the four checks and
records the findings in the pull request; `python -m tests.prose` has no unjudged finding; the docs
build passes with `-W`.

## 2. Size

Hand-written words on main df133299 (generated `<!-- generated -->` blocks excluded):

| area | words | reader |
| --- | --- | --- |
| README, `docs/index.md`, `docs/workflow.md`, getting-started (3 pages) | 4,700 | data scientist |
| user guide (7 pages) | 24,000 | data scientist |
| technical-reference entries (16 pages, `dr-tmle/` 7 pages) | 200,000 | statistician |
| method-evidence prose (107 study pages) | 205,000 | statistician |
| development (15 pages), `docs/README.md`, `architecture-invariants.md`, `roadmap.md`, `references.md` | 115,000 | contributor |
| examples (17 notebooks) | reviewed in X68 (#499 to #516) | data scientist |

The numbers on study pages are already test-gated (`tests/unit/test_method_evidence.py` checks each
rendered value by containment), so correctness there is mostly about prose claims.

## 3. Methods in scope

The merged pull requests of these rows give the method list. Item C builds the full list, with PR
numbers, from TRACKER orders 0d to 0g (RM44 to RM47), 9 to 15 with their sub-rows (the BP rows),
and 16 to 36 (X89 is 36). Rows that merged before the B0 update (#296) count when the B0 merge note
names them as beta rows (for example X32); others are out. X44 and X45 are B5 rows, kept because
they shipped before the beta and have technical entries.

| row | method or contract | main technical entry |
| --- | --- | --- |
| RM42, RM43 | support labels and support rows; refusal reason codes; hard-stop review | `scope-and-refusals.md`, `evidence.md`, `hard-stop-review.md` |
| X14 | hazard-based and monotone survival | `longitudinal-tmle.md` |
| X16 | C-TMLE candidate sequences | `collaborative-tmle.md` |
| X19 | incremental interventions over time | `longitudinal-tmle.md` |
| X21 | adaptive-propensity IPTW | `adaptive-iptw.md` |
| X22, X33 | targeting and fitting options; survival node bounds | `point-treatment-tmle.md`, `longitudinal-tmle.md`, `inference.md` |
| X26 | plug-in OVB limits with a declared mechanism | `validation-methods.md` |
| X31 | continuous vector components at a node | `longitudinal-tmle.md`, `point-treatment-tmle.md` |
| X32b | repeated outcomes for SDR and IPSI | `longitudinal-tmle.md` |
| X38 | long-panel adapter and policy history | `longitudinal-tmle.md`, user guide |
| X39 | longitudinal evidence over three to five decisions | `longitudinal-tmle.md` |
| X40 | continuous-policy validation, declared support | `longitudinal-tmle.md` |
| X41 | sequential g-computation and IPW | `sequential-baselines.md` |
| X42, RM44 | the two applied tutorials; truncation curve on a known mechanism | `longitudinal-tmle.md` |
| X43 | categorical incremental policies | `point-treatment-tmle.md`, `longitudinal-tmle.md` |
| X44 | structural nested mean (dynamic effects) | `structural-dynamic-effects.md` |
| X45 | parametric g-formula | `parametric-gformula.md` |
| X46 | repeated cross-fitting for longitudinal fits | `longitudinal-tmle.md`, `cv-tmle.md` |
| X58 | per-arm outcome-adaptive C-TMLE intervals | `collaborative-tmle.md` |
| X30 | C-TMLE0 (split from X16; #312, #378) | `collaborative-tmle.md` |
| X32 | `LTMLE` repeated outcomes (#305) | `longitudinal-tmle.md` |
| RM45 to RM47 | `replace` and the baseline support frame (#318); the DR-TMLE support report (#322); `omitted_variable_bounds(benchmark=)` (#337) | `scope-and-refusals.md`, `dr-tmle/`, `validation-methods.md` |
| X79 | repeat-stability control | `development/method-benchmarking.md` and the study pages (D, C) |
| X82 | refutation and sensitivity checks for every estimator | `validation-methods.md`, user guide |
| X83, X84 | DR-TMLE fold leak fix; fold-leak audit | `dr-tmle/`, `cv-tmle.md` |
| X89 | readable result summaries | user guide `results-assessment.md`, and every page that prints a summary |

X82, X83 and X89 reach many more pages than their main entry. C lists every page each one touches
(grep of the class and function names), so the owning items check those sections too.

## 4. Items

Each item is one thread and one cleverly-tmle PR, Opus 5.5 medium (the work needs judgment on
claims; no item is mechanical enough for Sonnet). Items touch disjoint files, so they merge in any
order without conflict. Each PR gets an independent Opus medium reviewer agent; the author records
the reviewer's findings and their fate in the PR body (the acceptance rule). The only shared file is
the prose ledger `tests/prose-report.md`: each PR merges main, reruns `python -m tests.prose
--update` and merges one at a time. No item renames a heading unless a check requires it; when one
must, the item asks the owner of each linking page to update the link instead of editing it.

| item | files | checks | notes |
| --- | --- | --- | --- |
| C coverage | plans repo only: `reviews/x69/coverage.md` | coverage | for each method of section 3 (and the full list it builds), with the anchor of each section that gets all four checks: user-guide path, technical entry anchor, evidence row (validation grid or `evidence.md`), refusal rows in `scope-and-refusals.md`. Each gap becomes a task for the item that owns the file. Runs first; the other items start when it lands, and take its gaps |
| U1 front door | `README.md`, `docs/index.md`, `docs/workflow.md`, `docs/getting-started/` | all four | data-scientist reader; reader review only for a page rewritten whole |
| U2 user guide | `docs/user-guide/` | all four | data-scientist reader. Includes the X89 summaries section and the X82 checks |
| T1 longitudinal entry | `docs/technical-reference/longitudinal-tmle.md` | all four, for the sections of section 3's rows; coverage and correctness only elsewhere | 31k words; the most-changed entry |
| T2 point entries | `point-treatment-tmle.md`, `cv-tmle.md`, `collaborative-tmle.md` | as T1 | |
| T3a validation and inference | `validation-methods.md`, `inference.md` | as T1 | 47k words |
| T3b contract pages | `scope-and-refusals.md`, `evidence.md`, `index.md`, `hard-stop-review.md`, `natural-extension-verdicts.md` | as T1 | 48k words |
| T4 other entries | `dr-tmle/`, `adaptive-iptw.md`, `sequential-baselines.md`, `structural-dynamic-effects.md`, `parametric-gformula.md`, `msm-projections.md` | as T1 | |
| A API pages | hand-written `docs/api/*.md` and `docs/api/object-index.rst` (not the generated autosummary pages) | coverage and correctness | they name X21, X38, X45, X82 and RM47 objects |
| D contributor pages | `docs/development/`, `docs/README.md`, `docs/architecture-invariants.md` | correctness only, for statements about section 3's methods (X79 lives here) | `roadmap.md` and `references.md` are excluded: the roadmap describes open work, and `references.md` is a ledger checked by its own tests. Dated release notes are history and are not corrected |

The method-evidence hub pages (`method-evidence/index.md`, `validation-grid.md`) belong to T3b
for prose outside generated blocks. Study pages (`method-evidence/`) are covered by C (each method has a registered study and an
evidence row) and by T1 to T4, which check the study links and the claims their entries make about
the studies. Their prose is not rewritten. A method with no evidence row is a gap C reports to the
coordinator as a roadmap note; no item registers a study.

The examples are out of scope: X68 reviewed every notebook, and the persona flags left open are
listed in `reviews/x68/index/persona-u-followups.md`. U2 takes the two that are user-guide
questions (protocol fields and "composite strategy" glosses), as cross-links only. The page flags
stay a follow-up after beta unless Eric asks otherwise.

## 5. Rules for every item

- Read `writing-for-readers.md` and `contributing.md#write-documentation` first. Rewrite only text
  the four checks require; do not sweep wording that already passes.
- Correctness: cite the evidence for each claim you keep or change (a code path, a test, an artifact
  row, or a source). A claim with no evidence is corrected or removed, never softened into a hedge.
- Do not change code, tests or studies. A claim that is wrong because the code is wrong becomes a
  roadmap or tracker note for the coordinator, not a doc edit that hides it.
- Keep every anchor that other pages link to (see section 4 for renames).
- Tests: docs pages are read by more tests than links and prose. Run every test file that names a
  changed page (`grep -rl <page> tests/`), which includes `test_documentation_runtime`,
  `test_refusals`, `test_registry`, `test_support_rows`, `test_simulated_confounding` and
  `test_method_evidence`; then `python -m tests.prose --update`, and judge every new finding. Run
  `ruff format` on the tree when a Python example in Markdown changes. Leave the full suite and
  `nox -s docs` to CI (Eric's rule, 2026-10-24), and merge only when the `docs` job (`-W`) and the
  rest of CI are green.
- Check claims by risk: numbers, conditions, refusal scope and support labels first. Record in the
  PR body what was not checked, so the reviewer and X69's closing note can see it.
- Docstrings are out of scope unless a page quotes one that is wrong.
- Each PR body lists, per page: the claims corrected or removed (with evidence), the sentences cut
  for succinctness (counts), and the reviewer's findings with their fate.

## 6. Other scope options

- Full review: add every section of the technical entries to all four checks, the study-page prose
  (split by study family into about four more items), and `roadmap.md`. About ten to twelve items.
- User-facing only: C, U1 and U2 run; T1 to T4 and D are replaced by C's coverage gaps alone.

## 7. Order and threads

1. C (this thread). 2. When C lands: U1, U2, T1, T2, T3a, T3b, T4, A, D in parallel, one thread each, started
by the coordinator from a short brief that points to this plan and to C's gap list. 3. This thread
tracks the items, updates TRACKER row 30, and closes X69 when all PRs merge.

No registered study. No new theory.

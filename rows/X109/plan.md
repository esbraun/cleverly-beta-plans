# X109 plan, rev 1

User guide: capability map and configuration reference. Docs row; no study. Base: cleverly-tmle
main `49d57a71`. Review source: `rows/X109/reviews/ug-inventory.md` (findings UG-S1..S3, UG-U1..U11,
UG-P1..P4, section 5 item 4).

## 0. Sources read

No paper is cited by this row. Facts come from code and from the owning documentation pages:

- `src/cleverly/methods.py:437-892` (`ModelSpec`, `CrossFitting`, `Targeting`, `Inference`,
  `Runtime` docstrings and fields), `:1109-2837` (the typed method objects).
- `src/cleverly/study.py:6440-6560` (`available_methods()` records, incl. the always-unavailable
  `riesz_tmle` row with roadmap `R1`, `_continuous_methods`, `_trial_methods`).
- `docs/technical-reference/index.md:18-60` (implementation matrix, 41 rows).
- `docs/roadmap.md` (X5 mediation, R1/R2 Riesz; no row for graph identification, front-door
  adjustment, instrumental variables or transport: grep).
- Run at `49d57a71`: `available_methods()` on `TimeToEvent(grid=(1,2,3,4))` fits `tmle`,
  `collaborative_tmle`, `drtmle`, `sdr`, `ipsi`, `gcomp`, `ipw`, `parametric_gformula`; on
  `grid="continuous"` only `tmle`. Field lists and defaults of the five config groups and of each
  typed method printed by `dataclasses.fields` (ModelSpec 15, CrossFitting 8, Targeting 18,
  Inference 8, Runtime 3).

Every finding of the review is re-checked against `49d57a71` before it is edited (scope rule).
Confirmed so far: S1 (`PointTreatment` has `cluster=`, no `id=`), S2 (`methods.py:575-577`), S3,
U1, U3, U4 (`Inference.simultaneous=None` = band everywhere but `SurvivalCTMLE`), U5, U7, U8, U9,
U10, U11 (`isotonic`, `survival_model` point refusals in their docstrings).

## 1. Scope

Three PRs, in order:

- **PR A, part (a): capability map.** Rewrite `docs/user-guide/capabilities.md`.
- **PR B, part (b): configuration reference.** A new guide page `docs/user-guide/settings.md`
  ("Settings reference") plus targeted edits to `methods-learners.md`, and a fast test that ties
  the page's tables to the dataclasses.
- **PR C, part (c): engine-only options.** Waits for X123 part (a). Not planned in detail here; a
  rev of this plan adds it once X123 (a) settles the route.

Out of scope: UG-P1, P2, P3 (X114 owns the new pages; PR A links variable importance to its API
page until X114 (a) lands, and X114 updates the link), UG-P4 (follows X123 (a); goes in PR C),
section 5 items 1 and 2 (X110 owns `results-assessment.md`; `estimands.md`/`longitudinal.md`
`id=` wording belongs to X111/X112), item 3 (`ctmle_estimand` vs `selection_estimand` rename: a
code question, sent to X124's successor only if confirmed unintended; recommendation: leave, the
engine and method spellings are documented on their API pages). Notebooks are not touched.

## 2. Theory

None new. Every statistical statement is borrowed from its owning page (writing-for-readers.md,
"Facts a reader page borrows") and linked in the same paragraph: intervals from the inference
status table, refusals from scope-and-refusals and each method's refusal section, labels from the
method-evidence pages, defaults from the dataclass (tied by the new test in PR B).

## 3. Changes

### PR A: `capabilities.md` as a task and method map

Keep the file name (quickstart.md:382 and X107's plan link it) and the headings
`## Why a request can be refused` and `## Extending the package`. New title: "What cleverly can
estimate". Structure:

1. **Opening paragraph (answer first).** Two to four sentences: the package estimates causal
   effects with TMLE and related targeted estimators for one treatment decision, treatments over
   time, time-to-event outcomes and a trial pooled with external rows; find your question in the
   tables; the implementation matrix in the technical reference is the authoritative inventory
   with the evidence per row.
2. **The map** (UG-U1, U2): grouped tables, each with columns
   `question you ask | what to ask cleverly for | where to read`. "What to ask for" names the
   design and the typed quantity or engine (`ATE`, `RegimeContrast` on `TimeToEvent`, ...). "Where
   to read" links the guide page (by file, section named in words) and the matrix row's theory
   page. Groups (headings are plain landmarks):
   - *One treatment decision*: means, ATE, ratios, multi-arm contrasts; ATT and ATC; a known
     treatment mechanism; natural-course mean, PAR and PAF; missing outcomes and controlled direct
     effects; fixed and dynamic rules; known stochastic rules; value of a learned rule
     (`LearnedRuleValue`, `OptimalRuleValue`).
   - *Changing a dose or the odds of treatment*: continuous modified treatment policies; vector
     treatments; continuous policies at declared boundaries; incremental interventions (point,
     over time, categorical); smoothed dose-response curve (`DoseResponseTMLE`, engine only until
     X123 (b): say so in plain words, no link to an unmerged route).
   - *Who benefits*: conditional effects on a declared basis; targeting curves; external scores
     (`assess_score`, `compare=`); EP learner (`EPMethod`, no interval: borrow and link).
   - *Treatments over time*: end-of-study LTMLE; SDR; sequential g-computation and IPW; structural
     nested mean model; parametric g-formula; repeated outcomes (IPSI, SDR rows and the general
     row); MSM projections (point and longitudinal).
   - *Time to an event*: point-treatment survival on a grid; hazard targeting beyond a held
     treatment; longitudinal survival and competing risks (incl. `eliminate=` and `Separable`
     regimens, which the matrix files under this row: link survival.md sections); collaborative
     TMLE of a risk curve; drift-corrected survival TMLE (`DRTMLEMethod` on `TimeToEvent`);
     continuous-time survival and competing risks (`grid="continuous"`, `TMLEMethod` only).
   - *A trial with external data*: `TrialWithExternalData` + `TrialATE` + `AdaptiveTMLEMethod`.
   - *Ranking candidate exposures*: `variable_importance` (not a matrix row; links the API page
     and `validation-methods.md` section that covers it).
   - *Choosing how to fit*: one row each for collaborative TMLE, DR-TMLE, adaptive-propensity
     IPTW, cross-fitting and CV-TMLE, targeting and fitting options, inference/diagnostics/
     sensitivity, and the longitudinal evidence row. These point to `methods-learners.md`, the
     new settings page (PR B adds that link) and `results-assessment.md`.
   Every one of the 41 matrix rows maps to exactly one map row (the implementer records the
   mapping in the PR's claim ledger). Tables are justified (R8): the reader compares many items
   across the same three columns.
3. **Remove restated fact blocks** (section 5 item 4): the adaptive IPTW contract paragraph pair,
   the incremental `T35`/`G43` sentences, the trial paragraph (17 settings), the longitudinal
   estimator table and its two follow-up paragraphs, and the SNM paragraph. Each claim gets a
   fate in the claim ledger; before dropping a claim the implementer confirms its owning page
   states it (longitudinal.md "Report the sequential baselines", "Estimate structural blips",
   "Simulate the parametric g-formula"; sequential-baselines.md, parametric-gformula.md,
   structural-dynamic-effects.md refusal sections; adaptive-iptw.md; trial-with-external-data.md).
   Where an owning reader page lacks a claim the map needs (e.g. "baselines refuse `n_folds > 1`
   and `msm=`"), the map row carries one clause and links the refusal section.
4. **"What is not implemented"** (rename of "Explicitly unimplemented", UG-S3): separable direct
   and indirect effects and controlled direct effects ship (link rows above). Natural and
   interventional mediation effects: roadmap X5. Direct Riesz-representer learning: roadmap R1,
   R2; explain that `available_methods()` lists `riesz_tmle` as unavailable with that reason on
   every design. Graph-based identification, front-door adjustment, instrumental-variable effects
   and transport to another population: no roadmap item; out of current scope. EP learning of
   targets other than a conditional contrast and the rule of a learned rule: keep, borrowed with
   link to conditional-effects tech page. Link `../roadmap.md` (file).
5. "Why a request can be refused" and "Extending the package": unchanged except wording the
   review flags (none).

Index: no change to `index.md` in PR A.

### PR B: settings reference and `methods-learners.md`

**New page `docs/user-guide/settings.md`, "Settings reference"** (added to the `index.md`
toctree after `methods-learners`). Reader: data scientist; leads with how to use it ("every
setting a method takes, its default, and which fits read it; pass a group object or the keyword
shortcut"). One short code fence showing the five groups with keyword shortcuts (needs a
PRELUDES entry in `tests/unit/test_documentation_runtime.py` or no free names; prefer a
self-contained fence that only constructs the objects and runs without data).

Sections and tables, columns `setting | default | what it changes | read by`:

- *Models and learners* (`ModelSpec`, UG-U5): all 15 fields. "Read by" names the design or
  estimand that consults the slot (e.g. `missingness_learner`: missing outcomes or a missing
  treatment; `intermediate_learner`: controlled direct effects; `pseudo_learner`: longitudinal
  and grid survival fits, SDR's transform; `censoring_learner`: longitudinal censoring;
  `competing_learner`: `eliminate=`; `density_bins`/`ratio`: modified treatment policies;
  screening trio: point treatment mechanism; `hazard_pooling`, `survival_model`: longitudinal and
  grid survival; `outcome_by_arm`: point treatment, arms). One paragraph after the table on
  screening and the density ratio (what `screen_treatment` drops; `"density"` vs
  `"classifier"`), and the default learner library sentence linked to methods-learners
  "Learner choices". Continuous-time hazard learners: one sentence that they are chosen on the
  engine (`ContinuousSurvivalTMLE(hazard_library=...)`) and that PR C documents the route.
- *Folds* (`CrossFitting`): 8 fields, with `repeats` combine rule (median; mean for a learned-rule
  value, UG-S2), `targeting_scheme`, `fold_evaluation` (UG-U8).
- *The correction step* (`Targeting`, UG-U7): all 18 fields; "read by" marks the longitudinal-only
  ones (`isotonic`, `ratio_trim`, `node_bounds`) and point-only ones (`conditional_form`).
- *Intervals and bands* (`Inference`, UG-U4): 8 fields, then a paragraph: the band is on by
  default for any fit with several parameters except a collaborative risk-curve fit; what
  `n_bootstrap` costs (one full refit per replicate; `planned_fits` counts them); when
  `band_scale="identity"` or `band_reference="t"` (borrow from inference.md, link).
- *Seeds, run labels and parallel jobs* (`Runtime`): 3 fields; `n_jobs` vs thread limits (link
  `set_thread_limit` API page; X114 (b) will own the run-time page).
- *Method options* (UG-U10, U9 fields): one table per typed method with its own fields beyond the
  five groups: `CollaborativeTMLEMethod` (15), `DRTMLEMethod` (9), `AdaptiveIPTWMethod` (2),
  `AdaptiveTMLEMethod` (4), `EPMethod` (2), `IPWMethod` (1), `ParametricGFormulaMethod` (5).
  `TMLEMethod`, `SDRMethod`, `IPSIMethod`, `GComputationMethod` take none (one sentence). `name`
  is excluded (not a user setting).

Defaults are printed as Python literals exactly as `repr(default)` gives them, in backticks.

**Test `tests/unit/test_documentation_settings.py`** (fast tier): parse each table on
`settings.md` under its heading; assert the set of first-column names equals the dataclass's
fields (minus `name` and the five group fields on method objects) and that each default cell
equals `repr` of the field default (`default_factory` called). Each table is located by a marker
the test reads (the class name in the section's first sentence, or a heading-to-class map in the
test). A mutation control: the test's own self-check that a renamed field or changed default
fails (unit test of the parser on a doctored table string). Add a row to writing-for-readers.md
"Facts a reader page borrows": "an argument default | the settings reference | this test".

**`methods-learners.md` edits** (keep headings `Method presets`, `Learner choices`,
`Count the model fits before a long run`, `Two fold layers`):

- *Method presets*, top (UG-U3): a table `method object | `method=` name | what it fits | designs`
  for all 11 typed methods, from `available_methods()` on point, longitudinal, discrete
  `TimeToEvent`, continuous `TimeToEvent` and trial designs. States that `DRTMLEMethod` and
  `CollaborativeTMLEMethod` fit a grid `TimeToEvent` design, that a continuous-time fit takes
  `TMLEMethod` only, and links longitudinal.md for the three baselines.
- *Collaborative strategies* (UG-U9): a strategy table `strategy | what it selects | interval |
  cost` for the seven strategies, replacing the scattered sentence on which strategies refuse the
  interval; interval column borrowed from collaborative-tmle.md with link. Selection fields are
  linked to the settings page.
- *Other method options* (UG-U10): one sentence and link per method (DR-TMLE `guard`,
  `reduction`, `update_order`, `evaluation`, `randomized` → dr-tmle tech page; adaptive IPTW
  `form` → adaptive-iptw.md; adaptive TMLE `working_basis`, `source_learner`, `force_arm` →
  trial-with-external-data.md "Options").
- *Immutable configuration*: link the settings page as the full list.
- *Two fold layers*: `repeats` combine rule incl. learned-rule mean (UG-S2), link cv-tmle.md;
  `id=` → "a declared cluster (`cluster=` on the design; the engine classes spell it `id=`)" in
  both sentences (UG-S1); new subsection "Pool the correction or run it per fold" for
  `targeting_scheme="fold"` and `fold_evaluation=True` with when to choose each and the link to
  `technical-reference/cv-tmle.md` (UG-U8).
- *Targeting and bounds*: "Five `Targeting` options" → "Five of the `Targeting` settings ...;
  the settings reference lists all 18" (UG-U7); longitudinal list adds `isotonic` and
  `survival_model` (UG-U11).

`capabilities.md` "Choosing how to fit" rows link the settings page (PR B edits them).

## 4. Tests

- PR B's `test_documentation_settings.py` as above, with its parser mutation control.
- Existing: `tests/unit/test_documentation_links.py`, `test_documentation_runtime.py` (fences,
  PRELUDES), `test_documentation_prose.py`, `python -m tests.prose` + `--update` with judged
  findings in `tests/prose-report.md`, `nox -s docs` (`-W`). Fast tier subset only in cloud; CI
  runs the full suite.

## 5. Studies

None. Docs and one doc-tie test.

## 6. Plots and assessment

No new estimator, engine, target or option. Nothing added to KINDS or the plot result matrix.

## 7. Docs

Pages: `capabilities.md` (A); `settings.md` new, `index.md` toctree, `methods-learners.md`,
`capabilities.md` links, `docs/development/writing-for-readers.md` owner table (B). Roadmap: X109
leaves `docs/roadmap.md` (Documentation table and its contract section) and joins the delivered
page in the PR that completes the row (PR C). PRs A and B leave the roadmap untouched.

Reader review (writing-for-readers.md "The reader review"): PR A (whole-page rewrite) and PR B's
new page each get the mechanical report, an answer key with claim ledger (A: every claim of the
old page with its fate), a fresh persona round per iteration and an accuracy review. The quiz Q1-Q6
is example-shaped; for these reference pages the key adapts them (Q1 "which page do I read for a
survival risk difference?", etc.) and Q7 is page-specific. Records go in `rows/X109/reader-review-a/`
and `-b/`.

## 8. Order and dependencies

PR A first. PR B branches from PR A's branch (both touch `tests/prose-report.md`, and B edits
capabilities links), opened after A merges or rebased on main if A merged. PR C after X123 (a).
Neighbours: X107 links `methods-learners.md#learner-choices`, `#count-the-model-fits-before-a-long-run`,
`#method-presets` and `capabilities.md` (kept). X114 links its pages from `capabilities.md`
(row stubs left for it). X110 owns the band sentence in results-assessment.md.

## 9. Open questions

1. New page versus growing `methods-learners.md` (561 lines) for the reference tables: recommend the
   new page; the narrative page stays a chooser, the reference is a lookup, and the test ties one
   file. The scope names methods-learners; the roadmap text ("a configuration reference") does not
   fix the file.
2. Matrix-row tie test for PR A (assert every matrix theory link appears in capabilities.md):
   recommend yes, small, catches a new matrix row the map misses. Cost: the map links tech-ref
   anchors that the matrix already links (link test resolves them).
3. "Read by" accuracy: the column is the novel information and the easiest to get wrong. Each
   cell is checked against the code path that reads the field (grep of the attribute in
   `src/cleverly`), listed in the PR B claim ledger.

---

# Rev 2: remediation of plan review 1

`rows/X109/plan-review.md` (amend then implement; 1 blocker, 8 major, 9 minor, 1 nit). Rev 2
supersedes rev 1 wherever they differ. Every finding is accepted.

## PR A changes

- **One map row per matrix row (F9).** The map has exactly one row for each of the 41 matrix
  families, plus extra rows that are not matrix families (`eliminate=`/`Separable`, variable
  importance). The repeated-outcome rows split into three; the two regime rows and the three
  incremental rows stay separate. MSM sits once, under "One treatment decision", naming both point
  and over-time projections (F19).
- **Tie test (F9, OQ2).** `tests/unit/test_documentation_capability_map.py`: parse the matrix's
  first column in `technical-reference/index.md`; a dict in the test maps each family name to the
  first cell (question text) of its map row; assert the dict's keys equal the matrix family set
  and that every question text is the first cell of a table row on `capabilities.md`. Mutation
  controls: a doctored matrix with an extra family and a doctored page missing one row both fail
  (the parser functions take text, so the controls run on strings).
- **Engine-only rows (F8).** `DoseResponseTMLE` and `StructuralNestedMean` rows say in plain words
  that the fit is called directly and the study interface does not offer it yet; no study route
  is linked. Neighbours: X123 (b) and (c) will change those rows.
- **Learned rules (F14).** The row names `LearnedRuleValue`, `OptimalRuleValue`,
  `LearnedRuleContrast`, `OptimalRuleContrast` (exported, checked) and the learned two-node rule.
- **`riesz_tmle` (F5).** "`effect.available_methods()` lists `riesz_tmle` as unavailable on every
  design; where direct Riesz learning is the missing piece, the reason names R1." No design list.
- **Dropped claims (F16).** Owner list for the claim ledger adds
  `method-evidence/categorical-incremental.md` (T35/G43) and
  `method-evidence/adaptive-tmle-trial.md` (17 settings).
- **Quickstart link text (F15).** If X107's quickstart PR (#758) has merged when PR A opens, PR A
  updates the link text at quickstart.md:382; otherwise the X107 thread gets the new title.

## PR B changes

- **Band default (F1, blocker).** The page says the band is on by default for a fit with several
  parameters, except the collaborative and the drift-corrected (DR-TMLE) risk-curve fits, and links
  the inference page. The two docstrings that misstate the code (`Inference.simultaneous`,
  `methods.py:805-808`; `ModelSpec.survival_model`, `:495-500`) are corrected in PR B. X124 is
  closed, and the project rule is to fix within the row; the PR body names the two docstring edits.
- **Defaults that differ (F2).** Each group table's default column is the dataclass default. A
  table "Where a method or design changes a default" lists every exception:
  setting | where | value. The test computes the expected set: (i) for each of the 11 method
  classes, every group field whose value differs from `TMLEMethod()`'s; (ii) the resolved
  survival defaults of `DRTMLEMethod` and `CollaborativeTMLEMethod` from
  `estimator_kwargs(longitudinal=True)` against `TMLEMethod`'s on group-field keys; (iii) the
  continuous-time defaults read from `survival/data.py` `continuous_kwargs` (`max_iter` 500,
  `step_size` 0.1, `tol` None) on a default method; (iv) the longitudinal `g_bounds="auto"`
  resolution `(0.01, 1.0)` from `estimator_kwargs(longitudinal=True)`. It asserts the table's
  (setting, where) pairs equal that set and each value cell equals the resolved repr. The baselines'
  GLM learners are stated in the table as `None` → main-terms `GLM`, with the test reading the
  baseline translation. The existing "an argument default" row in writing-for-readers.md "Facts a
  reader page borrows" is edited (not duplicated): owner "the API signature, and for the five
  setting groups the settings reference", tie "the signature; `test_documentation_settings.py`".
- **Where a setting applies (F3, OQ3).** Column "used on" with tokens from {point, over time,
  exact times, trial}. The test derives them from code: point and over time by translating a
  method that sets the field to a non-default sample value (a dict in the test) with
  `estimator_kwargs(longitudinal=False/True)` and recording which raises; exact times from
  `cleverly.survival.data._READ`; trial from `ATMLE_FIELDS`. "Over time" covers grid time-to-event
  fits (same translation). The prose column's learner semantics are checked by the claim ledger
  (grep of each field's readers in `src/cleverly`).
- **Keyword spellings (F4).** Column "keyword" with the `SHORTCUTS` key; the test compares it with
  `SHORTCUTS` (four differ: `cross_fit`, `stratify_folds`, `targeting`, `cv_evaluation`).
- **Copied case lists (F6).** The C-TMLE strategy table has no interval column: columns strategy |
  what it selects | cost. One sentence gives the common case (the selector strategies report no
  interval; `"derivative"` and the parametric `"oat"` pair can) and links the inference status
  table, the owner. The method table in "Method presets" drops the designs column: method object |
  `method=` name | what it is for | where to read. Design facts UG-U3 needs (DR-TMLE and C-TMLE fit
  a grid `TimeToEvent` design; an exact-times fit takes `TMLEMethod` only; the three baselines are
  longitudinal) are three sentences linking survival.md and `available_methods()`.
- **Word budget (F7).** `settings.md` is a lookup reference. PR B adds `"settings": <n>` to
  `BUDGETS` in `scripts/render_for_reader_review.py` with a comment giving the reason, `<n>` set
  from the measured page plus 10%, approved by the accuracy reviewer with the answer key and
  recorded in the PR body. No row moves into a dropdown. The methods-learners.md edits are not a
  whole-page rewrite (no reader review for that page; its budget is already over at 4,170 and the
  edits keep additions small).
- **Counts and citations (F10, F11).** `CollaborativeTMLEMethod` has 14 own fields; S2 is
  `methods.py:569-572`.
- **PRELUDES (F12).** `"docs/user-guide/settings.md": ""` in `test_documentation_runtime.py`.
- **Method tables (F13).** "Method options" has one `###` subheading per method object; the test
  maps subheading to class.

## Reader review (F17)

The answer key for each page (A: `capabilities.md`; B: `settings.md`) carries adapted Q1-Q6 for a
reference page and its own Q7, approved by the accuracy reviewer before the first persona round:

- Q1 What is this page for, and when would you open it?
- Q2 Which page would you read to estimate the difference in 90-day risk of an event between
  treating everyone and no one? (A) / What is the default number of outer folds, and how do you
  change it with a keyword? (B)
- Q3 Which question on the page does the package not answer, and what tracks it? (A) / Which
  settings does an exact-times survival fit ignore or refuse? (B)
- Q4 Where do you find whether a fit reports an interval? (both)
- Q5 What would you change to fit with your own learners? (both)
- Q6 What should you not conclude from the page?
- Q7 (A) How do you estimate a dose-response curve, and why not through the study interface?
  (B) When is the simultaneous band off by default?

Records in `rows/X109/reader-review-a/` and `reader-review-b/`.

## Process note (F18)

The PR A draft in the working tree predates the verdict. It is revised to rev 2 before any commit.

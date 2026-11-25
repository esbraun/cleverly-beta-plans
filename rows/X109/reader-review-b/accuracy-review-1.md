# X109 PR B accuracy review, round 1

Worktree `/home/user/x109b`, branch `claude/x109-b`, `fc44f11c` on `772711de`.
Scope: `docs/user-guide/settings.md` (new), the `docs/user-guide/methods-learners.md` edits,
`tests/unit/test_documentation_settings.py` (new), the two docstring edits in
`src/cleverly/methods.py`, and the answer key `reader-review-b/key.md`.

Checks I ran:

- `pytest tests/unit/test_documentation_settings.py`: 10 passed.
- `pytest tests/unit/test_documentation_runtime.py -k settings`: 1 passed.
- `tests -k prose`: 33 passed. `python -m tests.prose` adds no new finding on either page.
- `render_for_reader_review.py docs/user-guide/settings.md`: PASS, 2246 main-path words of 2500.
- Scratch scripts that fit a point ATE with an extra setting, and that call `available_methods()`
  on longitudinal panels (both described under the findings below).

## Verdict: fix then pass

Two "what it changes" claims are false against the code: screening (finding 1) and the sentence
that says a fit refuses a setting it does not read (finding 2). Four more cells or sentences say
the opposite of the code or leave out a condition (findings 3 to 6). The test is sound and fails
loudly; the items on it are hardening. The docstring edits are valid numpydoc. The key needs the
Q6 and Q7 amendments below. I approve the 2500-word budget.

## Settled question: "over time" against "time-to-event design"

Neither wording is exact. The precise scope is **an event outcome over time with one treatment
given at the start**.

- `CausalStudy._longitudinal_engine` (`src/cleverly/study.py:7642-7666`) sends every
  longitudinal `CollaborativeTMLEMethod` fit to `SurvivalCTMLE` and every `DRTMLEMethod` fit to
  `SurvivalDRTMLE`, through `estimator_kwargs(longitudinal=True)`. No other longitudinal route
  exists for these two classes.
- Both engines refuse a non-event panel. `collaborative.survival_design_refusal`
  (`src/cleverly/longitudinal/collaborative.py:391-398`) returns `SEQUENTIAL_REFUSAL` for a
  treatment that changes over time and `OUTCOME_REFUSAL` for `not data.is_survival`.
  `drift.drift_design_refusal` (`drift.py:1219`, `OUTCOME_REFUSAL`) does the same.
  `available_methods()` reads both refusals through `_survival_collaborative_refusal` and
  `_survival_drift_refusal` (`study.py:6407-6424`). I checked this directly: on
  `LongitudinalTreatment(outcome="Y2", treatment=("A1","A2"), ...)`, both methods are listed as
  `does not fit: implementation_gap`.
- The routes are not limited to `TimeToEvent`. `LongitudinalTreatment(outcome=("Y1","Y2"),
  treatment="A1", censoring=("C1","C2"), ...)` holds one treatment over every time point
  (`data.py:669`, `treatment_held`), and its `available_methods()` lists both
  `collaborative_tmle` and `drtmle`. The resolved defaults (`simultaneous=False`,
  `survival_model="hazard"`, DR-TMLE `max_iter=200`) apply to that fit too.

So "over time" in the "Where a method changes a default" table is true but too broad: it
suggests C-TMLE and DR-TMLE fit a repeated or end-of-study outcome over time, and they refuse
both. "On a time-to-event design" (settings.md:123, both docstring edits, and the
methods-learners sentence at :23-24) is too narrow if a reader takes it to mean `TimeToEvent`.
Write "on an event outcome over time" everywhere (see finding 3).

## Findings

### 1. blocker: screening rows describe neither the threshold nor the default the code applies

Where: settings.md:48, :49, :50 and the paragraph at :55-57.

Text: "drop covariates … whose correlation with the treatment is below the threshold", "the
absolute correlation that screening keeps", "keeps each covariate whose absolute correlation
with the treatment reaches `screen_threshold`, and at least `min_retain` of them".

Evidence: `screen_by_correlation` (`src/cleverly/learners/screeners.py:61-102`), which
`_screened` (`estimators/_nuisance.py:1436`) and the DR-TMLE path call, behaves as follows:

- It keeps a column when the **p-value** of its correlation test is below `threshold`
  (`keep = pvalues < threshold`). This is R `tmle`'s `screen.corP` rule. A larger threshold
  keeps more covariates, which is the opposite of an absolute-correlation bar.
  `tests/unit/test_learners.py:754` uses `threshold=0.01` as a p-value.
- With `min_retain=None`, the default, `floor = p`. When fewer than `p` columns pass, the code
  adds back the strongest `p`, so it keeps every column. `screen_treatment=True` with
  `min_retain=None` therefore does nothing. Reproduced on n=500 with 5 columns:
  `screen_by_correlation(x, y, threshold=0.1)` returns all `True`. With `min_retain=1`,
  `threshold=0.1` keeps column 2 (|r| = 0.099, p ≈ 0.03), and `threshold=0.3` keeps more columns
  than `0.1` does.

The `ModelSpec` docstring (methods.py:478-481, "Absolute correlation threshold") and the
`CorrelationScreener` docstring ("None keeps only what clears it") carry the same error. The page
copied it from them. This is a code or docstring defect that predates this PR.

Fix: either fix the code in its own change (decide whether the threshold is a p-value or a
correlation, and make `min_retain=None` stop meaning "keep all"), or make the page say what the
code does today. For the second option:

- `screen_threshold`: "the p-value of a covariate's correlation with the treatment below which
  screening keeps it".
- `screen_treatment`: "test each covariate's correlation with the treatment, and fit the
  treatment model on those that pass".
- Paragraph: "Screening needs `min_retain`; with `min_retain=None` it keeps every covariate."

Fix the `ModelSpec.screen_threshold` and `min_retain` docstrings in the same change, and report
the no-op default to the maintainer. A page-only fix does not satisfy "Refuse unsupported … do
not silently return".

### 2. blocker: "A fit refuses a setting it does not read" is false for a single-treatment fit

Where: settings.md:28-29.

Text: "A fit refuses a setting it does not read when you change it from its default, rather than
ignoring it."

Evidence: the point branch of `TMLEMethod.estimator_kwargs` (methods.py:1340-1388) refuses
`ratio_trim`, `hazard_pooling`, `node_bounds`, `survival_model` and `isotonic`. It neither
carries nor refuses `pseudo_learner`, `censoring_learner` or `competing_learner`. I checked this:
`effect.estimate(..., pseudo_learner=LinearRegression())` on a `PointTreatment` ATE (with
`q_bounds`) fits with no error and no warning. The same holds for `censoring_learner=` and
`competing_learner=`. The longitudinal branch (`_LONGITUDINAL_POINT_ONLY`), the exact-times
translation (`survival/data.py:252-264`) and `AdaptiveTMLEMethod` (`ATMLE_FIELDS`) do refuse what
they do not read. The pre-existing sentence at methods-learners.md:616 ("settings an engine
cannot use raise `MethodConfigurationError` … rather than being ignored") makes the same claim.

Fix: the better fix is in code. Refuse the three over-time learners in the point translation,
following the `_POINT_HAZARD_POOLING` pattern, and the sentence then stands. Add a check to the
settings test that makes the sentence enforceable: for every field whose "used on" lacks
`point`, a changed value must make `TMLEMethod.estimator_kwargs(longitudinal=False)` raise, and
likewise for `over time`. That check would have caught this. If code is out of scope for this
PR, reword: "Most fits refuse a setting they do not read; a single-treatment fit ignores
`pseudo_learner`, `censoring_learner` and `competing_learner`." Then open a roadmap item.

### 3. major: scope of the C-TMLE and DR-TMLE resolved defaults (the settled question)

Where:

- settings.md:122-124 ("on a time-to-event design") and the table rows at :236-240 ("over time").
- methods-learners.md:23-24 ("On a time-to-event design with a grid, … run their survival
  forms").
- The `ModelSpec.survival_model` docstring (methods.py:498-502) and the `Inference.simultaneous`
  docstring (methods.py:808-812).

Evidence: see the settled question above.

Fix:

- Table: write the place as "`CollaborativeTMLEMethod` on an event outcome over time" and the
  same for `DRTMLEMethod`. Change `expected_changes` to emit that place string at
  test_documentation_settings.py:284.
- Paragraph: "… collaborative TMLE and DR-TMLE on an event outcome over time, which report
  pointwise intervals only."
- Docstrings: "on an event outcome over time (the `SurvivalCTMLE` and `SurvivalDRTMLE`
  routes)".
- methods-learners: "On an event outcome over time with one treatment at the start (a
  `TimeToEvent` grid, or an event panel on `LongitudinalTreatment`), … run their survival forms;
  they refuse other designs over time."

### 4. major: the band default sentence is broader than the code

Where: settings.md:122.

Text: "With `simultaneous=None` a fit with several estimates reports the band, except two
risk-curve fits".

Evidence: `None` translates to `True` (methods.py:1282). Several fits with several estimates then
refuse the band instead of reporting it:

- A repeated point-treatment fit refuses it (`estimators/tmle.py:3314-3328`,
  `_REPEATED_BANDS_TEXT`, "Set simultaneous=False"). methods-learners.md:443 says so.
- The selecting C-TMLE strategies refuse the band (`estimators/ctmle.py:1945-1947`).

Interval facts are borrowed facts. The owner is `technical-reference/inference.md`.

Fix: "With `simultaneous=None` a fit with several estimates adds the band where it can. Collaborative
TMLE and DR-TMLE on an event outcome over time report pointwise intervals only, and a fit that
cannot build a band, such as a repeated single-treatment fit, refuses it
([how every method reports uncertainty](../technical-reference/inference.md))." Fold this into
the paragraph's existing link instead of adding a list.

### 5. major: `isotonic` says the opposite of what it does

Where: settings.md:101.

Text: "keep a survival curve and its band from decreasing".

Evidence: `LTMLE` `isotonic` (`longitudinal/estimator.py:9401-9406`) projects the reported levels
onto a **non-decreasing** curve. Those levels are the risk or cumulative incidence by each time.
A survival curve (the share still event-free) falls by nature, so keeping it "from decreasing"
reads as the reverse.

Fix: "keep a risk curve (the share with the event by each time) and its band from going down".

### 6. major: `g_bounds="auto"` "chooses it from the target"

Where: settings.md:88.

Evidence: `resolve_g_bounds` (`utils/bounds.py:123-150`) sets `"auto"` to
`5 / (sqrt(n) log n)` of the (effective) sample size for means and the ATE, and a fixed 0.025 for
the ATT and ATC. Over time, `"auto"` becomes `(0.01, 1.0)`, which the last table already lists.
"From the target" leaves out the main input, the sample size.

Fix: "`"auto"` tightens the cap as the sample grows (a fixed 0.025 for the ATT and ATC)".

### 7. major: collaborative TMLE "oat" interval status lost in the methods-learners rewrite

Where: methods-learners.md:141-143.

Text: "The selecting strategies report no confidence interval … `"derivative"` reports the
ordinary TMLE interval, and `"oat"` with the two parametric models below can report one."

Evidence: the old text said that `"oat"` with a flexible learner refuses the three accessors.
The `CollaborativeTMLEMethod` docstring (methods.py:1572-1577, Notes) says `"oat"` selects
nothing and still withholds the interval except on the parametric per-arm fit. The table at
:138-139 does not mark which strategies count as "selecting", so a reader can take `"oat"` with
default learners as interval-reporting.

Fix: "`"greedy"`, `"ordered"`, `"discrete"`, `"lasso"`, `"learners"`, and `"oat"` with flexible
learners report no confidence interval, …; `"derivative"` reports the ordinary TMLE interval,
and `"oat"` with the two parametric models below can report one."

### 8. minor: "A learned-rule value uses it"

Where: methods-learners.md:516.

Evidence: `LearnedRuleValue` defaults to the stacked report. `fold_evaluation=True` is optional
(`study.py:2707-2709` and `:6348-6351`).

Fix: "A learned-rule value can report it in place of the default stacked value."

### 9. minor: double-robustness claims lack their condition (R7)

Where: settings.md:169 ("keep the interval valid when one of the two models is wrong") and
methods-learners.md:12.

Evidence: DR-TMLE's interval is valid when one model is consistent and the other may be wrong,
under the contract in `technical-reference/dr-tmle/index.md`. The `CollaborativeTMLEMethod` See
Also entry says "valid in the cases its contract lists".

Fix: "…when one of the two models is wrong and the other is estimated well (the conditions are
on the linked page)".

### 10. minor: `nuisance_bound` cell is vague

Where: settings.md:90.

Text: "the lower bound of auxiliary regressions".

Evidence: `TMLE` passes it as `missingness_bound` (`estimators/tmle.py:6223`, `:6407`). It is the
floor on the fitted observation (missingness) and intermediate probabilities.

Fix: "the smallest fitted chance of an observed outcome (and of an intermediate level) the fit
allows".

### 11. minor: `tol` default `None` at exact times is unexplained

Where: settings.md:244.

Evidence: `continuous_kwargs` (`survival/data.py:230-234`, `:293`): `None` means the walk stops by
the `1 / (sqrt(n) log n)` rule. An explicit `tol=1e-10` also reads as `None`.

Fix: add one clause under the table: "On exact times `tol=None` stops when the score falls below
a sample-size rule, and `step_size` is the first step of that walk."

### 12. minor: C-TMLE `selection_estimand` resolution over time is not stated

Where: settings.md:160.

Evidence: methods.py:1752-1756. Over time, the default `"ate"` resolves to `None`, the engine's
per-arm selection. The changed-defaults table covers group settings only.

Fix: append to the cell "; over time the default selects per arm", or say once that the last
table lists group settings only.

### 13. minor (test): changed-default discovery is hard-coded

Where: test_documentation_settings.py:279-290.

Evidence: `expected_changes` diffs only `CollaborativeTMLEMethod` and `DRTMLEMethod`
translations, only for `RESOLVED_KEYS`, plus `g_bounds` and the exact-times triple. A new method,
or a new key that a translation resolves, would not appear, yet the page says the last section
"lists each case". A generic diff of every method's `estimator_kwargs(longitudinal=False/True)`
against `TMLEMethod`'s, over the keys both carry, reproduces today's set: AdaptiveTMLE
`n_folds` 5; baselines `n_folds` 1, which is the `enabled=False` row; and the C-TMLE and DR-TMLE
rows. I ran that diff.

Fix: replace the two hard-coded loops with that generic diff, mapping engine keys back to fields
through the translation. Keep the exact-times block.

### 14. minor (test): mutation controls cover deletion only for the changed-defaults table

Where: test_documentation_settings.py:386-401.

Evidence: the set comparison would catch a changed value or place, but no control shows it.
`used on` is controlled only in the "add a kind" direction.

Fix: add three controls:

- `("| `max_iter` | `DRTMLEMethod` over time | `200` |", "… `100` |")`, a wrong value.
- A wrong place, for example `over time` → `exact times` on the `g_bounds` row.
- A dropped kind: `"| point, over time, exact times, trial | whether each row's"` → drop
  `exact times`.

Add the refusal check from finding 2 and give it its own control.

### 15. nit (test): weak check for methods with no options

Where: test_documentation_settings.py:338.

Evidence: `` f"`{name}`" not in options `` passes when the name appears anywhere in the section,
such as a table cell. The check is not vacuous today, because the names are in the :143
sentence.

Fix: check that the sentence at :143 contains the name, or accept the check as is.

Other test notes (no action needed):

- Parsing is not vacuous. A missing `##`/`###` heading yields "no section …". An empty table
  yields "… is not on the page" for every field. A malformed row raises.
- All compared values are code constants under `repr`, with no computed floats, so library
  rounding cannot move the test. The learner `repr` in `_reads` sits behind an `is not` check.

### 16. nit: counts in prose that no test ties to the code

Where: methods-learners.md:581-582 ("lists all 18") and settings.md:22-23 ("Four keywords
differ").

Evidence: both are correct today (18 `Targeting` fields; the four differing keywords match
`SHORTCUTS`). Nothing gates either count.

Fix: drop "18" ("lists them all"). Keep the four-keyword sentence, because the table rows are
tested, or drop the number.

### 17. nit: writing

- settings.md:8, "The two lines below fit the same way:". These are two statements over several
  lines, and they configure a fit rather than run one. This is also page narration. Write
  "These two forms set the same fit:" or drop the clause and let line 22 say it.
- settings.md:87, "until the score equation is solved". "Score equation" is jargon undefined
  for this reader (R3). Write "until a further correction no longer moves the fit".
- settings.md:123, "drift-corrected DR-TMLE". "Drift" is undefined. Finding 3's wording removes
  it.
- settings.md:174-177 and :199-201: "reduced regressions", "working models", "bias model" are
  undefined. These rows link the reference, so acceptable, but one gloss would help ("the small
  regressions on the fitted predictions that DR-TMLE adds").
- settings.md:178: `reduced_crossfit` does not name the second value. Write "…or R `drtmle`'s
  pooled form (`"pooled"`)".
- methods-learners.md:138: "adds one extra covariate per option along the lasso penalty".
  "Covariate" here means a column of the correction step, not a data column. Write "adds one
  extra term per option to the correction step".

No tells beyond these. No paragraph exceeds six sentences, and the prose tool reports no new
finding on either page.

### 18. Docstring edits: pass

The `ModelSpec.survival_model` and `Inference.simultaneous` edits are prose inside existing
`name : type` entries. `numpydoc lint` reports no new check from `docs/conf.py`'s set (the PR02
lines it prints for the dataclasses predate this PR and come from the CLI lacking the generated
signature). `:class:`CollaborativeTMLEMethod`` resolves in-module. Content is accurate apart from
the scope wording in finding 3.

### 19. Release wording and model identifiers: pass

The added lines contain no alpha/beta release wording, no model identifiers and no em dashes.

## Answer key

- Q1, Q2, Q4, Q5: correct and supported by the cited sections.
- Q3: correct. `continuous_kwargs` refuses every field outside `_READ`
  (`survival/data.py:252-264`). Optionally add "and only `TMLEMethod` runs there"
  (`survival/data.py:238-244`), which methods-learners.md:25 states.
- Q6: amend. "A fit refuses one it does not read" is false today (finding 2). After the fix, the
  answer stands if the code refuses. Otherwise replace it with "most fits refuse one they do not
  read".
- Q7: amend to: "With `simultaneous=None`, on the collaborative TMLE and DR-TMLE fits of an event
  outcome over time (a `TimeToEvent` grid or an event panel with one baseline treatment), which
  report pointwise intervals only. Other fits with several estimates add the band where they
  can; a repeated single-treatment fit and the selecting C-TMLE strategies refuse it."
- Claim ledger: add rows for the screening semantics (finding 1) and the refusal sentence
  (finding 2). Neither is tied to the code by the settings test, and both are false today.

**Budget: approved.** 2246 measured main-path words × 1.1 = 2471, about 2500. The fixes above add
about 60 to 90 words, which still fits. Re-measure after the fixes.

## Re-review needs

Findings 1 to 7 resolved, either by code fixes or by rewording to what the code does. The
finding 2 refusal check added to the test. The key amended for Q6 and Q7. The settings test,
`test_documentation_runtime.py -k settings`, `python -m tests.prose` and `nox -s docs` rerun.

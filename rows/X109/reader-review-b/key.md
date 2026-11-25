# X109 PR B reader review: answer key and claim ledger

Page: `docs/user-guide/settings.md` (new). Reader: data scientist. Reader view:
`render_for_reader_review.py` output. Budget: `BUDGETS["settings"] = 2750` (lookup reference; first set at 2500 from a 2246-word
measure, re-set on accuracy review 2's advice to the post-review measure of 2515 plus about 10%).

## Quiz (plan rev 2, reference-page adaptation) and answers

- Q1 What is this page for, and when would you open it? A: to look up a setting's keyword, default,
  the fits that read it and what it changes; open it when a guide page names a setting or before
  changing one (opening paragraph).
- Q2 What is the default number of outer folds, and how do you change it with a keyword? A: 10
  (`CrossFitting.n_folds`); pass `n_folds=5` to `estimate` (Folds table). `AdaptiveTMLEMethod`
  uses 5 ("Where a method changes a default").
- Q3 Which settings does an exact-times survival fit ignore or refuse? A: every setting whose "used
  on" cell lacks "exact times", e.g. `outcome_learner`, `submodel_alpha`, `band_reference`,
  `ratio_trim`; a fit refuses a setting it does not read when changed from its default (intro).
  Exact times also changes `max_iter` 500, `step_size` 0.1, `tol` None, and takes `TMLEMethod` only.
- Q4 Where do you find whether a fit reports an interval? A: "Intervals and bands" for the settings
  (`alpha`, `n_bootstrap`, `simultaneous`) and the linked "How every method reports uncertainty"
  page; `ratio_trim` notes a trim that moves a ratio removes the interval.
- Q5 What would you change to fit with your own learners? A: the learner slots in "Models and
  learners" (`outcome_learner=`, `treatment_learner=`, ...), each an unfitted scikit-learn
  estimator; `None` is the default Super Learner library.
- Q6 What should you not conclude from the page? A: that a setting applies to every fit (the "used
  on" column limits it; a kind of fit outside that column raises an error on a changed setting);
  that `stratify_by` stratifies folds (no fit applies it yet); that `submodel_alpha` is the interval level;
  that `None` always means the same default (methods change some, last section); that turning on
  `screen_treatment` alone drops covariates (`min_retain=None` keeps all).
- Q7 When is the simultaneous band off by default? A: with `simultaneous=None`, DR-TMLE over time
  (event outcomes only) reports an interval for each estimate and no band, and collaborative TMLE
  over time reports no interval; the selecting collaborative TMLE strategies report no interval; a
  point fit with repeated outer splits and several estimates raises an error until
  `simultaneous=False`; other fits with several estimates add the band (paragraph after
  "Intervals and bands"; "Where a method changes a default").

## Claim ledger (new page)

Every table row is tied to the code by `tests/unit/test_documentation_settings.py`: keyword
(`SHORTCUTS`), default (dataclass field default), "used on" (`estimator_kwargs` read check per
engine, `_READ`, `ATMLE_FIELDS`), method option tables (class own fields and defaults) and the
changed-default table (`estimator_kwargs` resolution and class defaults). "What it changes" cells
and the prose paragraphs are checked by the accuracy review against the field docstrings and the
engines.

| claim | check |
| --- | --- |
| a fit that does not read a changed setting raises | `test_a_fit_refuses_a_setting_it_does_not_read` (point and over time, every group field) with a mutation control; exact times `survival/data.py` `_READ` refusal; trial `ATMLE_FIELDS` refusal. Was false for point fits given `pseudo_learner`/`censoring_learner`/`competing_learner`; PR B adds the refusal |
| screening keeps p-value below `screen_threshold`; `min_retain=None` keeps all | `learners/screeners.py:76-101`. The `ModelSpec` and `CorrelationScreener` docstrings' "absolute correlation" wording is a pre-existing code-doc defect, reported for a separate fix |
| `g_bounds="auto"` rule | `utils/bounds.py:123-130` |
| exact-times `tol=None` rule | `survival/engine.py:462-464` |
| C-TMLE / DR-TMLE over time fit only an event outcome with a baseline treatment | `study.py:7642-7666`, engine `OUTCOME_REFUSAL`/`SEQUENTIAL_REFUSAL` (accuracy review 1, finding 3) |
| repeated point fits with several estimates raise under the default band; selecting C-TMLE strategies report no interval | `estimators/tmle.py:3314-3328`, `estimators/ctmle.py:1945` |
| collaborative TMLE over time reports no interval | `longitudinal/collaborative.py:1616`, inference.md:313 |
| `stratify_by` is refused when cross-fitted and ignored in sample | `methods.py:577-585`, `estimators/tmle.py:6921-6940` |

## Rounds

- Accuracy 1 (`accuracy-review-1.md`): fix then pass; budget 2500 approved. Blockers: screening
  wording (page now states the code's rule; docstring defect reported separately), point fits
  silently accepting the three over-time learners (refusal added with a test). Majors and minors
  fixed; changed-default derivation made generic over every method; three mutation controls
  added.
- Persona 1: Q1-Q3, Q5, Q7 correct; Q4 points to the inference page (correct per key); Q6 assembled.
  Blocking flags fixed: `effect` and the group objects named, "engine" dropped, Super Learner
  glossed, adjustment set, outer folds, learned-rule value, ATT/ATC, `q_bounds` consequence, the
  selecting strategies, method names expanded, `guard` letters, the three reference estimators;
  one-line intros with links for EP, sequential IPW, parametric g-formula; the band paragraph split.
- Persona 2: quiz correct (Q6 weakly supported). Blocking flags fixed: section headings carry
  their object (`## Folds: \`CrossFitting\``, test keys updated), the band-paragraph scope matched
  to the changed-default table, `g_bounds` over time, `q_bounds` advice, `stratify_by` values,
  `bootstrap_resampling` "auto", the grid-survival wording.
- Persona 3: quiz correct. Blocking flags fixed after the round: TMLE expanded, hazard and score
  glossed, `effect` linked to the quickstart, "pointwise" stated in plain words. Per the guide,
  three rounds is the stop; these fixes were not re-read by a fourth persona (reported in the PR
  body). Not fixed by choice: `q_bounds` placement (the quickstart covers continuous outcomes),
  which learner slots a basic fit needs (methods-learners "Learner choices" owns it), the
  screening row (Fix-20 rewrites screening).
- Budget: page grew to 2494 of 2500 through the review fixes; trimmed the density-ratio and
  keyword-list sentences to stay under.
- Accuracy 2 (`accuracy-review-2.md`): fix then pass. Majors fixed: collaborative TMLE over time
  reports no interval; repeated point fits raise under the default band; `stratify_by` applied by no
  fit. Minors and nits fixed (refusal sentence tied to the "used on" column, `nuisance_bound`,
  `tol`, score wording, reduced regressions, `effect`, derivative cell, refusal alternative).
  Budget re-set to 2750. Not done: IPW censoring weights in the one-line intro (optional), "lists
  all 18" left untested (true today).

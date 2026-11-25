# X110 part (a) plan, rev 1: one "Confidence intervals" section

Base: cleverly-tmle main `0649a94f`. Docs only; no code, test or study change beyond the prose
ledger and, if a new fence needs it, nothing in `PRELUDES` (the page already has the `_RESULT`
prelude).

## 0. Findings re-checked on current main

| id | still true at `0649a94f` | evidence |
| --- | --- | --- |
| UG-01 | yes. `data-design.md:46-50` and `results-assessment.md:237-243` state "below 10 such clusters, or 20 for longitudinal TMLE" as universal. `results-assessment.md:202-206` states the exception, so the page disagrees with itself | `src/cleverly/_inference_status.py:118,142,173-181`: defaults 10 and 20; `CLUSTER_INTERVAL_FLOORS` in-sample TMLE 6, stacked 10, fold-evaluated 8, cross-fitted DR-TMLE with a declared mechanism 8, in-sample LTMLE 6, cross-fitted LTMLE 4, each for its measured contrast only (`MEASURED_CONTRASTS`, `:190-205`). `technical-reference/inference.md:527-528` repeats the simplification; X115 owns that line |
| UG-02 | yes. `results-assessment.md:248` says "Use `Inference(simultaneous=True)`"; examples at `:1137`, `:1191`, `:1233` pass `simultaneous=False` unexplained | `methods.py:866-872` (`None` = band wherever the engine can build one, except C-TMLE and DR-TMLE on an event outcome over time). Run (below): a default `CounterfactualMean` fit prints "Simultaneous 95% bands" |
| UG-03 | yes, `results-assessment.md:35-43` | `inference.md:39-110`: exceptions keep `interval_scale == "identity"` (`att`, `atc`, a contrast over more than two arms, a median over repeated splits, a survival risk difference); `effective_df`; df column below 250 (`:109`) |
| UG-04 | yes, `reading-output.md:120-140` omits the skew note | run below: note [1] of a continuous summary |
| UG-13/UG-20 | yes. No reader page shows `alpha`, `n_bootstrap` or the band options in use. `settings.md:118-142` (X109, merged) now lists every `Inference` setting with its default, so this section links that table and does not copy it | `methods.py:855-948`; `point-treatment-tmle.md:353` (`n_bootstrap > 0` experimental, X55 (a) in sample, F2 stacked), `:392` (only the default band is measured) |

Run at `0649a94f` (`make_linear_ate(n=400, seed=21)`, linear learners, default cross-fitting,
`q_bounds` declared): `CounterfactualMean` summary shows the band block and note "[2] ... No
validation study covers the bands for this kind of fit, so cleverly marks them experimental",
while both `ey[...]` read `supported`, `interval_scale == "skew_t"`, `effective_df` 363 and 303,
no df column. `ATE` with `alpha=0.1, n_bootstrap=50`: a "90% CI" column, a "Bootstrap (iid
resampling, 50 usable replicates)" table with `bootstrap SE` and `percentile 90% CI`, the Wald
`ci` unchanged, and `ate.bootstrap.support.label == "experimental"` (reason names F2).
`simultaneous=False`: `result.simultaneous is None`. The support code never reads `alpha`
(`grep alpha src/cleverly/_support.py src/cleverly/_support_rows.py`: no hit).

## 1. Scope

A new H2 section in `docs/user-guide/results-assessment.md`, **"Confidence intervals, the
bootstrap and bands"**, placed right after "Reading a summary" (the part (b) split will keep it on
the "read and save results" page, so its anchor survives). It answers "which interval do I get,
and how do I change it", for a point-treatment fit first, with links out for the over-time pages
(`longitudinal.md`, `survival.md` already cover their own bootstrap and band).

Content, main path first:

1. **The interval you get.** 95% by default, from the standard error of each row's contribution.
   Yes/no outcome means on a scale that stays in range, their difference built from the two
   means' intervals; continuous outcomes the skew-widened t. The ordinary symmetric interval for
   the exceptions (one sentence listing them). `estimate.interval_scale` names which one
   (`"range_logit"`, `"mover"`, `"skew_t"`, `"identity"`), `estimate.effective_df` the t degrees
   of freedom, and the summary prints a `df` column only when some estimate's df is below 250.
   Link `inference.md#small-sample-scale`. This replaces the paragraph at `:35-43`, which keeps
   one sentence and a link to the new section.
2. **Change the level.** `alpha=0.1` gives 90% intervals (keyword or `Inference(alpha=...)`); the
   support label does not change with `alpha`. One short fence.
3. **Add a bootstrap.** `n_bootstrap=199` refits every model on each resample and adds a
   "Bootstrap" table with a bootstrap SE and a percentile interval beside the usual interval,
   which it does not replace. `bootstrap_resampling` resamples clusters when the design declares
   them. On a point-treatment fit the bootstrap reads `experimental` (link the owner row,
   `point-treatment-tmle.md` table at `:353`, and X55, F2); `bootstrap_interval="bca"` is
   refused there. Read the label in `estimate.bootstrap.support`. Same fence as 2, so one fit.
4. **Clusters.** One paragraph: t with cluster count minus 2 below 40 clusters; under the fit's
   floor the interval reads experimental; below 3, no interval. The floor is 10 for most fits and
   20 over time, lower only for the one contrast a registered study measured for that kind of fit
   (no numbers; link `inference.md#few-clusters`, which holds the floor table). Fold-evaluated
   fits use cluster count minus folds (keep the `data-design.md` sentence, linked).
5. **Bands.** On by default when a fit reports several estimates; `simultaneous=False` turns it
   off; name the fits where `None` means no band (C-TMLE and DR-TMLE on an event outcome over
   time) and the repeated-splits refusal by linking `settings.md#intervals-and-bands-inference`
   rather than restating. The band covers all estimates at once, so it is wider; logit scale for
   probabilities; the dose-response exception. The band carries its own label
   (`result.simultaneous.support`): only the default band (Mammen, logit, normal reference,
   10,000 draws) is measured, any other option reads experimental, and even the default band can
   read experimental while each interval reads supported (the run above). No band on a fit with a
   t reference. Say once why the later examples on the page pass `simultaneous=False`: each reads
   one estimate.
6. A short table "option, what changes, label" for `alpha`, `n_bootstrap`,
   `bootstrap_resampling`, `simultaneous`, and the band options, label column linking the owner
   rows. Short, because `settings.md` holds defaults.

Edits elsewhere:

- `results-assessment.md` "Contrasts and simultaneous inference" (`:229-258`): delete the cluster
  paragraph (`:236-243`) and the band paragraph (`:248-255`), replace with one sentence linking
  the new section; keep the contrast, ratio, Wald-test and inherited-status material.
- `results-assessment.md` "Read the support label" (`:176-182`) and "Result structure"
  (`:197-206`): keep; add the new-section link in place of the duplicated floor numbers in
  `:202-206` (it is correct but repeats the floors; replace with "below the fit's floor (see
  [clusters](#...))").
- `data-design.md:46-50`: rewrite the floor sentence as in item 4 and link the new section plus
  `inference.md#few-clusters`.
- `reading-output.md` "Labels, warnings and notes": one sentence on the skew-widened interval
  note, linking the new section.

Out of scope: `technical-reference/inference.md:527-528` (X115 (a) owns it, per the scope); the
page split (part (b)); refutation (c); `CoverageStudy` (d).

## 2. Checks

- New fences: one fit on the `_RESULT` prelude's `study` (`study.estimate(ATE(), ...,
  alpha=0.1, n_bootstrap=..., cross_fit=False, random_state=...)` with linear learners and a small
  `n_bootstrap`, such as 20, to stay fast; the text says 199 for real use). Check the prelude's
  outcome is binary so no `q_bounds` is needed, or pass `cross_fit=False`.
- `pytest -q tests/unit/test_documentation_runtime.py -k results_assessment` and the link/anchor
  tests (`tests/unit/test_documentation*.py -k "link or anchor"`), `ruff format --check` over the
  tree, `python -m tests.prose` then judge, `--update`, reasons in `tests/prose-report.md`,
  `nox -s docs`.
- No reader review: the scope requires it for (b), and this is a new section, not a page
  rewrite. The implementation review reads the section as the data-scientist reader.

## 3. Open questions

1. Put the section in `results-assessment.md` now, or wait for the split? Recommend now: (a) can
   merge first per the scope, and placing it after "Reading a summary" means (b) moves it intact.
2. Fix `inference.md:527-528` here too? Recommend no: X115 (a) owns it; note it in the PR.

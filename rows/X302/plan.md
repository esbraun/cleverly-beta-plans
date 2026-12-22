# Audit batch B: support reasons and derived labels

Rev 3, 2026-12-22. One plan for X214, X215, X225, X227, X233, X284, X302 and X305
([handoffs/batches.md](../../handoffs/batches.md)). Each row's evidence and acceptance checks are in
`rows/<ID>/scope.md`. Code is cited at cleverly-tmle `claude/x151-f18-pr` @ 6afacaede, which the
batch branch `claude/project-thread-6fas3o` builds on and which merges first. All eight findings
were confirmed there by reading the code.

No row changes an estimate, a variance, an interval, a threshold or an inference status. Only X225
changes a label, from `supported` to `experimental`, and only where no study supports it. Nothing
here touches study code or needs a rerun.

## Shared: numbers that must read as different

New `cleverly.utils.text.distinct_texts(*values, spec=".4g") -> tuple[str, ...]`. Every value is
printed in `spec`. When two unequal values then share a text, all are printed at one common `g`
precision: the smallest one, no lower than the digits already shown, at which every unequal pair
differs (17 digits at most, which separates any two doubles). One precision for all sides keeps
their order, so the printed comparison is true. Callers print every returned text, the limit
included. It only formats: no comparison or tolerance reads it. Tests: 0.25001 against 0.25; a
`.0f` count of 19.6 against a floor of 20; and, over seeded random near-ties and adjacent floats,
unequal values give unequal texts whose parsed order is the order of the values.

## X214 (docs)

The paragraph "In the dose-response pilot" of `docs/technical-reference/dose-response.md`, and the
same readings in `docs/roadmap.md` X95, which quote 0.922, 0.948 and 0.921 against the current CSV.
Both separate three things: the pilot, which read the sample Kish size; the previous registered run
at `58538bfa`, before X158-F6 changed the score weights, the label's Kish size and the floor (50 to
60), whose tail split was 3,350 to 650; and the current run at `d04af48c`. Current values, from
`pair-support.csv`: stratified pair (h = 1, a = 0.25, V = 1), n = 8,000, mean node Kish 139, 4,000
of 4,000 fits above the floor, coverage 0.927, SE ratio 0.96; `tail` pair, 2,354 fits above the
floor covering 0.937 and 1,646 below covering 0.933. Keep the limitation that one pair near the
floor validates nothing elsewhere.

Test over both pages, on the passage about the current run: read the counts and rates out of the text, assert how many were found, and
compare them with the CSV row keyed by scenario, pair, stratum and floor group. Negative control:
the same check fails on the previous paragraph's text.

## X215 (text)

`low_dose_support_plugin` in `_inference_status.py`. The status reads the declared floor, which a
user may raise above the study's 60, so the text names both. `shown_reason`: the effective or
window row count is below the declared floor; below the default floor of 60, the registered study
reports coverage only for the fits that happened to fall there, which does not establish coverage;
X95. `reason`: an acceptance study on fresh seeds accepted the default floor of 60, instead of
"provisional until". `plain_reason` makes the same claim about 60 and not about the declared floor.

Tests: the returned reason of `_pair_support(..., True)` holds the scope clause and the old
sentence fails the same check; the above-floor call returns its input unchanged; a declared floor
of 200 reads true; the CSV has below-floor fits.

## X225 (label)

`combine_support(kind=...)` checks only inputs whose row it finds, so a supported record without a
row, or with a row id the registry does not hold, passes unchallenged. Change: with a `kind`, such
a `supported` input makes the result experimental, unless the record licenses the quantity itself.
The reason does not deny evidence, since a study may measure a quantity the helper cannot
recognize: "This estimate's inputs name no registered support row, so their record does not establish that a
study measured this derived quantity." `Support` gains `derives: tuple[str, ...] = ()`, the derived
quantities a rowless record licenses, and `combine_support` gains `quantity=None`.
`ratio_contrast` passes `quantity="risk ratio"` for `kind="rr"` without `complement`.
`mediation_support` sets `derives=("risk ratio",)` for a binary outcome of a functional measured on
the ratio scale, which is the interventional one. `smooth_contrast` passes no quantity, because an
arbitrary function cannot be identified; `MediationResult.contrast()` already reads experimental.

The fit's own effects are built with the same helpers, so the mediation builders set each effect's
support from `mediation_support` explicitly. `MediationResult._unmeasured` combines the inputs
without a kind and adds its specific reason with X5, so that reason stands alone and once. Other
rowless producers do not reach the rule with a kind (review R8): continuous-time results replace
the helper's support, and the dose response, effect curves and exposure ranking pass no kind.

Tests: one seeded binary fit with and without `Z`; natural ratio, odds ratio, a smooth transform
and the measured interventional ratio, helper against result method: equal numbers, equal labels,
the helper's reason states the missing evidence and the method keeps its specific reason once. The
label of every fit-reported effect (static difference, static ratio, continuous, incremental) is
unchanged. A row-carrying estimate is unchanged, and an unknown row id reads as no row. Mutation control: without the rowless branch the
natural ratio reads supported.

## X227 and X305 (formatting)

Use `distinct_texts` in each reason that prints a configured value beside the limit it failed:
`dose_response_support` (support floor), `truncation_reason` (each endpoint with the studied one,
point and longitudinal), `nuisance_floor_reason`, `range_reason` (tilt ratio and tilt deltas),
`mediation_support` (tilt ratio and bound), the sparse-arm notes (count and floor, `.0f`) and
the concentrated-leverage note (`.2f`). A text that prints `:g` today passes `spec="g"`.

Tests: dose floor at both adjacent floats, 60 itself and 45, in the pair and band reasons;
`nuisance_bound` exact, inside the 1e-9 tolerance and 0.010001, both splitting choices; the
propensity pairs (0.025001, 0.975) and (0.025, 0.974999) at n = 4,000; the mediation bound just
above its automatic one at n = 800 and 1,000. Ordinary values keep their current text exactly.

## X233 (text)

`support_for` adds `RATE_CONDITION_SENTENCE` to every supported interval. For an SNMM key it adds
`STRUCTURAL_RATE_CONDITION_SENTENCE` instead: the same rate condition; no held-out report exists
for this method; `result.structural_diagnostics.learner_diagnostics` holds a Super Learner's inner
cross-validated risks, of the first split when the fit repeats, and is empty for a plain learner;
compare learners on held-out rows yourself; no such check proves a rate. `_combine` strips either
sentence in both places it strips one now. The structural `nuisance_models` refusal in
`assessment.py` says the same, and that `n_constant_fits` counts classification regressions
with a one-class fold, the largest count over splits, and does not check the outcome fits. `nuisance-learners.md` and `structural-dynamic-effects.md` follow. Blip fits hold
a held-out report of their first stage, so they and every other method keep the general sentence;
the docs say that a blip fit's second stage keeps only the Super Learner record.

Tests: a plain and a wrapped SNMM fit (reason, `nuisance_models` status, record counts of 0 and
more than 0); an SNMM interval and point-only pair combine to one supported record; an LTMLE fit
keeps `result.assess()` in the reason and returns held-out losses.

## X284 (text)

Two records say "J - 2 degrees of freedom". The df an interval uses is `reference_df` capped by the
arm leverage: the summary's df column, and in a frame the smaller of `reference_df` and
`leverage_df`. Both records now name those, "at most J - 2". They do not name `effective_df`, and
no number, because a cap or a contrast can change it after the reason is written. The rest differs
by record.

- `unmeasured_estimand_plugin`: no registered study sets an interval floor for this estimate below
  40 clusters; a study at one cluster count does not set one; the floor reason says which case it
  is. The recorded reason `"no study"` becomes `"no floor study"` in `UNMEASURED_REASONS`, both
  `NO_STUDY` constants, the two fallback literals and the doctest of `estimand_interval_floor`, the
  tests that pin it, and the docs and docstrings that say no study measured the estimate.
- `few_cluster_estimand_plugin`: no registered study supports this estimate's interval below its own
  floor, and the fit has fewer clusters. The current "measured it only from its own floor" is false,
  since the studies ran counts below most floors.

No floor and no status moves. Tests: the three audited paths (iterated mean, one-step hazard,
iterative hazard) at J = 25, each arm and contrast: status and interval as before, and the df the
text names equals the displayed one and rebuilds the interval, while J - 2 does not. The arm-0 risk
is the measured target and arm 1 the unmeasured one. A leverage-capped point contrast, whose
interval df is below its `reference_df`, and a fit with one row per cluster. The reason, summary and frame of each record hold its
own sentence and no denial.

## X302 (text)

`sparse_arm_plugin` is stamped in five cases, and its text claims a measured shortfall and a
widened interval in all of them.

| case | count | variance widened | texts after the change |
| --- | --- | --- | --- |
| arm estimate | below floor | yes | few rows, widened |
| arm estimate with one dominant row or cluster | above floor | yes | concentrated, widened |
| arm estimate, replicate weights or cluster jackknife | below floor | no | few rows, not widened |
| composition, regime or longitudinal fit (`label_sparse_arms`) | below floor | no | few rows, not widened |
| direct Riesz, or a `nan` count | none | no | no count |

- `shown_reason` says that the weights of an arm sit on few effective rows, or mostly on one row or
  cluster, where no registered study supports the interval. That is true in each measured case, and
  the note after it gives the count.
- With no count, `_sparse_support` writes `ARM_COUNT_UNAVAILABLE_REASON` (no count of effective rows
  is available, so the floor cannot be checked and the variance has no leverage correction; F44)
  in place of the record's `shown_reason`: by a `shown=` override of `support_for` when the sparse
  status rules, and in the append branch when another shown status outranks it, whose own reason
  stays. For a draw without counts it stands alone, because "not derived for this estimand" is
  false for a Riesz ATE. A `nan` composition keeps that note and "No count of ... can be read".
- The estimates summary picks one of three plain sentences: no count, when
  `ARM_COUNT_UNAVAILABLE_REASON` is in `support.reason`, which derived estimates inherit; widened,
  when `leverage` is set and scales the variance; else few rows, not widened. The record's
  `plain_reason`, `reason` and `assessment_note`, which readers of a status alone print, are true
  in all five cases. An estimate built outside a classified fit prints the record's `plain_reason`.
- `band_support` and the bootstrap summaries call `support_for` themselves. They use the no-count
  text when an estimate they cover holds it.
- `docs/technical-reference/inference.md` on the Riesz representer follows.

Tests: direct Riesz ATE and RR and a contrast of its means; `with_arm_leverage` below, at and above
the floor, and concentrated with a count above it; the band of two Riesz
means; a composition below its floor; a replicate-weight fit; a no-count
estimate under an outranking status. Each checks the reason, summary and frame. Variance, status,
label and evidence are compared with values stored from the commit before the change, with a
relative tolerance.

## Order, checks and handoff

One commit per row: helper with X227 and X305 (two commits), X214, X215, X225, X233, X284, X302.
Targeted tests per row, then the modules that read these texts; `ruff`, `mypy`, `nox -s docs`,
`tests.docs_impact` and `tests.prose` before the PR. Tutorials whose
printed output changes are re-executed: `msm-projections`, `collaborative-tmle` and
`schedules-and-intensity` print the sparse-arm sentence. After X151 merges, merge main, rerun the affected tests, open the
PR.

## State after the split (2026-12-22)

The other seven rows merged in cleverly-tmle #1252 (`12764c199`). X302 stays open because it rewrites
arm-leverage notes that exist only on X151's branch.

- Code: cleverly-tmle `claude/project-thread-6fas3o` @ `346508c85`, all eight rows on X151's branch
  tip `54729ba69`. X302 is in `4750ce094`, with review fixes in `e82398f4b` and `346508c85`.
- Next, once X151's library PR is on main: carry only X302's part to main, and keep main's version of
  everything #1252 changed. Rerun the affected tests, mypy, ruff and `docs_impact`, and the
  tutorials msm-projections, collaborative-tmle and schedules-and-intensity. Then review and PR.
- Check in the same PR: `ParameterEstimate.effective_df` (`influence.py`) seems to contradict its
  docstring for a fit with one row per cluster.

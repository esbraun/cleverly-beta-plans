# Audit batch B: support reasons and derived labels

Rev 1, 2026-12-22. One plan for X214, X215, X225, X227, X233, X284, X302 and X305
([handoffs/batches.md](../../handoffs/batches.md)). Each row's evidence and acceptance checks are in
`rows/<ID>/scope.md`. Code is cited at cleverly-tmle `claude/x151-f18-pr` @ 6afacaede, which the
batch branch `claude/project-thread-6fas3o` builds on and which merges first. All eight findings
were confirmed there by reading the code.

No row changes an estimate, a variance, an interval, a threshold or an inference status. Only X225
changes a label, from `supported` to `experimental`, and only where no study supports it. Nothing
here touches study code or needs a rerun.

## Shared: numbers that must read as different

New `cleverly.utils.text.distinct_text(value, *others, spec=".4g")`: `value` in `spec`, or, when
that text equals the text of an unequal `other`, the shortest `g` precision (up to 17 digits, which
round-trips a double) at which it differs from each of them. Equal values keep the short text.
It only formats. No comparison or tolerance reads it.

## X214 (docs)

`docs/technical-reference/dose-response.md`, the paragraph "In the dose-response pilot". Split it
in two: the pilot (sample Kish label, earlier score), then the current registered run at
`d04af48c`, with the node-Kish floor. Current values, from `pair-support.csv`: stratified pair
(h = 1, a = 0.25, V = 1), n = 8,000, mean node Kish 139, 4,000 of 4,000 fits above the floor,
coverage 0.927, SE ratio 0.96; `tail` pair, 2,354 fits above the floor covering 0.937 and 1,646
below covering 0.933. State that the first registered run, before the score and the floor changed,
split that cell 3,350 to 650, and that its numbers do not describe the current label. Keep the
limitation that one pair near the floor validates nothing elsewhere.

Test: parse the counts and rates out of the page and compare them with the CSV row keyed by
scenario, pair, stratum and floor group. Negative control: the same check fails on the previous
paragraph's numbers (3 of 4,000, 0.921, 0.922, 0.948).

## X215 (text)

`low_dose_support_plugin` in `_inference_status.py`. `shown_reason`: the registered study reports
coverage below its floor only descriptively, on the fits that happened to fall there, so no study
establishes the interval's coverage there; X95 holds the measurements. `reason`: the floor of 60
was accepted by an acceptance study on fresh seeds, instead of "provisional until". `plain_reason`:
"not validated there" instead of "not measured there". The text says rows or window count, since
either can put a pair below.

Tests: `_pair_support` above and below the floor; no record text says "provisional" or "no
registered study measures"; the CSV has below-floor rows with replicates, so the denial would be
false.

## X225 (label)

`combine_support(kind=...)` checks only inputs that name a row, so a supported record without a
row passes unchallenged. Change: with a `kind`, a `supported` input with `row is None` makes the
result experimental, with a reason saying that its evidence licenses no derived estimate, unless
the record licenses the quantity itself. `Support` gains `derives: tuple[str, ...] = ()`, the
derived quantities a rowless record licenses, and `combine_support` gains `quantity=None`.
`ratio_contrast` passes `quantity="risk ratio"` for `kind="rr"` without `complement`.
`mediation_support` sets `derives=("risk ratio",)` for a binary outcome of a functional measured on
the ratio scale, which is the interventional one. `smooth_contrast` passes no quantity, because an
arbitrary function cannot be identified; `MediationResult.contrast()` already reads experimental.

The fit's own effects are built with the same helpers, so the mediation builders set each effect's
support from `mediation_support` explicitly. `MediationResult._unmeasured` combines the inputs
without a kind and adds its specific reason, so no reason appears twice.

Other producers of rowless supported records: the dose response, effect curves, continuous-time
survival (point and longitudinal), exposure ranking. Continuous-time results replace the helper's
support with their own, so they do not move. The implementation checks the rest and lists each in
the commit.

Tests: on one seeded binary fit with and without `Z`: natural ratio, odds ratio, a smooth
transform, the measured interventional ratio; helper against result method, label and numbers, with
label `supported` only for the interventional ratio. Fit-reported effects keep their labels. A
row-carrying estimate is unchanged. Mutation control: without the rowless branch the natural ratio
reads supported.

## X227 and X305 (formatting)

Use `distinct_text` in each reason that compares a configured value with a limit:
`dose_response_support` (support floor), `_bound_text` in `truncation_reason` (each endpoint
against the studied one, both pairs, point and longitudinal), `nuisance_floor_reason`,
`_split_sentences` (tilt ratio and tilt deltas), and `mediation_support` (tilt ratio and bound).
The sparse-arm notes "about 30 effective rows (floor 30)" have the same defect and take it too.

Tests: dose floor at both adjacent floats, 60 itself and 45, in the pair and band reasons;
`nuisance_bound` exact, inside the 1e-9 tolerance and 0.010001, both splitting choices; the
propensity pairs (0.025001, 0.975) and (0.025, 0.974999) at n = 4,000. Ordinary values keep their
current text exactly.

## X233 (text)

`support_for` adds `RATE_CONDITION_SENTENCE` to every supported interval. For an SNMM key it adds
`STRUCTURAL_RATE_CONDITION_SENTENCE` instead: the same rate condition; no held-out report exists
for this method; `result.structural_diagnostics.learner_diagnostics` holds a Super Learner's inner
cross-validated risks and is empty for a plain learner; compare learners on held-out rows
yourself; no such check proves a rate. `_combine` strips either sentence. The structural
`nuisance_models` refusal in `assessment.py` says the same about plain learners, and
`nuisance-learners.md` and `structural-dynamic-effects.md` follow. Blip fits and every other
method keep the sentence, once their assessment is checked to hold a report.

Tests: a plain and a wrapped SNMM fit (reason, `nuisance_models` status, record counts of 0 and
more than 0); an LTMLE fit keeps `result.assess()` in the reason and returns held-out losses.

## X284 (text)

`unmeasured_estimand_plugin` and `few_cluster_estimand_plugin` say "J - 2 degrees of freedom" and
the first says no study measured the estimate below 40 clusters. New text: a Student t reference
with the estimate's own degrees of freedom (`reference_df`), at most J - 2; no registered study
sets an interval floor for this estimate below 40 clusters, and a study at one cluster count sets
none. The text names the field, not the number, because the leverage cap and a post-fit contrast
change the number after the reason is written. The recorded reason `"no study"` becomes
`"no floor study"`, for the same false denial, in `UNMEASURED_REASONS`, both `NO_STUDY` constants
and the docs. No floor and no status moves.

Tests: the three audited paths (iterated mean, one-step hazard, iterative hazard) at J = 25: each
arm and contrast keeps its status and interval, `reference_df` is under 23, and neither the
reason, the summary nor the exported frame says "J - 2 degrees" or denies a measurement; the arm-0
risk is the measured target and arm 1 the unmeasured one.

## X302 (text)

`sparse_arm_plugin` is stamped in three cases: a measured count below the floor with the
correction, a measured count without it, and no count at all. Its one text claims a measured
shortfall and a widened interval in all three. Change: `_sparse_support` writes, when there is no
count, `ARM_COUNT_UNAVAILABLE_REASON` (no count is available, so the floor cannot be checked and
the variance has no leverage correction; F44) in place of the record's `shown_reason`, through a
`shown=` argument of `support_for`. Both no-count callers use it: a draw without counts in
`with_arm_leverage`, and a `nan` count in `label_sparse_arms`. The summary prints a second plain
sentence for an estimate whose `leverage` is `None`, which claims neither. The record's own
`plain_reason`, `reason` and `assessment_note`, which status-only readers print, cover both cases.
Other reasons of the estimate, such as an option mismatch, stay in place.

Tests: direct Riesz ATE and RR; `with_arm_leverage` below, at and above the floor, and concentrated;
the reason, the summary and the frame; variance, status, label and evidence unchanged.

## Order, checks and handoff

One commit per row: helper with X227 and X305 (two commits), X214, X215, X225, X233, X284, X302.
Targeted tests per row, then the modules that read these texts; `ruff`, `mypy`, `nox -s docs`,
`tests.docs_impact` and `tests.prose` before the PR. Tutorials whose printed output quotes a
changed sentence are re-executed. After X151 merges, merge main, rerun the affected tests, open the
PR.

# Accuracy review of the answer key, and the implementation review

## Key review, round 1 (Opus medium, repository access): CHANGES NEEDED

Every stored output reproduced on a rerun to `refute`. Confirmed: the target of `LearnedRuleValue`
with fold evaluation, which `refute` tests hold the realized rule, which sensitivity analyses read
`unavailable`, the lottery declaration, the study and probe numbers, and that the dropdowns hold
only conditions and limits (73 and 52 words).

| # | finding | remedy |
| --- | --- | --- |
| 1 | Q7 answerable from general knowledge of cross-validation | Q7 replaced: why the lottery fit may use every patient and the learned rule may not; `lottery-heading` now says the lottery is fixed before anyone looks at an outcome |
| 2 | "no standard error allows for that, so such a score has no honest interval" is false for the logistic model (Donsker class, vdL and Luedtke 2015 Section 6) | `failure-reading`: "with a flexible model such as the forest, no standard formula for an interval allows for ..."; Q7 and ledger row 34 |
| 3 | "does slightly worse than usual care" understates a harm about as large as the benefit | `title`: "harms patients with low need"; Q1, row 1 |
| 4 | deleting `association`'s "simulation only" line left `print(` open | the print fits one line again; every cell compiles with its marked lines removed (checked by script) |
| 5 | "no simulation study backs a verdict" is the wrong reason; a pass also needs SE and coverage | `refute-generated-reading`: 20 refits are fewer than the 400 its study needs; pass also needs matching SEs and coverage; row 53 |
| 6 | the interval also fails at 2,000 when the effect is weak for everyone (`weak_blip` meets C3) | `rule-reading` Details reworded; Q6, row 28 |
| 7 | the 0.9413 law has a wrong outcome model, not "the same form" | `method-evidence` row split by law; row 45 |
| 8 | the rules miss patients from -0.1 to about 0.2, not "just below 0" | `rule-reading`; row 24 |
| 9 | the sensitivity limits are one-sided | `sensitivity-reading` says so and why they sit inside the two-sided interval; row 42 |
| 10 | need lowers staying home only without navigation | `association-reading`; Q3; row 61 |
| 11 | "had every patient been offered navigation by that rule" | "had the offer followed that rule for every patient"; row 7 |
| 12 | `interpret` dropped the good-enough-model condition | added; row 62 |
| 13 | `estimands.md` edit incomplete; stale `simulated_confounding` docstring and `point-treatment-tmle.md` sentence | `estimands.md` names the bootstrap tests and the generated-outcome refusal; docstring and technical-reference sentence corrected |
| 14 | record omits that `simulated_confounding` runs on the learned rule | record.md row extended |
| 15 | ledger rows missing | rows 54 to 62 added; "benchmark" now defined in `sensitivity-heading` |

## Implementation review (Opus medium): one blocking finding

| # | finding | remedy |
| --- | --- | --- |
| 1 | the three new functions missing from `docs/api/object-index.rst` (`test_the_categorised_pages_and_the_object_index_agree` failed) | added |
| 2 | the fold-truth test could pass with a late-binding bug | test recomputes each fold's value with scikit-learn and checks the folds differ |
| 3 | `learned_rule_truth` accepted any fit | refuses a fit that is not `LearnedRuleValue`, or of another outcome or treatment; tested on an ATE fit |
| 4 | orphan page, no index row | retained: the X68 brief keeps `docs/examples/index.md` for the index step |
| 5 | notebook code clarity (`thread_limit`, `regimes.values`, wrapped print) | comments added; the print fits one line |
| 6 | unwrapped prose lines | rewrapped |
| 7 | at-a-glance percentages pinned only through the narration test | no action |

## Final accuracy review, round 1 (fresh Opus medium, repository access): FINDINGS OPEN

Confirmed against a rerun: the fold cutoffs (-0.02 to 0.193) and the fold-share explanation, the
settle-on-one-rule claim (C3), "no interval of its own" and the missing gain over current practice
(X11), the overlap and clear-best-rule definitions, the correction-step description, that only
matched patients carry weight, both strength readings, the 400-refit evidence text, the protocol
field list, the study numbers, and the dropdown contents.

| # | finding | remedy |
| --- | --- | --- |
| 1 | round-4 quiz overstated: Q2 and Q7 partial | persona-round-4.md regraded |
| 2 | ledger rows 23, 24, 58 stale | updated |
| 3 | placebo offers "mimic the real ones" | "shuffles the recorded offers among patients, so the share offered stays the same but the offer can have no effect" |
| 4 | `t` is in standard errors of the 20 refits' mean | corrected |
| 5 | one-sidedness alone does not put the limits inside the interval | "which sit inside the two-sided interval here because the shift is tiny" |
| 6 | `density_kind="known"` declares fixed chances; it does not pass them | "declares that they were fixed in advance, so the interval treats them as exact" |
| 7 | the offer helps every patient above 0, not "mostly" | "helps every patient in this simulation" |
| 8 | `reference=` on `RegimeMean` only marks the baseline | "marks the baseline for comparisons" |
| 9 | "well under one standard deviation" stretches the -0.61 to 0.57 intervals | "within about six tenths of a standard deviation" |
| 10 | unwrapped prose lines | rewrapped |

## Final accuracy review, round 2: PASS

The reviewer confirmed the ten remedies by a word diff of each cell, that the rewrap changed no
wording (beyond "Only TMLE, used next, answers this question", which the methods table supports)
and no Markdown structure, and the new `UNPRINTED_DECIMALS` entry for the nominal 0.95.

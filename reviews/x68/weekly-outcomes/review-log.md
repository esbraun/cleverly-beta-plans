# Reader review log: `docs/examples/weekly-outcomes.ipynb` (X68 N5)

Procedure: `docs/development/writing-for-readers.md` "The reader review". Reviewers are Opus
medium. Records: `answer-key.md` (Q7, quiz key, claim ledger), `weekly-outcomes.reader.md` and
`weekly-outcomes.report.md` (the latest mechanical render).

## Label probe (plan rule 3.2)

Run on the page's own law at n = 12,000 before the page was written; every planned
configuration prints `supported`: LTMLE in sample with `Repeated` (G27), SDR cross-fitted
(G38.cross_fitted), IPSI in sample (G37.in_sample). At n = 8,000 the refute subsets raised
`SparseInfluenceWarning`; at 12,000 they do not, so the page uses 12,000.

## Choices recorded

See "Deviations and choices to record" in `answer-key.md`: the 2,600-word budget (three
analyses), the drop-one-covariate sensitivity comparison with the refused tools in a dropdown,
"an order" instead of the plan's "full-price order", "scoring system" for the retailer's model,
and seed 3000 fixed in advance.

## Accuracy review, key approval (before round 1)

Verdict: KEY APPROVED WITH AMENDMENTS; page not ready. Findings and fixes:

| finding | fix |
| --- | --- |
| B1 bands "no simulation study checks them" contradicts the LTMLE study's passing `simultaneous_coverage` cell (the gap is in support row G27) | reworded: "built to cover"; "marks them experimental because its list of validated fits does not yet include bands for this kind of fit". G27's omission reported in the PR body for a follow-up |
| B2 SDR evidence row conflated the `lmtp` pairing (known mechanisms, 12,000 rows) with the fitted-mechanism five-fold cells (week 3) | row split into the two claims |
| B3 LTMLE row omitted the 8,000-row fitted-mechanism GLM cells; "no study uses logistic outcome models" false | row adds those cells; sentence narrowed to this page's data and outcome-model differences |
| B4 SDR in-sample shortfall is specific to cell-mean outcome models | sdr-heading says so |
| B5 IPSI interval needs a reasonably accurate outcome model, which this page lacks | Details say the theory gives no guarantee here and the interval rests on the page's simulation; reading says the study's outcome models are right for its data |
| M1 conditions of the conservative-interval claim | added maximum likelihood, no weight at the cap, large samples, and a link to "Known node mechanisms" |
| M2 ltmle-heading contradicted M1 | "simplest to trust when both are reasonably accurate", pointing to the Details |
| M3 win-back total misses its truth | total-reading says so |
| M4 total-heading reason | "estimated on the same customers, so their errors are related" |
| M5 IPSI comparison against current scoring | ipsi-reading says so |
| M6 SDR robustness is week by week | "that week's offer and tracking models" |
| M7 IPSI refusal has its own reason | sensitivity Details give it |
| M8 model conditions missing from conclusions | interpret adds them |
| M9 arrows missing from the Details table | row added |
| M10 "mostly" non-orderers | "include more customers who were not ordering" |
| M11 offer and tracking models, folds, propensity score undefined in prose | defined at first use; "(out-of-fold)" removed from the evidence table |

Mechanical report after the fixes: PASS, 2,534 of 2,600 main-path words, no "on this draw" or
"X, not Y".

## Persona round 1 (fresh Opus medium reviewer, reader view only)

Result: not a pass. At a glance gave the answer. Quiz: Q1 to Q6 correct with cited cells; Q7
correct, with the reviewer noting the page did not say why adjusting for an order an earlier code
changed does not remove part of that code's effect. Flags and fixes:

| flag (class) | fix |
| --- | --- |
| unit of 0.168 not stated (blocking) | At a glance: "about 17 more customers ordering per 100" |
| doubling the odds read as against no codes (blocking) | At a glance and ipsi-reading say it is against the current way of choosing |
| "tracked" used before defined (blocking) | At a glance defines it in words |
| "confounder" undefined (blocking) | defined in `plan` |
| why adjusting for earlier orders does not remove the earlier codes' effect (blocking) | `plan` names the problem; `ltmle-heading` explains the backward recursion and why it carries that effect back |
| `ate_regimen[...]` unglossed (blocking) | glossed in `data-reading` |
| protocol terms and purpose (blocking) | `protocol-heading` says it is optional and stored with each result; `protocol-reading` explains time zero, versions, intercurrent events, rationale |
| "declared code" (blocking) | glossed in `identify-reading` |
| what `history` is in a rule (blocking) | code comment in `identify` |
| `pseudo_learner` (blocking) | code comment in `ltmle` |
| `against_truth` on real data (blocking) | code comment: read `result.summary()` instead |
| "Probability limits", weights unread (blocking) | `ltmle-reading` reads the limits; `ltmle-heading` introduces the weights |
| `supported` against the IPSI Details (blocking) | `ipsi-reading` says the study's outcome models are right for its data and trust here rests on the page's simulation |
| effective size not judged (blocking) | `assessment-reading` judges 55% to 60% healthy |
| no plain conclusion after refutation (blocking) | "None of the three checks raises a concern." |
| no decision-terms conclusion (blocking) | `interpret`: whether a policy pays depends on the cost of a code, which the data do not hold |
| narration in `failure-mode-heading` and `identify-reading` (tell) | removed |
| restated outputs in `assessment-reading`, `refutation-reading`, `ltmle-reading`, `ipsi-reading` (tell) | numbers dropped where the output shows them |
| "law", "cells", "readings" (tell) | replaced by plain words in `method-evidence`, `sdr-heading` |
| "X, not Y" habit (tell) | `protocol-heading`, `failure-mode-reading`, `method-evidence`, `sdr-reading` rewritten |
| repeated simulation counts (minor) | moved to Details dropdowns (probe numbers) in `ltmle-reading`, `failure-mode-reading`, `total-reading`, `ipsi-reading` |
| seed sentence purpose (minor) | says why |

Kept, with reason: five names for a policy (plan, strategy, regimen come from the library's API and
the protocol; the page uses "policy" in prose and glosses `regimen`); the `if_weeks_independent`
column name is explained in `total-heading` right above it. Main path after fixes: 2,597 of 2,600
words.

## Persona round 2 (fresh reviewer)

Result: not a pass. At a glance gave the answer; Q1 to Q6 correct; Q7 recited correctly, but the
reviewer could not explain why the weekly curve may adjust for earlier orders when the `plan` cell
warned that adjusting for them hides part of the earlier codes' effect (blocking). Fixes:

| flag (class) | fix |
| --- | --- |
| how to build a `StudyProtocol` (blocking) | `protocol` code comment lists the ten constructor fields |
| rationale terms (blocking) | `protocol-reading` maps "sequential exchangeability" and "consistency" to the plain conditions |
| why one regression hides effect (blocking) | `plan` says part of a week-1 code's effect runs through the later orders, and one regression would hold them fixed |
| "carried back" opaque (blocking) | `ltmle-heading` spells out the backward steps: the week-2 model takes the week-3 predictions as its outcome and leaves out the week-2 order, so it averages over the orders the plan would cause |
| weekly curve vs one regression (blocking) | `failure-mode-reading`: each order adjusts only the codes after it |
| plan-table weight columns (blocking) | `ltmle-reading` points to the section that reads them |
| why run SDR (blocking) | `sdr-heading`: a second estimator with different weak spots, so a large disagreement would show one is off |
| narration and signposts (tell) | removed in `plan`, `protocol-reading`, `failure-mode-heading` |
| totals restated in `interpret` (tell) | `interpret` states the conclusion without the digits |
| "the record" undefined (tell) | defined in `identify-heading` |
| 380 of 400 reference (minor) | added in the Details |
| what to do on real data for IPSI (minor) | IPSI Details advise flexible outcome learners with cross-fitting |

Kept, with reason: five Details dropdowns quote the page's simulation, which the guide reserves
dropdowns for; the doubling-odds interval appears in the `ipsi` output and the main-path budget is
full; policy/plan/regimen vocabulary as in round 1.

## Implementation review (Opus medium)

No blocking findings. Truth enumeration checked against the generator by mutation; sweep log
reproduces from the CSV. Minor findings fixed: `offer_after_no_order` returns 0 or 1 for any
input; the protocol names the week's code as a cause of consent loss; mutant 1 described
accurately; the censoring test checks every later column; the callback asserts that win-back's
total interval misses and `always`'s holds. Kept: the band check reads stored output (the psi
pins tie the fresh run to it); `ORDER_PLANS` follows the `OFFER_*`/`PRICE_*` convention; the sweep's
learner omits `random_state`, which lbfgs does not use (row 3000 matches the page to 1e-9).

## Persona round 3 (fresh reviewer)

Result: quiz Q1 to Q7 all answered correctly with cited cells, including Q7's mechanism (the
backward fit uses each order only to adjust later codes, so routes through later orders stay in
the answer). At a glance gave the answer. Blocking flags remained, narrower than round 2's:

| flag (class) | fix |
| --- | --- |
| what `offer_after_no_order` does (blocking) | `identify` comment says it and to write your own rule the same way |
| methods table in `identify` output unread (blocking) | `identify-reading` reads it |
| what the correction step corrects (blocking) | `ltmle-heading`: it removes the bias the outcome models leave |
| "each plan keeps every unit observed" unread (blocking) | `ltmle-reading` reads it |
| `failure-mode-reading` seemed to contradict `plan` (blocking) | rewritten: the curve keeps every earlier order but uses the backward fit; plain separate regressions with the orders added would cut off part of the earlier codes' effect |
| `supported` vs no guarantee; no plain reading of IPSI (blocking) | `ipsi-reading`: about 25 more customers per 1,000 in week 1; the theory gives no interval guarantee here, report with that caveat, supported by the page's simulation |
| does the conclusion survive the sensitivity moves (blocking) | `sensitivity-reading`: even the largest move leaves every effect positive (asserted in the callback) |
| what a bound would give (blocking) | `sensitivity-heading` says it |
| interference unit (blocking) | `protocol-reading` explains it |
| what the data cannot check (blocking) | `interpret` separates the three unverifiable conditions from the partly checked overlap and models |
| restated totals in `total-reading`, narration of tables, band note repeated, "So" closers (tell) | removed |

Kept, with reason: the repeated mention that the outcome models miss the two-codes interaction
(each instance carries a different consequence: interval conservativeness, IPSI guarantee, study
coverage); fixed section headings shared across the X68 pages; minor flags on library names.
Main path 2,599 of 2,600 words.

Three persona rounds have run without a formal pass (each fresh reviewer finds new edge flags on a
page at its word budget, while the quiz moved from Q7 partial to all correct). Per the guide, the
open state goes to the maintainer with a recommendation.

## Final accuracy pass (same accuracy reviewer, current prose)

Earlier findings B2 to B5 and M2 to M11 resolved; B1 resolved in the prose, with the library-side
note (the band note and support row G27 omit the passing `simultaneous_coverage` cell) left for a
follow-up named in the PR. New findings and fixes:

| finding | fix |
| --- | --- |
| N1 (blocking) "each plan keeps every unit observed" misread as assuming no tracking loss | now: each answer is the order share had nobody stopped being tracked |
| N2 (blocking) "plain separate regressions" contradicted the LTMLE separate fits | restored "the same separate fit with every earlier order added"; the warning names a single regression only; the heading says the separate fits use the same method |
| N3 correction step stated without its condition | adds "when the offer and tracking models are right" and who is weighted |
| N5 "every effect positive" could read as significance | "every estimate positive" |
| M8 overlap missing from `interpret` | the checks "only partly check overlap and the models" |
| M1 link | points to "SDR on a repeated outcome" (the general projection argument) |
| SDR count in the main path | moved to a Details dropdown like the others |
| N10 ledger rows for claims added in rounds 1 to 3 | added to `answer-key.md` |

Round-3 quiz graded Q1 to Q7 correct against the key. Main path 2,586 of 2,600 words.

## Band note follow-up (fixed in the same PR)

The coordinator asked that the band-note mismatch be fixed within the row. Finding: support row G27
omitted the `band` kind, although the repeated LTMLE study's C4 `simultaneous_coverage/all_reported`
cell gates the default band of the in-sample fits over all fifteen parameters (joint coverage 0.934
to 0.948, a pass). G27 now lists `band` and `all_reported`, so the engine's own band reads supported.
The page's band is a `CausalStudy` band narrowed to six contrasts, which no study measures, so it
stays experimental; its support reason now says the band covers a subset of the fit's parameters.
The page sentence reads "They are marked experimental, because no study checks a band over just
these six rows." `tests/unit/test_repeated_band_support.py` holds a nonzero witness: two of its three
tests fail with the G27 change reverted. The accuracy check reported no open finding. Main path
2,597 of 2,600 words.

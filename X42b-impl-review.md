# Review of the X42b implementation (sequential pricing tutorial)

Reviewer: Opus, 2026-10-16. Branch `claude/project-thread-eimhlw`, diff `c1b2ce12...HEAD` (4 commits).
Review only: the code repo was not edited. Mutations and probes ran in a scratch copy under
`/tmp/claude-0/-home-claude/b19c6515-2433-5bb0-b6ba-b1a6fccade7c/scratchpad/x42b-impl/`
(`mutate.py`, `paired.py` + `paired.log` + `paired.csv`, `drop_usage.py`).

**Verdict.** The law, the truths, the decomposition, the fits and the method-evidence cell are
sound, and the requested checks pass. Seven findings block: B1 to B7. Four are scientific
statements on the page or in the protocol that are wrong (B1, B2, B3, B4), one is a DAG error
(B5), one is the callback (B6), and one is the roadmap grid (B7). Each fix is small.

## Checks run

| check | result |
| --- | --- |
| `scripts/execute_notebook.py docs/examples/sequential-pricing.ipynb --check` | every cell reproduced its stored non-image output (20.6 s) |
| `pytest -q tests/unit/test_documentation_runtime.py tests/unit/test_documentation_links.py tests/unit/test_datasets_pricing.py -k "pricing or interventions or sequential"` | 148 passed, 2754 deselected (68 s) |
| `tests/unit/test_documentation_prose.py` (scratch copy) | 18 passed. `python -m tests.prose --path` reports 7 advisory sentences over 25 words, none gated |
| `grep -rn "longitudinal-tmle\b\|longitudinal_tmle"` over docs/, src/, tests/ | only heading anchors of the technical entry and study pages, and the technical-reference toctree entry for `longitudinal-tmle.md`. No hit names the deleted notebook or callback. Stale hits exist only in untracked `docs/_build/` and `__pycache__/` |
| toctree (`docs/examples/index.md:110-124`) | intact: `longitudinal-tmle` removed, `sequential-pricing` added after `sequential-offers` |
| `longitudinal_navigation_protocol` | kept (`src/cleverly/datasets/navigation.py:197`, exported, used by `longitudinal-survival` and `example-notebooks.md:142`) |
| 12 deliberate mutations of the notebook prose against the callback (scratch copy) | 2 positive controls caught; 10 of 10 attribution mutations missed (B6) |
| paired re-run of `revenue_learner.py` on the same 60 seeds | the learner change moves the `price_up` revenue estimate by 0.0098, paired MC SE 0.0005 (B1) |

## Summary of findings

| id | grade | where | finding | fix in one line |
| --- | --- | --- | --- | --- |
| B1 | blocking | `revenue-reading`; `revenue_learner.py` | "60 draws cannot separate the two ... the probe does not show that the linear learner carries the bias" is false. The comparison uses unpaired MC SEs on paired draws | report the paired difference (0.0098, paired MC SE 0.0005) and say the linear learner carries most of the bias |
| B2 | blocking | `support-heading`, `support-reading` | the stated mechanism ("the moved prices carry a larger density ratio") is wrong. The heavy weights sit on held prices near the ceiling, and a growing share of subscribers gets weight zero | rewrite the mechanism as below and assert the zero-weight share |
| B3 | blocking | `pricing.py:632-633, 656-657`; `protocol-reading`, `plan`, `interpret` | the target population is defined by a post-time-zero event that the treatment can cause (staying open through month 3) | make the population baseline-defined, for example a three-month term with no exit before the renewal |
| B4 | blocking | `sensitivity` | "Dropping either one changes the question" is false for `usage`. The real reason is the library refusal of an empty `baseline=` (X63 part (c)) | state that reason, with the X63 link |
| B5 | blocking | `title` fence and arrow table | the graph omits `A_3 -> R`. Revenue is `Y A_3`, so the month-3 price enters revenue directly | add the arrow and a table row, and assert it in `_check_graph` |
| B6 | blocking | `tests/unit/tutorial_semantics/sequential_pricing.py` | the plan's section-7 "prose phrases" row is not implemented, and no reading's seed-draw attribution is asserted. 10 of 10 swaps of printed numbers between quantities pass | add phrase assertions built from the namespace, listed below |
| B7 | blocking | `docs/roadmap.md` grid (~line 167-169), `:1695` | X77 has no row in the main grid, so it is outside the planning contract | add an `after beta` row with its readiness route and link |
| O1 | optional | `interpret` | "The registered study covers this configuration and not this learner, plan, or factor": the study does measure both plans (exact ratio) | "The registered study measures both plans with the exact ratio. It does not measure this learner or the 6% and 25% factors" |
| O2 | optional | `association-reading` | "Each table confirms one arrow" and "Engagement is therefore a confounder" overclaim from associations; the heading says they show association only | "Each table agrees with one arrow of the graph"; drop "therefore", cite the graph |
| O3 | optional | `title` situation text; `pricing.py:4-5` | "the gap between its last price and that month's centre" reads as the current month. The law uses the last month's centre | "the gap between its last price and the last month's centre" |
| O4 | optional | `plan` | "The fit refuses that plan ... because no subscriber is observed at that price." The refusal reads the declared `Support` ("not identified under the declared support") | "because the price lies outside the declared band" |
| O5 | optional | `ltmle-reading`, `revenue-reading` | coverage counts are reported with no reference to the nominal 190 of 200 | add one sentence: at 200 draws the MC SE of a coverage near 0.95 is 0.015, so 0.925 to 0.935 lie 1 to 1.6 MC SE below nominal |
| O6 | optional | `support-reading` | the `share_truncated` sentence is right, but "On complete data it bounds nothing for the price ratio" implies censored data would bound it. On the classifier route `g_bounds` reaches no factor of the node (`longitudinal-tmle.md:591`) | "On the classifier route `g_bounds` reaches no factor of a price node, and these data have no censoring, so it bounds nothing here", with the link |
| O7 | optional | `plan` SDR row | "`price_down` has heavy ones" applies an `mtp-boundaries` finding to this page with no measure | "the technical reference measures this on another law"; or drop the clause |
| O8 | optional | `pricing.py:216, 276-277`; `docs/api/datasets.md` | "holds the price at the band edge" / "keeps the engine's price at the band edge" still reads as a cap (B1 of the plan review) | "keeps the engine's price where the raised price would leave the band" |
| O9 | optional | `docs/roadmap.md:111` | the closing text is hard to parse, and X42's record has no commit pointer, as the header gives for RM39 and RM40 | reword; add "The roadmap at commit `c1b2ce12` holds the record of X42" to the header list |
| O10 | optional | `docs/README.md:18-29` | the count is now right, but the text does not say that the pricing tutorial mirrors the longitudinal entry, and the next paragraph says a method tutorial joins the health program | name the pricing tutorial as the longitudinal entry's tutorial, and qualify the health-program rule |
| O11 | optional | `revenue-reading` | `SparseInfluenceWarning` on 42 of 200 renewal fits (`summary.log`) is not mentioned; only the revenue count is | one clause, or leave it if the renewal warning never prints on the page |
| O12 | optional | style | trailing space in `title` ("also causes $A_{t+1}$. "); "for a reason" (`plan`); "sends the prices below ... unchanged" (`assessment-reading`); "about a third of the sample carries them" (effective n is not a share that carries weights); "A regression gives an association" contradicts the next table, which names the adjust regression's causal estimand | edit in place |

## B1. The revenue-bias attribution is wrong

The page (`revenue-reading`, last-but-one paragraph) says: "For the `price_up` contrast the bias was
0.0028 with the quadratic learner and 0.0126 with the linear learner, each with a Monte Carlo
standard error of 0.0075 ... 60 draws cannot separate the two. The probe does not show that the
linear learner carries the bias."

Both learners fit the same 60 draws, so the two estimates are paired. The MC SE of each bias does
not bound the SE of their difference. I re-ran `revenue_learner.one_seed` on seeds 1000 to 1059
and kept the per-draw estimates (`paired.py`, `paired.csv`):

| plan | mean of linear minus quadratic | paired MC SE | correlation |
| --- | ---: | ---: | ---: |
| `price_up` | 0.0098 | 0.0005 | 0.998 |
| `price_down` | 0.0066 | 0.0011 | 0.989 |

The learner change moves the estimate by about 20 paired SEs. That shift is the size of the
200-draw bias (0.0092). The residual bias with the quadratic learner, 0.0028 (MC SE 0.0075), is not
distinguishable from zero. So the linear outcome learner carries most of the bias, as plan R1
expected. The implementer's departure is not supported.

**Fix.**

- `revenue_learner.py`: print the paired mean difference and its paired MC SE per plan.
  Regenerate `revenue_learner.log`.
- `revenue-reading`: "Switching to a quadratic outcome learner moved the `price_up` estimate by
  0.0098 on average (paired Monte Carlo standard error 0.0005), about the size of the bias. The
  linear outcome learner carries most of the bias. With the quadratic learner the bias was 0.0028
  (Monte Carlo standard error 0.0075)."
- Callback: replace the assertion `float(quadratic) < float(linear) < 2 * float(learner_error)`
  with a check of the paired line. Update `UNPRINTED_DECIMALS`.

## B2. The support-ladder mechanism

The `support-heading` says: "The moved prices carry a larger density ratio, and they concentrate
that weight on fewer subscribers." The exact node ratio for a rise by f, at an engine price a, is
0 on [l_t, f l_t), g(a/f) / (f g(a)) on [f l_t, u_t / f), and 1 + g(a/f) / (f g(a)) on
[u_t / f, u_t]. I computed it at month 3 on the page's draw:

| factor | engine prices with weight 0 (a < f l_t) | held share | max exact node ratio | Kish ratio | top-100 weights in the held region |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1.06 | 5.6% | 8.6% | 2.68 | 0.816 | 100% |
| 1.12 | 12.3% | 19.2% | 3.37 | 0.651 | 100% |
| 1.25 | 30.4% | 45.1% | 4.33 | 0.537 | 100% |

Two things shrink the effective n. No plan price lands below f l_t, so a growing share of
subscribers gets weight zero. Held prices and moved prices both land near the ceiling, so the
subscribers priced there carry every one of the largest weights. The moved prices themselves do not
carry the large ratios.

**Fix.** Replace the mechanism sentences with: "No plan price lands in the bottom of the band,
below the factor times $l_t$. A subscriber whose engine price lies there gets weight zero. Held
prices and raised prices both land near the ceiling, so the subscribers priced there carry the
largest weights. A larger factor widens both regions." Print the zero-weight share per factor in
`support` (`(frame["price_3"] < factor * (4 + 2 * frame["engaged_3"])).mean()`), and assert it in
`_check_support`, increasing with the factor.

## B3. The target population conditions on a post-time-zero event

`pricing_protocol()` eligibility (`pricing.py:632-633`) is "A subscription that stays open through
the month-3 renewal, so a cancellation-free window is a condition of the target population".
Intercurrent-event handling (`:656-657`) puts cancellation before month 3 outside the population.
Time zero is the month-1 price. Staying open through month 3 happens after time zero, and the
prices of months 1 and 2 can plausibly cause cancellation. Eligibility then depends on treatment.
The population differs between plans, and the contrast is not a causal effect in one population.
This is the classic target-trial error of eligibility read after time zero. A tutorial that teaches
the protocol should not show it. The synthetic law has no cancellation, so no number moves. The
estimand definition is wrong, not the arithmetic.

The story also creates the problem: "In each of three months, a pricing engine sets the renewal
price" implies a renewal decision in months 1 and 2.

**Fix (smallest).** Make the setting a three-month term. The subscriber commits to three monthly
payments at engine-set prices, and the renewal decision follows the third price. Eligibility is "a
three-month term that starts at time zero". Intercurrent events: "none; the term has no exit before
the month-3 renewal". Then reword the `title` situation, `plan` (target population row),
`protocol-reading` and `interpret` (population). The fingerprint and callback constant change. An
alternative is to keep the window and state it as a principal-stratum restriction with its own
unverifiable assumption, but that adds a concept the lesson does not need.

## B4. The sensitivity step gives a false reason

`sensitivity`: "A covariate-drop benchmark cannot run either. The only baseline covariate is
`usage`, and `engaged_t` defines the price band and the pieces of each policy. Dropping either one
changes the question." Neither policy nor band reads `usage`, so dropping it does not change the
question. `example-notebooks.md` (sensitivity table, longitudinal TMLE row) asks for the
covariate-drop benchmark on a longitudinal fit.

I tried it (`drop_usage.py`). `LongitudinalTreatment(baseline=[])` raises `DataError`: "A
longitudinal fit needs at least one baseline covariate, because the package fits no intercept-only
nuisance design. X63 in docs/roadmap.md tracks this." That is the real reason (`docs/roadmap.md:1510`,
X63 part (c)).

**Fix.** "A covariate-drop benchmark cannot run. Dropping `usage` leaves no baseline covariate, and
a longitudinal fit refuses an empty baseline ([X63, part (c)](../roadmap.md#x63-missing-data-intermediates-and-designs)).
`engaged_t` defines the price band and the pieces of each policy, so it cannot be dropped." Add a
callback check that the refusal holds (one `pytest.raises(DataError, match="at least one baseline")`).

## B5. The graph omits A_3 -> R

The fence draws `Y --> R` with the note "R = Y A_3", and the arrow table has no row for R. Revenue
is the product of the renewal and the month-3 price, so A_3 is a direct parent of R. That arrow is
the mechanical gain from a higher price among renewers. The `revenue-reading` relies on it: "the
subscribers who lapse outweigh the higher price of those who stay". The plan's DAG had the same gap,
and `_check_graph` does not see it. The standard asks that the graph and its table match the law.

**Fix.** Add `A_3 --> R   R = Y A_3: the price a renewer pays` to the fence. Add a table row: "`Y`
and `A_3` to `R` | revenue is the renewal times the month-3 price | the outcome definition | the
generator, `revenue = renewed * price_3`". Assert the row in `_check_graph`.

## B6. The callback misses attribution errors

The narration test accepts any decimal that some stored output prints. `_check_prose_phrases`
ties only the probe-log numbers to their quantities. No reading's seed-draw numbers or relation
words are tied. I ran these mutations in a scratch copy (`mutate.py`). Each reran
`test_tutorial_semantics_at_documented_size`, `test_every_narrated_decimal_matches_a_stored_output`
and the artifact test:

| mutation | result |
| --- | --- |
| control: swap the renewal coverage counts 186 and 187 | caught |
| control: standard error 0.0065 to 0.0069 | caught |
| `ltmle-reading`: `price_down` truth 0.1149 to 0.1081 (the engine-held value) | missed |
| `failure-mode-reading`: swap engagement-held -0.0906 and engine-held -0.0900 | missed |
| `failure-mode-reading`: "lies inside that interval on this draw" to "outside" for `price_down` | missed |
| `interpret`: revenue estimate -0.3130 to -0.3122 (the truth) | missed |
| `assessment-reading`: `price_up` row given the `price_down` weights | missed |
| `support-reading`: truths listed in reverse order | missed |
| `data-reading`: `price_up` and `price_down` levels swapped | missed |
| `association-reading`: 0.619 and 0.696 swapped | missed |
| `support-reading`: 2.19 and 4.17 swapped | missed |
| `revenue-reading`: revenue cut truth 0.1254 to 0.1149 | missed |

The plan (section 7, row "prose phrases") required checks for "on this draw" beside each one-draw
relation, no "cap" or "floor" for the plans, and "supported" explained once. None exist. The plan's
`price_down` "inside, so no prose claims outside" is asserted on the numbers (`covers(down,
adjust)`), but not on the prose, and the third mutation shows the gap. The plan's
"`share_assigned_1` not printed" assertion is also missing. The offers callback has the same scope,
so the gap is shared. This page has more seed-draw prose, and the plan asked for these checks.

**Fix.** In `_check_prose_phrases`, build each phrase from the namespace and assert it in the cell:

- `ltmle-reading`: f"It contains the true {truth[...]:.4f}" for each plan;
- `failure-mode-reading`: the four path values with their labels; "lies outside the LTMLE interval
  ... on this draw" for `price_up` and "lies inside that interval on this draw" for `price_down`,
  each guarded by the matching `covers` result;
- `revenue-reading`: each estimate, interval and truth, attributed by plan;
- `data-reading`: the six levels and four contrasts, attributed by plan;
- `association-reading`: the two shares and the two prices;
- `support-reading` and `assessment-reading`: each table row keyed by plan; the saturation sentence;
- `interpret`: each estimate and interval, attributed;
- the plan's phrase rules: no `\bcap(s|ped)?\b` or "floor" describing a plan outside the `plan`
  cell's refused-alternative sentence; `"supported"` explained in `ltmle-reading`;
- `support`: `"share_assigned_1" not in stored_output(NOTEBOOK, "support")`.

Rerun the twelve mutations afterwards. Each attribution mutation should fail.

## B7. X77 is not in the roadmap grid

`### X77. Censored data for continuous price policies` (`docs/roadmap.md:1695`) is an item with no
row in the main grid. The `after beta` rows (~lines 150-172) list X75 and X76 but not X77. The
header says "The main grid orders open work by beta milestone. ... An item enters the grid through
one of the acceptance routes". Its text is otherwise accurate. Censored categorical rows exist
(`_support_rows.py:1425`, `missing=("censoring",)`), and the G39 pricing rows are complete-data.

**Fix.** Add `| after beta | Censored data for continuous price policies | no new theory; Díaz,
Williams, Hoffman and Schenck (2023) include censoring | the shipped continuous-node modified
treatment policies and the learned censoring factor | [X77](#x77-censored-data-for-continuous-price-policies) |`.

## Scientific correctness: the claims that hold

| claim | evidence |
| --- | --- |
| law, coefficients and arrow table (except B5) | `pricing._LAW` and the docstring table agree with the plan law. `_check_graph` asserts every written coefficient, including -0.6, 1.5 (0.8 + 0.7), 1.8 (0.9 + 0.9) and 0.2 |
| exact truths and decomposition | quadrature with plan breaks; the dataset tests compare a fresh Monte Carlo, the study's pinned truths and path-held Monte Carlos with mutation controls. `truth.py` agrees to 3.2e-13 |
| two-path decomposition reading | `price_up`: total gap -0.0199 = engagement path -0.0097 + engine path -0.0103 (near additive). "About half" holds for `price_up`. For `price_down` the split is 0.0099 / 0.0068 (56% / 39%); the reading claims "half" only in the `price_up` sentence. The callback pins 0.4 to 0.6 for `price_up` |
| "different estimand" of the adjust regression | correct. The regression applies the plan to the observed (natural) prices, with engagement and the engine's next natural prices at their natural values. That is `ate_both_held`, a natural-direct-effect type of quantity. The model is correctly specified (the callback checks linearity of the true logit), so the gap is structural. The 400k limit -0.0801 agrees with the exact -0.0804 |
| omit regression | "an association, confounded by engagement" with the right mechanism; limits -0.0203 / 0.0270 are labelled an approximation from one draw, with the seed in `summary.log` |
| relations narrated without "on this draw" | all at or above the 90% rule in `summary.log` (193, 184, 200, 199 of 200; ladder width 200, effective n 200, max weight 192 of 200) |
| renewal coverage 186/200 and 187/200; revenue 185/200 and 191/200 | quoted as counts with their source, with no claim of nominal coverage. Honest, but bare (O5). The revenue bias is named. Not overclaimed |
| what `supported` means | `ltmle-reading` says it reads the configuration key (engine, nodes, splitting, outcome scale, ratio route) and not a measurement of this learner, plan or factor, and links the user guide. The rows are in sample (`_support_rows.py:2310-2322`). Correct (see O1 for the interpret wording) |
| `share_truncated` sentence | correct: `g_bounds` bounds censoring and categorical factors only (`longitudinal-tmle.md:482, 591`). 0 in every row and on 200 of 200 draws. See O6 for precision |
| q_bounds and "never clips" | `utils/bounds.py:42-58` (R-f1) |
| IPW refusal | `longitudinal/estimator.py:346-348`; asserted |
| static price refused | `longitudinal/regimen.py:1652-1667` ("no regular estimator of it exists"); not asserted in the callback (add one `pytest.raises(CapabilityError)` if cheap) |
| method-evidence cell | links `mtp-pricing` three times with "this page's law", copies no study numbers or cell names, has the four gap sentences (each verified against `mtp-pricing.md` and `mtp_pricing_common.QuadraticLogistic`'s piece indicators), the probe sentence, and both technical links |

## Fit to the standard

| requirement | status |
| --- | --- |
| question, estimand, method, implementation, assessment, interpretation | yes. Title (situation, graph), `plan` (question, estimand table, assumptions, method table), Steps 1 to 8, a `validation-heading`, Steps 9 to 11, method evidence, interpret |
| graph and arrow table match the law | all but `A_3 -> R` (B5). The list form is clearer than the plan's ASCII drawing. Accept that departure |
| comparisons instructive, with mechanisms | the failure mode names both blocked paths before the code and checks estimands first. The factor ladder needs the corrected mechanism (B2). Dropping the SDR and g-computation numbers is consistent with the standard's "no estimator as a mere reference value" and plan 4.4. Accept |
| validation separate from implementation | yes; the heading states that no check tests an identification assumption |
| ASD-STE100 style | mostly good: tables carry the parallel content, sentences are short, and the prose gate is clean. See O2 and O12 |

## Departures reported by the implementer

| departure | judgment |
| --- | --- |
| SDR and g-computation numbers dropped | accept (plan 4.4; the method table keeps one row each) |
| revenue-bias attribution reworded from the 60-draw probe | reject: the probe, read paired, supports the original attribution (B1) |
| index.md: health row removed; two sentences that the deletion made false fixed | accept. The removed row, the "two longitudinal tutorials" sentence, the top-box sentence and the day-seven sentence all described the deleted page. The new retailer paragraph is accurate |
| docs/README.md tutorial count rewritten | accept. It fixes a miscount (the parametric g-formula entry has no tutorial). See O10 |
| roadmap line ~111 read as the B3 milestone row | acceptable. The roadmap has no "closed-row" convention, only "a delivered row leaves the file". Keeping the milestone row, which defines dependencies, with a closing note is defensible. See O9 |
| causal graph in list form | accept, after B5 |

## Deletions, links and lost lessons

The grep, the toctree and `longitudinal_navigation_protocol` are clean (see "Checks run"). The
reverse links (technical entry line 38 and the MTP section, `mtp-pricing.md`, `references.md`) are
in place. The interventions, offers and MSM where-next edits are markdown only, and their stored
outputs are unchanged.

| lesson of `longitudinal-tmle.ipynb` | after X42b |
| --- | --- |
| treatment-confounder feedback; one regression fails both ways | this page, Step 8 |
| rule against a plan, `result.contrast` | `sequential-offers` |
| covariate-drop benchmark on a longitudinal fit | `sequential-offers` (this page cannot run it; B4) |
| censoring, protocol `replace`/`changed_fields`, learned binary mechanisms | `longitudinal-survival`, `sequential-offers` |
| cluster-robust longitudinal variance (`cluster=` on `LongitudinalTreatment`), with its 362/400 probe | **lost.** Recorded in X68 (`roadmap.md:898`). Accept |
| truncation curve on a longitudinal fit | **lost.** The owner accepted this (B3 row). No page now shows a longitudinal truncation curve |
| a longitudinal TMLE example in the health program | none remains apart from time-to-event. The README rule that method tutorials join the health program is now untrue for the longitudinal entry (O10) |

## Roadmap edits

| edit | judgment |
| --- | --- |
| X42 section and its B3 grid row deleted | correct under "a delivered row leaves the file". Add the commit pointer (O9) |
| B3 milestone row closing note | defensible; reword (O9) |
| X68 "add" row | correct links; the sentence on cluster-robust variance records the loss. "After the deletion of the health longitudinal tutorial" is history in a forward-looking file. "No example shows ..." is enough |
| X77 | content accurate; missing grid row (B7) |

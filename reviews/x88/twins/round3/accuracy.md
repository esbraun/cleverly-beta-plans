# X88 twins: accuracy review, round 3 (final)

Reviewed: `p3/page.md` (fresh outputs at HEAD 3c5f468e), `p3/report.md`, `p3/persona.md`, `key.md`,
the round-1 and round-2 reviews, `git diff aa5b71c8 3c5f468e`, the probe logs
(`generated_outcome_400.log`, `sensitivity_all.log`), `src/cleverly/protocol.py` (field docs),
`validation/nuisance.py` (attention rules), `sensitivity/positivity.py` (support grading),
`validation/refute.py` (subset reference, 400-draw rung), `docs/references.md#the-twins-example`,
and `method-evidence/stacked-point-treatment-cv-tmle.md`. I edited no repository file.

## Verdict

**FIX NEEDED (small).** Every round-2 fix is in place, and every number checks against its output or
the probe log. The fixes added one inaccuracy: a code comment (A2). My full pass found one claim
the page lost in the rewrite, the scope of the Hernández-Díaz citation (A1), plus two small
imprecisions (A3, A4). Of the persona's 24 blocking flags, 3 block under the guide. Each has a fix
of a sentence or less. Seven more are worth free fixes, in code comments or in text after "Go
deeper". The net main-path change of my proposed fixes is −2 words, so the page would stand at 1,987
of 2,000. Quiz: Q3, Q5 and Q7 are correct. Q2 and Q4 are correct with one small gap each. Q1 and Q6
are partly correct, the same pattern as round 2. **Recommendation: merge after the cheap fixes. No
restructure is needed** (see the end of this review).

## Round-2 findings: verification

| id | status | check |
| --- | --- | --- |
| F1 | correct | `protocol-reading`: "quit before it". This agrees with `interpret` and with the protocol's `assumption_rationale` |
| F2/P1 | correct, still hard to read (see T1) | `title`: "...with the same link to smoking, could stretch the interval to no loss." The bisection runs at `strongest_d` = 0.1822 and gives 0.0278 = 1.9 × 0.0145. The upper limit of −44.4 g supports "clear loss" |
| F3 | correct | "the bias check passes". The log says "standard-error ratio and coverage withheld" |
| F4 | correct | "refit 20 times each" |
| F5 | correct | `interpret`: "same-sex US twin pairs" |
| P2 | `time_zero` and `interference_unit` are correct. **`intercurrent_event_handling` is inaccurate here (A2)** | `protocol.py`: time_zero "Event that aligns eligibility, treatment assignment, and follow-up"; interference_unit "Unit within which interference may occur". The page's "the unit whose treatment affects only its own outcome" says the same thing from the other side (no interference between pairs) |
| P3 | correct | the comment "Writing this before the fit fixes the population and comparison before you see the estimate" makes no false claim. The protocol does have ten fields |
| P4 | correct | the header does print "data 38b89c10733cb0a8 \| folds 2e17bcad9ec0a91b", and the propensity limits are read in "Check the fit" |
| P5 | correct | "The bottom table gives -173.27 g: smoking made each twin about 173 g lighter". This is right for the pair mean, because the mean of two twins' effects is the effect on the mean |
| P6 | correct | 2,427.2 − 2,405.0 = 22.2 = 195.5 − 173.3. "196" is the round-half-even of the printed 195.5, which the semantic test pins (`round(-crude)`) |
| P7 | the text is accurate but sets up T3 | the library note reads "Review the learner before you change the model" (`_calibration_finding`) |
| P8 | correct | `nuisance_models` is flagged by the calibration rule alone: AUC 0.799 < 0.9, R² 0.085 ≥ 0.05, and no mean-only weight. `support` is graded by the clipped fraction, the ATT group's 12.89% at 0.025 (`_verdict_parts`). So "(the calibration slope)" and "(overlap)" are right |
| P10 | correct | code comment only |
| P12 | correct | "how much the estimate counts each pair" (but see T2) |
| P13 | correct | `psi_short − psi_long` is the shift when the covariate is left out. The limits [−302.0, −44.4] equal −173.27 ∓ 114.0 widened by about 14.6 ≈ 1.645 × 8.87. The 0.3 g difference comes from the bound's own standard error, and "sampling error" covers that |
| P14 | correct | the flip mask depends on the latent U, so the changed records make U affect both recorded smoking and the weights. The fit is refit at 9 grid cells, about 6.6 min at roughly 45 s each |
| P16 | correct | the 0.2523 interval (−0.37, 0.87) contains the whole band. L1 below 400 draws (`refute.py`: `DEFAULT_BAND_REPLICATES = 400`) |
| P17 | correct | `generated_outcome_400.py` is on main (9d3f63b6) at that path, and the remote is `esbraun/cleverly-tmle`. The log's `fit ... att -173.2687` matches this page's fit. (The script's docstring still says "section 9", which is cosmetic and outside the docs) |
| P18 | correct, but the cutoff is unstated (see T6) | Chinn: log OR = 1.81 × (−173.27/630.6) = −0.497, OR 0.608, √OR = 0.780. A negative SMD gives OR < 1 for the upper category, so "weighing above a cutoff" is the right direction |
| cuts | correct | the two "also"s, the plan narration and the crude-interval restatement are gone. Nothing they carried was lost: the crude CI is still printed |

## Accuracy findings (full pass)

| # | cell | quoted text | problem | evidence | proposed fix (main-path words) |
| --- | --- | --- | --- | --- | --- |
| A1 | `gestation-heading` (main path) | "...sets smoking pairs against unusually troubled non-smoking pairs ([Hernández-Díaz, Schisterman and Hernán, 2006](...))." | **Misattribution.** The citation now sits on a claim about gestational age, but the paper makes the argument for birth weight as the stratifying variable. The old page said "give this argument for birth weight ... The same graph applies to gestational age". The ledger marks this row "kept", but the rewrite dropped its qualifier | `docs/references.md#the-twins-example`: "The notebook applies the same graph argument to gestational age ... The paper does not analyze gestational age." Main 9d3f63b6 `gestation-heading` | "...non-smoking pairs (the argument that [Hernández-Díaz, Schisterman and Hernán, 2006](...) make for birth weight)." (+7) |
| A2 | `protocol` (code comment, new in round 2) | "# intercurrent_event_handling: events after time zero that change or hide the outcome." | The only event listed is fetal death of a twin, which happens *before* this protocol's `time_zero` ("Birth of the twins"). The comment repeats the library docstring, but on this page the comment and the field contradict each other. A careful reader copying the pattern gets the wrong idea | `protocol.py:55`; protocol output | free: "# intercurrent_event_handling: events between treatment and outcome that change or hide the outcome." (ICH E9(R1) sense; no output change) |
| A3 | `association-reading` (main path) | "A fair comparison matches mothers with the same recorded background." | TMLE does not match. It models and standardizes. The persona noticed this (minor flag) | `fit-heading` | "A fair comparison compares mothers with the same recorded background." (0) |
| A4 | `refute-heading` (main path); `simulated-confounding-heading` (Go deeper) | "the cell takes about 45 minutes"; "It takes about 10 minutes." | Both executions recorded in the diff took 38 min (refute) and about 7 min (surface) | execution timestamps 19:12:55→19:51:04 and 20:13:26→20:20:04 (and 17:53:55→18:32:15, 18:55→19:02 in the round-2 run) | "about 40 minutes" (0); "about 7 minutes" (free) |
| A5 | `title` (main path, optional) | "One twice as predictive of birth weight" | The factor is 1.9×, and `interpret` already says "about twice". The persona notes the two phrasings | `sensitivity` output | covered by T1 |

Checks that passed: the exclusion counts and the alphabetical code mapping (5 CA, 15 IN, 19 LA, 28 NE,
33 NY, 37 OK, 42 SD) against the references; the association directions; the reading of the
`identify` assumptions; `covariates = 60`; the g/(1−g) weight and the unclipped initial predictions;
every band difference in the gestation table; the lower-limit counts and the truncation curve; the
refutation readings (0.0818 SE = 0.726 g; subset reference 8.8717 × √(0.3/0.7) = 5.808); the RV/RVa
reading; the benchmark table against `sensitivity_all.log`; the bound and the bisection; "about 15
minutes" (13.8 min; 18 × 42–52 s in the log); the method-evidence study, which has `att` rows on a
bounded continuous law, both pass; all six link anchors; every number in the 400-refit log
(successful=400, 8767 s, 0.03182 [−0.06618, 0.1298], L2); the E-value numbers; and the surface cells.

## Ledger audit

No claim is lost without a reason, with one exception: A1, a "kept" row whose qualifier went
missing. The round-2 over-adjustment wording ("a bias that adjusting for them creates") is in the
ledger. One row is stale: the `att-fit` row "simplified: att-fit-reading 'a little less than the
2,427.2 g of the non-smoking pairs'" should now read "so background explains 22 g of the 196 g
simple gap". Every condition a claim needs is still present. None of the six dropdowns holds a
main-path explanation. The att-fit Details holds the exact interval conditions, with the plain
version on the main path. The sensitivity Details holds the exact definitions and the
single-benchmark caveat, and the others hold extras.

## Persona quiz grades (cited cells)

| Q | grade | reason |
| --- | --- | --- |
| Q1 | **partly correct** | It has the program framing and the ATT among smoking mothers (title, plan). It leaves out the scope (same-sex, two live births, states and years that asked) and "no tobacco at any time; a mother who quits partway counts as a smoker", which it gives under Q6. Same miss as round 2. The cited `plan` says only "had she not smoked". This is a reader miss, not a page gap: `load-data-reading`, `protocol-reading` and `interpret` carry both points |
| Q2 | **correct** | 173 g lighter, 156 to 191 g, possibly narrow, the scope, 2,405 vs 2,232 g. It does not say that the interval "covers sampling variation only", which `interpret` states. That is minor |
| Q3 | **correct** | Unmarried and less educated mothers have lighter twins even among non-smokers, and birth order pushes the other way. It adds the 22 g that adjustment removes. Correct (att-fit-reading) |
| Q4 | **correct, one small gap** | Every key item: confounding, the smoking record, smoking not changing C, selection with unequal weights, overlap (partly checked, and flagged), consistency, no interference, accurate models. It leaves out "dropping the unstated pairs does not bias" (`load-data-reading`, not cited) and the birth-weight record (plausibility). The first is on the page. The second is the small page gap noted in round 2 |
| Q5 | **correct** | Every key item, plus plausibility, simulated-confounding, over-adjustment, refute-generated and the gestation pattern, all from the comments |
| Q6 | **partly correct** | It has survival, fetal death, singletons, years and states, the split, partway quitting, "smoking helps early twins", that the checks cannot detect a missing confounder, that the E-value and the surface are not bounds, and the evidence limits. It misses the bound's modest margin (about twice birth order's outcome strength with alcohol's smoking strength) and that the refutation checks give no pass or fail here. As in round 2, the first miss traces to the title sentence (T1). The margin is also in `interpret` and `sensitivity-reading`, which the persona did not cite |
| Q7 | **correct** | The collider mechanism with U, the mediator point, and "neither the whole effect nor the part that bypasses gestation". Its note that the page does not give the direction of the adjusted bias is fair. The key does not require the direction |

## Persona blocking flags: triage

"Repeat" means a flag that round 1 or 2 raised and fixed or judged non-blocking. "Free" means a code
comment or text after "Go deeper".

| # | cell / flag | new or repeat | blocking? | smallest fix | main-path words |
| --- | --- | --- | --- | --- | --- |
| T1 | `title` sensitivity sentences, "stretch the interval to no loss" | repeat (R1, R2 P1), third round | **yes**: it is the caveat the reader must repeat, and the persona misses Q6 because of it | "One about twice as predictive of birth weight, with the same link to smoking, could stretch the interval to include no loss." | +2 |
| T2 | `sensitivity-heading` `cf_d` definition | repeat (R1, R2 P12), third round | **yes, in part**: the clause "measured on how much the estimate counts each pair" defeats every plain reading. The conclusions use only the ranking and the 1.9× | "`cf_d`, how much it adds to the prediction of who smoked (Details gives its exact scale)". The exact Riesz definition stays in Details, so nothing false remains | −2 |
| T3 | `assessment-reading` "suggests refitting ... before you report" | repeat (R2 P7), introduced by the P7 wording | **yes**: the page gives an instruction and then does not follow it, and the reader cannot tell whether 173 g stands | "...suggests trying a richer treatment learner in your own analysis; this page keeps its fit, so the estimate carries that caveat." In place of "suggests refitting with a richer treatment learner before you report; it does not show that the estimate is wrong." | +3 |
| T4 | `title` "may be a little narrow" has no reason | new | no: the reason is in `refute-reading`, and the summary cannot carry everything | none | 0 |
| T5 | `plan` diagram arrows | repeat (R2 minor) | no | add a legend line "  arrow = can cause" inside the text block (not counted as prose) | 0 |
| T6 | `evalue-reading` "which cutoff?" | repeat (R2 P18) | no (Go deeper). Fix it anyway | free: "...for twins weighing above any fixed cutoff, if the weights follow a logistic-shaped distribution in each group (Chinn's assumption)". This is accurate: Chinn's 1.81 holds at every cutpoint under that assumption |  free |
| T7 | `simulated-confounding-reading` scale sentence | repeat (R1, R2 A4a), third round | no (Go deeper), but still unparseable. Rewrite it | free: "The grid's outcome strengths of 0 and ±0.1 give correlations with the weights of 0.0018 and about ±0.23 (`induced_outcome_association`). The benchmarks sit at correlations of 0.138 and 0.171 (the 'outcome SD' figures; the numbers before them are in grams), so they fall between the grid's rows." | free |
| T8 | `evalue-reading` "is 1.88 large?" | new | no (Go deeper) | free: "Only subject experts can judge whether a hidden factor has risk ratios near 1.9 with both." | free |
| T9 | `refute` output "scatter ~ 5.808" | new | no (the reading gives the ratio) | free comment: "# subset expects the estimates to scatter by the standard error times sqrt(1/0.7 - 1)." (`refute.py`: SE·√((n/m − 1)·n/(n−1)) = 5.808) | free |
| T10 | `refute-generated` choosing `effect` and `intercept` | new | no (Go deeper; comments exist) | free comment: "# Here effect=-0.1 gives a true effect of about -152 g." | free |
| T11 | `simulated-confounding` how plausible 0.05 is | new | no (Go deeper) | free: "0.05 is about twice either benchmark." | free |
| T12 | `att-fit` `learner_folds`, `Inference`, `Runtime` | new | no | free comment: "# learner_folds: each SuperLearner's own CV folds. Inference sets the 95% level; Runtime the seed and cores." | free |
| T13 | `identify` output W, Y^a, "comparison arm" | new as blocking (R1 noted the protocol vocabulary) | no: the reading glosses the formula and the assumptions the reader needs, and the persona answered Q4 | optional free comment in `identify`: "# In the printout, W is the adjustment set (C in the graph) and Y^a the outcome under smoking status a." | free |
| T14 | `overlap-reading` "weigh only their small odds" | repeat (R1, R2) | no, but it is a cheap cut | "which count for little in the ATT" (accurate: weight g/(1−g) < 0.026) | −3 |
| T15 | `assessment-reading` why the lower-limit flag matters | repeat (R1, R2 P9) | no: the next cell answers with the truncation curve | none (optional +9 from round 2) | 0 |
| T16 | `plan` prenatal care | repeat (R1, R2 minor) | no: the ledger keeps the claim | none | 0 |
| T17 | `identify-reading` "nuisance" | repeat | no: "helper models" is the gloss | none | 0 |
| T18 | `fit-heading` why cross-fitting | new | no: `where-next` links the cross-fitting notebook | none | 0 |
| T19 | `att-fit` header lines | repeat (R1, R2 P4, a Details sentence added) | no | none | 0 |
| T20 | `att-fit` p-value | new | no: the interval carries the inference | none | 0 |
| T21 | overlap histogram unread | repeat (R2 P10, comment added) | no: the reading's quantiles describe it | none | 0 |
| T22 | `sensitivity-reading` robustness value reassuring? | new | no: the next paragraph gives the margin ("modest") | none | 0 |
| T23 | `sensitivity` "one-sided" limits | repeat (R2 P13, comment added) | no | none | 0 |
| T24 | `L1`/`L2`/`rung` | repeat (R2 P15) | no: defined at use | none | 0 |
| T25 | `method-evidence` CV-TMLE undefined | repeat (resolved in R2) | no: the text says "the TMLE with cross-fitting used here" (reader miss) | none | 0 |

Persona minor flags worth taking: A3 ("matches"), which costs nothing. The `load-data` output label
"pairs with smoking recorded" is a share. "share of pairs that smoked" would be clearer, but it
changes an output string and needs that cell re-executed. That is optional. The tells (restated
digits, repeated caveats) were judged in rounds 1 and 2, and the prose ledger carries them. Take
one tell: `protocol-reading` "Two lines matter." is a signpost (−3).

## Word budget (main path only)

Additions: A1 +7, T1 +2, T3 +3 = **+12**. Cuts: T2 −2, T14 −3, "Two lines matter." −3,
`gestation-heading` "would be wrong here" → "would be wrong" −1, and `title` "The main caveat is
that the answer" → "The main caveat: the answer" −2, which gives **−11**. Add one more:
`gestation-reading` "a share of 0.5024 against 0.4873" → "50.2% against 48.7%" (−3; not pinned by
the semantic test). That makes **−14**, a net of **−2**, so the main path goes from 1,989 to
**1,987**. A3 and A4 cost 0. Everything else is free.

## Findings, numbered

1. **A1** `gestation-heading`: restore the citation's scope, "(the argument that [Hernández-Díaz, Schisterman and Hernán, 2006](...) make for birth weight)" (+7). Mark the ledger row accordingly.
2. **A2** `protocol` comment: "events between treatment and outcome that change or hide the outcome" (free).
3. **T1** `title`: "One about twice as predictive ..., could stretch the interval to include no loss." (+2)
4. **T3** `assessment-reading`: "suggests trying a richer treatment learner in your own analysis; this page keeps its fit, so the estimate carries that caveat." (+3)
5. **T2** `sensitivity-heading`: move the `cf_d` scale clause to Details, "(Details gives its exact scale)" (−2).
6. **A3** `association-reading`: "compares" for "matches" (0).
7. **A4** `refute-heading` "about 40 minutes" (0); `simulated-confounding-heading` "about 7 minutes" (free).
8. Cuts: T14 "which count for little in the ATT" (−3), "Two lines matter." (−3), "here" (−1), "The main caveat:" (−2), gestation percentages (−3).
9. Free Go-deeper text and code comments: T6 (cutoff), T7 (scale sentence rewrite), T8, T9, T10, T11, T12, and optionally T13.
10. Ledger: update the `att-fit` row to the 22 g sentence, and the gestation-heading row for A1. Then run `python -m tests.prose` and refresh its ledger. A comment-only or prose-only change needs no re-execution. A4 needs none either.

## Recommendation for the maintainer

The page is accurate, and once fixes 1–8 are in (about fifteen minutes of editing, net −2 main-path
words) it is ready to merge. None of these fixes changes code that produces output. The two flags
that came back in all three rounds are the title's sensitivity sentences and `cf_d`. They are hard
because the omitted-variable bound has no plain-language scale, not because the page is built
badly. T1 and T2 contain them: the title gives the conclusion with its condition, and the scale moves
to Details. Neither needs a restructure. One optional structural change would help newcomers: a
sub-heading for the `identify` step, which the persona could not find under "Set up the analysis".
It is a heading only, costs about three words, and is not required for merge.

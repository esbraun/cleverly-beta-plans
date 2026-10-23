# X88 (0b) baseline: sequential-offers.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/sequential-offers.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/sequential-offers.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > Why does the page compare two offer policies within one fit on the same customers instead of subtracting two separately reported estimates, and which policy should the retailer pick?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 42 | no |
| main-path words | 6289 of 2600 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 2 | needs a reason |
| "on this draw" | 7 | judged as a tell |
| "X, not Y" | 3 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 12 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, ltmle-reading, blind-outcome-reading, failure-mode-reading, assessment-reading, refutation-reading, deployment-reading, sensitivity-reading |
| Reading the graph. | 1 | title |
| Placebo. | 1 | refutation-reading |
| Subset. | 1 | refutation-reading |
| Random common cause. | 1 | refutation-reading |
| Stability. | 1 | refutation-reading |

## Step numbers

- title: open. This is scientific judgment, and Step 12 probes it \| none, an assumption \| \| no
- title: ial g-formula is needed \| the graph and Step 3 \| \| say what declared offer probabiliti
- title: ared offer probabilities buy in LTMLE \| Steps 6 and 7 \| \| compare two policies on the j
- title: what the evidence does not establish \| Steps 8 to 11 and the final section \|
- plan: runs through week 4, as the protocol of Step 4 states \| \| intervention \| policy $d$, o
- plan: recorded history \| scientific judgment. Step 12 probes it with a benchmark \| \| positivi
- plan: ty is 0.25. Consent: empirical, read in Step 9 \| \| consistency \| an offer is the decla
- plan: ct. Both hold up to the truncation that Step 9 reads \| The table defines the terms th
- setup-heading: ## Step 1: set up The setup imports the librarie
- data-heading: ## Step 2: the data The generator `make_sequenti
- data-heading: e 1000 to 1099 that the review probe of Step 6 sweeps. The pilot of Step 11 uses that
- data-heading: ew probe of Step 6 sweeps. The pilot of Step 11 uses that seed plus 100000. The rule wa
- association-heading: ## Step 3: association first A confounder is a v
- protocol-heading: ## Step 4: write the protocol A `StudyProtocol`
- identify-heading: ## Step 5: design and identification `LongPanel`
- identify-reading: e last line prints the fingerprint from Step 4. The four printed assumptions are thos
- identify-reading: equential exchangeability does not, and Step 12 probes it. Step 9 reads the empirical p
- identify-reading: bility does not, and Step 12 probes it. Step 9 reads the empirical part of sequential
- ltmle-heading: ## Step 6: estimate the contrasts with LTMLE The
- ltmle-heading: s from below, so no weight exceeds 100. Step 9 reads its effect \| \| `Runtime(random_st
- blind-outcome-heading: ## Step 7: what the logged offer probabilities bu
- blind-outcome-heading: are not. The main-terms regressions of Step 6 are wrong. They omit the fatigue intera
- blind-outcome-heading: ement, which interacts with tenure. The Step 6 estimate therefore already rests on the
- blind-outcome-heading: timators target the `RegimeContrast` of Step 5, each policy against `none`. The code p
- blind-outcome-heading: ent model is the logistic regression of Step 6. G-computation reports a point estimat
- blind-outcome-heading: ch contrast. A row holds the truth, the Step 6 estimate, and the crude contrast of Ste
- blind-outcome-heading: p 6 estimate, and the crude contrast of Step 3. It also holds the wrong-model LTMLE es
- blind-outcome-reading: this model reproduces the crude bias of Step 3. The wrong-model LTMLE estimate for wi
- blind-outcome-reading: 38, 0.123) that contains the truth. The Step 6 estimate is 0.075. All four wrong-model
- failure-mode-heading: ## Step 8: the failure mode, a comparison that ig
- validation-heading: n: what each check can and cannot show Steps 9 to 12 check the fit. None of them check
- assessment-heading: ## Step 9: diagnostics, what the fit can check `
- refutation-heading: ## Step 10: refutation, what a refit can show `re
- refutation-reading: em tests consent exchangeability, which Step 12 probes.
- deployment-heading: ## Step 11: a synthetic deployment check A real c
- sensitivity-heading: ## Step 12: consent exchangeability, how much a re
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 6, LTMLE \| [LTMLE on declared known node
- method-evidence: -mechanisms-ltmle.md) \| another law \| \| Step 7, g-computation \| [Sequential g-computat
- method-evidence: three nodes. The refutation readings of Step 10 are descriptive. The [longitudinal refu
- interpret: etic deployment check, the benchmark of Step 12, the refutation readings of Step 10, an
- interpret: of Step 12, the refutation readings of Step 10, and the review probes \| \| assumptions
- where-next: ) states the g-computation estimator of Step 7. The [examples index](index.md#the-reta

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| influence curve | title | d it compares two policies on the joint influence curve. Each step shows its code, its output, |
| estimand | title | ows it \| \| --- \| --- \| \| state a policy estimand when engagement feeds back \| the next s |
| design | title | M randomizes \| encoded, and it holds by design \| the logged probabilities \| \| no `U` w |
| identify | title | ignore tenure \| a feature of this law. Identification does not need it \| the logged probabili |
| LTMLE | title | hat declared offer probabilities buy in LTMLE \| Steps 6 and 7 \| \| compare two policie |
| protocol | plan | ly send and runs through week 4, as the protocol of Step 4 states \| \| intervention \| pol |
| nuisance | plan | that reads the recorded history \| \| the nuisance models are main-terms parametric models |
| targeting | plan | them. The fit runs no offer model, and targeting uses the exact probabilities \| \| engage |
| positivity | plan | Step 12 probes it with a benchmark \| \| positivity \| each history that a policy can reach |
| cross-fitting | plan | s are main-terms parametric models \| no cross-fitting. These models have few parameters, and |
| truncation | plan | bilities are exact. Both hold up to the truncation that Step 9 reads \| The table defines |
| benchmark | plan | ific judgment. Step 12 probes it with a benchmark \| \| positivity \| each history that a po |
| review probe | data-heading | seed of the range 1000 to 1099 that the review probe of Step 6 sweeps. The pilot of Step 11 |
| fingerprint | protocol-heading | he study, introduces its fields and its fingerprint. The helper `offers_protocol()` returns |
| experimental | ltmle-reading | marks the four contrasts and the bands `experimental`, because no registered study covers th |
| L0, L1, L2 | blind-outcome-heading | ated` fits outcome regressions without `L1` and a fitted consent model. The review |
| support report | assessment-heading | operations that ran. It then prints the support report. The report shows how many customers fo |
| refute | refutation-heading | ## Step 10: refutation, what a refit can show `refute` refits |
| placebo | refutation-heading | , so the call runs 80 fits. The Markov placebo draws each customer's offer path from a |
| random_common_cause | refutation-heading | ould then return the null of zero. The `random_common_cause` check adds one column of independent n |
| subset | refutation-heading | s the paired shift of the estimate. The subset check refits on 70% of the customers. I |
| plasmode | refutation-reading | me runs. The generated outcomes and the plasmode refuse a binary outcome, because they r |
| generated outcome | refutation-reading | ement, and the fit adjusts for it. - No generated outcome runs. The generated outcomes and the pl |
| verdict | refutation-reading | is output tells you.** No test prints a verdict. For LTMLE, the registry calibrates a s |
| registry | refutation-reading | o test prints a verdict. For LTMLE, the registry calibrates a survival fit only, and thi |
| E-value | sensitivity-reading | t tutorials do not run on this fit. The E-value needs a per-period latent law for a seq |
| registered study | method-evidence | ge use one draw of a synthetic law. The registered studies in the table measure each method over r |
| method evidence | method-evidence | ## Method evidence The fits on this page use one draw of |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 6 | 2 |
| title | 7 | 2 |
| title | 11 | 4 |
| title | 4 | 2 |
| plan | 5 | 2 |
| plan | 5 | 3 |
| plan | 5 | 2 |
| plan | 3 | 3 |
| plan | 9 | 2 |
| data-reading | 7 | 2 |
| association-reading | 3 | 2 |
| protocol-reading | 7 | 2 |
| ltmle-heading | 7 | 3 |
| blind-outcome-heading | 5 | 2 |
| failure-mode-heading | 2 | 2 |
| assessment-reading | 5 | 5 |
| method-evidence | 2 | 3 |
| interpret | 6 | 2 |

## Persona review (verbatim)


Persona: data scientist, five years of Python, pandas and scikit-learn, regression, CIs and p-values; no causal inference training; never used cleverly; must explain to a manager by tomorrow.

Overall impression: I reached the end without being able to tell my manager which offer policy to run. The page opens with a graph, four tables and a glossary before any code, the answer is split between Step 8 and a table in the last section, and the vocabulary (law, node, nuisance, targeting, influence curve, registered cell, review probe, rung, support label) is the library's, not mine. There is no "At a glance" section.

## Flags

### Blocking (most important first)

**B1. No up-front answer and no recommended policy anywhere.** Cells `title`, `plan`, `interpret`. The page never says "run X". `interpret`: "so it names no best policy among the three". `plan`: "Which offer policy gives the largest share of full-price orders in week 4, and which policy beats which?" is asked and then left half-answered. I cannot tell whether "win-back then ship" (highest point estimate, 0.082) or "win-back" (the one quoted as "the estimate") or "shipping" is the recommendation, or what to do when the data cannot separate them (e.g. pick the cheaper one, run a test). Where: prose.

**B2. The comparison of policies (the core of Q7) is explained only in library terms.** Cells `title` ("compares two policies on the joint influence curve"), `plan` method table ("the joint influence curve gives the interval of a difference of two contrasts"), `failure-mode-heading`, `failure-mode-reading`. "Joint influence curve" is never defined in a way I can use; the glossary "how much each customer moves the estimate" does not tell me why it makes a paired SE. "Paired" vs "unpaired" are never tied to something I know (a paired t-test on the same people). `failure-mode-reading` says the unpaired SE "ignores their positive correlation" but never says, in plain words, that subtracting two correlated estimates cancels shared noise so the honest SE is smaller, and that the unpaired SE is too wide (conservative), not too narrow. I cannot tell whether "failure mode" means wrong answer, false positive, or lost power. Where: prose.

**B3. Undefined statistical/causal terms used in the main path.** Cells `title` (law, longitudinal TMLE, joint influence curve), `situation` (synthetic law, lost to follow-up, counterfactual), graph tables (confounder before it is defined in Step 3, mediator, censoring, identification, exchangeability, baseline confounder), `plan` (estimand, $Y^{d,\bar c=1}$, $\psi_d$, g-formula, sequential regression, positivity, consistency, interference, cross-fitting, first-order bias, pseudo-outcome, consistent estimator, truncation), `ltmle-heading` (g_bounds, cumulative product, effective n), `blind-outcome` (plug-in, residuals regressed on a covariate). "Law" in particular is used ~20 times as "the simulated data" with no definition. "Identification" and "exchangeability" are the backbone of the trust argument and get no plain meaning. Where: prose.

**B4. Library vocabulary with no plain meaning.** Cells `plan`, `data`, `ltmle-reading`, `blind-outcome-heading`, `refutation-reading`, `method-evidence`: "nuisance", "targeting", "node", "registered known-mechanism cells", "review probe", "registered cell `known_mechanism_accuracy/ate_regimen__ltmle_known_treatment__censoring_estimated`", "support label", "registry calibrates", "rung", "protocol fingerprint", "schema 1", "E10", "roadmap X82 / F13 / F16 / X66 (j)". I don't know what a "registered study" is or why I should care that my fit is "experimental". Where: prose.

**B5. Output with alarming labels and no plain reading.** Cell `ltmle` output: `support` column "experimental", "No registered study covers this configuration. Nearest row: G01 (canonical-ltmle), differing on treatment, qualifiers.", "R ltmle-compatible heuristic -- inspect truncation diagnostics", "a 'd' is a rule d_t(H_t) read off [W, L_1, ..., L_t]", "assigned arms, win_back: 6e5d6c23174182a2", "folds 738358eab9007cbb", "simultaneous 95% bands (multiplier bootstrap ...) [experimental]". `ltmle-reading` says only that the label "makes no coverage claim", which tells me neither whether I can trust the numbers nor what I would say to my manager. Where: output (and prose for the reading).

**B6. Simultaneous bands vs pointwise intervals: which do I report?** Cells `ltmle` output and `ltmle-reading`. Shipping is "significant" pointwise (0.0011, 0.1126; p = 0.0456) and not significant with the band (-0.0117, 0.1254). The page does not say which interval to quote or what "simultaneous" means in plain words (all four claims at once). Where: output + prose.

**B7. Fingerprint in the reading does not match the output.** Cell `protocol-reading`: "the fingerprint `94024dfd011817af`" while cell `protocol` output and `identify` output print `91f189a988d70fec`. I'd assume I ran something different. Where: prose (contradicts output).

**B8. Purpose of Steps 4 and 5 unclear; outputs not read.** Cells `protocol`, `protocol-reading`, `identify`, `identify-reading`. Why do I need a `StudyProtocol` and a fingerprint to estimate an effect? Is it required by the API or optional bookkeeping? `identify` prints "identified by explicit-adjustment", "required nuisances: ['sequential_outcome_regressions', 'treatment_and_censoring_mechanisms']", "sequential exchangeability given the recorded history at every node"; the reading repeats these strings instead of saying what I should check (e.g. "make sure every confounder you meant to adjust for appears in the history list"). Where: code, output, prose.

**B9. Code to change for my own data is not marked.** Cells `data`, `identify`, `ltmle`. Nothing says "replace these column names", "you need the logged probabilities; if you don't have them, do X", or "drop `truth` and `against_truth` on real data". `rule()` uses `history[f"engaged@{week}"]` with a magic naming convention and `OFFER_WEEKS`, `OFFER_PLANS`, `win_back` imported from `cleverly.datasets`, so I can't see how to write my own policy rule. Most of my companies do not log offer probabilities; the page does not say what changes when `treatment_probabilities=` is absent (it implies a `treatment_learner`, but never shows it). Where: code + prose.

**B10. Step 7's purpose is buried under a deliberately broken model.** Cells `blind-outcome-heading`, `blind-outcome`, `blind-outcome-reading`. "Dummy" learners, "blind" estimators, "deliberate mutation, and no analyst would choose it", "a covariate built from the exact offer probabilities" — I can't tell what lesson I'm meant to carry to my own analysis (it seems to be "if you know the assignment probabilities, the estimate survives a bad outcome model"). Also `blind-outcome-heading` says "The Step 6 estimate therefore already rests on the consent model" — I don't know what that implies for trust. Where: prose + code.

**B11. Step 9 diagnostics: no "what to look for / what is bad".** Cells `assessment`, `assessment-reading`. "score_equations passed", "effective_n", "share_truncated", "Kish ratio", "auc 0.647", "calibration_slope". The reading says "thin support" for 805 followers but gives no threshold, and "A completed result means the calculation ran. It is not a pass" without saying what I should then conclude. AUC 0.65 is called "poor" without saying whether that's a problem. Where: output + prose.

**B12. Step 10 refutation output is unreadable and ends with "VERDICT: none".** Cells `refute` output, `refutation-reading`. "rung L0", `ok` column "-", "first-order Markov kernel", "masked by the observed at-risk pattern", "Copy-fold resampling", "Covered: methods ['LTMLE']; ... outcome families ['survival']", "VERDICT: none. At least one test is descriptive, and no test with a verdict failed." I can't tell whether the fit passed or failed. Where: output (and prose that restates it).

**B13. Step 12 sensitivity: the conclusion is not stated.** Cell `sensitivity-reading`. "Read the table as a benchmark, not as a bound." What do I tell my manager — is a move of 0.24 SE reassuring? How large would an unrecorded cause have to be to overturn the result? Also the check only runs on the static policies, not the win-back rules that carry the recommendation; that limitation isn't spelled out as one. Where: prose.

**B14. Truth columns everywhere blur what I'd see on real data.** Cells `data`, `association`, `ltmle`, `blind-outcome`, `failure-mode`, `deployment`. Every table has `truth`/`covers`. Only `data-reading` once says "a real program has no `truth`". I can't easily see which columns of each output I'd have in production. Where: code + output.

**B15. Step 11 pilot code reads the outcome off week 3 rows with no explanation.** Cell `deployment`: `pilot.loc[pilot["week"] == 3, "full_price"]`. The reading never says this is "one row per customer" trick; also "population win-back level" isn't explained. Where: code.

### Tell

**T1. Fixed boilerplate opener** "**What this output tells you.**" in cells `setup-reading`, `data-reading`, `association-reading`, `protocol-reading`, `identify-reading`, `ltmle-reading`, `blind-outcome-reading`, `failure-mode-reading`, `assessment-reading`, `refutation-reading`, `deployment-reading`, `sensitivity-reading` (12 times). Where: prose.

**T2. Bold lead-in labels.** `refutation-reading`: "**Placebo.**", "**Subset.**", "**Random common cause.**", "**Stability.**"; `situation`: "**Reading the graph.**". Where: prose.

**T3. Tables where a sentence fits.** `plan`: "Each method feature answers one feature of the problem." table; three-estimator table; `blind-outcome-heading` table with a "reading | one draw shows no general property" row; `failure-mode-heading` two-row table; `ltmle-heading` settings table; `situation` element table; `interpret` "part of the answer" table; `method-evidence` table whose third column is "another law" twice. Where: prose.

**T4. Narration of the page.** `title`: "Each step shows its code, its output, and what the output tells you."; `plan`: "The table states what each one reads and when it is consistent.", "The table defines the terms this page uses most."; `ltmle-heading`: "The configuration is written out in full."; `validation-heading`: "Each reading names what its output does not show."; `blind-outcome-heading`: "The code prints one row for each contrast. A row holds...". Where: prose.

**T5. Output restated digit by digit.** `ltmle-reading` (every estimate, SE, interval, p-value); `failure-mode-reading`; `assessment-reading` (table re-typed with 59.676, 708.798...); `refutation-reading` ("-0.0023826", "0.01815", "-0.5872 on 19 degrees of freedom", "0.93129", "-0.012488", "-5.321e-05"); `deployment-reading`; `sensitivity-reading`; `association-reading` table. Where: prose.

**T6. Repeated defensive caveats.** "on this draw" / "one draw" in `ltmle-reading` ("That is one draw, not a coverage result"), `blind-outcome-heading` ("one draw shows no general property"), `blind-outcome-reading` ("On this draw" ×3, "One draw shows no general property"), `failure-mode-reading` ("This draw separates neither pair"), `association-reading` ("On this draw"), `deployment-reading`, `interpret` ("supported on this draw"); plus "teaching device" twice (`data-reading`, `association`). Where: prose.

**T7. Stacked qualifiers.** `plan` LTMLE row: "every outcome regression is correct, or the consent model is correct, because the offer probabilities are exact. Both hold up to the truncation that Step 9 reads"; `plan` assumption rows; `refutation` explanation. Where: prose.

**T8. "X, not Y" habit.** `plan` ("a plan of three offers, not the effect of one send"), `sensitivity-reading` ("a benchmark, not as a bound"), `assessment-reading` ("It is not a pass"), `ltmle-reading` ("one draw, not a coverage result"), `refutation` "and it does not ...". Where: prose.

**T9. Runs of one-idea sentences.** `data-reading` ("The CRM chose the probabilities, so they are known. Engaged customers have... Customers who are not engaged..."); `identify-heading`; `failure-mode-reading`; `deployment-reading`; `assessment-reading` support paragraph. Where: prose.

**T10. Checklist of what is not concluded.** `interpret` row "conclusions the page does not support" and "assumptions that stay unverified"; `validation-heading`. Where: prose.

**T11. Abstract vocabulary.** "the law" (passim), "the synthetic law", "the configuration", "the reading", "the mechanism" (`blind-outcome-heading` table row), "the recursion". Where: prose.

**T12. Backticks on output tokens.** `identify-reading`, `assessment-reading`, `ltmle-reading` (`support`, `experimental`, `passed`, `completed`, `auc`, `none`, `shipping`...). Where: prose.

**T13. Same template / numbered steps.** "Step 1" ... "Step 12" headings, "What you will learn" table mapping to step numbers. Where: prose.

**T14. Generic signposts.** `plan` "Each method feature answers one feature of the problem."; `validation-heading` "Steps 9 to 12 check the fit." Where: prose.

### Minor

- M1 `situation`: "The CRM draws each offer at random, with logged probabilities that read that engagement" — "read" for "depend on" is odd (also `L_t to A_t` row). prose.
- M2 `situation`: graph table column "where the law sets it" lists generator parameter names (`e1_tenure`, `y_fatigue`) I never see in the data. prose.
- M3 `plan`: "The code calls a policy a plan" — then the API calls it `DynamicRegimen`, `RegimeContrast`, "regimen" in output. Four names for one thing. prose/code/output.
- M4 `data`: seed paragraph ("the first seed of the range 1000 to 1099 that the review probe of Step 6 sweeps... plus 100000") is noise for me. prose.
- M5 `association` output split into two cells mid-table ("arrow L_1 -> C_1..." header separated from its numbers). output.
- M6 `association` code: the follower loop is dense (`np.asarray(rule(engaged), dtype=object)`); no comment on what "followed" means. code.
- M7 `data-reading`: "The estimator expects that shape. A complete-case frame would discard those customers" — does that mean I must not drop missing outcomes? Say so as an instruction. prose.
- M8 `ltmle-reading`: path `reviews/notebook-review/probes/sequential-offers/sweep.py` in reader prose. prose.
- M9 `ltmle` output summary block is ~35 lines; most is provenance (hashes, timestamp) I don't need. output.
- M10 `assessment` output: `effective_n` printed to three decimals (6628.778 customers). output.
- M11 `refutation-reading` final bullets about checks that do not run (negative control, future-treatment control, plasmode, Gaussian process) — I don't know these exist, so I don't miss them. prose.
- M12 `deployment-heading`: "No applied data access exists for this tutorial" — awkward. prose.
- M13 `failure-mode-heading` heading "the failure mode, a comparison that ignores the shared sample" — long and jargon. prose.
- M14 `method-evidence` third column says "another law" for both rows — uninformative. prose.

## Quiz answers

**Q1. What decision or question does this analysis answer?** Which three-week offer policy (no offer, discount every week, free shipping every week, win-back, win-back then ship) gives the largest share of full-price orders in week 4, and which policy beats which. Cells `plan` ("The retention lead asks one question..."), `interpret`.

**Q2. The answer, with uncertainty, for a manager.** Relative to sending no offers, win-back raises the week-4 full-price order rate by about 7.5 percentage points (95% CI 3.5 to 11.5 points). A discount every week lowers it by about 8.8 points (CI -14.7 to -2.9). Win-back beats a weekly discount by about 16 points (CI 11 to 22). The data cannot tell win-back apart from free shipping every week (difference 1.8 points, CI -3.2 to +6.9) or from win-back then ship (0.7 points, CI -3.3 to +4.6). Cells `ltmle` output, `ltmle-reading`, `failure-mode` output, `failure-mode-reading`, `interpret`. I could not produce this from the `interpret` table alone; I had to convert proportions to percentage points myself, and the page never gives a one-line manager sentence.

**Q3. Why is the simple comparison wrong?** The CRM sends "no offer" more often to engaged customers, and engaged customers order more, so the "no offer" group looks better than it should, which shrinks the apparent gain of the win-back rules (crude 0.049 vs true 0.072). Also, an earlier offer changes later engagement, which decides later offers, so one regression either blocks part of the effect or leaves the later offer confounded; and customers who withdraw tracking consent are a selected group. Cells `association-reading`, `situation` ("Reading the graph"), `association`. The selection part I partly infer; the page states it in graph terms ("make the customers who keep tracking consent a selected group").

**Q4. What must be true; what can't the data check?** Offers independent of outcomes given tenure and past engagement and offers (holds by design via the CRM's logged randomization); consent loss depends only on recorded history (cannot be checked; Step 12 only benchmarks it); every reachable history has some chance of the policy's offer and of staying consented (offers by design, consent read in Step 9); the offer is the declared code (consistency) and one customer's offer does not affect another (no interference), both judgment. Unverifiable: consent exchangeability, consistency, no interference. Cells `plan` assumption table, `interpret` ("assumptions that stay unverified"), `sensitivity-heading`. I needed the page's own words for "exchangeability"; its plain meaning is only implied by the "what it means here" column.

**Q5. Lines to change for my own data.** Best guess: `make_sequential_offers(...)` in `data` → load my panel; in `identify`, `LOGGED` mapping and the `LongPanel(unit=..., time=..., treatment=..., baseline=..., time_varying=..., censoring=..., outcome=...)` arguments; the `plans` dict and `rule()` (with `engaged@{week}` history naming); `offers_protocol()` in `protocol` → my own `StudyProtocol` (not shown how). Learners in `ltmle`. Drop `truth`/`against_truth`. Cells `data`, `identify`, `protocol`, `ltmle`. The page does not point to any of these; this is my inference, so per the rules this answer is only partially supported. It also never tells me what to do without logged probabilities.

**Q6. What not to conclude.** Not a claim about real data or another campaign (synthetic data); not that the method is unbiased in general; not a ranking of win-back vs win-back then ship (nor vs free shipping); not that consent loss is free of unrecorded causes; the deployment check does not prove the assumptions. Cells `interpret`, `deployment-reading`, `sensitivity-reading`.

**Q7. Why compare two policies within one fit rather than subtract two separately reported estimates, and which policy should the retailer pick?** Both contrasts are computed on the same customers and share the `none` reference group, so their estimates are positively correlated. Subtracting them and combining SEs as if independent (`sqrt(se_a^2 + se_b^2)`) gives a standard error that is too large (0.036 vs 0.027 for win-back minus discount; 0.035 vs 0.026; 0.031 vs 0.020), so the paired comparison from the same fit is the right interval. Cells `failure-mode-heading`, `failure-mode` output, `failure-mode-reading`. Which policy: the page does not say. It supports "not a weekly discount" and "win-back beats a weekly discount", but cannot separate win-back, win-back then ship, or (by implication) free shipping, and never compares win-back then ship with free shipping, so it "names no best policy among the three". Cells `interpret`, `failure-mode-reading`. As a reader I'd guess "win-back or win-back then ship, but run a pilot/larger test", but that is my guess, not the page's. The page also does not say the direction of the error (unpaired is conservative; you lose power, not validity) or why it is called a "failure mode".

## Structure

From the headings alone: Title → The situation → The causal graph → What you will learn → The question, the estimand, and the method → Step 1 set up → Step 2 the data → Step 3 association first → Step 4 write the protocol → Step 5 design and identification → Step 6 estimate the contrasts with LTMLE → Step 7 what the logged offer probabilities buy → Step 8 the failure mode, a comparison that ignores the shared sample → Validation: what each check can and cannot show → Step 9 diagnostics → Step 10 refutation → Step 11 synthetic deployment check → Step 12 consent exchangeability → Method evidence → What the analysis answers → Where to go next.

Headings that did not predict their content:
- "The question, the estimand, and the method" — actually four tables plus a glossary, including estimator theory; "estimand" means nothing to me.
- "Step 4: write the protocol" — I don't write anything; a helper returns a pre-made record.
- "Step 5: design and identification" — "identification" unknown; content is mostly declaring columns and policies.
- "Step 6: estimate the contrasts with LTMLE" — "contrasts" and "LTMLE" unexplained; this is where the main answer is, but the heading doesn't say so.
- "Step 7: what the logged offer probabilities buy" — actually a broken-model stress test.
- "Step 8: the failure mode, ..." — this is really "compare two policies head to head", the heart of the question; heading sounds like a warning section I could skip.
- "Step 10: refutation" — ends with no verdict.
- "Step 12: consent exchangeability, how much a recorded cause moves the estimate" — opaque.
- "Method evidence" — about registry studies, not my analysis.

"At a glance": there is none. Nothing gives the answer before any code. The answer arrives in Step 6/Step 8 readings and in the last section's table, ~1000 lines in. "What you will learn" lists skills in jargon ("state a policy estimand", "the joint influence curve") rather than the result.

## Top five changes

1. Open with a short answer: the business question, the recommended action (or "win-back or win-back then ship; stop weekly discounts; data can't separate the top policies, so pilot X"), the headline numbers in percentage points with intervals, and the one assumption that cannot be checked. Rename headings to landmarks: "Load the data", "Why a naive comparison misleads", "Estimate each policy", "Compare two policies head to head", "Check the fit", "How sensitive is the answer to hidden causes of dropout", "What to tell your manager".
2. Replace library and causal jargon with plain words at first use and drop most of the glossary/estimator tables up front: "law" → "the simulated data", define "confounder", "censoring/dropout", "exchangeability" ("no hidden cause of both X and Y"), "positivity", "influence curve"; remove registry/probe/rung/roadmap IDs from the main path; move graph tables and estimator theory to Details.
3. Rewrite Step 8 as the policy-comparison step: explain in two sentences that both estimates come from the same customers and the same no-offer group, so their errors move together; subtracting with an independent-SE formula overstates uncertainty (it is a paired comparison, like a paired t-test); then give the verdict for each pair and the recommendation. Fix the fingerprint mismatch in Step 4.
4. Make every output reading say what to look at and what would be bad (thresholds for weights/effective n, which interval to quote pointwise vs simultaneous, what "experimental" means for trust, what "VERDICT: none" means), and stop restating numbers; trim library outputs (hashes, timestamps, coverage registry text) or explain the two lines that matter.
5. Mark the lines to change for one's own data (column mapping in `LongPanel`, the logged-probability mapping and what to do without it, how to write a policy rule, building a protocol), and separate the "truth" teaching columns from what a real analysis prints; cut the repeated "on this draw" caveats to one sentence.


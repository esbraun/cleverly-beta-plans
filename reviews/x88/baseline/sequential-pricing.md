# X88 (0b) baseline: sequential-pricing.ipynb

- Page: cleverly-tmle main b20827c6, `docs/examples/sequential-pricing.ipynb`, before any X88 rewrite.
- Mechanical report: `python scripts/render_for_reader_review.py docs/examples/sequential-pricing.ipynb`
  (guide `docs/development/writing-for-readers.md`, "The mechanical report").
- Persona review: one fresh Opus 5.5 medium reviewer, isolated (it read only the rendered reader's
  view and a packet with the data-scientist card, the tells table, and the persona prompt from the
  guide, plus two baseline additions: say whether each flag sits in prose, code, or output, and
  group repeated instances). Its text follows verbatim, unedited.
- Baseline Q7 (set by (0b) for this round; not an approved key). The owning thread writes its own
  key, claim ledger, and Q7 before its first persona round, as the guide says.
  > Why can one regression of renewals on price not answer the month-by-month price question, and does the data support estimating a price rise larger than the one the page uses?
- Quiz answers below are the persona's own and are not graded; grading needs the owner's key.
- Library-output flags are collected, with a recommendation each, in
  [`../library-output.md`](../library-output.md).

## Mechanical report

Gated measures: FAIL: repeated bold opener, step numbers, main-path words.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 1 | no |
| step numbers | 35 | no |
| main-path words | 7532 of 2600 | no |
| dropdowns | 0 | reviewed |
| tables with fewer than three rows | 0 | needs a reason |
| "on this draw" | 5 | judged as a tell |
| "X, not Y" | 1 | judged as a tell |

## Bold openers

| label | uses | cells |
| --- | --- | --- |
| What this output tells you. | 11 | setup-reading, data-reading, association-reading, protocol-reading, identify-reading, ltmle-reading, revenue-reading, failure-mode-reading, support-reading, assessment-reading, refute-reading |
| Reading the graph. | 1 | title |

## Step numbers

- title: gagement leaves every price confounded. Step 8 shows both failures. ## What you will
- title: inside the band \| the next section and Step 5 \| \| read from the graph why one regress
- title: ial g-formula is needed \| the graph and Step 8 \| \| read the label `supported` and say
- title: el `supported` and say what it covers \| Steps 6 and 7 and the method evidence \| \| read
- title: ove, and say why the effect saturates \| Steps 9 and 10 \|
- plan: h term at time zero, as the protocol of Step 4 states \| \| intervention \| policy $d$, o
- plan: ce does not answer the question either. Step 8 shows why. \| assumption \| what it mean
- plan: holds by design. The density ratios of Step 9 show the empirical part \| \| consistency
- setup-heading: ## Step 1: set up The setup imports the librarie
- data-heading: ## Step 2: the data The generator `make_sequenti
- data-heading: e 1000 to 1199 that the review probe of Step 6 sweeps. The rule was set before the pag
- association-heading: ## Step 3: association first A confounder is a v
- protocol-heading: ## Step 4: write the protocol A `StudyProtocol`
- protocol-reading: cut. The question uses a 12% rise, and Step 9 also reads 6% and 25%. Each plan quotes
- identify-heading: ## Step 5: design and identification `Longitudin
- identify-reading: e last line prints the fingerprint from Step 4. The summary lists two interpretations
- identify-reading: ndomization is scientific judgment, and Step 12 says what could break it. Step 9 reads
- identify-reading: , and Step 12 says what could break it. Step 9 reads the empirical part of positivity.
- ltmle-heading: ## Step 6: estimate the renewal contrasts with LT
- ltmle-heading: fit has neither, so it bounds nothing. Step 9 reads the weights directly \| \| `Runtime
- revenue-heading: ## Step 7: estimate the revenue contrasts Revenu
- revenue-heading: who renews. Everything else stays as in Step 6.
- failure-mode-heading: ## Step 8: the failure mode, one regression for a
- validation-heading: n: what each check can and cannot show Steps 9 to 12 check the fit. None of them check
- support-heading: ## Step 9: support, a larger price move rests on
- support-reading: ity ratio of the degree-2 classifier of Step 6. The support table describes that model
- assessment-heading: ## Step 10: diagnostics, what the fit can check `
- refute-heading: ## Step 11: refits, what a perturbed fit can show
- refute-reading: the resampled estimates is 0.88 of the Step 6 standard error (0.0065). All 10 refits
- sensitivity: ## Step 12: strong sequential randomization, what
- method-evidence: aw of the study \| \| --- \| --- \| --- \| \| Step 6, LTMLE of the renewal contrasts \| [MTP
- method-evidence: e/mtp-pricing.md) \| this page's law \| \| Step 7, LTMLE of the revenue contrasts \| [MTP
- method-evidence: e/mtp-pricing.md) \| this page's law \| \| Step 9, the factor ladder, for `price_up` only
- interpret: eport, the factor ladder, the refits of Step 11, and the review probe. The registered s
- interpret: ncy, and no interference. The refits of Step 11 check the estimator's null and describe

## Dropdowns

None.

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | title | is no interference, and a field of the protocol \| none, an assumption \| **Reading the |
| method evidence | title | what it covers \| Steps 6 and 7 and the method evidence \| \| read the support of a larger price |
| estimand | plan | ## The question, the estimand, and the method The pricing lead asks |
| design | plan | he history \| the declared band holds by design. The density ratios of Step 9 show the |
| nuisance | plan | gistered study of this law uses \| \| the nuisance models are main-terms or degree-2 param |
| targeting | plan | ressions and the density ratios, with a targeting step \| the default of this page. It is consi |
| influence curve | plan | ios, that removes first-order bias \| \| [influence curve](../technical-reference/inference.md) \| |
| positivity | plan | e engine reads. No data test exists \| \| positivity \| the price that a plan assigns lies in |
| cross-fitting | plan | erms or degree-2 parametric models \| no cross-fitting. The registered cells for this configur |
| q_bounds | plan | in sample \| \| revenue is continuous \| `q_bounds`, the declared support of the revenue \| |
| registered study | plan | lassification. The route is the one the registered study of this law uses \| \| the nuisance model |
| LTMLE | plan | when to use it \| \| --- \| --- \| --- \| \| LTMLE \| the outcome regressions and the densi |
| review probe | data-heading | seed of the range 1000 to 1199 that the review probe of Step 6 sweeps. The rule was set befo |
| fingerprint | protocol-heading | he study, introduces its fields and its fingerprint. The helper `pricing_protocol()` return |
| identify | identify-heading | ## Step 5: design and identification `LongitudinalTreatment` reads the wide |
| experimental | ltmle-reading | multaneous bands. They carry the label `experimental`, and this page does not use them. |
| support report | assessment-heading | operations that ran. It then prints the support report of the renewal fit for the three plans |
| truncation | assessment-reading | o `price_down` at month 3. No weight is truncated. The nuisance report scores the outcom |
| refute | refute-heading | refits, what a perturbed fit can show `refute` refits the same LTMLE under a perturba |
| placebo | refute-heading | eference. Four tests run on this fit. `placebo` replaces each month's price with a pla |
| random_common_cause | refute-heading | the scatter that sampling alone gives. `random_common_cause` appends an independent noise column to |
| subset | refute-heading | bers whose previous value is nearest. `subset` refits on 70% of the units. It compare |
| plasmode | refute-reading | (`dummy_outcome`, `simulated_outcome`, `plasmode`) \| a process of the fit's outcome fami |
| generated outcome | refute-reading | e later node \| the prices are doses \| \| generated outcomes (`dummy_outcome`, `simulated_outcome`, |
| rung | refute-reading | ls you.** Every row is descriptive. The rung is `L0` and `passed` is `None`, because |
| L0, L1, L2 | refute-reading | Every row is descriptive. The rung is `L0` and `passed` is `None`, because no reg |
| verdict | refute-reading | s fit: the outcome family `binomial`. A verdict would need a registered study of this c |
| E-value | refute-reading | erivation for a sequential target \| the E-value has none for a sequential g-formula tar |
| sensitivity analysis | sensitivity | stimator) part G). So this page runs no sensitivity analysis. A covariate-drop benchmark cannot run |
| benchmark | sensitivity | sensitivity analysis. A covariate-drop benchmark cannot run. Dropping `usage` leaves no |
| MTP | method-evidence | ep 6, LTMLE of the renewal contrasts \| [MTP pricing](../technical-reference/method- |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| title | 6 | 2 |
| title | 6 | 2 |
| title | 9 | 4 |
| title | 4 | 2 |
| plan | 5 | 2 |
| plan | 4 | 3 |
| plan | 6 | 2 |
| plan | 4 | 3 |
| plan | 11 | 2 |
| data-reading | 5 | 2 |
| association-reading | 3 | 2 |
| protocol-reading | 7 | 2 |
| ltmle-heading | 7 | 3 |
| failure-mode-heading | 5 | 2 |
| support-reading | 3 | 6 |
| assessment-reading | 3 | 4 |
| refute-reading | 4 | 3 |
| refute-reading | 4 | 3 |
| method-evidence | 3 | 3 |
| method-evidence | 4 | 2 |
| interpret | 6 | 2 |

## Persona review (verbatim)


Reader: a data scientist with five years of experience (pandas, scikit-learn, regression, CIs, p-values) and no causal-inference training. I have never used cleverly, and I have to explain a result to my manager tomorrow.

Overall impression: I reached the answer only in the last section, after twelve steps. On the way I met about forty undefined terms, two library output dumps of 20+ lines each, and around ten readings that copy the output digit by digit. The core finding is simple: a 12% rise costs about 10 points of renewal and some revenue, and one regression gets it wrong. It is buried.

---

## Flags

### Blocking (most important first)

**B1. No answer up front, and the opening assumes the method.**
- cell `title` (prose): "This notebook estimates the effect of a price policy on month-3 renewal and revenue with longitudinal TMLE. The policy modifies the prices that the engine would set, and it stays inside the price band that the data support."
- "longitudinal TMLE" is never defined in words on the page. There is no "At a glance" and no early statement of the result. The first plain answer is in `interpret`, the last content cell. I can't tell my manager anything until I've read the whole page.

**B2. Library vocabulary with no plain meaning (grouped).**
- "law" / "synthetic law" / "offers law" / "the law of the study": `title`, `plan`, `data-reading` ("integrates the law by quadrature"), `support-heading`, `method-evidence` (prose).
- "protocol", "fingerprint", "schema": `protocol-heading`, `protocol-reading` ("schema version and the fingerprint `682ab02814f9837b`") (prose), `protocol` and `identify` output (output). I don't know why a fingerprint matters to me.
- "identify" / "identification" / "explicit-adjustment": `identify-heading` "Step 5: design and identification", `identify` output "identified by explicit-adjustment" (prose and output).
- "support label", "supported", "registered row/cell/study", "Row G39.ltmle.tau3 covers this configuration": `ltmle` output, `revenue` output, `ltmle-reading`, `revenue-reading`, `support-reading`, `method-evidence` (output and prose).
- "review probe" (`reviews/notebook-review/probes/...sweep.py`): `data-heading`, `ltmle-reading`, `revenue-reading`, `failure-mode-reading`, `assessment-reading`, `refute-reading`, `method-evidence` (prose). The definition only comes in `method-evidence`, after seven uses.
- "rung", "L0", "ok -", "VERDICT: none", "calibration covers": `refute` output, `refute-reading` (output and prose).
- "nuisance", "required nuisances: ['sequential_outcome_regressions', 'treatment_and_censoring_mechanisms']": `identify` output, `ltmle` output, `plan` glossary, `assessment-heading` (output and prose).
- "targeting", "pseudo-outcome" / `pseudo_learner`, "the recursion clips their predictions to the unit interval": `plan` glossary, `ltmle-heading` table (prose).
- "the route", "ratio route", "the classifier route": `plan` method table, `ltmle-heading`, `support-reading` (prose).
- "configuration": `ltmle-reading` ("a registered row covers this configuration: the engine, the number of nodes, the splitting, the outcome scale, and the ratio route"), `revenue-reading`, `support-reading`, `refute-reading` (prose).

**B3. Causal-inference terms used without a definition, or before one (grouped).**
- "confounder": first used in the `title` graph table ("baseline confounder"), defined only in `association-heading` (prose).
- "counterfactual": `title` element table (prose).
- "estimand": `plan` heading and table, `failure-mode-heading` (prose).
- "strong sequential randomization" vs "standard sequential randomization": `title` graph table, `plan` assumption table, `identify-reading` (prose). The `plan` table explains strong SR, but "standard" SR is never explained, and I can't see why the difference matters.
- "positivity", "consistency", "no interference": `plan` assumption table (prose). These get a "what it means here" column, which helps, but "positivity" is explained through "support of the engine's price given the history", which is itself jargon.
- "g-formula", "sequential g-formula", "sequential regression": `title` ("why one regression fails and the sequential g-formula is needed"), `plan`, `identify-reading` (prose). Never defined.
- "modified treatment policy": `title`, `plan` (prose). It is in the glossary, but only after many uses.
- "density ratio", "cumulative density ratio", "effective n", "Kish": `plan`, `support-heading`, `support-reading`, `assessment` code (`kish_ratio`), `assessment-reading` (prose and code). "Kish" is never explained. Why a weight of 31 is bad is never said.
- "logit": `title` graph table ("+0.6 on the logit") (prose).
- "treatment-confounder feedback", "natural-direct-effect type of quantity": `failure-mode-heading` table (prose).
- "stochastic intervention", "LMTP-SI": `identify` output, `identify-reading` (output and prose).
- "point mass", "invertible map", "piecewise smooth": `plan` (prose).
- "no regular estimator of its mean exists": `plan` ("The fit refuses a static price on a continuous node, because no regular estimator of its mean exists") (prose).
- "influence curve", "first-order bias": `plan` glossary (prose).
- "Monte Carlo standard error": `ltmle-reading`, `revenue-reading` (prose).
- "quadrature": `data-reading` (prose).
- "saturates": `title` learn table, `support-heading`, `support-reading` (prose). It is only implied by the 2.19 vs 4.17 numbers.

**B4. Step 6 summary output is a wall I cannot read.**
- cell `ltmle` (output): "a 'd' is a rule d_t(H_t) read off [W, L_1, ..., L_t]; its followers are a covariate-dependent set ...", "assigned arms, price_up: ed3314cb33273f4d", "regimens: natural_prices=(m:natural course/m:natural course/...)", "g_bounds: fixed [0.01, 1] on each cumulative treatment-and-censoring probability (package default; R ltmle-compatible heuristic -- inspect truncation diagnostics)", "data 2355e4f63d35f973 | folds 23ddc51b088c5ff9", a one-line paragraph of assumptions of more than 150 words, and "simultaneous 95% bands (multiplier bootstrap ...) [experimental]".
- The reading (`ltmle-reading`) explains the top table and the bands but none of the other lines. "10000 of 10000 units followed it throughout" is confusing for a policy that changes prices, and nobody explains it. I don't know what to look at except the first table.

**B5. Step 5 identify output: assumption dump with paper citations, and no "what to look at".**
- cell `identify` (output): "sequential exchangeability in the form the chosen interpretation names: strong sequential randomization (Díaz et al. 2023, Assumption 3) ... or standard sequential randomization (Assumption 2) for the LMTP-SI of their Theorem 1 (i)"; "each policy is known and fixed before the fit, or its cap is a declared tuner with a declared target (X40 part (e))"; "A_t independent of Y(a_t, d_{t+1}(A_{t+1}(a_t), H_{t+1}(a_t))) given H_t".
- `identify-reading` (prose) says "The summary lists two interpretations". It doesn't tell me whether I choose between them, how, or whether the code already chose. I can't see what this step does for my analysis. Why is there a separate "identify" call before "estimate" at all?

**B6. What "supported" means, and whether I should trust it, is unclear.**
- cells `ltmle` / `revenue` output: "supported. Row G39.ltmle.tau3 covers this configuration." (output)
- `ltmle-reading` (prose): "It does not mean that a study measured this learner, this plan, or these factors. The support label makes no coverage claim."
- `revenue-reading`: "The label does not cover the linear outcome learner or a revenue contrast."
- After reading all of this I still can't tell whether "supported" is good news. The label says supported, and every reading then says it doesn't cover what I fitted.

**B7. I can't adapt the code to my own data: the key objects are prebuilt.**
- cell `identify` (code): `from cleverly.datasets import PRICE_BANDS, PRICE_PLANS`; cell `protocol` (code): `protocol = pricing_protocol()`; cell `support` (code): `from cleverly.datasets import price_rise`.
- The price band, the three policies, and the protocol are all imported from the dataset module. The prose (`identify-heading`) names `ModifiedPolicy`, `DynamicRegimen`, and `policy_kind="known"`, and talks about "pieces" with "a known inverse", but no code builds one. I would have to write all of these for my own data and have no template. `planned_prices` in `failure-mode` is a numpy re-implementation, not the library object.

**B8. Step 6 setting table: why these choices, and which ones to change.**
- cell `ltmle-heading` (prose): "fits a logistic regression with a large penalty constant and a tight tolerance. An unconverged fit leaves the largest ratios dependent on the platform. It has no indicator for the pieces of a plan"; "`g_bounds` ... This fit has neither, so it bounds nothing"; "`CrossFitting(enabled=False)` ... the registered cells for this configuration fit in sample".
- code `ltmle`: `LogisticRegression(C=1e6, tol=1e-8, max_iter=100_000)`.
- I can't tell whether `C=1e6` is essential or arbitrary, or whether I should turn cross-fitting on for my data. The page gives a library-internal reason ("registered cells fit in sample") and not a data reason. It explains `g_bounds` only to say it does nothing.

**B9. Step 9 explanation of the larger rise is opaque, and the verdict is missing.**
- cell `support-heading` (prose): "It pushes more natural prices past $u_t / \text{factor}$ ... It also lifts the lowest price that the plan assigns to the factor times $l_t$. The exact density ratio is zero for a subscriber whose engine price lies below that value ... In the held region, from $u_t / \text{factor}$ to $u_t$, the plan's density adds the density of the raised prices to the density of the held prices."
- cell `support-reading` (prose): the page states the numbers, then "All three estimates are `supported`. The label covers the configuration and not the factor."
- It never says plainly whether I can report the 25% rise, and with what caution. It also never says that with 45% of prices held, "up_25" is no longer really a 25% rise.

**B10. Step 10 diagnostics: outputs with no reading of what is good or bad.**
- cell `assessment` (output): "validation score_equations passed", "support completed", "not scored: ['continuous node ratio estimated by classification, no density']", "auc 0.697 calibration_slope 1.004".
- `assessment-reading` (prose): "A completed result means the calculation ran. It is not a pass." It doesn't say what the score equations are or why passing matters. It doesn't say whether AUC 0.697 is acceptable, or what minimum effective-sample-size ratio would worry me (15.5% here).

**B11. Step 11 refute: four tests, and no conclusion I can use.**
- cell `refute` (output): "rung L0", "ok -", "Each trajectory is drawn from a first-order Markov kernel of the observed treatments and masked by the observed at-risk pattern", "Copy-fold resampling trains on fewer distinct units", "VERDICT: none. At least one test is descriptive, and no test with a verdict failed."
- cell `refute-reading` (prose): "only SJ can cover this placebo. The study SJ of X82 part J calibrates the placebo on a band that reads the history. The `placebo` row stays descriptive until SJ registers its rows."
- Roadmap item codes (X82, SJ, F16, F13, X63) are contributor material. I end the step not knowing whether my fit passed anything.

**B12. Step 12 tells me nothing can be done, through roadmap codes.**
- cell `sensitivity` (prose): "The technical reference derives no omitted-variable bound for a regime, shift, or modified treatment policy contrast (X82 part G)"; "a longitudinal fit refuses an empty baseline (X63, part (c))".
- The useful part (the engine might read a competitor's price or a manual override) is good, but it comes last. "Omitted-variable bound" and "covariate-drop benchmark" are not defined.

**B13. Units and scale of the answer not stated in manager terms.**
- cell `interpret` (prose): "moves the month-3 renewal share by -0.1025 ... It moves the mean month-3 revenue by -0.3129".
- No currency or "per subscriber", and no "10 percentage points". `ltmle-reading` does say "about ten points" once, but the summary goes back to raw decimals. I can't tell whether revenue is dollars per subscriber.

**B14. `SparseInfluenceWarning` is never explained.**
- cells `ltmle-reading`, `revenue-reading` (prose): "The sweep raised `SparseInfluenceWarning` on 36 of 200 renewal fits"; cell `refute` (code): `warnings.simplefilter("ignore", SparseInfluenceWarning)` with the comment "repeats the warning of Step 6", although Step 6 says "This draw raised none".
- I don't know what the warning means, whether I should worry if I see it, or why it is safe to silence it here.

**B15. `thread_limit()` and Step 8 helper code unexplained.**
- cell `failure-mode-heading` (prose): "The two regressions are scikit-learn code and not `cleverly` fits, so the code runs them inside `with thread_limit():`."
- I don't know why an sklearn regression needs a cleverly thread limit, or whether I need it.

**B16. Graph table full of generator internals.**
- cell `title` (prose), table column "where the law sets it": "`engaged_usage`, `price_usage`, `renew_usage`", "`centre_engaged`, `band_below`, `band_above`"; coefficients "(+0.6 on the logit)", "`L_{t-1}` enters the price mean with `-0.6`", "Last month's engagement raises it by `1.5` (`0.8` direct and `0.7` through the centre of the gap)".
- These are parameter names of the simulator, and I don't know why I need them. The arrows in plain words would do.

**B17. Revenue `q_bounds` step: purpose and choice unclear.**
- cell `revenue-heading` (prose): "A fit of a modified treatment policy refuses a continuous outcome without `q_bounds`, so the code declares `Targeting(q_bounds=(0.0, 10.0))`. The fit never clips an outcome."
- Why [0, 10]? How do I pick it for my outcome? What happens if a value lies outside? "Never clips" contradicts what I'd expect bounds to do.

**B18. Revenue-reading Monte Carlo paragraph: no conclusion in plain words.**
- cell `revenue-reading` (prose): "The standard error of a bias does not bound the standard error of a paired difference." "The linear outcome learner carries most of the `price_up` bias and about half of the `price_down` bias."
- The takeaway for me is probably "use a better outcome model for revenue", but the page never says that.

### Tells

**T1. Fixed boilerplate opener "What this output tells you."** (prose): `setup-reading`, `data-reading`, `association-reading`, `protocol-reading`, `identify-reading`, `ltmle-reading`, `revenue-reading`, `failure-mode-reading`, `support-reading`, `assessment-reading`, `refute-reading`. 11 times.

**T2. Bold lead-in label** (prose): `title` "**Reading the graph.**"

**T3. Tables where a sentence fits** (prose): `title` "element | on this page" and "What you will learn" (after this notebook you can | the step); `plan` "feature of the problem | feature of the method" and the four-estimator table (I only use one); `failure-mode-heading` "for the comparison | on this page" (one cell is "one draw shows no general property"); `protocol-reading` field table; `refute-reading` "Four checks do not run" table; `interpret` answer table.

**T4. Narration of the page** (prose): `title` "Each step shows its code, its output, and what the output tells you."; `plan` "The table states what each one reads and when to use it.", "The table defines the terms this page uses most.", "Each method feature answers one feature of the problem."; `ltmle-heading` "The configuration is written out in full."; `validation-heading` "Each reading names what its output does not show."; `support-reading` "The first table lists the weights of month 3. The second table lists the held share and the estimate of each plan."; `failure-mode-reading` "The first table gives, for each plan, ..."; `data-heading`, `support-heading`, `assessment-heading` "The code prints ...".

**T5. Output restated digit by digit** (prose): `data-reading` (every true value repeated: "0.7301 ... 5.3765 ... 0.6298 and 5.0643 ..."); `association-reading` table; `protocol-reading` table ("The other lines repeat each field"); `ltmle-reading`; `revenue-reading`; `failure-mode-reading`; `support-reading` table, which copies "6629.661" and "3508.672" from the output above; `assessment-reading` table ("10000.000"); `refute-reading` table.

**T6. Repeated defensive caveats** (prose):
- "on this draw" / one draw: `ltmle-reading` ("That is one draw, not a coverage result"), `revenue-reading`, `failure-mode-heading` ("one draw shows no general property"), `failure-mode-reading` (twice), `interpret`.
- "cannot see an error in the ratio": `support-reading`, `assessment-reading`.
- "the label does not cover ...": `ltmle-reading`, `revenue-reading`, `support-reading`, `method-evidence`, `interpret`.
- "does not check/test the identification assumption": `validation-heading`, `refute-reading` (twice), `sensitivity`, `interpret`.
- "A real program has no `truth`. Every comparison against it below is a teaching device." (`data-reading`) is fine once.

**T7. Stacked qualifiers** (prose and output): `identify` output assumptions (output); `ltmle` output "identification assumptions:" line (output); `plan` estimator table ("Its interval runs short of nominal under heavy cumulative density ratios, which the technical reference measures on another law"); `ltmle-reading` ("a registered row covers this configuration: the engine, the number of nodes, the splitting, the outcome scale, and the ratio route").

**T8. "X, not Y" as a habit** (prose): `data-reading` "integrates the law by quadrature and does not simulate it"; `failure-mode-reading` "estimates the `both held` value ... and not the truth", "the gap is structural and not a fitting error"; `failure-mode-heading` "scikit-learn code and not `cleverly` fits"; `assessment-reading` "It is not a pass"; `support-reading` "covers the configuration and not the factor"; `sensitivity` "It is not a test"; `interpret` "and not a pure scale"; `refute-reading` "It does not test the identification assumptions"; `method-evidence` "A review probe is not a registered study". About ten.

**T9. Runs of one-idea sentences** (prose): `identify-heading` ("The argument `treatment` lists ... The argument `time_varying` lists ... The argument `baseline` lists `usage`."); `title` situation ("A pricing engine sets the price of each month."); `refute-heading`; `ltmle-reading` ("The `support` label of each estimate is `supported`, and the reason names the registered row." standing alone as a paragraph).

**T10. Checklists of what is not concluded** (prose): `interpret` "conclusions the page does not support" row (six items); `method-evidence` "four parts of this page uncovered" table; `refute-reading` "Four checks do not run on this fit" table.

**T11. Abstract vocabulary** (prose): "the law" (throughout), "the configuration", "the route", "the reading"/"readings" (`validation-heading`, `refute-reading` "The other three readings agree on one point"), "the mechanism" (`failure-mode-heading` table row "mechanism").

**T12. Backticks on every output token** (prose): `supported`, `passed`, `completed`, `None`, `L0`, `binomial`, `auc`, `adjust`, `omit`, `both held`, `natural_prices`, `price_up` and more, throughout every reading.

**T13. Same template / numbered method steps as headings** (prose): "Step 1" to "Step 12", plus "Validation: what each check can and cannot show", "Method evidence", "What the analysis answers", "What you will learn". The steps read like a method recipe, not landmarks.

**T14. Spaced double hyphens** (output): `ltmle` output "cross-fitting: none -- nuisances fitted in sample", "R ltmle-compatible heuristic -- inspect truncation diagnostics".

**T15. Generic signposts / summary closers** (prose): `validation-heading` "Steps 9 to 12 check the fit."; `refute-reading` "The other three readings agree on one point."; `protocol-reading` "Read them as a checklist."

### Minor

- M1. `title` (prose): "renewal price" for every monthly price, and "renewal at the month-3 price". I'm unsure whether subscribers pay three months regardless or can lapse earlier ("no one can leave before the term ends" helps, but "renewal price" of month 1 is odd).
- M2. `title`/`data` (prose/output): "engagement score" is 0/1 in the data (`engaged_1 0.0/1.0`). "Score" made me expect a continuous number.
- M3. `title` (prose): "centre" vs "center" spelling is inconsistent with the rest of the docs.
- M4. `data-heading` (prose): the seed paragraph ("The rule was set before the page ran with this seed. No draw was chosen for its results") slows me down at Step 2.
- M5. `data-reading` (prose): "`usage` ... a standard-normal draw cut off at `2.5` in size", "The generator does not round it" are irrelevant detail.
- M6. "contrast" for "difference" throughout (`plan`, `ltmle-reading`).
- M7. `ltmle` (code): the `against_truth` helper is a third of the cell and exists only for synthetic data. Nothing marks it as "skip this on real data".
- M8. `title` learn table: "read the label `supported` and say what it covers" is a learning goal about library internals.
- M9. `plan` (prose): the citation "Díaz, Williams, Hoffman and Schenck 2023, Assumption 4" in the main path.
- M10. `refute-reading` (prose): "takes about two minutes" is useful, but it is buried at the end.
- M11. `support` (output): `effective_n` printed to three decimals (6629.661), which suggests false precision.
- M12. `assessment-heading` (prose): "the role that it leaves out" is cryptic until the output.

---

## Quiz answers

**Q1. What decision or question does this analysis answer?**
If the firm had raised each subscriber's monthly price by 12% for three months (only where the raised price stays inside that month's allowed band, keeping the engine's price elsewhere), what share would renew in month 3 and what would month-3 revenue be, compared with the engine's own prices? A 15% cut is the second comparison. (`plan`, `interpret`)

**Q2. The answer with uncertainty, for a manager.**
The 12% rise lowers month-3 renewal by about 10 percentage points (95% interval about 9 to 11.5 points) and lowers mean month-3 revenue per subscriber by about 0.31 (interval 0.20 to 0.42; the page does not give units). The 15% cut raises renewal by about 10.5 points (9.0 to 12.0). Its revenue effect is +0.07 with an interval from -0.03 to +0.18, so the page can't say whether the cut raises revenue. All of this holds only if the engine's log records every input that drives both price and renewal. (`ltmle-reading`, `revenue-reading`, `interpret`) I had to convert the decimals to "points" myself for everything except the first number.

**Q3. Why is the simple comparison wrong here?**
Engaged subscribers get higher prices and also renew more often (`association-reading`: mean price about 8.0 vs 5.9; renewal 0.81 vs 0.60), so a raw price–renewal comparison makes high prices look harmless. A price also lowers next month's engagement and moves the engine's next price. A single regression that adjusts for engagement blocks those effects, and one that leaves engagement out is confounded. (`title` "Reading the graph", `association-reading`, `failure-mode-heading`, `failure-mode-reading`) The page never shows the literal "simple comparison" (raw difference in means). It goes straight to regressions.

**Q4. What must be true, and which conditions can the data not check?**
(1) Strong sequential randomization: every common cause of price and renewal is in the recorded history (usage, engagement), argued from the engine log. It can't be checked, and it breaks if the engine reads a competitor's price or a manual override (`plan` table, `sensitivity`). (2) Positivity: the plan's price lies within the range the engine could set. The band holds by design, and the weights in Steps 9 and 10 show the empirical part (`plan`, `support-reading`, `assessment-reading`). (3) Consistency: the price is the quoted price (judgment). (4) No interference: one subscriber's price doesn't affect another's renewal (judgment). Not checkable: 1, 3, 4 (`plan` assumption table, `interpret`).

**Q5. Which lines would you change for your own data?**
I can only partly answer. I'd swap `frame` (`data`). In `pricing_design` I'd change `treatment`, `baseline`, `time_varying` and `outcome` (`identify`), and I'd replace `pricing_protocol()` (`protocol`), `PRICE_BANDS` and `PRICE_PLANS` (`identify`), `price_rise` (`support`), and `q_bounds` (`revenue`). I'd drop `against_truth` and every `truth[...]` line. The page shows no code to build a band, a `ModifiedPolicy`/`DynamicRegimen`, or a `StudyProtocol`, so I couldn't write the replacements (`identify-heading` names them only). It gives no guidance on learners or cross-fitting for real data (`ltmle-heading`).

**Q6. What should you not conclude?**
Not a general price elasticity, not an optimal price, nothing about prices outside the band, nothing about real (non-synthetic) data, not that the method is unbiased in general, and not a revenue effect of the cut. The 12% result also describes a plan that leaves about a fifth of prices unchanged, not a pure 12% scale. (`interpret`)

**Q7. Why can one regression of renewals on price not answer the month-by-month price question, and does the data support estimating a larger price rise than the page uses?**
One regression: a price changes next month's engagement and the engine's next price, and both affect renewal. A regression that includes engagement and the later prices holds them at their recorded values, which cuts those two paths. It estimates -0.080 against the truth of -0.100 for the 12% rise, even though the model is correctly specified. A regression without engagement is confounded (engaged people get higher prices and renew more) and gives -0.020. (`title` "Reading the graph", `association-reading`, `failure-mode-heading`, `failure-mode-reading`)
Larger rise: only thinly. At 25% the effective sample size falls to about 2,000 of 10,000, the maximum weight rises to about 20, and the interval widens (0.039 vs 0.025). 45% of month-3 prices are left at the engine's value and 30% of subscribers get zero weight, so the plan is no longer really a 25% rise. The estimate (-0.122) was close to the truth (-0.128) on this draw. The "supported" label covers the setup, not the factor, and no registered study measured 25%. (`support`, `support-reading`) The page never states this verdict outright. I assembled it from the numbers.

---

## Structure

From the headings alone: an intro with the situation and a graph, "what you will learn", a long section of question + estimand + method, then twelve numbered steps (set up, data, association, protocol, design and identification, estimate renewal, estimate revenue, failure mode, support, diagnostics, refits, sensitivity), a validation divider, method evidence, the answer, and next links.

Headings that did not predict their content:
- "The question, the estimand, and the method" (`plan`): also holds the assumptions table, the method-feature table, a four-estimator comparison, the explanation of why capped/static prices are refused, and the glossary. It is the densest cell on the page under a generic heading.
- "Step 4: write the protocol": I don't know what a protocol is in this library or why I need one. It turns out to be a printed record with a hash.
- "Step 5: design and identification": "identification" is never explained. The content is column setup plus an assumption dump.
- "Step 9: support, a larger price move rests on fewer customers": the subtitle helps, but "support" is jargon. It also contains the saturation finding, which the heading doesn't mention.
- "Step 10: diagnostics, what the fit can check" and "Step 11: refits, what a perturbed fit can show": the content is mostly what they *cannot* show.
- "Step 12: strong sequential randomization, what this page cannot probe": the heading leads with a term of art.
- "Validation: what each check can and cannot show": a heading with two sentences under it.
- "Method evidence": a contributor-facing provenance table.

"At a glance": the page has none. No answer appears before any code. The first plain result is in `ltmle-reading` (Step 6), and the full answer is in `interpret`, the second-to-last cell.

---

## Top five changes

1. **Put the answer first.** Open with a short block saying what was asked, what was found ("a 12% rise loses about 10 points of month-3 renewal and about 0.31 of revenue per subscriber; a 15% cut keeps about 10 more points but its revenue effect is unclear"), and the one condition it rests on (the engine log records every input). State units.
2. **Cut library and causal jargon from the main path.** Define each needed term in plain words where it first appears (confounder, estimand, positivity, modified price policy, weight / effective sample size). Drop "law", "protocol fingerprint", "identification", "registered row", "rung", "review probe", and the roadmap codes, or move them to a Details block. Remove the generator-parameter column from the graph table.
3. **Stop reprinting and copying the library's long summaries.** Print only the estimate table in Steps 5 and 6, or tell me which three lines to read. This probably needs a shorter default `summary()` in the library: the `ltmle` and `identify` outputs, the `refute` scope sentences, and "VERDICT: none" are all library text. Drop the "What this output tells you" opener and the readings that copy numbers. Give the conclusion and the one number that carries it.
4. **Show how to build the inputs for my own data.** Build one band and one "raise by X% where it stays in the band" policy in code instead of importing `PRICE_BANDS`, `PRICE_PLANS` and `pricing_protocol()`. Mark the truth-comparison code as synthetic-only, and say which settings (learners, cross-fitting, `q_bounds`) I should change and why.
5. **Collapse Steps 9 to 12 into one "How much to trust this" section with plain verdicts.** For example: "the 12% rise rests on about a third of the sample's worth of information; the 25% rise rests on a fifth and leaves almost half of prices unchanged, so report it with caution"; "the refits show the estimate is stable but do not test the key assumption"; "no sensitivity analysis exists for this design yet; here is what would break it". Say each caveat once.


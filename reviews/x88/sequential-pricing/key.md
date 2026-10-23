# X88 wave B: answer key and claim ledger for sequential-pricing.ipynb

Base: cleverly-tmle main b0a533eb. Rewrite branch: claude/project-thread-8nrdmq.

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Among subscribers who start a three-month term at time zero, what share would renew in month 3, and what month-3 revenue would be, if each monthly price had been 12% higher wherever the raised price stays inside that month's band (the engine's price elsewhere), compared with the engine's own prices. A 15% cut is the second plan. | title, plan |
| Q2 | The 12% rise lowers the month-3 renewal share by about 10 percentage points (-0.1025, 95% interval -0.115 to -0.090) and mean month-3 revenue by about 0.31 per subscriber (-0.42 to -0.20). The 15% cut raises renewal by about 0.105 (0.090 to 0.120); its revenue effect is unresolved (interval -0.03 to 0.18 includes zero). Intervals cover sampling variation only. | title, ltmle-reading, revenue-reading, interpret |
| Q3 | Engagement raises both the price (the band rises with it) and the renewal, so in raw data a high price looks harmless (confounding). Earlier prices also change later engagement, so engagement carries part of the effect; a single regression cannot both adjust for engagement and let it carry that effect. | association-heading, association-reading, plan |
| Q4 | Strong sequential randomization (the engine log records every common cause of a price, the later engagement and prices, and the renewal), consistency (a price is the quoted price), and no interference: none checkable from data. Positivity: the plan's price falls where the engine prices similar subscribers; guaranteed by the declared band provided the engine prices across the whole band, its thinness readable from the overlap check. Interval: outcome models and density ratios reasonably accurate. | plan, identify-reading, ltmle-reading, sensitivity, interpret |
| Q5 | The data cell (load own frame, one row per subscriber, columns in time order; drop truth lines); the protocol (StudyProtocol, ten fields); the design in the identify cell (column names, each price's band as a Support, plans as DynamicRegimen of ModifiedPolicy); the learners in the renewal cell; q_bounds in the revenue cell; the rise factors in the bigger-rise cell. | data, protocol, identify, ltmle, revenue, support |
| Q6 | Not a price elasticity, an optimal price, or the effect of a price outside the band; not a 12% rise for everyone (about a fifth of the prices are held at the engine's value); not whether the cut raises revenue; the checks that try to break the result give no pass or fail and cannot detect a missing confounder; no sensitivity bound exists for this plan; one simulated sample is not a general performance claim; the 6% and 25% plans and the linear revenue model are not covered by a simulation study. | interpret, revenue-reading, refute-heading, refute-reading, sensitivity, support-reading |
| Q7 | (Grade correct only when both halves are answered.) "Why can one regression of renewals on price not answer the month-by-month price question, and does the data support estimating a price rise larger than the one the page uses?" Answer: a price changes the next engagement and the engine's next price, and both change the renewal; the regression holds them at their recorded values, so even correctly specified it estimates the "both held" value (-0.0804, the regression gives -0.0796) instead of the truth (-0.1003); each path carries about half of the gap, and more data cannot close it, because the both-held value is the regression's limit (-0.0801 at n = 400,000 in the probe); omitting engagement is worse (-0.0202) because of confounding. A bigger rise: the data still give an estimate for 25% (-0.1223 against the true -0.1283, interval contains it), but it rests on far fewer subscribers (effective n about 1,977 of 10,000, largest weight 20), the plan leaves 45% of month-3 prices unchanged, and no simulation study checks the 6% or 25% plans. | failure-mode-heading, failure-mode-reading, support-heading, support-reading |

## Claim ledger

Fates: kept, simplified (new sentence or cell), moved to Details (dropdown in the named cell), moved to a linked page, dropped (reason).

| old cell | claim | fate |
| --- | --- | --- |
| title | a price changes later engagement and the engine's next prices, and engagement steers those prices | simplified: plan (graph and the paragraph under it) |
| title | the notebook estimates the effect of a price policy on month-3 renewal and revenue with longitudinal TMLE; the policy modifies the engine's prices and stays inside the band | simplified: title (At a glance), plan, ltmle-heading |
| title | link to the technical reference section "Modified treatment policies at a node" | moved: where-next names the section and links the file (R14) |
| title | the situation: monthly plan on a three-month term; three payments; no one can leave before the term ends; engine sets each month's price | kept: plan |
| title | before each price the engine scores engagement; reads usage, engagement, and the gap between its last price and the last month's centre; draws inside a band whose limits rise with engagement; renew or lapse after the third price | simplified: plan text (band, engagement, renew or lapse) and graph rows (usage, the carried gap measured from last month's band) |
| title | synthetic law; the examples index states how it differs from the offers law | simplified: where-next (index link, retailer-program section named) |
| title | elements table (data 10000 rows, no missing value; time order; treatment band $[4+2e, 8+2e]$ and centre $6+2e$; outcome renewed and revenue; observed; counterfactual never shown) | simplified: data-heading, data-reading, plan. "centre" is now "the band's middle"; counterfactual notation dropped (the reader gets the quantity in words) |
| title | node table (W, L_t, A_t, Y, R, U) and the graph | simplified: plan graph with column names; symbols dropped (R11) |
| title | arrow table with law coefficients (`+0.6`, `+0.3`, `-0.35`, `1.5`, `-0.45`, `0.1`, `1.8`, `0.2`) and parameter names | moved to a linked page: the `make_sequential_pricing` docstring, which method-evidence names (`help(make_sequential_pricing)`); the arrows stay in the graph |
| title | no U: engine logs every input, strong sequential randomization, scientific judgment | kept: plan, identify-reading, sensitivity |
| title | no interference: one customer's price does not change another's renewal | kept: identify-reading, interpret |
| title | reading the graph: two paths from a price to the renewal (via next engagement, via the engine's next price); engagement causes the next price | kept: plan, failure-mode-reading |
| title | one regression holding later engagement and prices at recorded values blocks both paths; omitting engagement confounds every price | kept: failure-mode-heading, failure-mode-reading, association-reading |
| title | "What you will learn" table | dropped: a list of sections (R1); the headings carry it |
| plan | the pricing lead's question; raise applies where raised price stays inside the band; engine's price elsewhere; compare with engine prices; second plan cuts by 15% | kept: plan |
| plan | estimand table (population: active monthly subscribers who start a three-month term at time zero; intervention maps; counterfactual Y^d, R^d with later engagement and prices responding; psi_d; contrasts) | simplified: plan (population and plans in words), identify-reading (later engagement and prices respond), ltmle-heading |
| plan | each policy reads the month's engagement, recorded before the price | simplified: plan (the band depends on engagement scored before the price) |
| plan | a pure 12% scale assigns prices above the ceiling; the fit refuses that plan before any learner, because that price lies outside the declared band | kept: plan ("before any learner" dropped as implementation detail; the refusal is kept and tested) |
| plan | a capped rule puts a point mass at the ceiling; not invertible; theory needs invertible map (Díaz et al. 2023, Assumption 4); the plans are piecewise smooth invertible | simplified: plan ("each piece of a rule maps different prices to different prices") |
| plan | held share definition | kept: support-heading |
| plan | a fixed price for everyone answers a different question; the fit refuses a static price on a continuous node, no regular estimator | moved: Go deeper, other-estimators (the refusal stays tested in `_check_refusals`) |
| plan | an elasticity regression does not answer the question | kept: failure-mode section, interpret |
| plan | assumption table (strong sequential randomization, positivity, consistency, no interference) and how each is assessed | simplified: identify-reading |
| plan | method-feature table (sequential regression; MTP at a continuous node, density ratio, continuous_treatment declares the band; ratio="classifier" route of the registered study; no cross-fitting because main-terms models and registered cells fit in sample; q_bounds for revenue; RegimeContrast against natural_prices) | simplified: identify-heading, ltmle-heading, revenue-heading |
| plan | four estimators table (LTMLE, SDR, g-computation, IPW) with conditions; IPWMethod refuses an MTP | moved: Go deeper, other-estimators |
| plan | terms table (node, history, natural price, MTP, band and support, held share, density ratio, effective n, nuisance, targeting, influence curve) | simplified: each term defined where used (plan, ltmle-heading, support-heading, support-reading); nuisance, targeting and influence curve replaced by plain words (outcome model, correction step) or kept in Details |
| setup-heading | fits pass learners, cross-fitting, seed explicitly so a rerun reproduces | simplified: setup-heading |
| setup-reading | outputs came from the printed version | kept |
| data-heading | the generator returns a wide frame; prints shape, names, missing count, true values | simplified: data-heading |
| data-heading | seed 1000, the first of the probe range; rule set before the page ran; no draw chosen; an interval can miss | simplified: data-heading (fixed before the page ran, not chosen); the probe range moved to ltmle-reading Details |
| data-reading | 10000 rows, 9 columns, no missing value because no censoring | simplified: data-reading |
| data-reading | column table (usage truncated normal at 2.5; engagement before price; prices unrounded; renewed; revenue) | simplified: data-reading; the truncation at 2.5 moved to the `make_sequential_pricing` docstring (named in method-evidence); unrounded price in protocol-reading |
| data-reading | truths from pricing_truth() by quadrature, not simulation; the six levels and four contrasts | simplified: data-reading (exact computation; natural levels and the four contrasts; the plan levels dropped as redundant with the contrasts) |
| data-reading | a real program has no truth | simplified: data-heading and the data cell comment |
| association-heading | engagement is a confounder; a price changes the next engagement; three arrows read; association only | kept: association-heading, association-reading |
| association-reading | 0.619 vs 0.696; 5.946 vs 8.033 and months 2 and 3 a gap of about two; 0.598 vs 0.809 | kept (months 2 and 3 in "each month") |
| association-reading | one regression cannot condition on engagement without blocking part of the price effect, nor omit it without confounding | kept |
| protocol-heading | StudyProtocol records the design before any model; fields and fingerprint introduced in point-treatment; pricing_protocol(); three strategies; no censoring | simplified: protocol-heading and the cell comment; the cross-page reference dropped (the comment lists the ten fields) |
| protocol-reading | fingerprint 682ab02814f9837b; read fields as a checklist | simplified: the ID mentioned once (library-words rule) |
| protocol-reading | population and eligibility on time zero, no later event defines it | kept |
| protocol-reading | time zero after usage and month-1 engagement, before the price | simplified: "follow-up starts at the first monthly price" (the output prints the full line) |
| protocol-reading | strategies and versions; the 12% question; 6% and 25% in the ladder; one-month quote | simplified: protocol-reading (unrounded, one month); ladder in support section |
| protocol-reading | outcome and horizon; intercurrent events none; no censoring | simplified: protocol-reading, data-reading (no value missing) |
| protocol-reading | interference unit; assumption rationale | simplified: protocol-reading (one account per customer), identify-reading |
| identify-heading | LongitudinalTreatment arguments; PRICE_BANDS band; DynamicRegimen of ModifiedPolicy pieces with known inverses; policy_kind="known"; PRICE_PLANS; RegimeContrast | simplified: identify-heading and the identify cell comment; "pieces with known inverses" dropped from prose (the plan cell states the one-to-one condition; the source of price_rise shows the pieces) |
| identify-reading | history_names per month; earlier prices join through the policy; history at price_3 list | simplified: identify-reading (the `history at` lines) |
| identify-reading | summary names the estimand and the sequential g-formula; the fingerprint line | dropped: the output prints both; the persona needs which lines to read |
| identify-reading | two interpretations: MTP effect (asked, needs strong SR) and stochastic intervention (standard SR, different question) | simplified: MTP effect in identify-reading; the stochastic one moved to Details (identify-reading) |
| identify-reading | strong SR is judgment; the sensitivity step says what breaks it; the support step reads positivity | kept: identify-reading, sensitivity |
| ltmle-heading | configuration table (logistic outcome, linear pseudo with clipped targets, degree-2 classifier with large C and tight tolerance, unconverged fit platform-dependent, no plan-piece indicator; ratio route of the registered study; in sample; g_bounds bounds nothing; Runtime) | simplified: ltmle-heading bullets; the no-indicator fact in method-evidence; g_bounds moved to Details (assessment-reading); clipping of the earlier predictions moved to Details (ltmle-reading) |
| ltmle-heading | compares each contrast with truth; prints the support label and its reason | simplified: ltmle-reading |
| ltmle-reading | -0.1025, SE 0.0065, (-0.1152, -0.0899); about ten points; contains -0.1003 | kept |
| ltmle-reading | 0.1050, (0.0896, 0.1203), contains 0.1149; one draw is not a coverage result | kept; the one-draw caveat said once, in interpret (R10) |
| ltmle-reading | probe: 186 and 187 of 200; MC SE about 3 draws; bias -0.0002 and 0.0004, MC SE 0.0005; SparseInfluenceWarning 36 of 200, none on this draw | moved to Details (ltmle-reading) |
| ltmle-reading | `supported` means a registered row covers engine, nodes, splitting, outcome scale, ratio route; not this learner, plan, or factors; the label makes no coverage claim | simplified: ltmle-reading ("a simulation study covers this kind of fit ... does not cover these exact models or plans"); the link to the user guide section dropped (the plain meaning is given) |
| ltmle-reading | simultaneous bands carry `experimental` and are not used | kept |
| (new) | interval valid in large samples when models reasonably accurate; exact double-robustness condition | new: ltmle-reading and its Details, from the old estimator table |
| revenue-heading | revenue is renewed times the month-3 price; continuous; support [0, 10]; MTP fit refuses a continuous outcome without q_bounds; never clips | kept: revenue-heading |
| revenue-heading | link to "limits of the continuous-policy evidence" | simplified: method-evidence names those limits and links the technical entry |
| revenue-heading | linear outcome learner is cheap and does not match the law (zero or the price) | kept |
| revenue-reading | -0.3129, (-0.4224, -0.2035), truth -0.3122; lapses outweigh the higher price | kept |
| revenue-reading | 0.0743, (-0.0307, 0.1792), truth 0.1254; contains zero; does not tell the sign | kept |
| revenue-reading | probe: contains zero on 60 of 200; biases 0.0099 and 0.0094 about 2.5 MC SE; SD 0.0557 and 0.0537, a sixth; coverage 184 and 191; SparseInfluenceWarning 46 of 200, none here | moved to Details (revenue-reading) |
| revenue-reading | learner probe: 0.0028 vs 0.0132, MC SE 0.0075 and 0.0074; paired shift 0.0104 (0.0005), 0.0076 (0.0010); linear learner carries most of the price_up bias and half of price_down; 60 draws cannot tell the quadratic bias from zero | moved to Details (revenue-reading) |
| revenue-reading | the SE of a bias does not bound the SE of a paired difference | simplified, in Details (revenue-reading): "The paired standard error is the one to read, because both models fit the same draws." |
| revenue-reading | supported; the label does not cover the linear learner or a revenue contrast | kept |
| failure-mode-heading | natural tool is one logistic regression on usage, engagement, prices with plan prices swapped in; correctly specified (logit linear in these columns); answers a different question | kept |
| failure-mode-heading | comparison table: LTMLE targets the policy effect; adjust regression targets a natural-direct-effect type quantity; omit targets an association; a correct model does not repair the estimand; mechanism of both paths; Hernán and Robins Chapter 20 treatment-confounder feedback; pricing_truth gives exact limits; one draw shows no general property | simplified: failure-mode-reading (mechanism, both held, correct model cannot close the gap); moved to Details (natural-direct-effect type, Hernán and Robins, association); one-draw caveat in interpret |
| failure-mode-heading | the regressions are scikit-learn code, so they run under thread_limit; planned_prices writes each rule | simplified: the code comment (thread_limit) and failure-mode-heading (`planned_prices` dropped from prose, the code shows it) |
| failure-mode-reading | price_up: truth -0.1003, LTMLE -0.1025, adjust -0.0796 outside (-0.1152, -0.0899), omit -0.0202 | kept |
| failure-mode-reading | adjust estimates both held -0.0804; each path about half; engagement held -0.0906; engine held -0.0900; structural, not a fitting error | kept |
| failure-mode-reading | price_down: truth 0.1149, LTMLE 0.1050 in (0.0896, 0.1203); adjust 0.0938 inside on this draw; limit 0.0973 further from the truth | kept |
| failure-mode-reading | omit targets an association; engaged get higher prices and renew more; shrinks to zero; limit -0.0203 and 0.0270 from one draw of 400000 (summarize.py) | kept (mechanism in main text); limit moved to Details |
| failure-mode-reading | probe: 193 and 185 further; 194 and 127 outside; omit outside on every draw; between on 200 and 199 | moved to Details |
| failure-mode-reading | report the LTMLE estimate; a correct outcome model does not repair it | kept |
| validation-heading | Steps 9 to 12 check the fit; none checks an identification assumption; each reading names what it does not show | dropped: the cell was a section list. The non-check of the assumption is kept in refute-heading, assessment-reading, and sensitivity |
| support-heading | a larger factor pushes more prices past u/factor, held at the engine's value; lifts the lowest assigned price to factor times l; exact ratio zero below; share grows with the factor | kept |
| support-heading | in the held region the plan's density adds raised and held; exact ratio one plus the raised ratio; subscribers near the ceiling carry the largest ratios; weight falls on fewer subscribers; effect saturates | kept: support-heading, support-reading |
| support-heading | one LTMLE fit of 6%, 12%, 25%; price_rise(factor); prints zero-weight and held share, estimate, month-3 weights and effective n | kept |
| support-reading | ladder table: zero-weight, held, max weight, effective n, width | kept (effective n rounded to whole subscribers) |
| support-reading | larger factor: more zeros, more held; max weight rises, effective n falls, interval widens; estimates -0.0598, -0.1025, -0.1223 vs -0.0587, -0.1003, -0.1283; saturation 2.19 vs 4.17 | kept; "each interval contains its truth" added (tested) |
| support-reading | weights from one model, the degree-2 classifier; the table cannot see an error; no piece indicator; positive ratio at every price, not exact zeros | simplified: assessment-reading (cannot see an error); moved to Details (assessment-reading: positive ratios); the no-indicator fact in method-evidence |
| support-reading | share_truncated 0; g_bounds reaches no price-node factor on the classifier route; no censoring; ratio_trim trims per-node ratios at a pooled quantile, not used | simplified: assessment-reading (no weight trimmed); moved to Details (assessment-reading) for g_bounds and ratio_trim |
| support-reading | an out-of-band plan would stop the fit; theory needs the assigned price inside the support (Assumption 1); held share keeps the plans in the band | simplified: plan (refusal), identify-reading (positivity in plain words); Assumption 1 citation dropped (the identify summary prints it) |
| support-reading | all three supported; label covers configuration not factor; no registered cell measures 6% and 25% | kept |
| assessment-heading | result.assess() runs the applicable checks; prints the ops that ran; support report of the renewal fit; nuisance models scored and the role left out | simplified |
| assessment-reading | score_equations passed; support and nuisance completed; completed is not a pass | kept |
| assessment-reading | the support table divides by the classifier's ratios; cannot see an error | kept |
| assessment-reading | table: natural 1.000/10000; price_up 13.704/3508.672 about a third; price_down 31.240/1554.276 heaviest | simplified: price_down in prose; price_up's month-3 numbers are in the bigger-rise table; natural's equal weights dropped (the output shows 1.000) |
| assessment-reading | price_down holds prices below l/0.85 and leaves 19.7% unchanged | kept |
| assessment-reading | cumulative ratio is a product of three monthly ratios; 4.646 to 13.093 to 31.240; minimum ESS ratio 15.5% at price_down month 3; no weight truncated | kept |
| assessment-reading | outcome calibration slope 1.004, auc 0.697; in sample, so near 1 does not show correctness; classifier unscored | kept |
| assessment-reading | probe weights: 14.82 (SD 2.03), 31.76 (SD 5.21); ESS/n 0.361 and 0.154 | moved to Details (assessment-reading) |
| refute-heading | refute refits under a perturbation and compares with a reference; four tests | simplified |
| refute-heading | placebo replaces each price with a no-effect placebo; contrast exactly 0; keeps each band, donor's position into the subscriber's band; one of 5 nearest donors | simplified: refute-heading bullet; donor mechanism moved to Details (refute-reading) |
| refute-heading | subset 70% compares scatter with sampling; random_common_cause noise column at every node (noise_nodes=True); bootstrap_stability resamples | kept |
| refute-heading | each test refits the three-node fit, n_replicates=10 half the default to bound run time; tests the price_up renewal contrast; the revenue contrast takes the same tests | kept; revenue clause moved to Details (refute-reading) |
| refute-reading | every row descriptive: rung L0, passed None, no registered row; scope sentence names the nearest row (survival LTMLE, GLM, discrete) and the first difference (binomial) | simplified to the guide's plain wording (`verdict` reads `descriptive`); the scope sentence dropped (library internals), and the print no longer shows it |
| refute-reading | placebo 0.00064, t 0.72, p 0.49, SE/SD 1.98, SD 0.0028 | kept (0.0006, t, p); SE/SD and SD moved to Details |
| refute-reading | subset 0.0042 vs 0.0042, ratio 0.98, p 0.93; cannot indicate bias | simplified (ratio 0.98); p dropped (redundant with the printed statistic line); "cannot detect a missing confounder" covers "cannot indicate bias" |
| refute-reading | rcc -0.034 SE, spread of paired differences 0.060 SE | simplified (-0.034); the 0.060 spread dropped (redundant: the printed `refuted_sd` shows it) |
| refute-reading | bootstrap spread 0.0057, mean shift -0.0027, 0.88 of the SE 0.0065, all 10 refits succeeded | simplified (0.88 of the standard error); the mean shift and the success count dropped (redundant with the printed table) |
| refute-reading | placebo law exact 0; the fit returns about 0; probe 400 draws (mean -0.00013, t -0.45, p 0.65, SE/SD 1.01, 94.5% contain 0); 1.98 from low spread 0.0028 vs 0.0056 | moved to Details (refute-reading) |
| refute-reading | placebo prices depend on engagement through the band; a rejection can show a treatment model that cannot follow the band; tests the pipeline, not identification | moved to Details (band dependence); "not identification" kept as "cannot detect a missing confounder" |
| refute-reading | the readings agree the estimate does not depend on rows or an irrelevant column at ten refits; none checks identification | simplified: "all four behave as expected"; "none can detect a missing confounder" |
| refute-reading | placebo and subset calibration is a survival LTMLE with GLM; covered placebo row has a discrete treatment with no band | dropped: library registry detail; the plain reading says no study covers this fit |
| refute-reading | SJ (X82 part J) calibrates the band placebo for 3-node LTMLE with five folds, its learners, 20 draws; this fit differs, so descriptive; bootstrap has no result | moved to Details (refute-reading), with the roadmap file link |
| refute-reading | the cell reads price_up only, about two minutes; raise n_replicates for finer ratios | simplified: refute-heading (two minutes); "raise n_replicates" dropped (the Details shows what 400 draws give) |
| refute-reading | checks that do not run (negative control, future_treatment, generated outcomes, evalue and simulated_confounding) and why | moved: Go deeper, skipped-checks (paragraphs instead of a table of reasons, R8) |
| sensitivity | no omitted-variable bound for a regime, shift, or MTP contrast (X82 part G); no sensitivity analysis | kept |
| sensitivity | covariate-drop benchmark cannot run: empty baseline refused (X63 part (c)); engagement defines the band | moved: Go deeper, skipped-checks |
| sensitivity | strong SR at risk; fails when the engine reads an unlogged input (competitor price, manual override); moves both; no output shows it; engine log is an argument, not a test | kept |
| method-evidence | one draw; the registered study measures over repeated draws; the study page gives law, models, results | simplified: method-evidence |
| method-evidence | table: steps 6, 7, 9 against MTP pricing on this law | simplified: method-evidence prose (data simulated like this page's, both plans at three months with the exact ratio) |
| method-evidence | gaps: learned ratio only for the price_up mean; study classifier is screened quadratic with piece indicators; revenue only the price_up mean with a correct outcome model, no contrast, price_down, or linear learner; no 6% and 25% | kept |
| method-evidence | a review probe is a script under reviews/notebook-review/probes/, not a registered study; repeats over 200 draws | kept |
| method-evidence | technical entry lists evidence and limits; continuous-policy limits for revenue and ratio learner | kept (file link, sections named) |
| interpret | the question restated; the estimate with interval, population, intervention with later engagement and prices responding | kept |
| interpret | the cut: renewal 0.1050 (0.0896, 0.1203); revenue 0.0743 (-0.0307, 0.1792) contains zero; sign unresolved | kept (rounded) |
| interpret | each plan leaves about a fifth of the prices at the engine's value; describes the plan, not a pure scale | kept |
| interpret | evidence behind the reading (truths, regression comparison, support report, ladder, refits, probe; the registered study measures both plans with the exact ratio, not this learner or the factors) | simplified: method-evidence; the evidence list dropped from the conclusion (each section gives its own) |
| interpret | unverified: strong SR, consistency, no interference; refits check the null and describe stability; sensitivity runs no analysis | kept (assumptions); the refit and sensitivity limits stay in their sections |
| interpret | not supported: general elasticity, optimal price, price outside the band, applied data (synthetic, no applied data access), method unbiased in general, revenue effect of the cut | kept; "no applied data access" folded into "one simulated sample" |
| where-next | sequential offers (categorical rules, censoring, declared offer mechanism, paired comparison); time-to-event (disenrollment, competing event); longitudinal user guide (panel, sequential baselines); technical reference MTP section; examples index | simplified; "declared offer mechanism" dropped (named on that page) |

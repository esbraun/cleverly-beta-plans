# X88 wave B: answer key and claim ledger for sequential-offers.ipynb

Base: cleverly-tmle main b0a533eb (after the pilot #455). Rewrite branch:
claude/project-thread-6y4xsw. Owner: cloud thread 6y4xsw.

## Landmark changes from the plan (section 2)

- "A dry run on fresh simulated customers" moved under "Go deeper": it is a check that prints nothing
  to act on (both samples come from one simulated law where every assumption holds), and the main
  path was over budget with it (pilot lesson 1).
- "How we know the method works" sits under "Go deeper", as in the pilot.
- Round 2 renamed three headings for a newcomer: "Describe the study", "Name the columns and the policies", and "Check the weights and the consent model".
- "Validation: what each check can and cannot show" is absorbed into "Check the fit" (one sentence).

## Quiz answers

| question | correct answer | cells |
| --- | --- | --- |
| Q1 | Which of five three-week offer policies (no offer, discount every week, free shipping every week, win-back, win-back then ship) gives the largest share of full-price orders in week 4, among active subscribers whose term runs through week 4, had everyone followed the policy and stayed tracked; and which policy beats which. | title, plan |
| Q2 | Against sending nothing, win-back raises the week-4 full-price share by about 0.075 (95% CI 0.035 to 0.115), roughly 7 or 8 more customers in 100 placing a full-price order (either phrasing is correct); a weekly discount lowers it by about 0.088 (CI -0.147 to -0.029); win-back beats the weekly discount by 0.163 (paired CI 0.110 to 0.217). Win-back cannot be separated from free shipping every week or from win-back then ship, so no single best policy. Intervals cover sampling variation only, and they rest on a correct consent model. | title, ltmle-reading, failure-mode-reading, interpret |
| Q3 | The system sends no offer to engaged customers more often, and engaged customers order more, so the customers who happened to get no offer all three weeks were more engaged (0.646 vs 0.562), which flatters the no-offer group and makes the rules look worse (win-back 0.049 vs true 0.072). Also, earlier offers change later engagement, which drives later offers, so no single regression can both adjust for and not block engagement; and the customers still tracked are a selected group. | plan, association-reading |
| Q4 | Consistency (an offer is the declared code), no interference, sequential exchangeability (each week, nothing unrecorded drove both the offer or the consent loss and the order), and overlap (a real chance of the policy's offer and of staying tracked each week); and, for the interval, a correct consent model (the outcome models here are simple and miss part of the truth). The offer parts hold by the system's randomization with logged probabilities (and probabilities at least 0.25); the consent overlap is read by the weight checks. The data cannot check: no unrecorded cause of consent loss and the order, consistency, no interference. | identify-reading, ltmle-heading, assessment-reading, interpret |
| Q5 | The data cell (load own long table, drop truth); the protocol (StudyProtocol, ten fields); in the identify cell the LOGGED mapping (or drop treatment_probabilities and pass a treatment_learner), the LongPanel column names, the plans and rule (history names "x@week"); the learners in the ltmle cell; the covariate dropped in the sensitivity cell. | data, protocol, identify, ltmle, sensitivity |
| Q6 | Not a claim about real customers or another campaign (one simulated sample); not a ranking of win-back, free shipping and win-back then ship; free shipping's gain is the least certain once all four are judged together; the checks that try to break the result cannot detect a missing cause of consent loss and print no pass or fail; the engagement-drop comparison is not a bound; not a general performance claim for the method. | title, ltmle-reading, failure-mode-reading, refutation-heading, refutation-reading, sensitivity-reading, interpret |
| Q7 | "Win-back gains 0.075 (SE 0.020) over no offers and free shipping 0.057 (SE 0.028). Does this show win-back is better? How does the page say to check, what does it find, and would treating the two as independent make you too confident or too cautious, and why?" Answer: no; use the paired `result.contrast(...)`, which gives 0.018 with interval -0.032 to 0.069, so the data cannot rank them. Treating them as independent is too cautious: both effects come from the same customers and the same no-offer group, so their errors are positively correlated and partly cancel when subtracted; the independent standard error is too large (0.035 vs paired 0.026). | failure-mode-heading, failure-mode, failure-mode-reading |

## Claim ledger

Fates: kept, simplified (new cell or sentence), moved to Details (dropdown in the named cell), moved
to a linked page, dropped (reason). "old" cells are those of b0a533eb.

| old cell | claim | fate |
| --- | --- | --- |
| title | an offer changes engagement and engagement steers the next offer; LTMLE estimates policy values and compares two policies on the joint influence curve | simplified: plan (engagement trap), ltmle-heading (LTMLE), failure-mode-heading (paired comparison); "joint influence curve" dropped as a term, the mechanism kept in plain words |
| title | retailer sends one of three offers in each of three weeks; CRM scores engagement before each send; CRM randomizes with logged probabilities that read engagement; consent withdrawal loses the customer | kept: title, plan |
| title | synthetic law; index relates it to the health program | simplified: title "data are simulated"; index link kept in where-next |
| title | situation table (data, time order, treatment, outcome, observed, counterfactual) | simplified: title, plan (quantity in words), data-reading; "counterfactual" as a term dropped (the quantity is stated in words) |
| title | node table and graph fence | kept: graph fence in plan; node legend simplified into the plan sentence before the fence |
| title | arrow table, 11 rows (assertion and role of each arrow and absent arrow) | moved to Details (plan); the "where the law sets it" column dropped (generator parameter names; the callback still checks each coefficient in the law) |
| title | no competing event; term fixed at time zero runs through week 4 | moved to Details (plan); also protocol-reading (no account closes early) |
| title | reading the graph: L_2 lies on A_1 -> Y path and causes A_2, so one regression blocks or confounds; sequential g-formula handles both | simplified: plan ("Engagement is the trap") |
| title | L_t -> C_t and L_t to Y make the consenting customers a selected group | kept: plan |
| title | D makes the discount effect depend on engagement, so a rule can beat every static policy | kept: plan |
| title | the two encoded absences are the exchangeability assumptions | simplified: plan (missing U is the key assumption), identify-reading |
| title | "What you will learn" table | dropped: replaced by At a glance (R1); its skills are each taught in their sections |
| plan | the question: which policy gives the largest full-price share, which beats which; a policy is a plan of three offers | kept: title, plan |
| plan | target population (active subscribers, term fixed at first send through week 4) | simplified: interpret ("among active subscribers whose term runs through week 4"), protocol-reading |
| plan | five policies, two rules read engagement; win-back definitions | kept: plan, title |
| plan | counterfactual Y^{d, c=1}, estimand psi_d, contrasts against none and difference of two contrasts | simplified: plan (quantity in words); formula moved to Details (plan) |
| plan | a one-week offer effect defines no policy; "ever discounted" has the same flaw | dropped: redundant with "a policy is a three-week plan" and the engagement trap |
| plan | the discount effect depends on engagement, so a rule can beat static policies | kept: plan |
| plan | assumption table: offer exchangeability by design; consent exchangeability judgment probed by the benchmark; positivity offers by design (min 0.25), consent empirical; consistency judgment; no interference judgment (one account per customer) | simplified: identify-reading (all five in plain words, with which are checkable); "one account per customer" reason dropped (the protocol output prints it) |
| plan | method-feature table: sequential regression; declared probabilities, no offer model, exact probabilities in targeting; consent model; main-terms models so no cross-fitting, registered known-mechanism cells run in sample; joint influence curve for differences | simplified: ltmle-heading (each setting), identify-heading (no offer model), failure-mode-heading; "registered cells run in sample" dropped as a reason (library-internal evidence wording; method-evidence names the study) |
| plan | estimator table: g-computation consistent if every outcome regression correct; IPW if consent model correct; LTMLE if either, because offer probabilities exact, up to truncation | moved to Details (blind-outcome-reading); LTMLE condition also kept in plain words in ltmle-heading and blind-outcome-heading |
| plan | terms table (node, history, policy, win-back, declared mechanism, nuisance, targeting, influence curve, sequential positivity) | simplified: each defined where used (policy: title; win-back: title/plan; history: identify-reading; declared mechanism: identify-heading; helper models: identify-reading; correction step: ltmle-heading; influence curve: Details in ltmle-reading; overlap: identify-reading); "node" dropped (the page says "week") |
| setup-heading | every fit passes learners, cross-fitting and seed explicitly, so a rerun reproduces | kept: setup-heading |
| setup-reading | stored outputs come from the printed version; another version can print different numbers | kept |
| data-heading | long panel one row per customer-week; withdrawn customers have no later rows | kept: data-heading, data-reading |
| data-heading | seed rule: 1000 is the first seed of the probe range; pilot uses +100000; rule set before the page ran; no draw chosen for results, so an interval can miss | simplified: data-heading ("fixed before the page first ran, so the draw was not picked"); probe range kept in Details (ltmle-reading, association-reading); pilot seed dropped (visible in code) |
| data-reading | 57154 rows, 10 columns, 20000 customers, up to three rows | dropped from prose (printed; the callback still asserts it) |
| data-reading | column table | simplified: data-reading prose |
| data-reading | logged probabilities 0.40/0.25 engaged, 0.30/0.45 not engaged | dropped from prose: printed in the data head; the association output shows the realized shares, and identify-reading keeps "at least 0.25" |
| data-reading | 2686 withdrew, no outcome; estimator expects that shape; complete-case frame would discard them | simplified: data-reading ("Keep them ... dropping them would leave only the selected group") |
| data-reading | truths from offers_truth() by enumeration, not simulation | dropped: implementation detail; "true values" kept |
| data-reading | the five true levels; discount last, win-back then ship first; win-back contrast 0.0722; real program has no truth, comparisons are a teaching device | kept: data-reading (levels), title (0.072); "no truth" kept in data-heading and the data cell comment |
| association-heading | confounder definition; engagement in weeks 2 and 3 is one and the earlier offer changes it; crude contrast keeps the still-consenting, adjusts for nothing | kept: plan (confounder), association-heading |
| association-reading | three arrows confirmed with 0.886/0.551/0.661, 0.399/0.246/0.440, 0.969/0.929 | simplified: association-reading keeps 0.886, 0.551, 0.399, 0.308, 0.969, 0.929 |
| association-reading | so one outcome regression cannot condition on engagement without blocking, nor omit it without confounding | kept: plan |
| association-reading | crude keeps 17314 of 20000; win-back crude 0.049 vs 0.072; discount -0.110 vs -0.068 | simplified: win-back kept; discount numbers dropped from prose (printed) |
| association-reading | mechanism: CRM sends none to engaged more often (0.399 vs 0.308), followers of none more engaged (0.646 vs 0.562), engaged order more, lifts the reference, lowers rule contrasts | kept: association-reading |
| association-reading | free shipping also favors engaged (0.355 vs 0.251); followers 0.671 vs 0.646; crude 0.054 near 0.059 | moved to Details (association-reading) |
| association-reading | probe: crude win-back below truth on 96 of 100, by 0.0314, MC SE 0.0019; crude shipping bias -0.0061 (MC SE 0.0029), about two SE, not shown to be zero | moved to Details (association-reading) |
| protocol-heading | StudyProtocol records design before any model; point-treatment tutorial introduces fields and fingerprint; offers_protocol names five policies and consent/expiry handling | simplified: protocol-heading (ID ties results; fields in the code comment); point-treatment link dropped (the comment gives the fields) |
| protocol-reading | first line gives schema and fingerprint `94024dfd011817af` | dropped: the fingerprint was stale (the output prints 91f189a988d70fec, the baseline's B7); the ID is mentioned once without the hex |
| protocol-reading | field table (population and eligibility incl. fixed term; time zero; strategies and versions; outcome and horizon; intercurrent events: consent censors under hypothetical strategy, codes expire; interference unit; assumption rationale) | simplified: protocol-reading (time zero before the first offer, codes expire, term through week 4, hypothetical strategy for withdrawal); the other fields are printed and named in the code comment |
| protocol-reading | marketing consent vs tracking consent | kept: protocol-reading |
| identify-heading | LongPanel names unit, time, treatment, baseline; time_varying; censoring; treatment_probabilities declares the mechanism, no offer model | kept: identify-heading |
| identify-heading | a plan is a tuple or a DynamicRegimen; rule_kind="known" fixed function chosen before the fit; each_node; RegimeContrast vs none | simplified: identify-heading (tuple or rule); rule_kind and each_node left to the code (no reading uses them) |
| identify-reading | history_names lines: week 1 holds tenure and engaged@1; later weeks add engagement; offers join through the policy | simplified: the history_names print removed (it duplicated the summary's `history at` lines); identify-reading reads `history at` |
| identify-reading | history at offer@3 lists ...; no week-4 engagement | simplified: identify-reading; the week-4 clause dropped (the callback still asserts it) |
| identify-reading | summary names estimand and identification; required nuisances | simplified: identify-reading |
| identify-reading | four assumptions; offer exchangeability by design; consent part probed by the benchmark; positivity read by the support check | kept: identify-reading |
| ltmle-heading | settings table (outcome logistic, pseudo linear clipped to unit interval, censoring logistic, no treatment learner, no cross-fitting, g_bounds 0.01 so no weight exceeds 100, runtime) | simplified: ltmle-heading bullets and assessment-heading (cap at 100); "clips to the unit interval" dropped (an implementation detail no reading uses) |
| ltmle-heading | against_truth helper | kept: ltmle-reading names it |
| ltmle-reading | win-back 0.0754, SE 0.0204, CI (0.0353, 0.1154) contains 0.0722 | kept (SE in refutation-reading) |
| ltmle-reading | discount -0.0878 (-0.1467, -0.0289) contains -0.0680; shipping 0.0569 (0.0011, 0.1126), p 0.0456, excludes zero narrowly; win-back-ship 0.0820 (0.0355, 0.1285); all four contain truth on this draw; one draw is not a coverage result | simplified: ltmle-reading (point values, shipping lower limit, all intervals hold the truth); the p-value dropped (printed); "one draw" said once in interpret (R10) |
| ltmle-reading | probe sweep.py, 100 draws, seeds 1000-1099, coverage 95, 95, 92, 94 | moved to Details (ltmle-reading) |
| ltmle-reading | support column experimental, no registered study covers; label makes no coverage claim | simplified: ltmle-reading |
| ltmle-reading | simultaneous bands critical value 2.411; answer which differ from none jointly; discount, win-back, win-back-ship exclude zero, shipping (-0.0117, 0.1254) contains it | simplified: ltmle-reading (bands hold for all four at once; shipping's band includes zero); the critical value dropped (printed) |
| blind-outcome-heading | offer probabilities known, outcome regressions not; main-terms regressions wrong (omit fatigue interaction; true regression averages over unrecorded week-4 engagement that interacts with tenure); so the main estimate already rests on the consent model | moved to Details (ltmle-reading) |
| blind-outcome-heading | compares g-computation and LTMLE under a deliberately wrong outcome model; same estimand keys | simplified: blind-outcome-heading (now under Go deeper); "same estimands" printed and not narrated |
| blind-outcome-heading | assumptions added; mechanism: wrong model returns follower mean, g-comp has no correcting term, LTMLE targeting repairs via covariate from exact probabilities and fitted consent model | simplified: blind-outcome-heading and blind-outcome-reading |
| blind-outcome-heading | evidence: registered cell known_mechanism_accuracy/...; test_known_node_mechanisms E10; technical reference | simplified: Details (blind-outcome-reading) keeps the unit test and the reference link; the registered cell id dropped (library vocabulary; method-evidence links the study) |
| blind-outcome-heading | prior-only classifier and mean regressor; consent model the main one; g-comp point only because interval needs GLM | kept: blind-outcome-heading |
| blind-outcome-reading | blind g-comp equals crude on every row; win-back 0.049 vs 0.072; win-back-ship 0.050 vs 0.099; reproduces crude bias | simplified: win-back kept; win-back-ship dropped (printed) |
| blind-outcome-reading | blind LTMLE win-back 0.080 (0.038, 0.123) contains truth; main estimate 0.075; all four cover on this draw; nearer than g-comp for three; wider SE 0.022 vs 0.020 | simplified: blind-outcome-reading; "nearer for three" dropped (the table shows it, and the probe sentence carries the general claim) |
| blind-outcome-reading | probe: blind g-comp win-back bias 0.0314; blind LTMLE bias -0.0060, coverage 93 of 100 | moved to Details (blind-outcome-reading) |
| failure-mode-heading | both computations target the same estimand, differ only in SE; paired from joint influence curve with covariance; unpaired assumes independence; two contrasts share none arm and every customer so correlate positively; the unpaired number is the failure mode | simplified: failure-mode-heading (paired t-test analogy, shared customers and no-offer group) |
| failure-mode-reading | win-back minus discount 0.163, paired SE 0.027, CI (0.110, 0.217), truth 0.140, unpaired SE 0.036, excludes zero | kept |
| failure-mode-reading | win-back minus shipping 0.018 (-0.032, 0.069); win-back-ship minus win-back 0.007 (-0.033, 0.046); unpaired 0.035, 0.031; truths 0.013, 0.027; neither separated | simplified: estimates and intervals kept; truths and SEs dropped from prose (printed) |
| failure-mode-reading | unpaired larger in every row, ignores positive correlation; report the paired interval | kept |
| interpret | probe: those pairs excluded zero on 8 and 26 of 100 draws | moved to Details (failure-mode-reading); added there: paired SE below unpaired on every draw (summary.log) |
| validation-heading | the checks check the fit, none checks an identification assumption | simplified: assessment-heading |
| assessment-heading | assess runs checks; support report counts followers, weights, truncation; weight definition; consent model on fitted rows | simplified: assessment-heading |
| assessment-reading | operations ran: score equations passed, support and nuisance completed, completed is not a pass | simplified: the print shows "checks that need attention: none"; the status table is no longer printed (the callback still asserts it) |
| assessment-reading | support table divides by declared probabilities and fitted consent model, cannot see an unrecorded cause | kept: assessment-reading |
| assessment-reading | per-policy week-3 followers, weights, effective n | simplified: win-back (1247, 19.7), discount (436), shipping cap kept |
| assessment-reading | static policy sends one offer to both groups, lower probability in one, so few follow; win-back sends likeliest offer in each group | kept |
| assessment-reading | min ESS ratio 86.4%; one truncated row, shipping week 3, 0.002 = 1 of 550 | kept |
| assessment-reading | offer probabilities alone ≥ 0.0156; cap reached through consent probabilities for a low-tenure never-engaged customer | kept: assessment-reading (customer), Details (0.0156 and why) |
| assessment-reading | consent AUC 0.647/0.645/0.650, poor separation because consent varies little; slopes 1.003/1.004/1.000; in-sample so a slope near 1 does not show correctness | simplified: assessment-reading (about 0.65; slopes at 1; fitted rows) |
| refutation-heading | refute refits win-back on changed data; four checks; 20 refits each, 80 fits | kept: refutation-heading |
| refutation-heading | Markov placebo from first-order kernel masked by consent pattern, should return zero; random common cause adds noise to every node; subset 70% vs sampling reference; stability with replacement | simplified: refutation-heading bullets ("follow the week-to-week pattern of the logged offers but ignore the customer") |
| refutation-reading | no verdict; registry calibrates LTMLE on survival only; report names outcome family as the difference | simplified: refutation-reading ("the only study ... covers time-to-event outcomes"); the full summary is no longer printed (R12); check_refits asserts the sentence |
| refutation-reading | placebo mean -0.0023826, spread 0.01815, t -0.5872 (p 0.564), SE/SD 1.15; does not test effect or confounding | simplified: -0.0024 kept; t printed; SE/SD 1.15 dropped (no longer printed, and it is a descriptive number with no reference) |
| refutation-reading | subset scatter 0.012468 vs 0.013387, ratio 0.93129 (p 0.75); SE on the right scale; cannot indicate bias | simplified: 0.0125 vs 0.0134, SE 0.0204 about the right size; p dropped |
| refutation-reading | noise moved -0.012488 SE, spread 0.06524; no reference law | simplified: -0.01 SE; spread dropped (no longer printed) |
| refutation-reading | stability moved -5.321e-05, spread 0.01597 vs SE 0.0204; no reference; subset is the calibrated stability check | simplified: spread 0.0160 kept; "no reference" folded into the verdict sentence; "subset is the calibrated check" dropped (no check is calibrated for this fit) |
| refutation-reading | three checks do not run: negative control (tenure is adjusted; refute refuses), future treatment (three levels; no variable; roadmap X82), generated outcomes and plasmode refuse binary outcome; plasmode needs binary nodes and no declared mechanisms | moved to Details (refutation-reading); "roadmap X82" dropped (library roadmap id) |
| refutation-reading | none of the checks tests consent exchangeability | kept: refutation-heading |
| deployment-heading | a real campaign would pilot; tutorial pilot synthetic; policy= draws 10000 under win-back; everyone consents; RegimeMean; independent so SE is hypot | simplified: deployment-heading (now under Go deeper) |
| deployment-reading | pilot 0.609 (SE 0.0049), fit 0.596 (0.0133), difference -0.0135 (0.0141) = -0.95 SE; population 0.600 | simplified: SEs dropped from prose (printed) |
| deployment-reading | within 1.96 SE; on applied data a failed assumption could move the fit; here one law with assumptions holding so the check tests the estimator only; a small difference proves no assumption | kept |
| sensitivity-heading | offers exchangeable by design; consent exchangeability at risk; excludes U; engagement is a recorded cause with tenure | kept: sensitivity-heading |
| sensitivity-heading | no omitted-variable bound for longitudinal fits, so a benchmark; refit static contrasts without engaged; declared probabilities unchanged so the move comes from outcome and consent models; rules need engaged; tenure only baseline | kept |
| sensitivity-reading | -0.088/0.057 to -0.095/0.054; moves -0.007/-0.003, -0.239/-0.095 SE | simplified: levels kept, moves as "a quarter of a standard error or less" |
| sensitivity-reading | benchmark not a bound; dropping engaged hides a real cause; the move describes the dropped covariate only; an unrecorded cause can act through other paths and be larger; only the fixed-offer effects are refit, the rules cannot be | kept (restored in round 3) |
| sensitivity-reading | E-value needs per-period latent law (F16); simulated-confounding needs uncensored panel, one latent, offers have three levels (F13, X66 (j)) | moved to Details (sensitivity-reading); X66 (j) dropped (F13 is the stop the library prints) |
| method-evidence | fits use one draw; registered studies measure over repeated draws; LTMLE known node mechanisms (another law); sequential g-computation and IPW (another law); none covers three levels at three nodes; refutation study calibrates placebo and subset on survival only; review probe is not a registered study; technical entry | simplified: method-evidence (under Go deeper); the refutation-study link dropped from here (refutation-reading says what it covers); "review probe" replaced by "a simulation we ran for this page" in each Details |
| interpret | estimate 0.0754 (0.0353, 0.1154), population and intervention, assumptions | simplified: interpret |
| interpret | win-back beats discount (0.110, 0.217); discount lowers (-0.1467, -0.0289) | simplified: interpret, title |
| interpret | not resolved: win-back vs shipping, win-back-ship vs win-back; page does not compare win-back-ship with shipping, names no best among three | kept: title, interpret |
| interpret | evidence list (exact probabilities, support report, deployment check, benchmark, refutation, probes) | dropped: redundant with the sections themselves |
| interpret | unverified assumptions: consent exchangeability, consistency, no interference | kept |
| interpret | not supported: applied data or another campaign; method unbiased in general; ranking of the two rules | kept |
| where-next | pricing tutorial (continuous price, three monthly nodes, density ratio); longitudinal user guide; sequential baselines states g-computation; index | simplified: density ratio dropped (that page explains it); the sequential-baselines technical page dropped here (method-evidence links its simulation study, and blind-outcome Details links the known-node-mechanisms theory) |

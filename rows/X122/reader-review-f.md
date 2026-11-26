# X122 part (f): reader review of `docs/examples/two-decision-rules.ipynb`

The page is new, so the claim ledger lists every claim of the new page with fate "new" and its
evidence; there is no earlier version to lose claims from.

## Mechanical report

`scripts/render_for_reader_review.py`: gated measures PASS, 1,706 main-path words of 2,000. One
dropdown (estimate-reading, 73 words: the p-value, probability limits, effective size and note [1];
no main-path explanation). One table with fewer than three rows: method-evidence (1 row), the
fixed one-row-per-claim layout every tutorial uses; the page makes one claim. One "X, not Y"
(truth-reading, "is not the value of the best possible rules: it is the value of the rules these
records taught"), kept: the distinction is the page's main caveat.

## Answer key

- Q1. Which patients should get navigation at discharge and telemonitoring at day 14, and what
  share would stay home through day 30 if every patient's two decisions followed rules learned
  from these records and nobody left follow-up (title, plan).
- Q2. 58.9% (95% CI 54.7% to 62.9%) would stay home through day 30 under the learned rules,
  against 46.0% under the best fixed plan in this simulation; the number is the value of rules
  learned from this sample (title, truth-check, interpret).
- Q3. Who got both offers was not random: the most ready patients got both, and readiness raises
  the chance of staying home, so their raw 0.360 overstates the 0.264 that both offers for
  everyone would give; and navigation lowers the day-14 score, which drives telemonitoring
  (association-reading, plan).
- Q4. No unrecorded common cause of either decision and the outcome (given the recorded history at
  that decision), dropout depending only on the recorded history, each offer one well-defined
  action with no interference: judgment. Every kind of patient had a chance of each option: the
  weights check it. The folds' rules settle on one rule with few near-ties: the rule check reads
  it in part. Also the models of who got each offer and who stayed in follow-up must be right
  (identify-reading, assessment-reading, interpret, method-evidence).
- Q5. The `make_two_decision_rules` line (load your frame), the "simulation only" lines,
  `TWO_DECISION_COLUMNS` (your column roles), the protocol fields, and the learners in the
  `LTMLE(...)` call (data, identify, protocol, estimate comments).
- Q6. Not the value of the best possible rules, nor of one rule a program would deploy (it is the
  ten folds' pairs); no interval for the gap to a fixed plan; nothing about a missing confounder
  (no check runs); the fixed-plan comparison is a simulation truth; one simulated draw
  (truth-reading, interpret).
- Q7. Why does the fit learn the day-14 telemonitoring rule before the discharge navigation rule?
  Because navigation lowers the day-14 score and changes how much telemonitoring helps, so the
  best navigation rule depends on the telemonitoring rule that follows. Grade on that mechanism;
  the numbers are not required. Supporting numbers: with telemonitoring for no one, navigation
  would help above readiness -0.05; under the best telemonitoring rule only above 0.23 (with
  others) or 0.32 (alone), so a first rule that ignored the day-14 decision would wrongly offer
  navigation to patients in between, 0.129 of all patients from -0.05 to 0.23 plus those living
  alone up to 0.32 (plan, first-rule-reading).

Key approved by the accuracy reviewer with these amendments (Q7 grading on mechanism, "with
telemonitoring for no one", the 0.129 scope, ledger rows added below, protocol-reading citation).

## Claim ledger (all "new")

| cell | claim | evidence |
| --- | --- | --- |
| title | 58.9% (54.7% to 62.9%) under the learned rules; true value 0.5537 inside the interval | truth-check output; callback `covers` |
| title | rules offer navigation mainly to the most ready, telemonitoring mainly where the day-14 score is high | rules output; callback |
| title | causal only if the recorded history captures every common cause of each decision, dropout and outcome | identify-reading; technical entry |
| plan | readiness and lives_alone confound navigation; day-14 score confounds telemonitoring and is moved by navigation | `_learned_regimen_law.py` |
| plan | readiness and living alone have no direct arrow into telemonitoring in this simulation | law: A2 depends on L2 only |
| plan | navigation changes score and telemonitoring's effect, so the best first rule depends on the second | law; first-rule output |
| data-reading | 1,821 followed at day 14; 1,691 with outcome; best fixed plan 0.4600; best pair 0.5579 | data output; callback |
| association-reading | both-offers group raw 0.360 > 0.264 truth; most ready group; low day-14 score | association output; callback (holds on every swept draw, plan review finding 3) |
| protocol-reading | a learned pair cannot be declared through CausalStudy; result does not store the protocol | study.py CausalStudy refusal (X11 (b2)); example-notebooks.md exception |
| identify-reading | conditions and which the data can check | technical entry, learned regimens |
| estimate-lead | fold-wise backward Q-learning, each patient follows the held-out fold's rules; cross-validating pseudo learner refused | `LearnedRegimen` code and refusal |
| estimate-reading | 555 followed, largest weight 6.1 | summary output |
| truth-reading | interval contains 0.5537; supported means a simulation study backs this fit; true value near 0.5579, above 0.4600; no interval for gap to fixed plan | truth-check output; G47 row; callback |
| rules-reading | no navigation at readiness ≤ 0.2, most above 0.4, less often alone; telemonitoring cutoff higher after navigation; best cutoffs 0.23/0.32 and 0.08/0.58 | rules output; callback |
| rules-reading | fold disagreement 0.053/0.079; many near-zero gaps would hurt coverage, no study measures it | record; technical entry validation issues |
| assessment-reading | nothing needs attention; score equations passed; 555, 6.09, 539.14; no weight cut; refutation and truncation curve refit, so unavailable | assessment output; ledger "relearns the rules"; callback |
| interpret | 58.9% vs 46.0%; conditions; DynamicRegimen known rule on held-out records; no confounder check runs (bounds/E-value F16, simulated F13, refit-without-covariate relearns) | refusal codes; callback ledger |
| method-evidence | learned-regimen-ltmle study, this page's law, n, folds, learners; coverage rests on correct propensity/censoring models; near-ties unmeasured | study registry; test_datasets_two_decisions |
| first-rule-reading | cutoffs -0.05 vs 0.23/0.32; 0.129 between | first-rule output; truth root-finding test |
| balance-reading | confounding gaps 0.50 → near zero; censoring ≤ 0.08; feedback -0.70 by design | balance output; callback |
| influence-reading | kish 357.7 of 2,000; differs from 539 effective size | influence output; callback |
| setup-reading | the page needs pandas and matplotlib | imports; plotting cell |
| estimate-lead | a correction step removes the bias the outcome models leave | study targeting_necessity property; G47 limits |
| estimate-lead | `outcome_learner` fits each path separately when it learns the rules | learned.py rule-learning step |
| estimate-lead | a cross-validating pseudo learner is refused: its internal check would use a day-14 rule learned partly from the rows it checks against | learned.py refusal; technical entry refusal row |
| estimate-reading (Details) | the p-value tests only a zero share; no patient reached the probability floor | summary; support share_truncated 0 |
| truth-reading | a rule scored on its own training rows looks better; the folds avoid it | study fold_locality control (bias 0.090) |
| assessment-reading | 1,104 follow the navigation rule at day 14; a clean check cannot show the models are right | support output; assessment guide |
| method-evidence | the study measured only this simulation, size and fold count; elsewhere `supported` rests on theory | G47 limits ("Neither n nor the fold count is in the key") |
| balance-reading | balance covers only recorded covariates, no evidence against a missing confounder | definition |

## Accuracy review, round 1 (Opus, medium)

Findings and fates, all fixed in the page:

1. assessment-reading said 555 follow the rules at day 14; 555 is through day 30 (1,104 at day
   14). Fixed, callback pins 1,104.
2. "`supported` means a simulation study backs this kind of fit" too strong for other data. Now
   "backs this fit", and method-evidence says the study measured only this simulation, size and
   fold count, and that elsewhere the label rests on theory alone.
3. first-rule-reading "a rule learned on its own" overstated. Now "a first rule that ignored the
   day-14 decision, as if nobody got telemonitoring", and the 0.129 scope stated.
4. pseudo_learner refusal reason reworded to the code's.
5. outcome_learner "separately for each path" scoped to "when it learns the rules".
6. plan: "That is why the method learns..." in place of "So the fit learns".
7. rules-reading "few patients have a gain near zero" anchored: "95% of patients have a gain of at
   least 0.011", callback pins it.

## Persona round 1 (fresh Opus reviewer, reader's view only)

Quiz: Q1-Q7 answered correctly with supporting cells (Q7 on mechanism with the cutoffs). At a
glance gave the answer before code. Blocking flags and fates (all fixed):

- plan "Longitudinal TMLE adjusts..." undefined: now says it adjusts for each variable only at the
  decision it comes before, comparing patients alike in what was known then.
- association: the score problem's point unstated: now "the score is both a result of the first
  offer and a reason for the second".
- protocol labels (versions, intercurrent events) and "shared program", and the cell's purpose:
  reading now says the record lets a reviewer check what was estimated, changes no number, may be
  skipped on a first run, and glosses the two labels.
- identify: weights and folds used before introduced: now forward references.
- `LearnedRegimen` / `ey_regimen`: glossed (a regimen is a plan for every decision; ey is the
  expected outcome under it).
- weight undefined, no threshold: estimate-reading defines the weight (one over the chance of
  following and staying; 6.1 = one patient counts for about six); assessment-reading says the
  largest is far below the cap the probability floor sets.
- `supported` two meanings: truth-reading says the study used this very simulation;
  method-evidence says on your own data the label reads the same but no study measured data
  like yours.
- no interval for the gap to a fixed plan: reason given (the fit holds only the learned plan;
  separate intervals on the same patients give none for the difference), linked.
- interpret compares with a simulation truth: adds what to report on real data.
- `nuisance_models`, `score_equations` meanings: code comment and reading gloss them.
- E-value / bounds / simulated confounder sentence: rewritten in plain words.

Tells fixed: assessment-reading no longer restates the table; two "X, not Y" rewritten (interpret,
influence); stacked qualifiers in interpret split; "This page shows one simulated draw" dropped.
Retained: the one-row method-evidence table (the fixed layout of every tutorial's evidence
section); the "This needs judgment" marks in the conditions list (they say which conditions the
data cannot check, Q4). Minor fixed: 0.5537 vs 0.5579 in At a glance, "fixed plan" defined,
matplotlib named for the figure, figure read in balance-reading, kish difference explained.
Main path 1,987 of 2,000 words.

## Persona round 2 (new reviewer)

Quiz Q1-Q7 correct with supporting cells; At a glance gave the answer. Fixed: At a glance now
gives the best fixed plan (46.0%) and says the fit gives no interval for the gain; the
`CausalStudy` aside replaced by "the fit below does not take this record yet"; `pseudo_learner`
target stated (chance of staying home once the day-14 rule is followed); the 0.011 gain read as
about one more patient in 100; the rules cell says its bands suit this page; `score_equations`
reading says the estimate carries the correction; interpret says what to report on real data (a
separately fitted fixed plan gives its own interval but no test of the gain), links the guide's
`DynamicRegimen` example, and glosses the E-value; method-evidence says what `supported` means
on other data (the theory covers the fit; no study measured such data). Repeated caveats cut
(rules-reading's "no study measures that case", assessment-reading's model caveat folded into
interpret, truth-reading's duplicate gap sentence). Retained with reasons: the one-row
method-evidence table (every tutorial's fixed layout); "Longitudinal TMLE" in the title (defined
in the first section); the protocol's strategy labels (each label's line states its meaning in
the printed text); no learner advice beyond the comment (choosing learners is the subject of the separate
nuisance-learner page).

## Persona round 3 (new reviewer) and stop

Quiz Q1-Q7 correct with supporting cells for the third time; At a glance gave the answer. Per the
guide, three rounds without a clean pass: stop and report. Fixed after round 3: truth-reading says
the label means less on other data (pointing below); balance-reading's narrating sentence removed.

Open flags, reported to the maintainer with a recommendation to accept them for this page:

1. No interval for the gain over a fixed plan, so "do the rules beat navigation for everyone?"
   has no answer on real data. This is the method's limit (a learned regimen is fitted alone; the
   technical entry), stated on the page; a contrast with a fixed plan in one fit is not built.
2. Which single rule to deploy: the value is that of the ten fold pairs; the page says to write a
   rule down and score it on new records with `DynamicRegimen`, but cannot pick the rule. Same
   limit, stated.
3. Protocol vocabulary (intercurrent events, hypothetical/composite strategy, interference unit)
   and the record's purpose when the fit does not take it: shared by every longitudinal tutorial's
   protocol cell; the reading glosses the two labels a reader needs and says the record changes no
   number. A cross-page fix belongs to the tutorial template, not this page.
4. No numeric threshold for fold disagreement or near-zero gains: no registered study measures
   that regime, so the page cannot honestly give one (stated in method-evidence).
5. `nuisance_models` is listed but not read; the main path is at 1,996 of 2,000 words.

Tells retained: the one-row method-evidence table (fixed layout); the near-tie caveat appears in
the conditions, the rule check and the evidence section, each tied to its own check.

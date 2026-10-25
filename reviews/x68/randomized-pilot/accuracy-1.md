# X68 N2 randomized-pilot: accuracy review, round 1

Reviewer: accuracy reviewer (Opus, repository access). Branch `claude/project-thread-036g1e` at
8c7e721e. Read: the reader's view, `key.md`, `X68-plan.md` 2.2 and 3.1 to 3.3,
`writing-for-readers.md`, `example-notebooks.md`, `src/cleverly/datasets/pilot.py`, the callback
`tests/unit/tutorial_semantics/randomized_pilot.py`, the probe `sweep.py`, `sweep.log` and
`sweep.csv`, `point-treatment-tmle.md` "Known treatment mechanism" and "Stopping rules, step bound
and best iterate", `dr-tmle/index.md`, `dr-tmle/theorem.md` "A known treatment mechanism",
`adaptive-iptw.md`, `AdaptiveIPTWMethod` in `src/cleverly/methods.py`, and the three method-evidence
pages.

Checks I ran (scratch scripts, not committed):

- Group effects of the law by Monte Carlo (2,000,000 draws): the effect is 0.080 in the low-risk
  group and 0.203 in the high-risk group, so "the pilot favoured the patients it expected to gain
  most" is true on the probability scale as well as the logit scale.
- The step-bound fit on the page's draw reads `supported`, row T31 (the key is right; plan 2.2's
  table says T01.binary, which is stale). It took 48 iterations; the default fit took 1, which
  supports "usually solves its equation in one full step".
- The sweep passes `treatment_learner=` beside the declared chances; on the page's draw that fit
  equals the page's fit to machine precision (0.15241658...), so the sweep measures the page's
  configuration.
- `sweep.csv`: the fitted-chance estimate is below the recorded-chance estimate on 200 of 200
  draws, and the simple difference is negative on 189 of 200 (94.5%), so neither relation needs a
  "in this sample" qualifier under the 90% rule of `example-notebooks.md`.
- A 40-draw probe of the page's recorded-chance TMLE with an overfitting outcome learner
  (`RandomForestClassifier(n_estimators=100, min_samples_leaf=1)`), same law and n = 3,000, seeds
  500 to 539: in sample, mean error -0.0340, SD 0.0147, mean SE 0.0102, interval covered 8 of 40;
  with five folds, mean error -0.0038, SD 0.0161, mean SE 0.0207, covered 39 of 40. This drives B1.

## Part A: the answer key

Q7 is a question only this page answers, and it is not easy: its second half ("does it always
give the narrowest interval?") is a trap for a reader who takes "recording the chances bought ...
its interval holds" as "recorded chances always win", and its first half needs the condition (the
pilot followed its draw) and the failure condition (both models wrong), not just "recorded chances
are good". The quiz answers are correct against the stored outputs and the cited cells, with the
amendments below.

**APPROVED WITH AMENDMENTS** (apply before round 1):

1. Q7 and Q4, after B1 is fixed: the first half of Q7 ("TMLE's interval holds in large samples for
   any outcome model, as long as the pilot followed its draw") and Q4's "the outcome model does not
   need to be right" must carry the page's new condition: the outcome model is a simple one like
   this logistic regression, or its predictions come from out-of-fold models. Until the page says
   it, grade the answer without it; once the page says it, require it.
2. Q4: "Independent patients for the interval" is not on the page (search of the reader's view: no
   "independent" in any reading). Either the page adds the sentence (finding m5) or the key drops
   it. A persona cannot be marked wrong for a condition the page never gives.
3. Q7 grading rule, to keep it hard: a correct answer needs (a) the treatment model is right by
   construction, so the outcome model may be wrong, conditional on the pilot following its draw;
   (b) the fitted-chance failure needs both models wrong (a right fitted treatment model is not a
   failure); (c) "no": with a wrong outcome model, a correctly specified fitted treatment model
   can give a smaller true spread, and its reported standard error is then conservative. The
   numbers (0.095, 61 against 186) are optional. Note that (c) currently sits only in the
   estimate-reading Details dropdown; the persona sees dropdowns, so the key may cite it, but see
   m9.
4. Q6: "DR-TMLE and adaptive IPTW add no protection over TMLE once the chances are recorded" is a
   correct reading, but grade it as an optional item, since a reader may list it as a conclusion
   rather than as a thing not to conclude.

Q1, Q2, Q3 and Q5 are correct and supported by the cells cited.

## Part B: findings

### Blocking

**B1. estimate-reading, and the sentences that repeat it.** Quoted: "With them, the interval is
valid in large samples whatever the outcome model, as long as the pilot followed its draw." The
same claim appears in the estimate cell comment ("For your own data, swap in your outcome
learner. With recorded chances, the fit needs no treatment model."), the Details dropdown ("the
estimate is consistent for any limit of the outcome model, and its influence-curve interval is not
conservative"), assessment-reading ("With recorded chances the outcome model needs no further
check for the interval to hold"), and comparison-reading ("TMLE's interval then already holds for
any outcome model").

What is wrong: the main fit is in sample (`CrossFitting(enabled=False)`), and an in-sample
interval needs the outcome model not to overfit (a Donsker condition on the learner). A reader
who follows the comment and swaps in a flexible learner in sample gets a biased estimate and an
interval that is far too narrow. The claim is true for this page's logistic regression, and for
any learner with out-of-fold predictions, but "whatever the outcome model" drops the condition.

Evidence: my 40-draw probe above (random forest, in sample: covered 8 of 40, mean error -0.034,
mean SE 0.0102 against SD 0.0147; five folds: covered 39 of 40). `point-treatment-tmle.md:178`
states that cross-fitting is what removes the Donsker condition on the initial nuisance classes.
The registered evidence covers a parametric wrong outcome regression in sample
(`known-treatment-mechanism.md`, `binary_q_wrong`, main-terms logistic) and stacked CV-TMLE; it
has no in-sample flexible-learner cell. Moore and van der Laan (2009) treat a fixed limit
$\bar Q_\infty$ of a working model, not an overfit learner.

Fix: in the estimate-reading sentence, "valid in large samples whatever the outcome model, as long
as the pilot followed its draw and the outcome model is a simple one like this, or its
predictions come from out-of-fold models"; in the estimate cell comment, "with a flexible learner
such as a random forest, also set `CrossFitting(n_folds=5)`"; in the Details, add that an in-sample
fit needs an outcome model that cannot memorize the data (a Donsker class), and that out-of-fold
predictions remove this; scope the assessment-reading and comparison-reading sentences the same
way ("for any outcome model of this kind" or point back). The technical reference has the same
overstatement: `point-treatment-tmle.md:1075` "an interval that is not conservative, for any
outcome learner" should say "for any outcome learner when cross-fitted, and for a Donsker-class
learner in sample". That section is one this page's PR may edit (plan 3.7). Update Q7 and Q4 in
the key (Part A, amendment 1) and add a ledger row.

### Major

**M1. comparison-heading and comparison-reading: adaptive IPTW and the outcome model.** Quoted:
"Adaptive IPTW fits no outcome model at all: it weights each patient by one over an adjusted chance
of the option they got." and "Adaptive IPTW suits an analyst who wants no outcome model at all."

What is wrong: the code passes `models=logistic`, that is `ModelSpec(outcome_learner=
LogisticRegression(...))`, to `AdaptiveIPTWMethod`, and the method uses that learner. Its
`reduced_outcome_learner` defaults to `None`, which "takes `models.outcome_learner`"
(`src/cleverly/methods.py`, `AdaptiveIPTWMethod` docstring). The estimator regresses success on
the chance among offered patients (the reduced regression, `adaptive-iptw.md` "The estimator",
step 1) and uses that fit to adjust the chance. The reference's "fits no outcome regression" means
no regression of the outcome on the treatment and characteristics, which matches the page's own
definition of "outcome model" (estimate-heading: "predicts success from the offer and the
characteristics"). But a reader sees an outcome learner passed to a method the prose says fits no
outcome model, and the "adjusted chance" is adjusted with exactly that fit.

Fix: "Adaptive IPTW fits no model of success on the characteristics. It fits only a small
regression of success on each patient's recorded chance (the `outcome_learner` it is given),
uses it to adjust the chance, and weights each patient by one over the adjusted chance of the
option they got." Change the comparison-reading sentence to "suits an analyst who wants no model of
success on the characteristics". Add a ledger row citing `adaptive-iptw.md` "The estimator" and
the method docstring.

### Minor

**m1. association-reading.** Quoted: "because the pilot recorded the chances, the analysis can
correct for it exactly." "Exactly" reads as "gives the exact answer"; the correction uses the true
chances rather than estimated ones, but the estimate still carries sampling error (the page's own
interval). Suggest "can correct for it with the true chances, not estimated ones".

**m2. failure-reading.** Quoted: "The correction step needs either a right outcome model or a
right treatment model." True of the point estimate in large samples; not of the interval with a
fitted treatment model (`point-treatment-tmle.md:1076-1077`: conservative for a correct parametric
model, not established for a flexible learner with a wrong outcome model; the library-words row for
double robustness says "The interval needs both to be reasonably accurate"). Suggest "To stay on
target, the correction step needs either ...".

**m3. step-bound-heading and step-bound-reading.** Quoted: "A capped walk can help when a full step
overshoots, for example with extreme weights." and "With chances of 0.2 and 0.8 no weight is
extreme, so a full step does not overshoot here, and the default is the right choice." No source:
neither the `Targeting.step_bound` docstring nor `point-treatment-tmle.md` "The step bound" gives
a motivation, and the ledger row for step-bound-heading does not cover this sentence. Cite a source
for when the constrained step helps (the `tmle3` documentation, or a test that shows an overshoot),
or drop the motivation and say only what the output shows (the capped walk and the full step agree
here). The equality "does not overshoot here" is supported by the output; the general mechanism is
not.

**m4. estimate-reading Details.** Quoted: "The interval contained the true effect on 186 of them".
The reader is not told the benchmark. Add "(a 95% interval should hold it about 190 times)", so
186 reads as near the target and 61 (failure-reading) as far from it. 186 of 200 is within binomial
noise of 0.95.

**m5. interpret.** The conclusion lists the draw, consistency and no interference, but not that
the interval treats each discharge as independent of the others (the sibling page
`point-treatment-tmle.ipynb` says "This page treated each discharge as independent of the
others"). Patients within one hospital may share navigators. Add one clause, or drop it from the
key (Part A, amendment 2).

**m6. Generator docstring against the page.** `pilot.py`'s law table names `prior_utilization`
$U$ and `discharge_risk` $R$, with `high_risk` $H$. The page's graph uses R for the risk group and U
for "anything unrecorded". The key's ledger row "U affects success but has no arrow into the
offer | pilot.py" then cites a recorded column for a claim about unrecorded factors (in the law,
nothing unrecorded enters besides the Bernoulli noise; the claim rests on the design, not on
`pilot.py`). Not false on the page, but rename the generator's symbols (for example $P$ for
`prior_utilization`) or note the difference, and fix the ledger source to "design". The rest of the
docstrings match the law and the page: the chances 0.2 and 0.8, `chance_no_offer = 1 -
chance_offer`, `medication_burden` and `age` unused, the threshold at 0, the truth 0.142 by
quadrature.

**m7. Callback gaps.** `_check_step_bound` asserts only the estimate (within 1e-6), while the prose
says "the estimate and interval match it to four decimals"; add an assertion on both interval ends.
assessment-reading quotes "nuisance fits look reasonable" and "the model checks found no problem",
which no assertion pins (the narration test checks decimals only); assert the nuisance report's
verdict. Every other reading claim is asserted: the wrong-sign simple difference and the group
rates, the three changed protocol fields, coverage and the `known (declared)` line, the fitted-chance
direction, the "just reaches" margin and the fitted ranges, the sweep numbers against
`sweep.log`, the overlap numbers, the four labels and rows, and the refutation readings.

**m8. Claim-ledger corrections.** (a) assessment-reading: the source "support report 'treatment
mechanism known (declared)'" is not in the stored output, and "overlap, from the recorded chances"
is the page's own print label. The real evidence is `support.truncated["most_extreme"] == 0.2`
and ESS 969 of 1,513, which match the recorded chances exactly (I recomputed 969 from weights 5 and
1.25), and `_check_assessment` asserts the first. (b) Add rows for B1's condition, M1's wording,
and m3's sentence. (c) Plan 2.2's table gives T01.binary for the step-bound part; the fit reads T31,
as the key says.

**m9. "Not always the narrowest" sits only in a dropdown.** The plan's question for this page is
"what does recording the chances buy", and plan 2.2 says the page "does not claim the declared
chances always win". The main path makes no false claim (interpret says what recording bought
without "narrowest"), so this is not a budget dodge, and the dropdown otherwise holds only a
derivation, a citation and probe numbers, as the guide allows. The second dropdown (failure-reading)
holds probe numbers and their reading only. Since Q7 tests the point and the main path has 204 words
of room, consider one main-path clause in interpret, such as "Recording does not always give the
narrowest interval; Details under the estimate says when a fitted model can do better."

**m10. comparison-reading.** Quoted: "in every case an analyst can name before a fit". Accurate
(it is the reference's sentence), but a data scientist will not know what "a case an analyst can
name before a fit" is. Suggest "in every situation the DR-TMLE page lists".

### Checked and correct

At a glance (0.152, 0.112 to 0.193, -0.006, truth 0.142, the override caveat); plan (80% and 20% by
the risk group, the draw used nothing else, the risk group as confounder adjusted through the
score, the pilot favoured the larger gains: 0.203 against 0.080); data-reading; association-reading
numbers; protocol-reading (callback `changed_fields`); identify-reading (no hidden confounding and
overlap by design, conditional on the draw being followed); estimate-heading (the fit divides by
the recorded chance and fits no treatment learner, `point-treatment-tmle.md:1032-1035`; the
logistic model cannot capture $R^2$, the step at 0 or the offer-by-group interaction); the Details
remainder, consistency and non-conservative interval (`point-treatment-tmle.md:1053-1058`, Moore
and van der Laan 2009 Sections 2 and 5) and the parametric-mechanism sentence (line 1076, Section
4.2; `known-treatment-mechanism.md` `variance_direction` rows); failure-heading and
failure-reading numbers, the 61 and 186 counts, and the Details reading (SE/SD 1.27, so the misses
come from bias); assessment numbers (most extreme 0.200, largest weight 5, no cap, ESS 0.64);
refutation readings (subset scatter predicted $0.021\sqrt{1/0.7-1} \approx 0.0136$; ratio 0.80);
the "descriptive" explanation; method-evidence rows (TMLE study: two-level $W_2$ chances, R
`tmle`, in sample and five-fold stacked CV cells; DR-TMLE study: same law, R `drtmle`, in sample;
adaptive IPTW: law PD with chances depending on continuous $W_1$, ten folds, R comparator pending);
comparison numbers and labels; the DR-TMLE sentence (`dr-tmle/index.md` "What this solves",
`theorem.md` "A known treatment mechanism": "The ordinary TMLE interval is valid here too"); the
page presents neither DR-TMLE nor adaptive IPTW as fixing a TMLE problem; the step-bound output and
`iterate="best"` description (`point-treatment-tmle.md` "The best iterate"). No main-path
explanation sits in a dropdown to meet the budget (1,796 of 2,000 words).

Verdict: REVISE

# X88 sequential-offers: accuracy review 2

Reviewer: accuracy reviewer (read-only). Rewrite: branch `claude/project-thread-6y4xsw`, commit
d7b04b6 (round-1 review was of b85bb8b). Base: main b0a533e. Outputs judged against the executed
notebook `docs/examples/sequential-offers.ipynb` at d7b04b6 (the first copy of the reader's view
held stale outputs; the re-rendered view now matches the notebook). Also read: `key.md`, the round-2
source diff (b85bb8b..d7b04b6), the callback diff, `src/cleverly/datasets/offers.py`,
`validation/refute.py` (`noise_nodes`), `longitudinal/regimen.py` (`rule_kind`), the probe logs, and
`longitudinal-tmle.md` "Known node mechanisms". I re-ran the sensitivity cell's two fits with
intervals (scratchpad `run/sens.py`, same seed and learners) to test one new sentence (finding 1).

Every decimal in the prose matches the stored output or the cited probe log. New numbers in round 2:
t -0.59 (printed -0.5872), rho 0.93 (printed 0.9313), 0.6268/0.4596 as best/worst true level, the
0.01 floor = weight 100 (`g_bounds: fixed [0.01, 1]`), logged probabilities at least 0.25 (data
head). New factual glosses checked against code: $D$ is the count of discounts sent to engaged
customers (`_fatigue_step`); `win_back` returns "discount" at 0 and "none" at 1; `rule_kind="known"`
means a fixed rule chosen independently of the sample (`DynamicRegimen` docstring);
`noise_nodes=True` adds the noise column at every node (`refute` docstring); the consent law is
logit 2.6 + 0.8 L_t + 0.3 tenure, so the main-terms logistic consent model is correctly specified;
`CrossFitting(n_folds=...)` exists. The identify-cell comment (without logged probabilities the
estimate needs the outcome models or both the treatment and consent models) is the standard LTMLE
double robustness and matches `longitudinal-tmle.md`.

## Part A: the key

**Verdict: Q2, Q4, Q7 approved as amended, with one wording fix to Q2.**

- Q2: the amended last sentence ("Intervals cover sampling variation only, and they rest on a
  correct consent model") now matches At a glance, ltmle-heading, and interpret. Approve. Wording
  only: "roughly 7 or 8 more orders per 100 customers" should follow the page, "about 7 or 8 more
  customers in 100 placing a full-price order" (round-1 finding 11 was fixed on the page, not in
  the key). Grade either phrasing as correct.
- Q4: approved. The added clause ("for the interval, a correct consent model (the outcome models
  here are simple and miss part of the truth)") is right and is now stated on the main path
  (ltmle-heading, interpret), so the cells listed support it.
- Q7: approved as amended in round 1. The page supports every part of the answer on the main path
  (failure-mode-heading: shared customers and no-offer group; failure-mode-reading: 0.018,
  -0.032 to 0.069, unpaired larger, "partly cancels", "too wide"). The 8 of 100 stays optional.
- Ledger: one row no longer holds. sensitivity-reading, "benchmark not a bound ... an unrecorded
  cause can act through other paths and be larger": fate "kept", but round 2 dropped "act through
  other paths" (finding 4). Add a reason or restore it.

## Part B: findings

### Round-1 findings: status

| round-1 finding | status |
| --- | --- |
| 1 interval condition (major) | fixed: ltmle-heading main path, At a glance, interpret, key Q4 |
| 2 refutation study scope (major) | fixed: "for LTMLE the study covers only time-to-event outcomes" |
| 3 consent assumption too narrow | fixed in At a glance, sensitivity-heading, interpret |
| 4 assessment-heading vs overlap | fixed |
| 5 no offer model | fixed |
| 6 evidence for this page's case | fixed: method-evidence and blind-outcome Details |
| 7 node, potential history | fixed |
| 8 "all four behave as expected" | fixed (see finding 3 for the replacement wording) |
| 9 "partly cancels" | fixed |
| 10 "had every customer stayed tracked" | fixed |
| 11 small wordings (six items) | all six fixed |

### Major

**1. sensitivity-reading: a new sentence overstates what the benchmark shows.**

Quoted: "So the conclusions do not hinge on that one variable."

What is wrong: this sentence is new in round 2 (the round-1 text said "That shows how much this one
recorded cause matters"), and it is false for one of the page's statements and untested for the
headline. (a) The benchmark refits only the fixed-offer policies; the rules, win-back included,
cannot be refit without `engaged` (sensitivity-heading says so), so it says nothing about the
win-back conclusions. (b) The page's statement that free shipping's interval "only just excludes
zero (from 0.0011)" does hinge on it: without `engaged`, the shipping interval is -0.0005 to 0.1088
(my re-run of the cell's `reduced_fit`, same seed and learners; with engagement it reproduces the
stored -0.0878 / 0.0569 exactly). The discount conclusion survives (-0.1546 to -0.0354).

Evidence: sensitivity cell code (static policies only); re-run output
`() ate_regimen[shipping vs none] 0.0542 0.0279 [-0.0005, 0.1088]`.

Suggested fix: "So the two fixed-offer effects move little without that one variable; the rules,
win-back among them, cannot be refit without it." No new number is needed. If the author wants to
keep a conclusion-level reading, say the discount effect still excludes zero and free shipping's
interval, already borderline, would then just include it (this needs the interval printed).

### Minor

**2. interpret: "the data cannot check the first or the last two" implies the data can check
that the consent model is right.**

Quoted: "They assume that ... nothing unrecorded affects both who withdraws and who orders, that
the consent model is right, that each offer means its declared code, and that one customer's offers
do not change another's; the data cannot check the first or the last two."

What is wrong: correctness of the consent model is an observed-data question, so it is checkable in
principle, but assessment-reading says the page's diagnostics "cannot show it is right". A reader
told the data can check the second assumption will look for a check the page says does not settle
it. Suggested fix: "... the data cannot check the first or the last two, and the checks here do not
confirm the second."

**3. refutation-reading: "The noise and bootstrap rows have no reference value to compare against."**

What is wrong: the stored `expectation` column does print values for both rows (`~ 0.07536` and
`spread 0.01597 around the original fit`), and refutation-heading says the noise estimate "should
barely move". What they lack is a reference for how much movement or spread is too much (the
library's own wording: "no reference law gives it a verdict"; the bootstrap's printed spread is its
own). Suggested fix: "The noise column barely moves the estimate (0.0751), and the bootstrap
spread, 0.0160, has no reference for how large it should be." Or "...have no reference for how far
they may move."

**4. sensitivity-reading: "act through other paths" was dropped.**

Quoted: "That reassures only if no unrecorded cause of withdrawal matters much more than
engagement does ..."

What is wrong: an unrecorded cause can bias the estimate through a different path from engagement
even if it is no stronger, so "matters much more" is narrower than the old claim, which the ledger
marks "kept". Suggested fix: "...only if no unrecorded cause of withdrawal is stronger than
engagement or acts on the order in another way, which ..."

**5. refutation-reading: the placebo threshold "a size far beyond 2 would suggest a problem".**

What is wrong: a new reading rule, and the library declines to give one for this fit (verdict
`descriptive`, no calibration). As a heuristic it is reasonable (t on 19 degrees of freedom), and
"the average over its standard error" means the standard error of the 20-draw mean, not the fit's
0.0204. Suggested fix: "its `t`, the average divided by the standard error of that average, is
-0.59; a value well beyond about 2 would be a warning sign, though no study calibrates it for this
fit." Accept as is if words are short; the sentence is not false.

### Checked and found accurate

- ltmle-heading: "when that model is right, the interval holds, if anything slightly wide" matches
  `longitudinal-tmle.md` ("conservative for a correctly specified parametric censoring model");
  probe coverage 92 to 95 is consistent. The estimate's reliance on the known offer probabilities is
  stated in the previous sentence.
- plan: $D$ gloss and "Week-4 engagement ... is not recorded, which does no harm because it comes
  after the last offer" (it confounds no offer; its cost to the outcome model is in the ltmle
  Details).
- protocol-reading "censors" / "hypothetical" gloss matches the printed intercurrent-event line.
- method-evidence: the case "treatment probabilities known, censoring fitted, wrong outcome model"
  is the registered cell `ate_regimen__ltmle_known_treatment__censoring_estimated` in
  `known-node-mechanisms-ltmle.md`.
- blind-outcome Details: "the simulation study above" is above (method-evidence precedes it).
- Dropdowns: the eight blocks hold only the arrow table and formulas, the outcome-model
  misspecification detail, probe numbers, the cap derivation, and refusal reasons. The condition
  the interval needs, a correct consent model, is now on the main path. No main-path explanation
  sits in a dropdown to meet the budget (2,593 of 2,600).
- No statistical content changed in round 2: the callback diff removes only the now-unneeded
  "0.088" unprinted-decimal entry, and no code change alters a fit.

### Notes (not findings)

- Two source lines are left unwrapped by the edits (sensitivity-heading's first line runs past 100
  characters; refutation-reading breaks after "have no"). Formatting only.
- The 400-draw bias note from round 1 still applies if a later draft quotes LTMLE bias.

## Part C: quiz grading (persona 2)

The persona saw stale outputs for six code cells (data, association, identify, assessment, refute,
deployment). I graded on substance; no answer depends on a stale label. Its flags B1 to B3 and part
of B4 come from the stale view and do not apply to the executed notebook, which has the `verdict`
column and no `rung`/`ok` columns or report paragraphs. B5 is the same as my finding 2.

| question | grade | notes |
| --- | --- | --- |
| Q1 | partial | Has the question (which three-week plan gives the most full-price orders in week 4, against sending nothing). Missing the population (active subscribers whose term runs through week 4), the hypothetical "had everyone followed the policy and stayed tracked", and "which beats which". The five policies are only roughly named ("engagement-based rules"). Two of the three omissions are conditions, so this is a page signal: the quantity sentence in plan and the population in interpret do not reach At a glance. |
| Q2 | partial | Win-back 0.075 (0.035 to 0.115), 7 or 8 per 100, 0.163 (0.110 to 0.217), and the three-way tie are right. One number is wrong: the discount interval is given as "1.5 to 15 points"; the page has -0.147 to -0.029, so 2.9 to 14.7 points. It is a reader slip; the page prints the interval correctly in At a glance. Missing: that the intervals cover sampling variation only, and the correct-consent-model condition. "tracked-out customers don't differ in unrecorded ways" is a fair plain form of consent exchangeability. |
| Q3 | correct | Both mechanisms (no-offer group more engaged: 0.646 vs 0.562, crude 0.049 vs 0.072; engagement both confounder and mediator), plus the selected tracked group. |
| Q4 | correct | All four assumptions in correct plain words, the correct consent model with the reason, positivity at least 0.25 plus the weight checks, and the three uncheckable ones. Its doubt about whether the consent model can be checked is the page's fault (accuracy-2 finding 2, persona B5). |
| Q5 | correct | data, protocol, identify (LOGGED or treatment_learner, column names, plans), ltmle (learners, CrossFitting(n_folds=5)), sensitivity. Its note that association and deployment carry no own-data comment is fair (B8). |
| Q6 | correct | Real customers and general performance, no ranking of the three, sampling variation only, sensitivity is not a bound, refutation cannot detect a hidden withdrawal cause, free shipping least certain. Leaves out only "the checks print no pass or fail", a minor point. |
| Q7 | correct | No; `result.contrast(...)`, 0.018 (-0.032 to 0.069), cannot rank; too cautious, because the shared noise partly cancels; unpaired 0.035 against paired 0.026. Matches the amended key in full. |

Summary: 5 correct, 2 partial, 0 wrong. Q1 points to a page gap worth closing in round 3: At a
glance states neither the population nor the hypothetical "stayed tracked" quantity, which appear
only in plan and interpret. Q2's omissions are the reader's: At a glance already says the interval
"leans on a correct model of who withdraws", and interpret says the intervals cover sampling
variation only.

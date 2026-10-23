# Reader review: cross-fitting.ipynb

Persona: a data scientist with five years of Python, pandas and scikit-learn, no formal causal
inference and no cleverly experience, who has to explain whether a program worked to a manager by
tomorrow.

## 1. Flags

Location key: P = prose, C = code (including comments), O = stored output. I grouped repeated
instances into one row.

### Blocking

| # | cell id(s) | loc | quoted text | why it stops me |
| --- | --- | --- | --- | --- |
| B1 | estimate-reading; interpret; team-clusters-heading | P | "it treats patients as independent, which holds because these data have no teams" / "The real network's patients share teams, so the analysis to report must declare the team column." / "In the real network, 200 navigator teams each serve 15 patients" | The headline answer (0.157, 0.147 to 0.168) comes from a fit the page says is wrong for the real network, and the page has no team-declared fit of the *score*. The team fit uses a different dataset and a different outcome ("not comparable with the score effect above"). So I don't know which number or interval to give my manager. Do I report 0.157 with a wider interval? How much wider? The 1.54 factor comes from a different outcome. |
| B2 | interpret; team-clusters Details | P | "in the team data about 46% of teams have a negative average effect" | This sits in the conclusion with no reading. Does it mean the program harms patients in almost half the teams? Should I tell the sponsor? The only explanation, that "the unrecorded team factor enters the true outcome through an interaction with the offer", is in a collapsed Details block. |
| B3 | team-clusters Details (collapsed) | P | "The fitted logistic outcome model is wrong on purpose ... The estimate therefore relies on the treatment model" | A deliberately wrong model drives the team comparison, and I only learn this if I open a dropdown. It changes how I read the whole team section, so it belongs in the main text. |
| B4 | identify-reading; identify output | P/O | "consistency: Y = Y^a when A = a"; "no interference: one unit's potential outcome does not depend on ..."; "Y^a is independent of A given W" | The reading explains only positivity. `Y^a`, "potential outcome", "consistency" and "almost surely" get no plain meaning. The interpret cell's "an offer means the same plan for everyone" seems to be consistency, but nothing links the two. |
| B5 | identify-reading; identify output | P/O | "`required nuisances`" ... "two helper models"; "identified by explicit-adjustment: E_W[E(transition_score \| ...)]" | Good that nuisances = helper models. But "identified by explicit-adjustment" and the E_W[E(...)] notation are never read out, and "identify" (`study.identify`) is the library's word with no plain meaning beyond "lists what must be true". |
| B6 | protocol-heading; protocol | P/C | "The description does not change the estimate, but every result carries an ID that ties it to the description it came from." | Why would I fill in ten fields that don't change the estimate? The page gives no reason a newcomer would care about an ID. The comment fields "intercurrent_event_handling", "interference_unit" and "composite strategy" (output) are jargon. |
| B7 | protocol-reading | P | "one patient's offer affects only that patient's score; sharing a team only makes teammates' results move together" | The difference between interference and teammates "moving together" is the crux of the team section, and one clause doesn't explain it. Why is moving together not interference? |
| B8 | estimate output | O | "outcome family: gaussian; fluctuation: logistic (iterative)", "stacked CV-TMLE (Levy) ... targeting: pooled", "ATT/ATC to [0.025, 0.975]", "data e25f7a021cacfaa6 \| folds c7f4eafaaf319249", "P(A=1) = 0.4597", "p_value <1e-4" | The reading covers only `psi` and the bottom lines. I can't tell which of these lines I should look at or ignore. Is the p-value what my manager will ask for? |
| B9 | estimate-heading | P | "`Targeting(q_bounds=(0.0, 1.0))`: the score's known range, which out-of-fold predictions need stated up front, so that no held-out patient shapes its own predictions." | I don't understand how a range lets a held-out patient shape its own predictions. Why is this step there? |
| B10 | assessment-heading; sensitivity-heading | P | "A probability near 0 or 1 gives a patient an extreme weight"; "the share of the variation in the patients' weights" | Weights were never introduced. The TMLE description in estimate-heading talks about a "correction step", not weights. I can't tell where weights come from. |
| B11 | assessment-reading; assessment Details; interpret | P | "it puts 0.0063 of patients below 0.1, while 1.9% of these simulated patients truly are" vs "Overlap looked adequate" | The page shows the overlap check under-reports thin edges (196 of 200 draws, in Details) and then concludes overlap looked adequate. With my own data I have no truth to compare against. What should I do with this? |
| B12 | assessment output | O | "PASS: the targeting step solved the estimated efficient score equation." | The reading says "the correction step ran". "Efficient score equation" has no plain meaning, and I can't tell whether a FAIL would mean anything. |
| B13 | fold-check output; refutation-reading | O/P | "subset: scatter ratio rho = 0.9859"; "expectation ... scatter ~ 0.003564" | `rho` is never read here. The sensitivity Details later uses `rho` for something else ("how closely its two effects align"), so the same symbol has two meanings. |
| B14 | refutation-reading; refutation Details | P | "The noise moves the estimate by -0.165 standard errors" vs "its mean is about four of its own standard errors from zero. The noise column moves the boosted models consistently" | The heading promised the noise column "should barely move" the estimate. The Details say the shift is systematic. Did the check pass, or is this a warning sign? There's no verdict in words. |
| B15 | sensitivity output; sensitivity-heading | O | "nu^2, an input to the bound: 4.5363"; table column "gain" | Neither number is read in the main text. Both are explained only in collapsed Details, so I can't tell whether they matter. |
| B16 | sensitivity-reading | P | "The robustness value is 0.419 ... a confounder would need both strengths that large" and "`discharge_risk` ... score-side strength is capped at 1" | `discharge_risk` already exceeds 0.419 on the score side, which reads at first like the threshold is crossed. Spell out that both sides must exceed it at once and that `discharge_risk` is weak on the weight side (0.0449). |
| B17 | repeated-bounds; repeated-bounds-reading | C/O/P | "This bound uses the default strengths of 0.03 on both sides, which are not tied to this program." | Why run a bound whose inputs mean nothing for this program? The output also brings in "Riesz representer", "bias scale sqrt(sigma^2 nu^2)" and "one-sided CIs" with no reading. |
| B18 | bounded-reading | P | "A check with an outcome the offer cannot affect would need such a measure, and these data hold only the score." | "Such a measure" has no clear antecedent. The same paragraph says "The page runs no `plasmode`" before plasmode is defined (plasmode-heading comes next). |
| B19 | plasmode-reading | P | "The simulated outcomes carry the teams only through the resampled characteristics and offers, with no extra team effect" | If the simulated outcomes have no team effect, does the passing coverage test the team problem at all? The page doesn't say what the pass does or doesn't show for clustering. |
| B20 | surface-reading | P | "the moves come from relabeling recorded offers and outcomes rather than from confounding" | If the stress test hardly creates confounding (association ≤ 0.0142), what did it test? I can't take a conclusion from it, and the page doesn't say whether to run it. |
| B21 | team-clusters | C | `"W1": "team_law_w1"`, `"W2": "team_law_w2"`; `team_protocol = replace(protocol, outcome=...)`; `print("ID of the team study description:", team_protocol.fingerprint)` | "law" means nothing to me. Why copy the protocol, and why print its ID? Those last two output lines get no reading. I'd also want to know which of these lines are only there to dress a generic dataset (`make_clustered`) as navigation data. |
| B22 | bounded-truth; team-plasmode | C | `BoundedAdjustmentOutcome(effect=0.6, adjustment_scale=0.5)`; `BernoulliAdjustmentOutcome(effect=0.5, adjustment_scale=0.5)` | There's no hint how to choose these for my data, and `adjustment_scale` is never explained. |
| B23 | at-a-glance; failure-mode-reading | P | "missed the truth 47 times instead of 12" vs "should miss one time in twenty" | One place compares 47 with the out-of-fold 12 and the other with the 10 a 95% interval should miss. I can't tell which is the benchmark until I open the Details table. |
| B24 | interpret | P | "raise the average 30-day score by about 0.16 on its 0-to-1 scale" | A manager will ask whether 0.16 is a lot. The page has the baseline (0.391 among non-offered, data output) but doesn't put the effect in those terms or in points out of 100. |
| B25 | evalue-reading | P | "The E-value is 3.09 ... 2.94" | There's no guidance on whether 3.09 is large or small, or how it relates to the robustness value's "about twice the strongest characteristic". |

### Tell

| # | tells-table row | cell id(s) | loc | quoted text |
| --- | --- | --- | --- | --- |
| T1 | output restated digit by digit | team-clusters-reading | P | "contained the truth only 0.84125 of the time, against 0.9475" |
| T2 | same | method-evidence | P | "the in-sample interval contained the truth 0.5225 of the time, and the out-of-fold interval 0.945" |
| T3 | same | bounded Details | P | "-0.03615 in (-0.1341, 0.06185)" |
| T4 | same | refutation-reading | P | "-0.165 standard errors, less than the 0.2008 ... 0.0035 against 0.0036" (mixed precision too) |
| T5 | same | assessment-reading | P | "0.0239 ... 0.83 and 0.90 ... 0.96 ... 0.67" (every printed number repeated) |
| T6 | same | repeated-folds-reading; surface-reading; plasmode-reading | P | "0.0004, which is 0.0679"; "at most 0.02645 from 0.1256 ... 0.0301"; "0.9906 ... 0.945" |
| T7 | repeated defensive caveats | failure-mode-reading; team-clusters-reading; repeated-folds-reading; interpret; plasmode-reading; bounded Details; surface-reading | P | "Both intervals contain the truth here"; "Both intervals contain the true 0.104 here"; "so in this sample"; "One simulated sample with a known answer does not show how the method performs in general"; "The pass holds for outcomes simulated to resemble these data, not for their unknown real truth"; "The reading holds for the declared simulated outcome only"; "it does not show that no stronger team-level confounder exists" |
| T8 | repeated caveats (descriptive verdict explained four times) | refutation-reading; refutation Details; repeated-bounds-reading; bounded-reading | P | "gives a pass or fail only when a simulation study backs the check"; "no simulation study gives either number a pass or fail"; "no simulation study covers the limits ... so they are descriptive"; "shows the numbers without a pass or fail" |
| T9 | "X, not Y" as a habit | plan; team-clusters-heading; failure-mode-reading; repeated-folds-heading; repeated-bounds-reading; evalue-reading; plasmode-reading; surface-reading; team-clusters Details | P | "but not who gets the offer, so it is not a confounder"; "is not comparable with"; "do not prefer the tighter in-sample interval"; "Rather than pick a convenient split"; "which are not tied to this program"; "and it is not a bound on the bias"; "not for their unknown real truth"; "rather than from confounding"; "so it is not the coverage for teams of 15" (9 instances) |
| T10 | bold/code lead-in labels | estimate-heading; refutation-heading | P | "- `outcome_learner` and `treatment_learner`: gradient boosting."; "- `CrossFitting(n_folds=5)`: ..."; "- `random_common_cause` adds ..."; "- `subset` refits ..." |
| T11 | narration of the page / generic signpost | estimate-reading; at-a-glance; assessment-reading; team-clusters-reading | P | "The bottom lines give the answer:"; "Two traps lie on the way:"; "The last two lines say the model checks found no problem"; "The `folds one team spans` column shows the other change" |
| T12 | abstract vocabulary | team-clusters (code); bounded Details; bounded-truth code | C/P | "team_law_w1"; "The reading holds for the declared simulated outcome only"; `bounded.readings`, `bounded.rung` ("rung" is library vocabulary printed as "level") |
| T13 | backticks on every output token | refutation-reading; bounded-reading; plasmode-reading; sensitivity-reading; repeated-bounds-reading | P | "`verdict` column reads `descriptive`"; "level `L1`"; "level `L2`"; "(`discharge_risk`)" twice in one paragraph; "The `confidence limits:` line" |
| T14 | same template on every page | every "*-reading" cell | P | Every output is followed by a reading paragraph that opens by restating the output's numbers. I can't check other pages, but the mold is visible here. |
| T15 | narration of absence | repeated-bounds-reading | P | "The single-split bound prints no such line, and that silence says nothing either way about its calibration." |

### Minor

| # | cell id(s) | loc | quoted text | issue |
| --- | --- | --- | --- | --- |
| M1 | title | P | "Flexible models and grouped patients: the navigation offer across navigator teams" | Long. It doesn't say "out-of-fold" or "cross-fitting", which is what the page teaches. |
| M2 | at-a-glance | P | "the data's patterns are curved enough to need gradient boosting, and navigator teams serve the patients" | Both are asserted. "navigator teams serve the patients" doesn't yet say why teams matter. |
| M3 | at-a-glance | P | "declaring the team column" | Library usage before I know what declaring means. |
| M4 | plan (diagram) | P | "not drawn: T ──▶ A, and an unrecorded cause U" | "Not drawn" reads as "omitted for clarity". It should say "assumed absent". |
| M5 | data-reading | P | "through curves and interactions that a linear model cannot capture, hence the flexible models" | Nothing shown supports this. A one-line linear-vs-boosted comparison or a pointer would help. |
| M6 | estimate-heading | P | "Below about 10,000 rows a default `HistGradientBoostingClassifier` gives too extreme probabilities" | No evidence or source. And why is only the treatment learner regularized, not the outcome learner? |
| M7 | estimate code | C | `"""A shallow, regularized boosted propensity learner."""` | "propensity" is used before the page defines it. Elsewhere it says "treatment model". |
| M8 | failure-mode | C | `summary_line`, `side_by_side` defined mid-analysis | I'd wonder whether these are part of the method. A comment saying they're only display helpers would help. |
| M9 | failure-mode output | O | "TMLE (in-sample nuisances): nuisances fitted in-sample (cross_fit=False)" | "nuisances" again. The line just confirms the setting, but no reading says so. |
| M10 | team-clusters-reading | P | "in a simulation study with teams of 10" | The page's teams have 15 members. The mismatch is explained only in Details. |
| M11 | team-clusters | C | `result.split_plan.assignments[0]` | Reaching into internals for a teaching column. I'd not know whether to copy it. |
| M12 | repeated-folds | O/P | "median of 3 draws" vs "three splits" | Two words for one thing. Also, should I use `repeats=3` in my own report? "at the cost of one fit per split" isn't a recommendation. |
| M13 | bounded-heading | P | "`effect=0.6` is on the log-odds scale, which gives a true effect of 0.1382" | Why log-odds for a 0-to-1 score? A short why would help. |
| M14 | bounded Details; failure-mode Details; team-clusters Details; sensitivity Details | P | "`reviews/notebook-review/probes/cross-fitting-final/sweep.py`", "probe `summarize.py`", "`truth.py`" | Internal paths I can't open from the docs site. "probe" is in-house vocabulary. |
| M15 | method-evidence | P | "the shuffled-offer check" | Mentioned before and without being run or defined on this page. |
| M16 | evalue output | O | "Chinn's log(OR) / 1.81 step maps the standardised mean difference to an odds ratio" | Fine to skip, but no reading tells me I can skip it. |
| M17 | where-next | P | "[DR-TMLE](...) relaxes them" | DR-TMLE isn't expanded or described. |
| M18 | sensitivity | C | the bisection loop | The comment explains the purpose, but I can't tell whether a library function already does this or whether I should copy 10 lines. |
| M19 | setup-reading | P | "Another version of `cleverly` can print slightly different numbers." | A one-sentence cell that repeats the setup-heading line above. Merge them. |

Counts: 25 blocking, 15 tell, 19 minor.

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Would offering the navigation program to every eligible patient going home from hospital raise
their average 30-day transition score (0 to 1), compared with offering it to no one? That is the
average treatment effect of the *offer*, whether or not patients completed the calls. Cells:
at-a-glance, plan, protocol-reading.

**Q2. What is the answer, with its uncertainty, in words a manager understands?**
After adjusting for four recorded patient characteristics, offering navigation to everyone would
raise the average score by about 0.16 on a 0-to-1 scale (about 16 points out of 100), with a 95%
interval of 0.147 to 0.168. The interval covers sampling variation only. In the simulation the true
value was 0.163. Cells: at-a-glance, estimate-reading, interpret. Caveat (B1): the page says the
real network's report must declare teams, which makes the interval wider, but it never gives a
team-declared interval for the score. So I can't give the manager the interval I'm told to report.

**Q3. Why is the simple comparison wrong here?**
Offered patients score 0.185 higher, more than the true 0.163, because staff offered navigation
more often to patients with higher `discharge_risk` (0.198 against -0.231), who score higher anyway.
`discharge_risk` drives both the offer and the score, which makes it a confounder. Cells:
data-reading, data output, plan.

**Q4. What must be true for the answer to be trusted, and which conditions can the data not check?**
- No unrecorded factor drove both the offer and the score (plan, at-a-glance, interpret).
- An offer means the same plan for everyone, which is consistency (interpret, identify output).
- One patient's offer doesn't change another's score, which is no interference (protocol-reading,
  interpret).
- Every kind of patient had a real chance of either option, which is positivity or overlap
  (identify-reading).
- The interval is valid in large samples when both models are reasonably accurate, and it treats
  patients as independent, which requires declaring teams when patients share them
  (estimate-reading, interpret).

The data can't check the first three. Only positivity can be partly checked (identify-reading,
interpret), and even that check can miss thin edges (assessment-reading). The sensitivity analysis
(sensitivity-reading) and E-value (evalue-reading) say how strong a missing confounder would need to
be, but don't check for one.

**Q5. Which lines would you change to run this on your own data?**
- data: replace `navigation_data(...)` with `pd.read_csv(...)`, set `covariates`, and drop every
  line that uses `truth`.
- protocol: build `cleverly.StudyProtocol(...)` with the ten fields.
- identify: change `outcome=`, `treatment=` and the `covariates` list.
- estimate: swap the learners, and set `q_bounds` to the outcome's known range. A binary outcome
  needs none. A continuous outcome with no range needs `CrossFitting(enabled=False)`.
- team-clusters: add `cluster=` with my grouping column.
- sensitivity: benchmark every recorded confounder.

Cells: data, protocol, identify, estimate, team-clusters, sensitivity (code comments). Not covered:
the `effect=` and `adjustment_scale=` values in bounded-truth and team-plasmode (B22), and which
team-clusters lines are only dataset dressing (B21).

**Q6. What should you not conclude from this page?**
- That the effect is causal if an unrecorded factor drove both the offer and the score (at-a-glance,
  plan, interpret).
- That the interval covers anything beyond sampling variation (interpret).
- That the program works for every team: about 46% of teams in the team data have a negative effect
  (interpret).
- That the effect is the effect of completing the calls; it is the effect of the offer (interpret,
  protocol-reading).
- That one simulated sample shows how the method performs in general (interpret).
- That the noise and subset checks can detect a missing confounder (refutation-reading).
- That the plasmode pass holds for the real truth (plasmode-reading).
- That the team stress test rules out a stronger team-level confounder (surface-reading).
- That the top-box effect is comparable with the score effect (team-clusters-heading).
- That the E-value is a bound on the bias (evalue-reading).

**Q7. Why not report the colleague's tighter in-sample interval, and what else must change with
shared teams?**
Boosted models fit their training rows closely, so their errors there look smaller than on new
patients, and TMLE builds the standard error from those errors. The standard error comes out at
about 0.73 of its proper size. Over 200 simulated repeats the in-sample interval missed the truth 47
times (about one in four) instead of the one in twenty a 95% interval should. Reusing the rows also
pulls the estimate slightly low. Cells: failure-mode-heading, failure-mode-reading, at-a-glance,
failure-mode Details.

With shared teams, declare the team column (`cluster="navigator_team"`). That keeps each team in one
fold, so a patient's predictions never come from models trained on teammates, and it computes the
standard error from team totals. Here that made the SE 1.54 times larger. With 10 to 39 teams the fit
gives a wider t-based interval, and with fewer than 10 a point estimate only. If team practice also
swayed who got the offer, declaring teams would not remove that bias. Cells: team-clusters-heading,
team-clusters-reading, team-clusters output, plan.

## 3. Structure

From the headings alone:

1. At a glance
2. The question
3. The data
4. Set up the analysis
5. Estimate the effect with out-of-fold predictions
6. Why predicting on the training rows misleads
7. Patients who share a navigator team
8. Check the fit
9. Try to break the result
10. What if a confounder is missing?
11. What we can and can't conclude
12. Go deeper: How we know the method works / Does the random fold split matter? / Test the method
    on outcomes with a known effect / A risk-ratio version of the confounder question / Simulate a
    hidden factor at the team level
13. Where to go next

I'd describe it as: answer, question, data, a fit done right, the same fit done wrong, the team
problem, checks, sensitivity, conclusion, extras. That order is sensible.

Headings that didn't predict their content:
- **Title**: it says "grouped patients" and "navigator teams" but not "out-of-fold" or
  "cross-fitting", which is half the page.
- **Set up the analysis**: it holds the protocol and the list of causal assumptions (identify). I
  expected data prep. The assumptions list is the most important thing here and has no heading of
  its own.
- **Patients who share a navigator team**: it doesn't warn that this switches to a different
  simulated dataset with a different outcome. That switch causes B1.
- **Does the random fold split matter?**: it also holds an unrelated sensitivity bound with default
  strengths (repeated-bounds).
- **Test the method on outcomes with a known effect**: it also holds the team plasmode check, whose
  intro cell has no heading, and a paragraph on checks the page doesn't run.
- **Try to break the result**: mostly predicts the content, but the checks don't really try to
  break anything, and the page reaches no pass or fail verdict.

At a glance: yes, it gave the answer (0.157, 95% CI 0.147 to 0.168, truth 0.163), the two traps
and the main assumption before any code. But it states the answer from the no-teams fit, and the
conclusion later says the real analysis must declare teams. So the "At a glance" answer is not the
one the page says to report (B1). Its "47 times instead of 12" is also ambiguous about the benchmark
(B23).

Flags by location:
- Prose: B1–B4, B6, B7, B9–B11, B14, B16, B18–B20, B23–B25; all tells except T12 (partly code);
  most minors.
- Code: B6 (comments), B21, B22, M7, M8, M11, M18, T12.
- Output: B5, B8, B12, B13, B15, B17, M9, M16.

Grouped repeats: digit-by-digit restating (T1–T6, 8 cells); caveats (T7, 7 cells, plus T8 four
times); "X, not Y" (T9, 9 instances); unread output lines (B8, B12, B13, B15, B17, 5 cells);
undefined "weights" (B10, 2 cells); internal probe paths (M14, 4 Details blocks).

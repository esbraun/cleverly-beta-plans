# Reader review: refutation.md (persona: data scientist, first cleverly use)

## 1. Flags

**Blocking**

1. The example fit: "Both models are fitted on every row (`cross_fit=False`), as a continuous outcome with no fixed range requires." I don't know what cross-fitting is or why a continuous outcome would need it off. Cross-fitting is only defined under Go deeper > Use the report in code ("splits the rows into folds..."). I can't tell whether my own result's setting matters for these checks.
2. Read the report: "`mean std. error / refit SD` ... near 1 the two agree ... rerun with more (`n_replicates=200`) before you read a low value". The value here is 0.660. Is that low? The page never says what a low value would mean (are my standard errors too small?) or what I should do if it stays low after 200 refits.
3. Read the report: "A placebo mean far from 0, or a spread ratio far from 1, each with a small p-value, would point to a problem in the analysis." There is no next step. Should I change learners, check overlap, or stop? I also don't know what "far" means without a cutoff.
4. Count the refits before a long test: the output column `candidate fits` is never explained, and "model fits" vs "candidate fits" carry the same numbers. The text also uses "the generated outcomes" before the next section defines them.
5. Check against a known answer: "set ... the noise near your outcome's leftover spread, with `noise=GaussianNoise(standard_deviation=...)`". I have to change this line for my data, but "leftover spread" isn't defined (residual SD of the outcome model?) and nothing says how to get it from my result. The example also uses effect=0.5 while the advice is to "set `effect` near your estimate" (1.29).
6. Which simulated outcome fits your data: "A declared range (`q_bounds`) ... which you pass when you fit". No call shows how to pass it. The sentence "a cross-fitted TMLE fit of a continuous outcome must have one" and `result.method.targeting.q_bounds` are library vocabulary ("targeting") with no plain meaning.
7. Which simulated outcome fits your data: "reads the bias only, because a nonzero effect then differs from row to row". This doesn't say why an effect that varies by row stops the SE ratio and coverage from being read. Even the Go deeper section only states the rule.
8. Go deeper > More on measurement error: "`measurement_error_rule=EmpiricalInclusionRule()` adds a tail probability to the report". A tail probability of what, against what? This is unreadable even for someone who chose to go there. "Plain bootstrap inference does not add measurement error." is an orphan sentence.
9. Go deeper > Which fits take a generated outcome: the table piles up undefined terms ("regimes", "working-model coefficients", "incremental estimate", "fixed regimen", "`n_folds=1`", "hazard declarations", "structural nested mean model"). Even an opt-in reader can't parse it.

**Tell**

10. Repeated defensive caveats: "It has no p-value or cutoff", "Neither has a fixed cutoff", "the report gives no pass or fail", "no study sets a threshold for either", plus `no pass or fail` again and again in the prose.
11. Abstract vocabulary: "reading" and "reads", as in "Each test reads up to three numbers", "reads the bias only", "reads all three for every estimate", "keep their descriptive numbers".
12. Output restated: Test a control outcome: "The estimate of 0.11 has a z statistic of 0.78 (p-value 0.43)". The conclusion needs one number, not three. The noise-column bullet in Read the report does the same (0.004 and 0.07).
13. Narration: All three numbers on a yes-or-no outcome: "The summary then lists the bias, the SE ratio and the coverage, each against its band." It narrates output that isn't shown.
14. Backticks on every token: Go deeper sections (Placebo and noise options, A later treatment as a control, Every test and argument). Main sections are moderate.
15. Stacked qualifiers: the Which fits table cell "Bias only where the quantity varies across rows, as with the default logit link, or on a fit that reports no interval".

**Minor**

16. Run the default checks: "(`estimand=` names another estimate, by its row name in the fit's summary.)" "Estimand" is jargon. The `cleverly.validation.refute(result, ...)` aside distracts on the main path.
17. Run the default checks: "1 for a ratio, which the test reads as 0 on the log scale". This is fine but not needed for an ATE.
18. Read the report: the header says "Result: no pass or fail" while the first line says "All three tests look healthy". The explanation comes a paragraph later, so put the reason closer.
19. Read the report: "SD about 0.08448" is overprecise in the output.
20. Read the report: "a simulation study or an exact reference backs that test for this kind of fit" is insider phrasing for why there is no verdict.
21. Check against a known answer: `plasmode` is never glossed as a word. `dummy_outcome` and `plasmode` have no code.
22. Test a control outcome: "a bad control". What makes a control bad?
23. Check stability under measurement error: "the interval of the fit runs from 1.03 to 1.54" doesn't appear in any output on the page.
24. Go deeper > Estimates with no no-effect value: "`assess()`" and "`Not run`" are unexplained.
25. Go deeper > A later treatment as a control: "node `future_treatment_node + 1`" is hard to follow.

## 2. Quiz answers

**Q1.** Does the analysis behind my estimate return known answers on data like mine? The page tests that by changing the problem so the right answer is known, refitting, and comparing (Try to break the result: "changes the problem so that the right answer is known in advance ... checks the estimate against that answer"; "Passing these tests says that the analysis returns known answers on data like yours").

**Q2.** "When we shuffled who got the program, the method found no effect, as it should (average -0.03, p = 0.55). Adding a random noise variable barely moved the estimate (0.004 standard errors). Refitting on 70% subsamples, the estimates varied about as much as our standard error predicts (ratio 0.87, p = 0.48). So the software and the uncertainty estimate behave correctly here. The tool gives no formal pass/fail for this kind of fit, so this is our reading of the numbers." Sources: Read the report bullets, "so the standard error is about the right size", "Here none does, so each prints `no pass or fail`". The page has no plain-words summary for a manager, so I assembled one from the bullets.

**Q3.** The checks can't show that no confounder is missing (Try to break the result: "A refutation cannot show that no confounder is missing ... not that your estimate is causal"). The placebo "says nothing about confounding in your data". A simulated-outcome pass "holds only for the simulated outcome you declared, which is not your real outcome" (Check against a known answer). A zero negative-control estimate "does not prove that nothing is missing".

**Q4.** Rows must be independent unless dependence is declared as clusters. The checks "cannot detect rows that depend on each other when you have not declared it" (intro). A negative control must be unaffected by the treatment yet share the confounding (Test a control outcome). The simulated outcome must match the outcome's kind (Which simulated outcome fits your data). What they can't detect: undeclared dependence and missing confounders (intro). Partly supported: the "must be true" conditions are scattered and never gathered in one place.

**Q5.** Skip the example block and put my result in place of `ate_result` (The example fit: "use your result, with its own settings, in place of `ate_result`"). Then change these lines:
- the `effect=` and `noise=` in the simulated outcome (Check against a known answer), choosing the class from the table;
- the `control` array (Test a control outcome);
- `variables=` and the noise size (Check stability under measurement error: "Name your own covariates in `variables=`").

Gap: no hint on how to compute the noise SD (flag 5).

**Q6.** Don't conclude that the estimate is causal or that no confounder is missing (intro; placebo bullet: "it says nothing about confounding in your data"). Here, don't claim a formal "pass" either, because the result column says "no pass or fail" (Read the report).

**Q7.** With the default logit link of `BernoulliAdjustmentOutcome`, a nonzero effect varies from row to row. The SE ratio and coverage print only when the estimated quantity is the same at every row, so only bias prints (Which simulated outcome fits your data; Go deeper > All three numbers on a yes-or-no outcome). To get all three, use `link="identity"` with values that keep every row's chance between 0 and 1, or use `plasmode`, which "reads all three for every estimate on a fit that reports an interval". The page states the rule but never the reason behind it (flag 7).

## 3. Structure from headings

Try to break the result > The example fit > Run the default checks > Read the report > Count the refits before a long test > Check against a known answer > Which simulated outcome fits your data > Test a control outcome the treatment cannot affect > Check stability under measurement error > Go deeper (Use the report in code; Estimates with no no-effect value; All three numbers on a yes-or-no outcome; Which fits take a generated outcome; Placebo and noise options; A later treatment as a control; Stability on bootstrap samples; More on measurement error; Save the draws as they finish; Refute a sample of a large fit; Every test and argument).

From these I predicted: what refutation is, an example, the default checks and how to read them, cost, simulated-outcome checks, a negative control, measurement error, then reference. That prediction mostly held.

Headings that did not predict their content:
- **Check against a known answer.** The intro says every test checks against a known answer, so this heading doesn't separate this section from the rest. The section is about replacing the outcome with a simulated one.
- **Try to break the result.** The page tests the analysis, not the result. It says so itself ("not that your estimate is causal").
- **Which simulated outcome fits your data.** It also defines `q_bounds` and gives the yes/no "bias only" rule, which a reader wouldn't expect from this heading.
- **Use the report in code.** It also covers seeds and `seed_spread`, which explains cross-fitted refits.
- **Estimates with no no-effect value.** The double negative is hard to parse. It's really about estimates (levels) where the placebo can't run.
- **Count the refits before a long test.** It predicts the section, but it comes before any long test has been introduced.

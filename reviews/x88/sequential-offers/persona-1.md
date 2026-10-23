# Reader review: sequential-offers.ipynb (persona 1)

Persona: a data scientist with five years of Python, pandas and scikit-learn, no formal causal
inference, has never used cleverly, must explain a program's effect from observational data to a
manager by tomorrow.

## Part 1. Flags

Location key: P = prose, C = code (including comments), O = output.

### Blocking

| # | cell | loc | quoted text | why it blocks me |
| --- | --- | --- | --- | --- |
| B1 | plan | P | "A discount sent to an engaged customer lowers the later order ($D$ counts these)" and the `D` node in the graph | `D` is not in the variable list above the graph. "Counts" suggests a tally, the graph draws it as a cause. I cannot tell if `D` is a column, an unobserved node, or just a label for an interaction. The Details row ("a direct offer path; engagement modifies the discount effect") helps only if I open it. |
| B2 | plan / Details | P | "`L_4` to `Y` ... a mediator after the last send, which the data do not record" | The graph draws `L_4` like the recorded `L_1..L_3`, and the main text says `U` is "the unrecorded cause". Now `L_4` is unrecorded too, and "mediator" is not defined. I cannot tell if an unrecorded `L_4` is a problem. Main text never says. |
| B3 | protocol (O), Details of plan | O / P | "Tracking-consent withdrawal before week 4 censors the customer. The strategy is hypothetical" | "Censor" and "hypothetical strategy" are never defined in the main text. "Censoring" appears only in a collapsed Details table. The protocol-reading paraphrases the idea ("the order they would have placed had tracking continued") but never connects it to the word the output prints. |
| B4 | protocol, identify, ltmle | O | "causal study protocol: schema 1; 91f189a988d70fec", "assigned arms, win_back: 6e5d6c23174182a2", "data 4ff95105cdca0278 \| folds 738358eab9007cbb" | Hashes with no meaning given at the point they appear. The ltmle-reading eventually says "IDs for the data and code version, needed only to reproduce the fit", but the protocol cell's "each result carries an ID" does not say which string is the ID or what I do with it. Grouped: 4 instances. |
| B5 | identify | C | `each_node(...)`, `rule_kind="known"`, `from cleverly.datasets import OFFER_WEEKS, win_back, win_back_then_ship` | To write my own rule I need to know what `win_back` looks like (input, return type) and what `rule_kind="known"` means and its alternatives. The page imports the rule from the dataset module and never shows it. I can only infer from the association cell that it takes a 0/1 array and returns offer labels. |
| B6 | identify (O), identify-reading | O | "each observed history equals the potential history under its realized regimen", "at every node", "remaining under observation" | "Potential history", "realized regimen" and "node" are not given plain meanings. The reading translates consistency and exchangeability well, but "node" is used again later (`noise_nodes=True`, `each_node`) without definition. |
| B7 | ltmle (P) vs ltmle Details | P | "the estimate stays on target in large samples if either the outcome models or the consent model is right; the interval needs both to be reasonably accurate" vs Details: "The outcome models are wrong" | Main text says the interval needs both models to be reasonably accurate. The Details then say the outcome models here are wrong, yet the intervals cover. I cannot tell whether I may trust the intervals I just reported, or what "reasonably accurate" means for a model that is "wrong". This is the main number for my manager. |
| B8 | ltmle | P / C | "`CrossFitting(enabled=False)`: these simple models are fitted on all rows, without out-of-fold predictions." | Tells me what the setting does, not when I should turn it on. For my own data with, say, gradient boosting, should I enable it? Code comment says only "swap in your learners". |
| B9 | ltmle (O), ltmle-reading | O / P | "`support` ... experimental: No registered study covers this configuration. Nearest row: G01 (canonical-ltmle), differing on treatment, qualifiers." | The reading says no validation study covers this setup, but not what that means for me: can I quote the numbers to my manager, and with what caveat? "Registered", "G01", "qualifiers" have no meaning given. |
| B10 | ltmle (O) | O | "regimens: ... win_back=(d:d@1/d:d@2/d:d@3)" and "a 'd' is a rule d_t(H_t) read off [W, L_1, ..., L_t]; its followers are a covariate-dependent set" | Notation from the Details graph (`H_t` never defined anywhere). The reading's blanket "the other lines record the settings" does not cover it; I do not know if I must check it. |
| B11 | ltmle (O) | O | "g_bounds: fixed [0.01, 1] on each cumulative treatment-and-censoring probability (package default; R ltmle-compatible heuristic -- inspect truncation diagnostics)" | The cap is explained only two sections later ("caps every weight at 100") and the link between 0.01 and 100 is only in a collapsed Details at the very end of Check the fit. I am told to "inspect truncation diagnostics" but not where. Not told whether I should change the cap for my data. |
| B12 | ltmle (O) | O | "simultaneous 95% bands (multiplier bootstrap, critical value 2.411 vs 1.960 pointwise) [experimental]" | The reading explains when to quote bands, good. But "[experimental]" on the bands, "multiplier bootstrap" and "pointwise" get no meaning. If the bands are experimental, can I quote them, as the reading tells me to? |
| B13 | data, deployment | O / C | `full_price` 1.0 on all three rows of customer 0; the explanation "The week-4 order repeats on every row" appears only in the deployment cell near the end | To prepare my own long table I need to know where the outcome goes: every row, the last row only? The data-reading does not say. It also does not say that rows stop after a customer withdraws (57154 rows, not 60000), which I need to format my data. |
| B14 | data, ltmle, identify | P / C | "ate_regimen", "ey_regimen", `psi` | "ate" and "ey" are never expanded (average treatment effect, expected Y). The data-reading gives their content but not the abbreviation. `estimate.psi` appears in code with `psi` only defined as $\psi_d$ in a collapsed Details. |
| B15 | identify (C), ltmle intro | C | "Without logged probabilities, leave out treatment_probabilities and pass a treatment_learner to ModelSpec." | My data are observational, with no logged probabilities. The page builds every claim on the known probabilities ("randomization covers the offers", "needs only one of the other two pieces", positivity "holds for the offers"). It never says what changes when I fit a treatment model: which assumption I lose, whether the either-or protection still holds, and what extra check I need. |
| B16 | refutation, refutation-reading | P / O | "`bootstrap_stability` refits on customers drawn with replacement." and "so here you judge the numbers" | Every other check states what to expect; this one does not. "You judge the numbers" gives no rule for what a bad number looks like, e.g. a placebo `t` beyond 2 or a scatter ratio far from 1. The printed `t = -0.5872` and `rho = 0.9313` are never read out in words. |
| B17 | refute | C | `noise_nodes=True` | Unexplained argument; I would not know whether to keep it on my data. |
| B18 | assessment | O | "checks that need attention: none" | I am not told what checks `assess()` runs, so "none need attention" carries no information I can repeat to my manager. |
| B19 | sensitivity-reading | P | "That shows how much this one recorded cause matters. It is a comparison, not a bound" | The page never states a conclusion in plain words: is a move of 0.24 standard errors reassuring? The reading stops at "only someone who knows why customers withdraw tracking can judge", which leaves me no sentence to report. |

### Tell

| # | cell | loc | quoted text | tells-table row |
| --- | --- | --- | --- | --- |
| T1 | at-a-glance, plan, identify-reading, assessment-reading, refutation intro, sensitivity, interpret | P | "which the data cannot check" / "the consent half needs judgment" / "nothing here can see an unrecorded cause of consent loss" / "None of them can detect a missing cause of consent loss" / "none of which the data can check" | repeated defensive caveats (about 7 instances of the same consent caveat) |
| T2 | data-reading | P | "The true week-4 share (`ey_regimen`) is 0.5275 with no offers, 0.4596 ..., 0.5865 ..., 0.5997 ..., and 0.6268 ..." | output restated digit by digit |
| T3 | ltmle-reading | P | "Win-back gains 0.0754 (95% interval 0.0353 to 0.1154), win-back then ship 0.0820, and free shipping 0.0569, while a weekly discount changes it by -0.0878" | output restated digit by digit (and to four decimals, while At a glance uses three) |
| T4 | ltmle-reading | P | "The answer is in the top table, one row per policy against no offers." | narration of the page |
| T5 | ltmle intro, refutation intro | P | bullets headed "`outcome_learner` and `pseudo_learner`:", "`placebo` swaps...", "`subset` refits..." | bold (here code-formatted) lead-in labels |
| T6 | sensitivity Details | P | "a per-period latent law", "one time-fixed latent variable", "roadmap F16", "roadmap F13" | abstract vocabulary ("law"), internal roadmap codes |
| T7 | ltmle (O) | O | "cross-fitting: none -- nuisances fitted in sample", "heuristic -- inspect truncation diagnostics" | spaced double hyphens (in library output) |
| T8 | ltmle Details, failure-mode Details, association Details, blind-outcome Details | P | "A simulation we ran for this page (script ...), seeds 1000 to 1099" repeated four times | the same template repeated; say once where the 100-draw study lives |

### Minor

| # | cell | loc | quoted text | note |
| --- | --- | --- | --- | --- |
| M1 | plan Details | P | "competing event", "identifies", "sequential exchangeability and positivity" | dense, but in Details, so acceptable; "identifies" is library vocabulary |
| M2 | setup | C | `pd.set_option(...)` | harmless, but why it is there is not said |
| M3 | association | C | `from cleverly.datasets import OFFER_PLANS` and `rule(engaged)` | `OFFER_PLANS` not described; local name `rule` later shadowed by the `rule()` function in the identify cell |
| M4 | association-heading | P | "then makes a quick analysis's comparison" | awkward phrasing |
| M5 | association-reading | P | crude discount -0.110 vs truth -0.068 | the reading explains the bias for win-back but not why the discount comparison is too negative (its followers' engagement 0.404) |
| M6 | identify | C | `effect.summary(protocol="fingerprint")` | argument not explained |
| M7 | identify-reading | P | "Sequential positivity, here called overlap" | "overlap" is introduced and not used again |
| M8 | ltmle Details | P | "The interval comes from how much each customer moves the estimate." | hint of influence functions; fine but vague |
| M9 | assessment | O / P | "calibration slope 1.003" | what a good slope is gets said only indirectly ("sit at 1"); `kish_ratio` variable name unexplained |
| M10 | assessment-reading | P | "a never-engaged customer with low tenure" | claim not visible in any output |
| M11 | failure-mode | P | paired intervals for three pairs | no word on whether several pairwise comparisons need the wider, simultaneous treatment the vs-none bands got |
| M12 | blind-outcome-heading | P | "because its interval needs `GLM` outcome models" | GLM not expanded, and why a dummy model blocks it is not said |
| M13 | refutation Details | P | "negative-control outcome", "future-treatment check", "plasmode" | jargon in Details; acceptable |
| M14 | sensitivity | P | "`cleverly` has no bound on a missing confounder" | "bound" in this sense is undefined |

Counts: 19 blocking, 8 tell, 14 minor.

## Part 2. Quiz

**Q1. What decision or question does this analysis answer?**
Which three-week weekly-offer plan (none, weekly discount, weekly free shipping, win-back,
win-back then ship) leaves the most customers placing a full-price order in week 4, each compared
with sending nothing. (cells: at-a-glance, plan)

**Q2. The answer, with uncertainty, for a manager.**
Win-back (discount only to customers who are not engaged) raises the share of customers placing a
full-price week-4 order by about 7.5 points over sending nothing, between 3.5 and 11.5 points with
95% confidence, about 7 or 8 more orders per 100 customers. A discount every week lowers it by
about 9 points (3 to 15). Win-back beats the weekly discount by about 16 points (11 to 22). We
cannot tell win-back apart from weekly free shipping or from win-back then ship, so no single best
policy is named. (cells: at-a-glance, ltmle-reading, failure-mode-reading, interpret)

**Q3. Why is the simple comparison wrong?**
Engagement is affected by earlier offers and also drives later offers and the order, so it is
both a result and a confounder. Customers who happened to get no offer for three weeks were more
often engaged (0.646 vs 0.562) and engaged customers order more, which flatters the no-offer
group. The simple comparison also uses only customers still tracked, and engaged customers keep
consent more often, so it is a selected group. It puts win-back at 0.049 against a true 0.072.
(cells: plan, association, association-reading)

**Q4. What must be true, and what can the data not check?**
Consistency (each offer is the same declared code), no interference (one customer's offers do not
change another's order), sequential exchangeability (each week, given the record so far, nothing
unrecorded drives both offer or consent loss and the order), and positivity (every customer had a
real chance of the policy's offers and of staying tracked). The offer half of exchangeability is
covered by randomization, and positivity can be inspected through weights. The data cannot check
that consent loss depends only on engagement and tenure, nor consistency or no interference.
(cells: identify-reading, assessment-reading, interpret, at-a-glance)

**Q5. Which lines would I change for my own data?**
The `make_sequential_offers(...)` line in the data cell (load my long table, and drop every line
using `truth`, including `against_truth`, `true_vs_none`, and truth columns); the protocol fields
in the protocol cell; `LOGGED` and the column names in `offers_design` (identify cell), or drop
`treatment_probabilities` and add a `treatment_learner`; the policies in `plans` and the rule
functions; the learners in the ltmle cell; the dropped cause in the sensitivity cell. (cells:
data, protocol, identify, ltmle, sensitivity) I could not write my own rule function with
confidence, since `win_back` is never shown (B5).

**Q6. What should I not conclude?**
That win-back is the best policy (it cannot be ranked against free shipping or win-back then
ship); that the result carries over to another campaign or real customers (one simulated sample);
that the method is shown to work in general; that the consent assumption is verified (the
sensitivity check is a comparison, not a bound). (cells: at-a-glance, interpret,
failure-mode-reading, sensitivity-reading)

**Q7. Win-back vs free shipping: why not subtract and use sqrt(se_a^2 + se_b^2)?**
Both effects are estimated on the same customers and share the same no-offer group, so their
errors move together, as in a paired t-test. The unpaired formula treats them as independent and
overstates the standard error (0.035 against a paired 0.026 here), giving an interval that is too
wide. `result.contrast(...)` computes the paired standard error. With the paired calculation,
win-back minus free shipping is 0.018, interval -0.032 to 0.069, which includes zero, so the data
cannot rank the two. (cells: failure-mode-heading, failure-mode, failure-mode-reading,
at-a-glance)

## Part 3. Structure

From the headings alone I would describe the page as: a summary (At a glance), the question,
the data, why the naive comparison fails, setup, the main estimate, pairwise comparison, fit
checks, robustness checks, a consent-loss sensitivity check, conclusions, then optional deeper
material (validation evidence, what known probabilities buy, a pilot dry run) and links.

Headings that did not predict their content:

- "The data" opens with an import cell and a library version print before any data.
- "Set up the analysis" hides three distinct things: a study description (`StudyProtocol`), the
  column mapping and policy definitions, and the list of assumptions (`identify`). The second and
  third have no heading of their own, so the assumption listing, which is central, is hard to find.
- "Check the fit" is about weights and how many customers back each policy, plus the consent
  model; I expected checks of how well the outcome models predict.
- "What the logged offer probabilities buy you" is really a demonstration of LTMLE against
  g-computation with a deliberately useless outcome model; the heading predicts the theme but not
  the experiment.
- "Comparing two policies on the same customers" is fine, though its cell id is "failure-mode".

At a glance: yes, it gave me the answer, with intervals and a plain per-100 reading, plus the
main caveat and the fact that the data are simulated, all before any code. It is the strongest
part of the page.

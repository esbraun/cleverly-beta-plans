# Persona 5 review: sequential-offers.ipynb

Reader: a data scientist with five years of Python, pandas and scikit-learn, no formal causal
inference training, and a manager briefing due tomorrow.

Counts: 1 blocking, 2 tells, 9 minor.

## 1. Flags

### Blocking

- **sensitivity / sensitivity-reading (prose)**. The cell says "`cleverly` has no bound on a hidden
  cause of withdrawal ... so the code drops `engaged`, a real cause of withdrawal here, and refits".
  The reading then says "The move describes engagement only. The move is not a bound". I can't tell
  what this step tells me about the assumption it is meant to probe, which is a *hidden* cause of
  withdrawal. The missing step is something like "a hidden cause about as strong as engagement would
  move the estimate by roughly this much". Without it I can't turn the 0.24-SE move into a sentence
  for my manager. All I can say is "we dropped a real variable and it hardly mattered", and I don't
  know whether that should make me more or less confident. The step's purpose is unclear, and so is
  the conclusion to draw from it.

### Tells

- **sensitivity-reading (prose): runs of one-idea sentences, with an "X, not Y" contrast.** "So
  engagement shifts these effects little once tenure is kept. The move describes engagement only.
  The move is not a bound: ..." These are three short sentences that circle one idea and repeat
  "The move" twice. Join them into one sentence that also says what the check does show (see the
  blocking flag).
- **At a glance (prose): stacked qualifiers in the main reading.** "(95% confidence interval 0.035
  to 0.115, which covers sampling variation and assumes a correct model of who withdraws)". A
  parenthesis inside the headline number holds both the interval and two conditions. The withdrawal
  caveat also has its own paragraph directly below, so the parenthetical could keep just the
  interval.

### Minor

- **Repeated caveat about a hidden cause of withdrawal (prose; grouped).** It appears in At a
  glance ("which the data cannot check"), plan ("The missing $U$ is the key assumption"),
  identify-reading ("the consent half needs judgment"), refutation-heading ("None of them can
  detect a hidden cause of withdrawal"), sensitivity-reading and interpret. Each instance has a
  local reason, but six is a lot. The refutation-heading and identify-reading instances could be
  shorter.
- **plan (prose).** "The missing $U$ is the key assumption" reads at first as "U is missing from
  the data". It means the *absence* of U is assumed. "Assuming no such $U$" would be clearer.
- **plan (prose/graph).** $D$ is "built into the simulation, not a column". The page doesn't say
  whether the analysis loses anything by not seeing $D$. I inferred that $D$ is determined by
  earlier offers and engagement, which the analysis adjusts for, but the page never says so.
- **protocol / identify / ltmle (output; grouped).** The line "causal study protocol: schema 1;
  91f189a988d70fec" appears three times and is never explained. In ltmle the catch-all "remaining
  lines matter only for reproducing the fit" covers it. In protocol and identify nothing does.
- **ltmle (code).** The comment on `pseudo_learner=LinearRegression()`, "earlier weeks, whose
  targets are predictions", took me a second to read. I only understood why it is a regression and
  not a classifier because the targets are predicted probabilities.
- **ltmle (output).** "multiplier bootstrap" in the simultaneous-bands header has no plain meaning.
  The reading explains what the bands are for, which is enough to use them.
- **ltmle-reading (prose).** "Here the outcome models are simple and miss part of the truth". I
  only know this because the data are simulated, and the evidence is in a Details block. The page
  doesn't say how I would judge this on my own data.
- **refute (output).** The `expectation` value "scatter ~ 0.01339" and the line "random_common_cause:
  paired shift in standard errors = -0.0125" get no direct reading. The prose says the subset refits
  "spread about as much as predicted", but it never says that 0.01339 *is* the predicted spread.
- **plan Details (prose).** $\psi_d$, "sequential exchangeability", "positivity" and "mediator"
  appear without definitions. They are in a collapsed block and are defined later in
  identify-reading, so this only slowed me down.

## 2. Quiz

**Q1. What decision does this analysis answer?** Which of five three-week offer policies (none,
weekly discount, weekly free shipping, win-back, win-back then ship) would leave the most active
subscribers placing a full-price order in week 4, if all stayed tracked. Each policy is compared
with sending nothing. Cells: At a glance, plan.

**Q2. The answer, with its uncertainty.** Win-back, which gives a discount only to customers who
aren't engaged, raises the week-4 full-price share by about 7.5 points over sending nothing (95%
interval 3.5 to 11.5 points), so roughly 7 or 8 more customers in 100. A discount every week lowers
it by about 9 points (interval 3 to 15 points lower), and win-back beats it by about 16 points
(11 to 22). The data can't tell win-back apart from free shipping every week or from win-back then
ship, so no single best policy can be named. Cells: At a glance, ltmle-reading,
failure-mode-reading, interpret.

**Q3. Why is the simple comparison wrong?** Engagement drives which offer a customer gets and also
whether they order. The week-1 offer also changes later engagement. A single regression therefore
either blocks part of the earlier offer's effect (if it adjusts for engagement) or leaves the later
offer confounded (if it doesn't). Engaged customers also keep tracking consent more often, so the
customers still seen in week 4 are a selected group. In this data, customers who happened to get no
offer in all three weeks were more often engaged (0.646 against 0.562). That flatters the no-offer
group, so the simple comparison puts win-back at 0.049 when the truth is 0.072. Cells: plan,
association-reading.

**Q4. What must be true, and what can't the data check?**
- Consistency: each offer is one declared code.
- No interference: one customer's offers don't change another's order.
- Sequential exchangeability: given the record so far, nothing unrecorded drives both the offer or
  the consent loss and the order. Randomization covers the offers; the consent part needs judgment.
- Positivity: everyone has a real chance of each policy's offer and of staying tracked.
- The consent model is right, since the outcome models are simple here.

The data can't check the hidden-cause-of-withdrawal, declared-code, or no-spillover assumptions.
The consent checks can't confirm the consent model either. Cells: identify-reading,
ltmle (prose), interpret, assessment-reading.

**Q5. Lines to change for my own data.**
- data cell: replace `make_sequential_offers` with loading my long table, and drop every `truth`
  line.
- protocol cell: fill in the ten `StudyProtocol` fields shown in the comment.
- identify cell:
  - `LOGGED` maps offers to logged-probability columns. Without logged probabilities, drop
    `treatment_probabilities` and pass a `treatment_learner`.
  - Change the column names in `offers_design`.
  - Set `OFFER_WEEKS` and `plans`, writing my own rule functions in place of `win_back`.
- ltmle cell: swap in my own learners, with `CrossFitting(n_folds=5)` if they are flexible.
- association cell: `OFFER_PLANS` becomes a dict of my policy rules.
- sensitivity cell: drop each recorded cause of consent loss in turn.

Cells: data, protocol, identify, ltmle, association, sensitivity (code comments).

**Q6. What not to conclude.**
- This is one simulated sample with a known answer, so it says nothing about real customers or
  about how the method performs in general.
- Don't claim win-back is better than free shipping or than win-back then ship.
- The sensitivity check is not a bound.
- A pilot that agrees with the estimate doesn't prove the assumptions.
- Free shipping's gain over nothing is the least certain: its simultaneous band includes zero.

Cells: interpret, failure-mode-reading, sensitivity-reading, deployment-reading, ltmle-reading.

**Q7. Is win-back better than free shipping?** No. Subtract the two effects with
`result.contrast(...)`, which accounts for the fact that both effects use the same customers and
the same no-offer group, like a paired t-test. The paired difference is 0.018 (interval -0.032 to
0.069), which includes zero, so the data can't rank the two. Treating the effects as independent
gives a standard error of 0.035 instead of 0.026, which makes me too cautious: the interval comes
out too wide. That happens because the shared noise partly cancels when you subtract, and the
independent formula ignores this. Cells: failure-mode-heading, failure-mode, failure-mode-reading.

## 3. Structure

From the headings alone:

1. At a glance
2. The question
3. Setup
4. The data
5. Why a simple comparison misleads
6. Write down the study design
7. Columns, policies, and what must hold
8. Estimate each policy's effect
9. Comparing two policies on the same customers
10. Check the weights and the consent model
11. Try to break the result
12. What if customers who withdraw consent differ?
13. What we can and can't conclude
14. Go deeper, with three subsections:
    - How we know the method works
    - When the outcome models are useless
    - A dry run on fresh simulated customers
15. Where to go next

The order is question, data, naive answer, setup, estimate, compare, diagnostics, robustness,
conclusion, then extras.

Headings that did not predict their content:
- "What if customers who withdraw consent differ?" promises a probe of a hidden difference. The
  section actually drops a *recorded* variable and declines to say what that implies (see the
  blocking flag).
- "When the outcome models are useless" is slightly opaque before reading. It turns out to be a
  deliberate-failure demonstration comparing LTMLE with g-computation.

Every other heading predicted its content.

**Did "At a glance" give the answer before any code? Yes.** It gives the policy question, the
headline effect with its interval in "per 100 customers" terms, the losing policy, the pairs the
data can't separate, the main untestable assumption, and the fact that the data are simulated. My
only complaint is the stacked parenthetical on the headline interval.

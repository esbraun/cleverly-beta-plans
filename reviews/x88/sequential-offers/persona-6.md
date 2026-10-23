# Persona 6 review: sequential-offers.ipynb

Reader: a data scientist with five years of Python, pandas and scikit-learn. No formal causal
inference and no cleverly. I have to explain to my manager by tomorrow whether a program worked.

Overall: I could brief my manager from "At a glance" alone, and the rest of the page mostly
explained each step before or right after its code. Most of the jargon gets a plain gloss where
it first appears (confounder, censors, positivity, exchangeability, nuisances, node, LTMLE,
effective sample size, calibration slope, Monte Carlo standard error, E-value, plasmode, GLM).
The flags below are mostly small.

Counts: **1 blocking, 2 tells (grouped), 13 minor.**

## 1. Flags

### Blocking

B1. **association (code)**: the simple-comparison code hard-codes the simulation's weeks and
columns: `for week in (1, 2, 3)`, `wide[("consent", 3)] == 1`, `kept[("full_price", 1)]`,
`("engaged", 1)`, and the `week_one` / `week_two` merge. The only hint for my own data is the
`OFFER_PLANS` comment. I would want to run this naive comparison on my own data to show my
manager why the simple answer is wrong, and nothing says that these lines change with the number
of weeks and the column names. The `support["time"] == 3` line in **assessment (code)** is the
same problem in a smaller form (see M10).

### Tells

T1. **Repeated defensive caveat** (prose, several cells, one group). The caveat that "nothing
unrecorded drives both withdrawal and the order, and the data cannot check it" appears in
**at a glance** (para 3), **plan** ("The key assumption is that $U$ does not exist"),
**identify-reading** ("the consent half needs judgment"), **refutation-heading** ("None of them
can detect a hidden cause of withdrawal"), **sensitivity-reading**, and **interpret**. Each
instance adds a little, and it is the page's main caveat, so this is mild. Still, by the
refutation section I was skimming past it. Keeping it in At a glance, the sensitivity section,
and the conclusion would be enough.

T2. **Output restated number by number** (prose, 2 instances).
- **sensitivity-reading**: "moves the discount effect from -0.088 to -0.095 and the shipping
  effect from 0.057 to 0.054, a quarter of a standard error or less". The number that carries the
  point is the quarter of a standard error, and the four estimates are already in the table.
- **deployment-reading**: "The pilot's share is 0.609 and the estimate is 0.596, a difference of
  -0.0135, or -0.95 standard errors". The -0.95 carries it, and the other three numbers are
  printed directly above.

### Minor

M1. **at a glance (prose)**: "if all of them stayed tracked". "Tracked" is used before the third
paragraph says it means keeping tracking consent. That is two paragraphs later, but it slowed me
down on first read.

M2. **at a glance / plan (prose)**: "engaged" is only ever "a score". The page never says what it
measures (opens, visits, recent orders). That's fine for simulated data, but I would have to
explain it to my manager.

M3. **plan (prose)**: "$D$ the number of discounts sent to engaged customers so far (built into
the simulation, not a column)". I read the graph as a picture of this simulation, and the page
never says whether I would draw my own graph for my data. Small.

M4. **plan (prose)**: "Engagement is the trap." This is a punchy opener that the next sentence
explains anyway.

M5. **association-heading (prose)**: "Three arrows of the graph show up directly in the data."
The page names the three arrows only after the output, in association-reading, so I read the
first part of the code without knowing what it was checking.

M6. **protocol / identify (code + output)**: `summary(protocol="fingerprint")` and the output line
`causal study protocol: schema 1; 91f189a988d70fec` are never read. I guessed it is an ID for the
study description.

M7. **ltmle (output)**: the `p-value` column gets no reading. Nor do `multiplier bootstrap`,
`known factors (declared, no learner)`, or the `assigned arms` hashes. The reading's "The
remaining lines matter only for reproducing the fit" covers most of these, but I would have liked
one word on what the p-value tests (that the policy's effect against no offers is zero, I assume).

M8. **ltmle-reading (prose)**: "`experimental` ... Mention the label when you report the numbers."
I understand what the label means, but not how much it should lower my confidence, or what to say
to a manager beyond "not covered by a validation study".

M9. **ltmle (code)**: `pseudo_learner=LinearRegression()  # earlier weeks, whose targets are
predictions`. The page doesn't say why I'd use a plain linear regression on targets that are
probabilities, or whether I should change it.

M10. **assessment (code)** and **deployment (code)**: `support["time"] == 3` and
`pilot["week"] == 3` hard-code the last week. The deployment comment explains its line, but the
assessment line has no hint.

M11. **refutation-heading (prose)**: "random offers that follow the week-to-week pattern of the
logged ones but ignore the customer". I couldn't tell what "week-to-week pattern" means (the
same offer shares each week? the logged probabilities?).

M12. **refutation-reading (prose)**: "the bootstrap refits spread by about four fifths of the
standard error, which 20 refits cannot tell apart from it". The "it" is ambiguous, and I had to
re-read the sentence to see that "it" is the standard error.

M13. **Details summary titles (prose, 4 instances)**: "over 100 draws", "and 100 repeated
draws", "the comparisons over 100 draws", "the three estimators, and 100 repeated draws". These
titles follow one mould. They are useful, but the repetition shows. **blind-outcome (prose)**
also has a small unexplained claim: "its interval needs `GLM` ... outcome models". The page
doesn't say why.

Location summary: blocking B1 is in code. T1 and T2 are in prose. The minors are prose
(M1–M5, M8, M11–M13), code (M6, M9, M10), and output (M6, M7).

## 2. Quiz

**Q1. What decision or question does this analysis answer?**
Which weekly offer plan over three weeks (nothing, a discount every week, free shipping every
week, win-back, or win-back then ship) would leave the most active subscribers placing a
full-price order in week 4, compared with sending nothing, if everyone stayed tracked.
Cells: title, **at a glance**, **plan**.

**Q2. The answer with its uncertainty, in manager words.**
Win-back (a discount only to customers who aren't engaged) raises the share placing a full-price
week-4 order by about 7.5 points over sending nothing, about 7 or 8 more customers in 100 (95%
interval 3.5 to 11.5 points). A discount every week lowers it by about 9 points (interval -14.7 to
-2.9), and win-back beats it by about 16 points (11.0 to 21.7). Win-back cannot be told apart from
free shipping every week or from win-back then ship, so no single best policy among those three
can be named. The intervals cover sampling noise only and assume the model of who withdraws is
right.
Cells: **at a glance**, **ltmle-reading**, **failure-mode-reading**, **interpret**.

**Q3. Why is the simple comparison wrong here?**
Engagement drives the offer the system draws (engaged customers more often get no offer), drives
the order, and drives who keeps tracking consent. Earlier offers also change later engagement, so
a single regression either blocks part of the week-1 offer's effect or leaves the week-2 offer
confounded. Among tracked customers, those who happened to get no offer for three weeks were more
often engaged (0.646 against 0.562), which flatters the no-offer group. The simple comparison
puts win-back at 0.049 against a true 0.072, and both engagement-based policies come out too low.
Cells: **plan**, **association-reading**.

**Q4. What must be true, and which conditions can the data not check?**
- Consistency: each offer is one declared code.
- No interference: one customer's offers don't change another's order.
- Sequential exchangeability: each week, given the record so far, nothing unrecorded drives both
  the offer or the consent loss and the order. Randomization covers the offer half, but the
  consent half needs judgment.
- Sequential positivity: every customer had a real chance of the policy's offer and of staying
  tracked. The logged probabilities are at least 0.25, and the weight check reads the consent
  part.
- The consent model is right, because the outcome models here are simple and the interval rests
  on the consent model.

The data cannot check the hidden-cause-of-withdrawal assumption, the declared-code assumption, or
the no-spillover assumption, and the consent-model checks cannot confirm that model. The
"drop `engaged`" refit only benchmarks against a recorded cause and gives no bound.
Cells: **identify-reading**, **ltmle-heading**, **assessment-reading**, **sensitivity-reading**,
**interpret**.

**Q5. Which lines would you change for your own data?**
- **data**: replace `make_sequential_offers(...)` with loading a long table (one row per customer
  and week, with the outcome repeated), and drop every line that uses `truth`, including
  `true_vs_none` in **association** and `against_truth` / `covers` in **ltmle**.
- **association**: `OFFER_PLANS` becomes my dict of policy functions. (The hard-coded weeks and
  columns also need changing, but the page doesn't say so; see B1.)
- **protocol**: fill the ten `StudyProtocol` fields instead of calling `offers_protocol()`.
- **identify**: `LOGGED` maps offers to my probability columns, or I leave it out and pass a
  `treatment_learner`. I also change the column names in `offers_design`, my rule functions in
  `rule(...)`, `OFFER_WEEKS`, and the `plans` dict.
- **ltmle**: swap the learners, and use `CrossFitting(n_folds=5)` for flexible ones.
- **sensitivity**: drop each recorded cause of consent loss in turn through `time_varying`.
- **deployment**: use a real pilot table.

Cells: **data**, **association**, **protocol**, **identify**, **ltmle**, **sensitivity**,
**deployment**.

**Q6. What should you not conclude?**
- That win-back is the best policy. The data cannot rank it against free shipping or win-back
  then ship.
- That the intervals cover anything beyond sampling noise, or that they hold if a hidden cause
  drives withdrawal or the consent model is wrong.
- Anything about real customers or about the method's general performance. This is one simulated
  sample.
- That the consent checks or the refutation checks prove the assumptions. They cannot detect a
  hidden cause of withdrawal, and a pilot that agrees would not prove the assumptions.

Cells: **interpret**, **failure-mode-reading**, **refutation-heading**, **assessment-reading**,
**deployment-reading**.

**Q7. Win-back 0.075 (SE 0.020) vs free shipping 0.057 (SE 0.028).**
No, it does not show that win-back is better. The page says to subtract the two effects with
`result.contrast(...)`, which accounts for both effects coming from the same customers and the
same no-offer group, like a paired t-test. That gives a difference of 0.018 with a paired SE of
0.026 and an interval of -0.032 to 0.069, which includes zero, so the data cannot rank them. The
true gap is 0.013. Treating the two as independent gives an SE of 0.035, larger than the paired
0.026, because the shared noise partly cancels when you subtract. So the independent formula
makes you **too cautious**: its interval is too wide. In the 100-draw simulation, the paired SE
was below the unpaired one on every draw.
Cells: **failure-mode-heading**, **failure-mode** (output), **failure-mode-reading**, and the
Details in **failure-mode-reading**.

## 3. Structure from the headings alone

Title: "Treatments repeated over time: which weekly offer policy brings the most full-price
orders?"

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
14. Go deeper
    - How we know the method works
    - When the outcome models are useless
    - A dry run on fresh simulated customers
15. Where to go next

From the headings alone, I read the page as: the answer first, then the problem and its trap,
the data, why the naive comparison fails, setting up the study, estimating, comparing policies,
diagnostics, robustness, the conclusion, and optional extras. That's a clear arc that matches
the content.

Headings that did not quite predict their content:
- **"What if customers who withdraw consent differ?"** The heading promises an answer to the
  hidden-cause question. The section instead drops a *recorded* cause and refits, and it says
  outright that this "says nothing about how far a hidden cause would move them". A heading like
  "How much the answer leans on engagement" would fit better.
- **"How we know the method works"** says mostly that no study covers this exact setup (three
  offer levels over three weeks). It is honest, but the heading oversells.
- **"When the outcome models are useless"** is accurate, but the point of the section is why LTMLE
  survives a bad outcome model when g-computation does not. I didn't guess that from the heading.
- **"Columns, policies, and what must hold"** predicted its content well. The others predicted
  theirs.

**Did "At a glance" give the answer before any code?** Yes. It gives the question, the win-back
effect with its interval and a "7 or 8 in 100" translation, the weekly-discount result, the
statement that the top three policies cannot be ranked, the main untestable assumption, and the
fact that the data are simulated with the truth. I could have briefed my manager from it alone.

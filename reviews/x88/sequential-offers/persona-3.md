# Persona 3 review: sequential-offers.ipynb (reader's view)

Persona: data scientist, five years of Python/pandas/sklearn, regression and CIs, no formal causal
inference, never used cleverly, has to explain a program's effect to a manager tomorrow.

Overall: I could follow this page. "At a glance" gave me the answer, the interval, the ranking
limit and the main caveat before any code. Most outputs have a reading that starts with the
finding. My real blockers are a few outputs where the page says "you judge the numbers" without
saying what to look at, and a couple of lines I'd have to change for my own data that carry no hint.

## 1. Flags

### Blocking (3)

B1. **refutation-reading** (prose, about the refute output): "The noise and bootstrap rows have no
reference for how much movement or spread is too much. `descriptive` in the `verdict` column means
no simulation study backs a pass or fail ... so you judge the numbers."
Output with a reading that does not say what to look at. For the placebo and subset rows I get a
yardstick (t near 0, rho near 1). For the bootstrap row (spread 0.0160) and the random-common-cause
row (shift -0.0125 standard errors) I am told to judge, but not against what. Should I compare the
bootstrap spread 0.016 with the standard error 0.0204? Is a shift of 0.0125 SE small? One sentence
like "the bootstrap spread is close to the standard error, and the noise column moves the estimate
by a hundredth of a standard error, so neither is a warning" would fix it. Same group, output:
the line `random_common_cause: paired shift in standard errors = -0.0125` is never read.

B2. **identify** (code): `from cleverly.datasets import OFFER_WEEKS, win_back, win_back_then_ship`
and the `plans = {...}` dict built from `OFFER_WEEKS`.
Code I would change for my own data with no hint at these lines. Other blocks say "For your own
data, change the column names" or "map each offer to its logged-probability column", but nothing
says that `OFFER_WEEKS` becomes my number of decision weeks, or that `plans` is where my own
policies go and that `win_back` must be replaced by my own function (the `rule` comment describes
the signature, but doesn't say "write your own like this"). Related, in **association** (code):
"For your own data, OFFER_PLANS becomes your policies, written as functions of engagement" tells me
what it becomes but not its shape (a dict of name to function of a 0/1 array? what does a fixed
policy look like there?).

B3. **ltmle-reading** (prose, about ltmle output) / **method-evidence** (prose): "`experimental` in
the `support` column means no validation study covers this exact setup" and "No study covers three
offer levels over three weeks."
A conclusion not stated in plain words: I don't know whether "experimental" should change how I
present the 0.075 to my manager. Is it a warning that the interval might be off, or just
bookkeeping? The page never says what this label means for trust. The output line "Nearest row:
G01 (canonical-ltmle), differing on treatment, qualifiers" is library vocabulary (registered study,
row G01, qualifiers) with no plain reading.

### Tell (5)

T1. Repeated defensive caveat (prose, grouped): the "data cannot check whether an unrecorded cause
drives withdrawal" point is restated in **title** ("which the data cannot check"), **plan** ("The
missing $U$ is the key assumption"), **identify-reading** ("the consent half needs judgment"),
**assessment-heading** ("None of these can test whether an unrecorded cause drives consent loss"),
**refutation-heading** ("None of them can detect a hidden cause of withdrawal"),
**sensitivity-reading** ("someone who knows why customers withdraw must judge"), **interpret**
("The data cannot check the first..."). Each is locally sensible, but by the fifth time it reads as
reflexive. Say it in At a glance, the question, and the conclusion; elsewhere drop it.

T2. Output restated number by number (prose): **association-reading** first paragraph, "After a
week-1 discount, 0.886 of customers are engaged in week 2, against 0.551 after no offer. The system
sends no offer to engaged customers more often (0.399 against 0.308), and engaged customers stay
tracked more often (0.969 against 0.929)." Three pairs of numbers, no statement of why each one
matters. The heading cell promised "Three arrows of the graph show up directly in the data", so
say which arrow each one is (offer changes later engagement; engagement drives the offer;
engagement drives staying tracked) and give one number for each.

T3. Stacked qualifiers / internal parentheticals (prose): **refutation-reading** "(no study sets
that threshold for this fit)" and "(for LTMLE, the study covers only time-to-event outcomes)".
These are library bookkeeping inside the main reading; they slow me down and don't change what I do.
Put them in a Details block.

T4. Narration of the page (prose): **protocol-heading** "`offers_protocol()` returns this
campaign's description; the comment shows the call for your own study." and **plan** "The method
below fits one model per week instead." The code and comment already say this.

T5. Backticks on output tokens (prose): **ltmle-reading** and **identify-reading** wrap many output
words (`history at`, `explicit-adjustment`, `required nuisances`, `regimens`, `d`, `g_bounds`,
`support`, `experimental`). Moderate, not severe, but the identify reading is mostly quoted output
tokens glossed one by one.

### Minor (8)

M1. **title** (prose): "or from a variant that adds free shipping for engaged customers, so no best
policy among these three can be named." The variant has no name here; "these three" makes me count
back. Name it "win-back then ship" as later cells do.

M2. **title** (prose): "A discount every week changes the share by -0.088". "Lowers it by 0.088 (about
9 fewer in 100)" would read like the win-back sentence and is what I'd tell a manager.

M3. **interpret** (prose): "The data cannot check the first, third, or fourth" makes me count the
assumptions in the previous sentences. Name them.

M4. **association-reading** (prose): "and puts both rules too low". "Rules" for the two
engagement-dependent policies is only implied at this point (the plan cell says "a rule that reads
engagement"; the formal meaning comes in identify-heading). Say "both engagement-based policies".

M5. **protocol / identify / ltmle** (output): "causal study protocol: schema 1; 91f189a988d70fec"
and `summary(protocol="fingerprint")`. I don't know what the fingerprint is for; one clause would do
("an ID that ties the result to this study description").

M6. **ltmle** (output): "simultaneous 95% bands (multiplier bootstrap, ...) [experimental]". The
reading explains bands well, but "[experimental]" on the bands themselves is unexplained. Is it the
same meaning as the support column?

M7. **assessment-reading** (prose): "calibration slopes sit at 1, the ideal". I know AUC, but
calibration slope only vaguely; a short "(1 means predicted chances neither over- nor understate the
spread)" would help.

M8. **identify-reading** (prose): second paragraph defines four assumptions in one block of dense
sentences, including "the output's 'potential history'". It is correct and readable, but it's the
heaviest paragraph on the page for me; a list of four one-line definitions would scan faster, or
put the formal output wording in Details.

## 2. Quiz

**Q1. What question does this analysis answer?**
Which three-week weekly-offer plan (none, weekly discount, weekly free shipping, win-back, win-back
then ship) leaves the most customers placing a full-price order in week 4, compared with sending
nothing, had every customer stayed tracked. Cells: title, plan.

**Q2. The answer with uncertainty, manager words.**
Win-back (discount only to customers who aren't engaged) raises the share of customers placing a
full-price order in week 4 by about 7.5 percentage points over sending nothing (95% interval 3.5 to
11.5 points), about 7 or 8 more customers in 100. A weekly discount lowers it by about 9 points
(3 to 15). Win-back beats a weekly discount by about 16 points (11 to 22). We can't tell whether
win-back is better or worse than weekly free shipping or win-back then ship. Cells: title,
ltmle-reading, failure-mode-reading, interpret.

**Q3. Why is the simple comparison wrong?**
Engagement drives which offer the system sends and also drives the order and whether the customer
stays tracked, and earlier offers change later engagement. Customers who happened to get no offer
all three weeks were more often engaged (0.646 vs 0.562), and engaged customers order more, so the
no-offer group looks better than it should; the simple comparison puts win-back at 0.049 against a
true 0.072. Also, those still tracked are a selected group (engaged customers keep consent more),
and one regression on all three offers can't both adjust for week-2 engagement and keep the week-1
offer's effect. Cells: plan, association-reading, data-reading.

**Q4. What must be true, and which can't the data check?**
(a) Given each customer's record, nothing unrecorded affects both who withdraws consent and who
orders (offers are randomized so their half holds by design); (b) the consent model is right (the
interval leans on it because the outcome models are simple); (c) each offer means its declared code
(consistency); (d) one customer's offers don't change another's orders (no interference); (e) every
customer had a real chance of each policy's offers and of staying tracked (positivity, checked by
the weights). The data can't check (a), (c), (d); the consent-model checks can flag a poor model
but can't show it's right; the sensitivity refit is not a bound. Cells: identify-reading,
ltmle-heading, assessment-heading, assessment-reading, sensitivity-reading, interpret.

**Q5. Lines to change for my own data.**
data: replace `make_sequential_offers(...)` with loading my long table, drop `truth` lines.
protocol: fill the ten `StudyProtocol` fields instead of `offers_protocol()`.
identify: `LOGGED` mapping (or drop it and give a `treatment_learner`), column names in
`offers_design`/`LongPanel`, the rules passed to `rule(...)`, and (no hint, see B2) `OFFER_WEEKS`
and `plans`. ltmle: the learners, with `CrossFitting(n_folds=5)` for flexible ones. association:
`OFFER_PLANS` becomes my policies. sensitivity: drop each recorded cause of consent loss in turn.
Drop the blind-outcome and dry-run truth comparisons. Cells: data, protocol, identify, ltmle,
association, sensitivity, blind-outcome, deployment.

**Q6. What not to conclude.**
Not that any one policy is best (win-back vs free shipping vs win-back then ship can't be ranked);
not anything about real customers or how the method performs in general (one simulated sample);
not that the no-hidden-cause-of-withdrawal assumption is confirmed (the checks can't detect it, and
the sensitivity move is not a bound); not that a pilot agreeing proves the assumptions; and don't
claim several policies beat no offers together using the pointwise intervals (use the simultaneous
bands; shipping's band includes zero). Cells: title, failure-mode-reading, interpret,
sensitivity-reading, deployment-reading, ltmle-reading.

**Q7. Win-back 0.075 (SE 0.020) vs shipping 0.057 (SE 0.028).**
No, it doesn't show win-back is better. The page says to subtract the two effects with
`result.contrast(...)`, which accounts for both effects sharing the same customers and the same
no-offer group (like a paired t-test). It finds a difference of 0.018 with paired interval -0.032 to
0.069, which includes zero, so the data can't rank them. Treating them as independent makes you too
cautious: the unpaired SE is 0.035 against the paired 0.026, because the shared noise partly cancels
when you subtract, so the unpaired interval is too wide. Cells: failure-mode-heading, failure-mode
(output), failure-mode-reading.

## 3. Structure from the headings

Title (sequential offers, which policy wins) → At a glance → The question → Setup → The data → Why a
simple comparison misleads → Write down the study design → Columns, policies, and what must hold →
Estimate and compare the five policies → Comparing two policies on the same customers → Check the
weights and the consent model → Try to break the result → What if customers who withdraw consent
differ? → What we can and can't conclude → Go deeper (How we know the method works; When the outcome
models are useless; A dry run on fresh simulated customers) → Where to go next.

From headings alone I'd describe it as: answer first, the problem, the data, why the naive approach
fails, set up the study, estimate, compare policies, diagnostics, robustness, the hidden-cause
question, conclusion, then extras. That's a sensible path.

Headings that did not fully predict their content:
- "The question" (plan): it also holds the causal graph and the key reason one regression fails
  ("Engagement is the trap"). That's the most important idea on the page and the heading undersells
  it.
- "Columns, policies, and what must hold" (identify-heading): predicts the content, but the cell is
  also where the policies are defined as code and where the analysis approach (sequential
  g-formula) is named; I wouldn't look there for "how do I write my own policy".
- "When the outcome models are useless" (blind-outcome-heading): I first read it as advice for
  when my models are bad; it is actually a deliberate demonstration that the correction step
  rescues a useless outcome model. "What the correction step buys" would predict it better.

At a glance: yes. Before any code it gave the question, the headline effect with interval and a
per-100 translation, the weekly-discount result, the inability to rank the top policies, the main
untestable assumption, and the fact that the data are simulated with the true value. I could have
written my manager email from it alone.

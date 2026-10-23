# Persona 4 review: sequential-offers.ipynb (reader's view)

Persona: data scientist, five years of experience with pandas and scikit-learn, no formal causal
inference, has to explain a program's effect to a manager tomorrow.

Overall: I could get the answer from At a glance, and almost every output has a reading that tells
me what to look at. Most of my flags are small. The one real gap is the consent-withdrawal check,
where the page never says in plain words what the small move means for trusting the headline.

## 1. Flags

### Blocking (1)

- **B1, sensitivity-reading (prose).** "a quarter of a standard error or less (`move_in_se`)... The
  move is not a bound: an unrecorded cause that matters more than engagement... could move the
  estimates further". The page explains why the check is not a bound. It never says what the small
  move does tell me, for example "a hidden cause about as strong as engagement would barely change
  the answer". The headline policy, win-back, gets no number from this check at all ("The rules,
  win-back among them, cannot be refit without it"). I can't tell my manager what this section
  bought, or how much it should reassure us about the win-back figure. The sensitivity cell's
  intro has the same gap: "the code drops `engaged`, a real cause of withdrawal here, and refits"
  gives the mechanics, but not the logic of why dropping a known cause tells us anything about an
  unknown one.

### Tells (3)

- **T1, output restated digit by digit (prose, 4 places).**
  - refutation-reading: "average -0.0024 against the original 0.0754... `t`... is -0.59... spread
    by 0.0125 against 0.0134 predicted, a ratio (`rho`) of 0.93... standard error of 0.0204...
    spread by 0.0160". That is about seven numbers copied from the output above it. The conclusion
    ("none of the four looks like a warning") would carry this with one number.
  - deployment-reading: "The pilot's share is 0.609 and the estimate is 0.596, a difference of
    -0.0135, or -0.95 standard errors". The cell prints all of these already.
  - sensitivity-reading: "moves the discount effect from -0.088 to -0.095 and the shipping effect
    from 0.057 to 0.054".
  - association-reading, first paragraph: 0.886 / 0.551, 0.399 / 0.308, 0.969 / 0.929.
- **T2, runs of one-idea sentences (prose).** association-reading: "The offer changes later
  engagement: ... Engagement drives the offer: ... Engagement drives staying tracked: 0.969 against
  0.929." These are three parallel colon sentences, each one a statement plus a number pair. One
  sentence could join them (it doubles as T1).
- **T3, repeated defensive caveats (prose and code comments).** The "this is simulated, real data
  have no truth" warning comes back again and again: data (prose, "which real data never give
  you"), the data cell's comment ("Real data have no `truth`"), blind-outcome code ("runs only on
  simulated data"), deployment code ("the true share exists only in simulated data"),
  deployment-reading ("Both samples come from simulated data in which every assumption holds"),
  interpret ("This is one simulated sample with a known answer"). "cannot show it is right" also
  appears in both assessment-reading and interpret. Saying each one once, plus the code comments,
  would be enough.

### Minor (11)

- **M1, ltmle code (code).** `pseudo_learner=LinearRegression(),  # earlier weeks, whose targets are
  predictions`. "pseudo" is library vocabulary. The comment hints why it is a regressor, not a
  classifier, but I would not know what to swap it for on my own data.
- **M2, ltmle output and reading (output).** "effective n" and "max truncated share" appear in the
  output before the page defines them; the definitions only arrive in the assessment section. The
  forward pointer ("which the weight check below reads") is there, but I stalled on them first.
  The same goes for "known factors (declared, no learner)", which is covered only by "The remaining
  lines matter only for reproducing the fit".
- **M3, protocol and identify output (code/output).** `summary(protocol="fingerprint")` and "schema
  1; 91f189a988d70fec": the page never says what the fingerprint is or why I would want it.
- **M4, ltmle-reading vs At a glance (prose).** The page says to quote the simultaneous bands
  "when you claim several policies beat no offers together". At a glance then reports several
  policies with pointwise intervals. I am not sure which interval goes in my manager's summary.
- **M5, ltmle-reading (prose).** "mention the label when you report them": in what words? I'd
  like one sentence I could paste ("no validation study covers this exact setup").
- **M6, ltmle-heading (prose).** "Here the outcome models are simple and miss part of the truth, so
  the interval rests on the consent model". We know that here only because the data are simulated.
  On my own data I would not know which model to lean on, and the page never says.
- **M7, plan (prose) vs ltmle Details.** "Week-4 engagement... is not recorded, which does no harm".
  A later Details block says the true regression averages over that unrecorded week-4 engagement,
  which is part of why the outcome model is wrong. I read "does no harm" as no harm to
  identification, but the two statements seem to pull against each other.
- **M8, identify-reading (prose).** "Sequential positivity, here called overlap": "overlap" is never
  used again on the page, so the alias only adds a word.
- **M9, identify code (code).** `each_node(...)` gets no plain-words gloss; I had to infer "apply
  this function at each week" from the comment.
- **M10, blind-outcome-heading (prose).** "its interval needs `GLM` (generalized linear model)
  outcome models". The page gives no reason, and I am left wondering whether the main fit's
  logistic models count.
- **M11, backticks on many output tokens (prose, throughout).** Examples include `history at`,
  `required nuisances`, `explicit-adjustment`, `support`, `experimental`, `G01`, `regimens`, `d`,
  `g_bounds`, `t`, `rho`, `descriptive`, `verdict`, `move_in_se`, `blind_gcomp`, `crude`. This is
  moderate, nowhere near the extreme in the tells table, but it makes the readings choppy.

## 2. Quiz

**Q1. What decision or question?** Which of five three-week offer plans (none, weekly discount,
weekly free shipping, win-back, win-back then ship) leaves the most customers placing a full-price
order in week 4, compared with sending nothing. *Cells: At a glance, plan.*

**Q2. Answer with uncertainty, manager words.** If everyone stayed tracked, win-back (a discount
only to disengaged customers) would raise the full-price order share by about 7.5 points (95%
interval 3.5 to 11.5), about 7 or 8 more customers in 100. A discount every week would lower it by
about 9 in 100 (interval -14.7 to -2.9), and win-back beats the weekly discount by about 16 points
(11 to 22). The data cannot tell win-back apart from weekly free shipping or from win-back then
ship, so we can't name a single best policy. *Cells: At a glance, ltmle-reading,
failure-mode-reading, interpret.*

**Q3. Why is the simple comparison wrong?** Engagement drives which offer a customer gets, drives
later orders, and drives who stays tracked. The offers also change later engagement, so one
regression fails whether or not you adjust for it. The customers who happened to get no offer in
every week were more engaged (0.646 vs 0.562), which flatters the no-offer group: the simple
comparison puts win-back 0.049 above no offers against a true 0.072. Customers still tracked in
week 4 are also a selected, more engaged group. *Cells: plan, association-reading.*

**Q4. What must be true, and what can't the data check?** Consistency (each offer is exactly its
declared code), no interference (one customer's offers don't change another's order), sequential
exchangeability (each week, given the record, nothing unrecorded drives both the offer or consent
loss and the order), positivity (a real chance of each policy's offer and of staying tracked each
week), and, for the interval, a correct consent model. Randomization covers exchangeability for the
offers, and the logged probabilities (at least 0.25) cover positivity for the offers. The data
cannot check the no-hidden-cause-of-withdrawal assumption, the declared-code assumption, or the
no-spillover assumption. The consent checks can flag a poor consent model but cannot show it is
right. *Cells: At a glance, identify-reading, interpret, assessment-reading.*

**Q5. Lines to change for own data.**
- the data cell: replace `make_sequential_offers(...)` with loading my long table, and drop the
  `truth` lines;
- the protocol cell: build `cleverly.StudyProtocol(...)` with the ten fields instead of
  `offers_protocol()`;
- the identify cell: the `LOGGED` mapping (or drop it and pass a `treatment_learner`), the column
  names in `offers_design`/`LongPanel`, `OFFER_WEEKS`, and the `plans` dict (tuples or
  `rule(name, f)` with my own `f`);
- the ltmle cell: the learners in `ModelSpec`, plus `CrossFitting(n_folds=5)` if they are flexible;
- the association cell: `OFFER_PLANS` as my own dict of policy functions;
- the sensitivity cell: drop each recorded cause of consent loss in turn.

The blind-outcome and deployment checks need truth or a real pilot. *Cells: data, protocol,
identify, ltmle, association, sensitivity, blind-outcome, deployment (code comments).*

**Q6. What not to conclude.** Don't name a best policy among win-back, free shipping, and win-back
then ship. Don't read the results as being about real customers or about how the method performs
in general: this is one simulated sample. Don't treat the drop-engagement check as a bound on
hidden withdrawal causes, and don't treat a pilot that agrees as proof of the assumptions. The
intervals cover sampling variation only. *Cells: interpret, failure-mode-reading,
sensitivity-reading, deployment-reading.*

**Q7. Win-back 0.075 (SE 0.020) vs shipping 0.057 (SE 0.028).** No, this does not show win-back is
better. The page says to subtract the two effects with `result.contrast(...)`, which pairs them,
because both come from the same customers and share the same no-offer group. The paired
difference is 0.018 with interval -0.032 to 0.069, which includes zero, so the data cannot rank
them. Treating the two as independent (`sqrt(se_a^2 + se_b^2)`, 0.035 here vs 0.026 paired) would
make you too cautious. The two errors move together, so the shared noise partly cancels in the
difference, and the unpaired interval is too wide. *Cells: failure-mode-heading, failure-mode
output, failure-mode-reading.*

## 3. Structure from headings alone

Title (question) → At a glance → The question → Setup → The data → Why a simple comparison misleads
→ Write down the study design → Columns, policies, and what must hold → Estimate and compare the
five policies → Comparing two policies on the same customers → Check the weights and the consent
model → Try to break the result → What if customers who withdraw consent differ? → What we can and
can't conclude → Go deeper (How we know the method works; When the outcome models are useless; A
dry run on fresh simulated customers) → Where to go next.

From the headings alone, I read it as: the question and answer, the data, a naive comparison and
why it fails, setup of the design, the estimate, pairwise comparisons, diagnostics, robustness
checks, the hidden-withdrawal worry, conclusions, and optional extras.

Headings that did not fully predict their content:
- **"Estimate and compare the five policies"**: the section compares each policy only against no
  offers. Comparing policies with one another happens in the next section, so "compare" slightly
  overpromises.
- **"What if customers who withdraw consent differ?"**: the content is a drop-a-known-cause
  benchmark on the fixed policies only, and it gives no answer to the heading's question for
  win-back (see B1).
- **"Columns, policies, and what must hold"**: this is accurate but a mixed bag. I would not have
  guessed that it also holds the identification output and the assumption definitions, which
  matter most for Q4.

**Did At a glance give the answer before any code?** Yes. It gives the question, the win-back
effect with its interval and "7 or 8 in 100", the weekly-discount harm, the paired win-back vs
discount gap, the fact that the top three can't be ranked, the main untestable assumption, and the
fact that the data are simulated, with the true value. That is enough for the manager summary
before any code.

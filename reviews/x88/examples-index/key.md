# X88 (z) examples index: answer key and claim ledger

Page: cleverly-tmle `docs/examples/index.md`, branch claude/project-thread-2awiof. The index is a
landing page, so the quiz replaces the analysis questions Q1 to Q7 with routing questions.

## Quiz and key

- Q1. What are these examples, and which page should a newcomer read first? Key: complete runnable
  analyses (load data, estimate, check, conclude); nine simulated, one real; read "one treatment,
  one outcome" (point-treatment-tmle) first (Start here).
- Q2. Your outcomes are a follow-up survey that a quarter of people skip. Which page, and what
  mistake does it show? Key: survey-nonresponse; respondents-only estimates the effect for people
  like the respondents, a different number (Find the example table).
- Q3. You want to compare "offer to high-risk only" with the current practice. Which page, and what
  should you watch for? Key: interventions; each policy has its own baseline, and a capacity limit
  is part of the question; the page compares high-risk-only with offering no one and does not estimate it against current practice (table).
- Q4. In the health program, what is the treatment, and why not completed navigation? Key: the
  offer; uptake varies and the plan controls only the offer (The shared study design).
- Q5. Which pages use real data, and what follows for comparing with a true answer? Key: twins
  only; the others are simulated and compare with the truth; twins cannot (Start here, A real-data
  example).
- Q6. Where do you find the exact conditions and the simulation studies behind a method? Key: the
  technical reference page linked in "The methods behind each example".
- Q7. Why can't length of stay be an adjustment variable in the health program? Key: it happens
  after the offer; only information recorded before the offer goes into the adjustment (The shared
  study design).

## Claim ledger (old index at main 2e38dae)

| old claim | fate |
| --- | --- |
| two programs: health plan navigation; subscription retailer | kept (The program; The retailer program) |
| start with point-treatment TMLE | kept (Start here) |
| per-page failure modes (7 health rows) | simplified into "the mistake it shows": point-treatment (either model right keeps the point estimate on target; no guarantee if both wrong); CV-TMLE (in-sample predictions and ignored teams understate uncertainty); C-TMLE (extreme propensities; ordinary TMLE under-covers in a review probe: now "93% in 2,000 simulated repeats", probe reviews/notebook-review/probes/collaborative-tmle-oat/, as the notebook reports; "OAT C-TMLE targets the same ATE and a registered cell measures its coverage" moved to the linked notebook and reference); interventions (capacity cap is part of the question; two raises are two estimands); survey (complete-case estimates the effect standardized to respondents); longitudinal (death as censoring targets readmission in a world where death is prevented, not the total effect); MSM (a working model that misses the arm means still defines a parameter: "a straight line still reports a slope when it does not fit the levels") |
| method entry links per page | moved to "The methods behind each example" table, file links (R14) |
| observational assignment; randomize if you can | kept (The program) |
| synthetic laws make assumptions true by construction; real analysis must defend them | kept (The program) |
| consistency, exchangeability, positivity, no interference; Oxford chapter; consistency needs a well-defined intervention | kept in the dropdown with plain definitions; "well-defined intervention" now implicit in the consistency definition and the offer choice |
| shared study design table, every row | kept verbatim in substance, moved to a Details dropdown (R7: exact conditions); wording lightly plainer ("laws" to "simulated data") |
| `navigation_protocol()`; `dataclasses.replace`; `longitudinal_navigation_protocol()` with time zero at discharge and live-discharge eligibility | kept (The shared study design) |
| only baseline information; length of stay and completed contacts are post-assignment | kept |
| covariates independent standard normal; negative = below average; real covariates correlated; synthetic units | kept in the dropdown, except "the laws do not standardize a sample", dropped as implied by "below the population average" |
| intervention is the offer, fixing treatment versions despite uptake; contamination, protocol changes, capacity breaches recorded | kept (main text and dropdown) |
| two outcome families table | simplified to one paragraph (The program) |
| retailer: three weeks, three offers, randomized with logged probabilities depending on engagement; engagement responds to and drives offers; consent withdrawal = loss to follow-up; long panel; synthetic only | kept; "no applied data access, pilot is a synthetic deployment check" dropped as internal |
| `offers_protocol()`, datasets reference | kept |
| sequential-offers failure mode (unpaired comparison overstates SE of a difference) | kept (table) |
| sequential-pricing failure mode (one regression holds engagement and later prices fixed, or leaves engagement out) | simplified (table); the "leaves engagement out" branch moved to the notebook |
| pricing law: engine sets continuous price monthly; complete data; unknown price law so a band is declared and density ratios estimated; `pricing_protocol()` | kept, density ratios in plain words ("estimates how likely each price was") |
| TWINS: only real data; smoking effect on twins of smoking mothers (ATT) in grams; why the adjustment set stops before gestational age; refutation and sensitivity checks | kept (A real-data example and table); the refutation mention dropped as redundant with every page |

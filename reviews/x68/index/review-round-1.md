# X68 item Z review, round 1: examples index, examples contract, family table

Reviewed: `claude/project-thread-tlozpn` at `06c51df9` (one commit over main `3c8e2420`) in
`/home/user/cleverly-tmle`. Files: `docs/examples/index.md`, `docs/README.md`,
`docs/development/example-notebooks.md`, read against the seven new notebooks (markdown, code and
stored outputs), `point-treatment-tmle.ipynb`, `sequential-offers.ipynb`, the dataset helpers in
`src/cleverly/datasets/`, the technical-reference entries, and `X68-plan.md` (item Z, section 1,
section 3.7).

## Verdict

**REVISE.** The counts, the toctree, the method rows and the family table are right, and the link
and prose tests pass. One claim in `docs/README.md` is false. Several index sentences mislead or
are stale, and two plan items for Z are not done. All fixes are text edits to the three files,
plus notebook metadata. The page-level findings in section 3 wait for the re-execution PR.

Checks I ran: `python -m tests.prose` (no new finding on the three changed files), and
`.venv/bin/python -m pytest -q -p no:cacheprovider tests/unit/test_documentation_links.py
tests/unit/test_documentation_prose.py` (3510 passed). I did not run `nox -s docs`.

## 1. Accuracy

### What holds

- Counts. Sixteen simulated plus twins makes seventeen. The health program has thirteen pages:
  the seven older ones (point-treatment-tmle, cross-fitting, collaborative-tmle,
  survey-nonresponse, interventions, msm-projections, longitudinal-survival) and six new ones
  (randomized-pilot, population-impact, treatment-rules, schedules-and-intensity,
  discharge-to-readmission, model-based-over-time). The retailer has three: sequential-offers,
  sequential-pricing, weekly-outcomes.
- Both index tables have 17 rows, and every page is in a toctree.
- Each new method row matches what the page fits. Each new "mistake" cell matches a section the
  page has. Exceptions are listed below.
- The README table matches the entry-to-tutorial direction exactly. I checked it by grepping
  `examples/*.ipynb` links in each of the ten entries.
- The family table matches the code cells. I checked it against class use in every notebook:
  `RiskRatio`/`OddsRatio`, `PopulationAttributableRisk`, `ControlledDirectEffect`,
  `treatment_probabilities`, `Stochastic(..., density_kind="known")`, `LearnedRuleValue`,
  `JointPolicy`, `Incremental` on `cadence`, `IPSIMethod`, `SDRMethod`,
  `ParametricGFormulaMethod`, `snmm`, `TimeToEvent`, `cluster=`, `Targeting(step_bound=...)`.
  `ATC` is not fitted anywhere (cross-fitting names it only in a comment, and population-impact
  prints only its truth). `IPWMethod` is not fitted either.
- The anchors `#worked-examples-by-method-family` and `#implementation-matrix` resolve.
- The added text has no em dashes.

### BLOCKER

**B1. `docs/README.md:18-20`, "each entry and its tutorials link to each other in both
directions", is false.** Every entry links to the tutorials in its row, but three tutorials do
not link back to the entry that lists them:

- `point-treatment-tmle.ipynb` links `cv-tmle.md`, `dr-tmle/index.md` and `dr-tmle/theorem.md`,
  but not `point-treatment-tmle.md`.
- `survey-nonresponse.ipynb` links `cv-tmle.md#validation-issues-special-to-this-method`, but not
  `point-treatment-tmle.md`.
- `sequential-offers.ipynb` links `method-evidence/sequential-baselines.md` (the study), but not
  `technical-reference/sequential-baselines.md` (the entry).

Index edit now. Replace lines 18-21 with:

> [Examples](examples/index.md) carries sixteen tutorials and the TWINS notebook. Every method
> entry in the technical reference links to at least one tutorial, and the table lists the
> tutorials each entry links to. Three of them do not yet link back: point-treatment-tmle and
> survey-nonresponse link to the CV-TMLE entry instead of the point-treatment entry, and
> sequential-offers links to the sequential-baselines simulation study instead of its entry. A new
> method entry needs a new tutorial, or a new section in a tutorial that fits its question, and the
> entry and the tutorial link to each other in both directions.

Page edit after the re-execution PR (markdown only): add the missing backlink in each of the
three notebooks' "How we know the method works" cell. Then the hedge sentence can go.

### MAJOR

**M1. `docs/examples/index.md:81-85`. Two of the three pages do not call
`longitudinal_navigation_protocol()`.** longitudinal-survival calls it (cell with `program =
longitudinal_navigation_protocol()`). The readmission page's team program calls
`team_readmission_protocol()`, and model-based-over-time calls `recovery_score_protocol()`. Both
build on it (`src/cleverly/datasets/readmission.py:293`, `src/cleverly/datasets/recovery.py:323`),
but a reader adapting those pages will not find the named function in their code. Replace with:

> Three pages with decisions over time use `longitudinal_navigation_protocol()`, which includes
> only patients discharged alive and starts follow-up at discharge. The
> [time-to-event page](longitudinal-survival.ipynb) changes it with `dataclasses.replace`. The team
> program of the [readmission page](discharge-to-readmission.ipynb) and the
> [three-offers page](model-based-over-time.ipynb) call `team_readmission_protocol()` and
> `recovery_score_protocol()`, which are built from it.

**M2. `docs/examples/index.md:27`, "what a treatment does other than through a later step",
misdescribes the controlled direct effect.** That phrase describes a natural direct effect.
`ControlledDirectEffect(intermediate=1.0, ...)` sets the visit to yes for everyone. The page warns
that holding the visit at no could give another answer, so "the gap does not measure how much of
the effect the visit explains" (population-impact cell 30). Replace the situation cell with:

> the gain from offering everyone over current practice, or whether the offer still helps when a
> later step, such as a doctor's visit within 7 days, is guaranteed for everyone

**M3. `docs/examples/index.md:50-52` and `:101`, the program's outcome list and variations row,
are stale.** The thirteen pages now also use a top-box rating (population-impact), staying home
for 30 days (treatment-rules), readmission by day 30, 60 and 90 (discharge-to-readmission) and a
0-to-100 recovery score (model-based-over-time). The plan's Z scope covers "health-program
paragraphs". Replace lines 50-52 with:

> The main outcome is a 30-day transition score that patients report. Some pages use a variant: a
> yes-or-no successful transition, a top-box rating, staying home for 30 days, a 0-to-100 recovery
> score, a simulated score with no fixed range, readmission by day 30, 60 and 90, or, on the
> [time-to-event page](longitudinal-survival.ipynb), readmission and death.

Replace the "variations" cell on line 101 with:

> three schedules of contacts, an assigned navigation intensity, two service times, a randomized
> pilot, a learned rule or a lottery, or two or three decisions over time, each on its own page

**M4. Plan item Z is incomplete: orphan flags and the slow-job total.** All seven notebooks still
carry `"orphan": true` in their top-level metadata:

- `discharge-to-readmission.ipynb:1611`
- `model-based-over-time.ipynb:1352`
- `population-impact.ipynb:1547`
- `randomized-pilot.ipynb:1092`
- `schedules-and-intensity.ipynb:1494`
- `treatment-rules.ipynb:1355`
- `weekly-outcomes.ipynb:1436`

Plan 3.7 and item Z say Z removes them once the pages are in a toctree. The flag hides a future
`toc.not_included` regression, though it does not break today's build. The plan also asks Z to
record the slow-job total. `docs/development/example-notebooks.md:215` still says "On 2026-10-23
the longest notebook took 3 minutes", with no total for seventeen notebooks.

These are metadata and contributor-doc edits. Either make them in this PR, or hand them to the
re-execution PR explicitly so that its rewrite of the notebook JSON does not drop them.

**M5. `docs/examples/index.md:26`, randomized-pilot row, omits the failure the page leads with.**
The page's "At a glance" and "Why a simple comparison misleads" lead with an unequal-chance
randomization. The raw difference there is -0.006 against a true 0.142. A data scientist with a
pilot is the reader most likely to trust a raw comparison. Replace the mistake cell with:

> because the chance of the offer differed by risk group, a simple comparison of offered and other
> patients is confounded even though the offer was random (here -0.006 against a true 0.142).
> Replacing the recorded chances with a fitted model of who got the treatment gives up the one
> model known to be right; when that fitted model and the outcome model are both wrong, the
> estimate is biased

### MINOR

**m1. `docs/examples/index.md:29`, treatment-rules situation.** The page's title and first
paragraph lead with an offer that helps some patients and harms others. Replace with:

> a treatment that helps some patients and harms others, so you must decide who gets it, or share a
> limited number of places by lottery

**m2. `docs/examples/index.md:30`, schedules-and-intensity situation, is hard to parse.** Replace
with:

> a team chooses among several contact schedules, or sets two service times, and you want the effect
> of nudging those choices or raising both amounts

**m3. `docs/examples/index.md:33`, discharge-to-readmission situation.** "Readmission by several
days" is unclear, and the row leaves out dropout, which the page's first question rests on.
Replace with:

> one treatment at discharge and an event such as readmission by day 30, 60 and 90, when some
> patients leave follow-up, or patients who share a team over two decisions

**m4. `docs/examples/index.md:35`, weekly-outcomes row.** "Counted" suggests a count, but the
weekly outcome is yes or no. "Misstates" is vague: on the page the independent standard error is
smaller (0.029 against 0.031 for `always`). Replace the situation with:

> an outcome recorded every week, such as whether a customer ordered, while the treatment repeats

Replace the second clause of the mistake with:

> and adding the weekly variances as if the weeks were independent makes the interval for the total
> slightly too narrow

**m5. `docs/examples/index.md:173`, readmission method row, uses library wording.** "Time grid"
and "team-robust intervals" are library terms. Replace with:

> TMLE for the risk by each follow-up day after one treatment, and cross-fitted TMLE over two
> decisions with intervals that treat each team as one unit

**m6. `docs/examples/index.md:174`, pre-existing, but the table was touched.** The
sequential-offers row says "compared with two simpler estimators". The page fits only
`GComputationMethod` beside the crude comparison, and says that inverse probability weighting is
not fitted. Replace with:

> TMLE for treatments over time, compared with week-by-week g-computation and a simple comparison

**m7. `docs/examples/index.md:44-46` and `:90-91`, adjustment claims.** "Adjusts for patient
characteristics recorded before the offer" and "only information recorded before the assignment
goes into the adjustment" are now wrong for three pages. Those pages adjust later decisions for
information recorded after the first one: symptom flags, `readmitted_30`, weekly orders.

- Line 45: replace "recorded before the offer" with "recorded before each decision".
- Line 90: replace "And only information recorded before the assignment goes into the adjustment"
  with "And only information recorded before each assignment goes into its adjustment".

**m8. `docs/examples/index.md:61`, pre-existing.** "Every example ... needs at least these four
conditions" includes positivity. Schedules-and-intensity (cell 15: "doubling odds never gives a
patient a schedule they had no chance of"), weekly-outcomes (IPSI) and interventions say that an
odds change needs none. Replace the positivity bullet with:

> - positivity: every kind of patient had a real chance of each option the question compares. A
>   policy that only scales each patient's current chances, such as doubling the odds of an offer,
>   does not need it for the treatment;

**m9. `docs/examples/index.md:140-142`, weekly-orders paragraph.** It does not say how codes are
chosen, or that customers leave the data. A reader of the paragraph above it will assume the
chances are logged, as on the offers page. Append:

> Its scoring system draws who gets a code but does not log the chance, so the page estimates it,
> and customers who withdraw tracking consent leave the data.

**m10. `docs/examples/index.md:186-218`, toctree.**

- The caption "One treatment, harder data" now holds the randomized pilot, whose data are easier.
  Use "One treatment, other designs".
- The sidebar order differs from the table order in two places: msm-projections comes before
  treatment-rules and schedules-and-intensity, and sequential-pricing comes before
  model-based-over-time. Pick one order for both.

**m11. `docs/examples/index.md:46-47` and `:90`, line wrap.** These lines run past 100 characters
after the insertion. Rewrap the paragraphs.

**m12. `docs/README.md:36-41`.** The rule says a new tutorial joins the health program unless it
needs a law the program lacks, but only the pricing exception is explained. Append:

> The offers and weekly-orders tutorials use the retailer's weekly sends and weekly orders, a
> repeated outcome the health program does not record.

**m13. `docs/README.md:43-44`.** "The tutorial that shows it" does not cover the rows that say
no tutorial shows them (ATC, the longitudinal MSM, `IPWMethod`). Replace with:

> maps each family of the implementation matrix to the tutorials that show it, and names the
> families no tutorial shows.

**m14. `docs/development/example-notebooks.md:302`, "Each row is one family of the implementation
matrix".** The matrix has 32 rows (`technical-reference/index.md:20-51`). The table has 33, and
the last row (cluster-robust longitudinal variance) is not a matrix family. Replace the first
sentence with:

> Each row but the last is one family of the
> [implementation matrix](../technical-reference/index.md#implementation-matrix); the last is a
> feature the roadmap names that the matrix has no row for.

**m15. `docs/development/example-notebooks.md:326`, the SDR family.** weekly-outcomes fits
`SDRMethod` on a repeated outcome, which is the separate row 23. No tutorial fits end-of-study
SDR. The plan counts it, so keep the entry, but qualify it:

> weekly-outcomes (on a repeated outcome; no tutorial fits end-of-study SDR)

## 2. Writing quality of the added text

The added rows mostly lead with a concrete situation, define terms where the reader needs them,
and avoid library vocabulary. The exceptions are m2, m3, m5, and "sequentially doubly robust
estimator" in the weekly method row. That term is acceptable here because the page defines it.
The health-program sentence on the pilot (line 46-47) is clear. The README and family-table text
suits contributors. No paragraph exceeds six sentences, and I found no boilerplate opener or
page narration.

## 3. Cross-page check of the seven new pages

I read the seven "At a glance" cells and heading lists side by side with point-treatment-tmle and
sequential-offers. The seven follow the two X88 skeletons. Point pages follow point-treatment-tmle:
At a glance, The question, The data, Why a simple comparison misleads, setup, estimate, a "what
goes wrong" section, checks, Try to break the result, conclusions, Go deeper, Where to go next.
weekly-outcomes and model-based-over-time follow sequential-offers. Shared landmarks help a reader
who moves between pages, so I do not count the shared skeleton as a defect. The findings below
are drift within that skeleton and boilerplate that has forked.

All items in this section are **page edits, to make after the pending re-execution PR**.

**P1 (MAJOR). model-based-over-time "At a glance" omits the no-hidden-confounding caveat and the
simulated-truth sentence.** Every other page states both. Its third paragraph says only "Both
answers depend on their models". Its first sentence starts "In simulated data", so the answer is
not stated first. Replace "In simulated data, offering all three times raises" with "Offering all
three times raises". After the third paragraph, add:

> Both answers are also causal only if the recorded characteristics and symptom flags capture
> everything that drove both the offers and the score, which the data cannot check.
>
> The data are simulated, so we know the true gain (11.22), and the main fit's interval contains it.

**P2 (MAJOR). weekly-outcomes "At a glance" reports truths selectively.** It quotes the win-back
total, 0.228 (0.183 to 0.274), whose interval misses the true 0.28 (cell 24 says so). It gives
truths only for the `always` weekly effects, which are covered. After the totals sentence, add:

> Win-back's week-3 interval and its total's interval miss their true values (0.091 and 0.28); among
> many intervals a few misses are expected by chance.

Change the last sentence to:

> The data are simulated; the true effects of a code every week are 0.178, 0.122, and 0.110, and
> each interval contains its value.

**P3 (MINOR). The simulated-truth sentence comes in six forms.**

- "The data are simulated, so we know the true effect (0.163)." (point-treatment-tmle,
  randomized-pilot)
- The same sentence buried in a caveat paragraph (population-impact)
- "...and each interval contains its true value (...)" (treatment-rules, discharge)
- "...so we know the true effects (0.021 and 0.073)." (schedules)
- "The data are simulated; the true ... are ..." (weekly, sequential-offers)
- None at all (model-based, see P1)

Use one closing paragraph on every page: "The data are simulated, so we know the true <quantity>
(<value>), and <the interval contains it | which intervals miss>." In population-impact, move it
out of the caveat paragraph into its own paragraph.

**P4 (MINOR). Headings for the same step diverge.**

- Data step: "The data" (population-impact, randomized-pilot, schedules) against "Set up and load
  the data" (treatment-rules, discharge).
- Protocol step: "Set up the analysis" (population-impact, randomized-pilot), "Describe the study"
  (treatment-rules), "Record what the estimate is about" (schedules), "Write down the study design"
  (weekly, model-based), "Describe the study and its assumptions" (discharge).
- Conditions step: "What the answer assumes", "Name the columns, the question and its
  conditions", "What must be true for a causal answer", "Columns, plans, and what must hold",
  "Name the columns and the question".

Recommended: point pages use point-treatment-tmle's "The data" and "Set up the analysis".
Longitudinal pages use sequential-offers' "Write down the study design" and "Columns, <policies |
plans>, and what must hold". On treatment-rules and discharge, rename "Set up and load the data"
to "The data".

**P5 (MINOR). Forked boilerplate.**

- The seed sentence has three forms: "Every fit sets its seeds, so a rerun prints the same
  numbers" (population-impact, randomized-pilot, schedules), "...so reruns match" (treatment-rules,
  discharge), and "Every fit names its models and seeds, so a rerun prints the same numbers"
  (weekly, model-based). Use the first form on all seven.
- The version note "Another version of `cleverly` can print slightly different numbers." is on
  population-impact, treatment-rules and discharge, but not on randomized-pilot, schedules, weekly
  or model-based. Add it to those four.
- The disclosure "The seed ... was fixed before the page first ran" appears only on weekly and
  model-based. Either add it to the other five or drop it.
- weekly and model-based share one sentence pattern in "The question": "<X> is the trap. ... One
  regression of ... would hold those <X> fixed and cut off that part of the effect." So does the
  sequential-pricing index row. Rephrase the model-based version, for example: "The symptom flags
  cause the difficulty. ... Adjusting for both flags in one regression of the score would remove
  the part of the discharge offer's effect that works by preventing symptoms."

**P6 (MINOR). The navigation offer is described three ways.** Index, point-treatment-tmle,
population-impact and randomized-pilot say "a bedside plan and two navigator contacts (or calls)".
treatment-rules and discharge say "a navigator who helps with medicines, appointments and warning
signs", though both use `navigation_protocol()`, whose versions say bedside plan and two contacts.
In treatment-rules cell 0 and cell 1, and discharge cell 0, use: "navigation (a bedside transition
plan and two navigator contacts in the 30 days after discharge)". Keep the medicines and
appointments detail as a second clause if wanted.

**P7 (MINOR). Spelling mixes US and UK.** The index and README use US spelling ("analyze"). Change:

- randomized-pilot "favoured" to "favored"
- weekly-outcomes "favouring" and "favours" to "favoring" and "favors"
- model-based-over-time "modelling" to "modeling"
- treatment-rules and discharge-to-readmission "judgement" to "judgment"
- schedules-and-intensity "centred" to "centered"

**P8 (MINOR). Precision and sign phrasing in "At a glance".**

- population-impact quotes four decimals ("0.5756", "0.0956 (95% confidence interval 0.0739 to
  0.1173)", "0.0799") where the other pages and its own conclusion use three. Use "from 0.576 under
  current practice to about 0.671, a gain of 0.096 (95% confidence interval 0.074 to 0.117)", and
  "(0.080)".
- weekly-outcomes: replace "adds 0.0248 in week 1 and 0.0114 by week 3" with "adds 0.025 in week 1
  (interval 0.022 to 0.027) and 0.011 by week 3 (0.006 to 0.017)".
- discharge: "would lower readmission by day 90: -17.5 per 100 patients (95% confidence interval
  -22.2 to -12.9)" puts a negative number after "lower". Use "would lower readmission by day 90 by
  17.5 per 100 patients (95% confidence interval 12.9 to 22.2 fewer)". Make the same change in its
  conclusion cell.
- schedules: "the size of the extra is a less validated estimate" is vague. Use "no simulation
  study checks the interval for the size of that extra".

**P9 (MINOR). Caveat wording.** The caveat opens four ways: "The main caveat is" (pilot), "The
answer assumes" (population-impact, weekly), "Both answers are causal only if" (treatment-rules,
discharge), "Both answers assume" (schedules). This variety reads naturally and need not be forced
into one form. The confounder terms vary more ("missing confounder", "hidden confounder",
"unrecorded factor", "hidden cause"). Define it once per page, then use "missing confounder" in
headings, matching point-treatment-tmle's "What if a confounder is missing?".

**P10 (check after re-execution).** Stored protocol outputs in randomized-pilot, discharge (both
protocols) and weekly-outcomes print "Time zero:". The library now prints "Follow-up starts:"
(`src/cleverly/_summary/vocabulary.py:2250`), as the other four pages show. After re-execution,
reread the prose that quotes the label: weekly cell 12 ("time zero") and model-based cell 12. No
callback pins the label.

## 4. What the index still misses

- The randomized pilot's raw comparison is confounded by unequal chances (M5).
- The heterogeneous effect that motivates treatment-rules (m1).
- Dropout on the readmission page (m3).
- The weekly-orders paragraph leaves out the unlogged chances and tracking loss (m9).
- The contract's backlink gaps (B1).
- The orphan flags and slow-job total (M4).
- Optional: population-impact's quarter of unanswered surveys. The row names the decision
  question, and the survey row already covers missing outcomes, so I do not ask for it.

# X88 plan: rewrite the example notebooks for a data scientist who is new to causal inference (rev 2.1)

- Ask (Eric, 2026-10-23 00:15Z): "review and rewrite the examples. consider the audience to be a
  data scientist who is not familiar with the technical material and just wants to quickly grasp
  how to use the library to perform the analysis and interpret the results. the example should
  thus limit jargon and explain it when used, especially avoid jargon particular to the library.
  also update the table of contents to be intuitive landmarks that are graspable by a naive data
  scientist. use this point of view to validate the rewrite. a single thread should handle each
  example."
- Additions (Eric, 00:16Z to 00:17Z): update the docs-writing guidance in `CLAUDE.md` to match;
  the plan must extend to the other docs later; "we are starting with the examples though which
  are thick with AI smell".
- Row id: X88. Checked: TRACKER log 2026-10-22 21:00 names X88 as next free; `docs/roadmap.md` on
  cleverly-tmle main a9c6f66f has no X88 heading.
- Base surveyed: cleverly-tmle main a9c6f66f (after #442). Ten notebooks under `docs/examples/`,
  their callbacks under `tests/unit/tutorial_semantics/`, `docs/examples/index.md`, and
  `docs/development/example-notebooks.md`.
- Rev 2 adopts every finding of the Opus medium review `X88-plan-review.md` (REVISE: 9 major,
  6 minor). Rev 2.1 adopts the re-review (APPROVE WITH CHANGES: 2 major, 4 minor). Section 10
  maps each finding to its change.
- This thread plans only. Per-notebook threads do the rewrites.

## 0. What the survey found

| finding | evidence |
| --- | --- |
| The notebooks are long and dense: 4,000 to 7,800 words of prose each, 23 to 40 markdown cells | prose words per notebook: point-treatment 4,358; survey 4,012; twins 4,529; longitudinal 5,643; cross-fitting 5,895; collaborative 6,100; offers 6,763; msm 7,320; interventions 7,330; pricing 7,811 |
| The reader meets theory before code. Point-treatment reaches its first fit after a situation table, a five-row graph table, a four-row identification table, a seven-row "why this method" table and a terms table | `point-treatment-tmle.ipynb`, cells `title` and `plan` |
| Library and theory jargon runs through the prose without a plain meaning: nuisance, targeting, influence curve, clever covariate, Riesz representer, $\nu^2$, `cf_y`, `cf_d`, rung `L0`, registry, `Covered:`, protocol fingerprint, review probe, registered study, stacked CV-TMLE (Levy), OAT, plasmode | every notebook; for example the refutation reading of `collaborative-tmle.ipynb` explains why a `Covered:` sentence names a longitudinal row |
| The "AI smell" Eric names has concrete, repeated forms | section 1.4 lists them with examples from these notebooks |
| Some jargon comes from library output, not from the prose. `refute(...).summary()` prints `rung`, `L0`, `ok -`, and a `Covered: methods ['LTMLE'] ...` sentence that names a row unrelated to the fit | stored output of cell `refutation` in `collaborative-tmle.ipynb`; built in `src/cleverly/validation/_interpretation.py:1340-1348` |
| The house rules cause part of the problem. `CLAUDE.md` asks for one idea per sentence, a table wherever content is parallel, and Simplified Technical English. `example-notebooks.md` makes every reading start with `**What this output tells you.**` and fixes a 14-row outline that puts the protocol, identification, and theory before the estimate | `CLAUDE.md` "Documentation writing"; `docs/development/example-notebooks.md` lines 44 to 64 and 186 |
| The headings are method steps, not reader landmarks: "Step 5: design and identification", "Step 10: refutation, what a refit can show", "Step 12: consent exchangeability, how much a recorded cause moves the estimate". The prose refers to steps by number about 350 times | heading list of each notebook; count of "Step N" in markdown |
| Eight cross-notebook links point at heading anchors of `point-treatment-tmle.ipynb`, from six other notebooks. All ten notebooks, `docs/getting-started/quickstart.md:11` and `example-notebooks.md` (lines 59, 134) link to `index.md#the-program`, `#the-shared-study-design` or `#the-retailer-program` | `grep -rno "ipynb#" docs`; `grep -rn "index.md#" docs` |

## 1. The style guide

Item (0a) lands this section as `docs/development/writing-for-readers.md` in cleverly-tmle, with
the reviewer instructions of section 3 and the persona cards. It is written for every reader-facing
page (section 7), with one reader per documentation area (1.1). (0a) may tighten wording but not
change a rule without a plans change.

### 1.1 The readers

| area | reader | what changes |
| --- | --- | --- |
| `docs/examples/`, `docs/getting-started/`, `docs/user-guide/`, `README.md`, `docs/index.md`, `docs/workflow.md` | the data scientist below | every rule of 1.2 to 1.4 |
| `docs/technical-reference/` | a statistician who knows causal inference and wants the exact conditions | terms of art and formulas stay; tables stay the main device where the reader compares rows; the tells of 1.4 and rules R5, R10, R13, R14 apply |
| `docs/development/` and other pages under `docs/` (`docs/README.md`, `architecture-invariants.md`, `roadmap.md`, `references.md`) | contributors | the tells of 1.4; no persona review |

The data scientist:

| knows | does not know |
| --- | --- |
| Python, pandas, scikit-learn; fitting and validating a predictive model; train/test splits and cross-validation | causal inference theory: potential outcomes, identification, efficiency theory |
| regression, confidence intervals, p-values, standard errors | TMLE, influence curves, double robustness, positivity as a term, estimands as a term |
| that correlation is not causation, and roughly what a confounder is | `cleverly`'s object model and vocabulary: protocol, design, identify, method, assessment, refute, support labels, evidence registry |

Their goal: run this kind of analysis on their own data this afternoon, and explain the result to
a manager who asks "so did it work, and how sure are we?". They skim. They read the code and the
first sentence after each output. They come back to the details only if something looks wrong.

### 1.2 Rules

| # | rule | why |
| --- | --- | --- |
| R1 | Lead with the answer. Open each notebook with an "At a glance" cell: the question in one sentence, the answer with its interval in plain words, the one caveat that matters most, and the section list | the reader decides in 30 seconds whether this page is theirs |
| R2 | Put the main path first: data, the naive comparison, setting up the analysis, the estimate, checks, the conclusion. Move theory and comparisons between estimators into "Go deeper" sections after the conclusion, unless the lesson is the point of the page (section 2 marks those) | the reader wants to run the analysis before learning why it works |
| R3 | Define each unavoidable technical term in plain words the first time it appears, in the sentence that uses it. Link to the reference for the precise version | a separate terms table is read once and forgotten |
| R4 | Do not lean on `cleverly`'s internal vocabulary. Say what the code does in ordinary words, then give the API name in backticks: "describe the study (`StudyProtocol`)". Section 1.3 lists the replacements | library terms are the hardest jargon: the reader cannot look them up elsewhere |
| R5 | After each output, say what to look at and what it means, in two to four sentences. Point at the line or column. Do not restate every number | the reader needs the reading, not a transcript |
| R6 | Quote a number at the precision a decision needs: an effect to two or three significant figures. The narration test accepts a prose decimal within half a unit of its last written place (`tests/unit/tutorial_semantics/__init__.py:269-274`), so rounding in prose needs no new print. Do not round so far that the check stops meaning anything (no "0.3" for 0.2649) | 0.0021809 tells the reader nothing that -0.002 does not |
| R7 | Keep every statistical claim accurate. Simplify by choosing what to say, never by saying something false. A condition the claim needs stays in the sentence, in plain words. Formulas, derivations, exact conditions, and probe numbers go in a collapsed `:::{dropdown} Details` block or on the linked reference page | accuracy is not negotiable; density is |
| R8 | Write paragraphs, not tables, unless the reader compares several items across the same columns. A table with one or two rows, or a table of reasons, is a paragraph. Keep a paragraph to six sentences (`tests.prose` gates this) | the table-per-idea habit is the strongest machine tell in these notebooks |
| R9 | Vary sentence length and join related ideas, but do not make any connective a habit. Keep a sentence under about 30 words, most well under | runs of one-idea sentences read as a list with full stops; a repeated "because ... so ..." is a new template |
| R10 | State a caveat once, where it matters, in its strongest true form. Say once, in "What we can and can't conclude", that the page shows one simulated draw | repeated caveats teach the reader to skip them |
| R11 | Use the program's own words: "patients", "the navigation offer", "the experience score", "customers", "price". Use symbols ($A$, $W$, $Y$) only beside a formula or inside Details | the reader thinks in the business problem |
| R12 | Print only the part of a library summary the reader needs, with plain labels, unless the page teaches the summary itself. Show a full `summary()` once per notebook and say which lines matter | 40 lines of output bury the two the reading uses |
| R13 | Write headings as landmarks a newcomer recognizes: a question, a task, or a plain noun phrase in sentence case. No "Step N:" prefixes and no theory terms in headings, except a method's plain name where the page compares methods ("standard TMLE", "collaborative TMLE"), defined in the first sentence under it. Refer to another section by its name, not a number | the sidebar is the reader's map |
| R14 | Link to another notebook's file, not to its heading anchors, and name the section in words. The link test resolves a fragment only against a heading (`tests/unit/test_documentation_links.py:143`), so the only safe anchor is a heading that is meant to stay, such as the three index headings section 2 keeps | headings change in this rewrite and later |
| R15 | Use backticks only for code, column names, and an output token the reader must find. Do not backtick every printed word | backticks everywhere read as machine output |

Rules kept from the current house style: active voice with a named actor; one word for one
meaning; no em dash or ` -- `; evidence for each material claim (a source, a test, a stored
output, or a stated condition); check each scientific claim against code, tests, artifacts, and
sources; no empty transitions or intensifiers (the `tests.prose` rules).

### 1.3 Library vocabulary and its plain replacement

The prose must not lean on the left column. The right column is how to say it accurately. The API
name may follow in backticks.

| term | say instead |
| --- | --- |
| estimand | "the quantity we want to estimate". Define "estimand" once if the page uses the word more than twice |
| protocol, `StudyProtocol`, fingerprint | "the study description": who is in the study, when follow-up starts, what each option means, what the outcome is. The fingerprint is "an ID that ties each result to the description it came from"; mention it at most once |
| design, identify, identification | "tell `cleverly` which column is the treatment, the outcome, and the variables to adjust for"; "write down what must be true for the answer to be causal, and mark which of those the data can check" |
| nuisance (models), Q, g | "the outcome model" (predicts the outcome from treatment and covariates) and "the treatment model" (predicts who gets the treatment). Where present: "the response model" (who answers the survey), "the censoring model" (who stays in follow-up) |
| targeting, fluctuation, clever covariate | "a correction step that uses the treatment model to remove the bias the outcome model leaves" |
| influence curve | avoid. If needed: "the standard error comes from how much each row moves the estimate" |
| positivity, overlap | "overlap": in general, "the data hold people like each patient under the option the question asks about". Per page: treat-all versus treat-none: "every kind of patient had a real chance of either option"; a rule: "every patient had a real chance of the option the rule assigns"; an odds change (incremental): needs no overlap condition, so say so; a dose shift: "the raised dose falls where similar patients actually received doses"; over time: "at each step, and for staying in follow-up" |
| support report | "the overlap check". Never "support" alone, which collides with the support labels below |
| double robustness | "the point estimate stays on target in large samples if either the outcome model or the treatment model is right. The interval needs both to be reasonably accurate" |
| cross-fitting, CV-TMLE, folds | "each row's predictions come from models trained without that row, like out-of-fold predictions in cross-validation" |
| truncation, `q_bounds` | "a cap on extreme weights"; "the known range of the outcome (0 to 1 here)" |
| refute, placebo, `random_common_cause`, subset, plasmode, generated outcome | "try to break the result": "shuffle the treatment, so the estimate should be about zero"; "add a column of pure noise, so the estimate should barely move"; "refit on random 70% samples, so the spread should match what the standard error predicts for samples of that size"; "replace the outcome with one where we know the answer" |
| rung, `L0`/`L1`/`L2`, verdict, registry, `VERDICT_EVIDENCE`, `Covered:` | "`cleverly` gives a pass or fail only when a simulation study backs that check for this kind of fit. Here no study does, so it shows the numbers and you judge them". Where an `L1` reading prints, say what that level reads on that page |
| sensitivity analysis, robustness value, `cf_y`, `cf_d`, $\nu^2$, Riesz representer | "how strong would a missing confounder have to be to erase the effect?" Symbols go in Details |
| benchmark | for the omitted-variable bound: "a confounder as strong as `discharge_risk` could move the estimate at most this far, under the bound's assumptions". For a refit that drops a covariate (longitudinal, offers): "dropping this variable moves the estimate this far; that is a comparison, not a bound" |
| E-value | "how strongly a missing confounder would need to be linked to both the treatment and the outcome to explain the effect away" |
| registered study, review probe, method evidence | "a simulation study that checks this method"; "a simulation we ran for this page (script ...)" |
| support label (`supported`, `experimental`) | "`cleverly` marks a result experimental when no validation study covers its setup" |
| ATE, ATT, ATC | "the average effect if everyone got the offer versus no one" (ATE); "the effect among those who actually got it" (ATT). Keep the acronym after the first definition |
| MSM, LTMLE, C-TMLE, OAT, MTP, IPSI | spell out once in plain words ("a trend line across the three schedules"; "a method for treatments that repeat over time"); keep the acronym only where the API name needs it |

### 1.4 Machine-writing tells to remove

| tell | example now | what to do |
| --- | --- | --- |
| a fixed boilerplate opener | `**What this output tells you.**` before every output, 9 to 18 times per notebook | start with the finding |
| bold lead-in labels | "**Placebo.**", "**Subset.**" at the head of bullets | write the sentence |
| a table where a sentence fits | "Why this method" feature/choice tables; one-row "caution / why" tables | write the paragraph (R8) |
| narrating the page | "The table gives the answer and its limits." "The code prints the rows that need attention and three reports." "Name the mechanism before reading the numbers." | delete; let the heading and the code say it |
| restating output digit by digit | "The t statistics are -0.35605 (p = 0.726) and -0.36553 (p = 0.719) on 19 degrees of freedom" | give the conclusion and the one number that carries it (R5, R6) |
| repeated defensive caveats | "One draw is not a coverage result", "One draw shows a pattern, not a property", "on this draw" up to six times per page | say it once (R10) |
| stacked qualifiers | "asymptotically valid under positivity, the declared independence of the rows, and a rate condition on the nuisances" in the main reading | main text: "valid in large samples when both models are reasonably accurate"; the exact condition in Details |
| the "X, not Y" antithesis as a habit | 14 in interventions, 9 in msm | keep one where the contrast is the point; otherwise state X |
| runs of one-idea sentences | "The arms differ before the offer. The mean `discharge_risk` is 0.226 among offered patients and -0.219 among the others." | join related ideas (R9) |
| generic signposting and summary closers | "The analysis supports one statement." "Each choice below follows from a feature of the problem." | delete or replace with the statement itself |
| checklists of what is not concluded | five-bullet "The analysis does not support these conclusions" | two or three sentences on the limits a reader would reach for |
| abstract vocabulary | "the mechanism", "the reading", "the configuration", "the law" | name the thing: "the simulated data", "this fit", "the treatment model" |
| backticks on every output token | 528 backticks in pricing | R15 |
| template sameness across pages | every page with identical heading sets and an "At a glance" in one fixed mold | vary wording to fit the page; (z) checks across pages |
| em dashes, `--`, "it is worth noting", "Notably," | gated by `tests.prose` | keep gated |

### 1.5 The persona cards

The persona reviewer of section 3 receives one card and nothing about the library.

Data scientist (examples, getting started, user guide):

> You are a data scientist with five years of experience. You use Python, pandas and
> scikit-learn daily, you know regression, cross-validation, confidence intervals and p-values,
> and you know that correlation is not causation. You have never studied causal inference
> formally and have never used `cleverly`. You were asked to estimate whether a program worked,
> using observational data, and to explain the answer to your manager by tomorrow. Read the page
> the way you would: skim, read the code, read the first lines after each output. Flag every
> place where you do not know what a word means, why a step is there, what an output is telling
> you, or what to do next. You may know some of these terms from elsewhere; flag a term anyway if
> the page uses it without saying what it means here.

Statistician (technical reference, for section 7): a biostatistician who knows potential
outcomes, TMLE and semiparametric efficiency, and who wants the exact estimand, the conditions,
and the evidence, without reading around filler.

## 2. Tables of contents: section landmarks for each notebook

Headings: "At a glance" and each main-path landmark are level two. "Go deeper" is level two, and
each lesson under it is level three. The owning thread may merge, split, or rename a landmark when
the persona review shows a clearer one, and records the change in its PR body. "Was" names
today's steps.

Shared skeleton:

| landmark | content | was |
| --- | --- | --- |
| At a glance | the question, the answer with its interval, the main caveat, the section list | new |
| The question | the decision, who it applies to, what is compared, in business words; the quantity in one plain sentence | `title`, `plan` |
| The data | what one row is, the columns, the known answer of the simulated data | data step |
| Why a simple comparison misleads | the naive difference and why it is off | association step |
| Set up the analysis | the study description, the roles of the columns, and the conditions the answer needs, each marked "the data can check this" or "this needs judgment" | protocol and identify steps |
| Estimate the effect | the fit, with each setting explained in a short list | main fit |
| Check the fit | overlap and model checks, in plain words | assessment |
| Try to break the result | the refutation checks | X86 refutation step |
| What if a confounder is missing? | sensitivity | sensitivity step |
| What we can and can't conclude | the answer for the manager, the conditions it rests on, the limits | `interpret` |
| How we know the method works | short: the simulation study that checks the method, and what it does not cover | `method-evidence` |
| Go deeper | page-specific lessons | theory and comparison steps |
| Where to go next | the next notebook | `where-next` |

The sidebar shows each notebook's H1 title. The title names the data situation first, so a reader
finds the page that fits their problem, then the page's question. (z) also groups the toctree
under captions (section 2.1).

| notebook | H1 title | landmarks ("+" page-specific; "(main)" a lesson that stays on the main path because it is the page's point) |
| --- | --- | --- |
| point-treatment-tmle | One treatment, one outcome: did the navigation offer improve experience scores? | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; Estimate the effect; + What happens when a model is wrong (main; was Step 7, and it answers "why not just run a regression?"); Check the fit; + Does capping extreme weights change the answer?; Try to break the result; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Where to go next |
| cross-fitting | Flexible models and grouped patients: the navigation offer across navigator teams | At a glance; The question; The data; Set up the analysis; Estimate the effect with out-of-fold predictions; + Why predicting on the training rows misleads (main); + Patients who share a navigator team (main); Check the fit; Try to break the result; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Go deeper: + Does the random fold split matter?; Where to go next |
| collaborative-tmle | A variable that strongly predicts treatment: when staffing drives the offer | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate with standard TMLE; + Estimate with collaborative TMLE; + What staffing does to each treatment model (main); Check the fit; Try to break the result; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Where to go next |
| interventions | Policies, not treat-all: three ways to change who gets navigation | At a glance; The three proposals; + Why "offer everyone" does not answer these questions (main); The data; + Proposal 1: offer navigation to higher-risk patients only (estimate; "Is there enough data for this rule?"); + Proposal 2: double each patient's odds of an offer; + Proposal 3: raise navigation intensity by half a level (estimate; "The capacity cap changes the question" (main); "Is there enough data for this raise?"); Try to break the results; What if a confounder is missing?; What the results mean for the office; How we know the methods work; Where to go next |
| survey-nonresponse | Missing outcomes: when many patients skip the follow-up survey | At a glance; The question; The data; + Who answers the survey; Set up the analysis; Estimate the effect; + What you get from respondents only (main); Check the fit; Try to break the result; + What if non-responders differ in ways we can't see?; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Where to go next |
| longitudinal-survival | Time to an event, with a competing event: readmission when some patients die first | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate readmission and death risk by day 30 and 60; + Compare the follow-up plans; + Why treating death as dropout answers a different question (main); Check the fit; Try to break the result; + How much does each recorded variable move the answer?; What we can and can't conclude; How we know the method works; Where to go next |
| msm-projections | Many treatment levels, one trend: summarizing three visit schedules | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate each schedule's average score; + Fit the trend line; + A trend line is a summary, not a fitted curve (main); + Code the schedules to match the board's question; Check the fit; Try to break the result; What if a confounder is missing?; What the analysis tells the board; How we know the method works; Go deeper: + The weights are part of the question; + A check with a model that cannot miss; Where to go next |
| sequential-offers | Treatments repeated over time: which weekly offer policy brings the most orders? | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate and compare the five policies; + Comparing two policies on the same customers (main); Check the fit (absorbs "Validation: what each check can and cannot show"); Try to break the result; + A dry run on fresh simulated customers; + What if customers who withdraw consent differ?; What we can and can't conclude; How we know the method works; Go deeper: + What the logged offer probabilities buy you; Where to go next |
| sequential-pricing | A continuous treatment over time: what a 12% price rise does to renewals and revenue | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Effect on renewals; + Effect on revenue; + Why one regression cannot answer a month-by-month question (main); + Is there enough data for a bigger price rise?; Check the fit (absorbs the validation section); Try to break the result; + What this analysis cannot check; What we can and can't conclude; How we know the method works; Where to go next |
| twins-causal-inference | Real data: does maternal smoking lower twins' birth weight? (after X86 (j)) | At a glance; The question; + Build the study group from the birth records; Why a simple comparison misleads; Set up the analysis; + Estimate the effect among smoking mothers; + Why we do not adjust for how early the twins were born (main); Check the fit; Try to break the result; What if a confounder is missing?; + Did we adjust for too much?; What we can and can't conclude; How we know the method works; Where to go next |

### 2.1 The examples index (item (z))

`docs/examples/index.md` becomes the landing page. It keeps the three headings that about 20
inbound links target, with their exact text: "The program", "The shared study design", and "The
retailer program". It adds landmarks around them:

| landmark | content |
| --- | --- |
| Start here | one paragraph: what these examples are, and which page to read first |
| Find the example for your problem | one table: your data situation in plain words ("treatment given once, outcome measured later"; "some outcomes are missing"; "treatment repeats over time"; "you want to compare policies, not just treat-all versus treat-none"), the example, and the trap it shows in one plain phrase |
| The program | the simulated health program, shortened |
| The shared study design | kept; the design table may move into a dropdown |
| The retailer program | shortened |
| A real-data example | twins |

The toctree is split under captions, for example "Start here", "One treatment, one outcome",
"Missing or censored outcomes", "Policies and treatment levels", "Treatments over time", "Real
data". (z) may refine them after its persona review.

## 3. Validation: the reader-persona review

Each notebook passes four checks before its PR opens. All run on the branch (project rule:
reviews on branches; open the PR only to merge). (0a) puts the procedure, the persona cards, and
the reviewer prompts in `writing-for-readers.md`, and adds the renderer
`scripts/render_for_reader_review.py` to cleverly-tmle, so the procedure works for any page.

### 3.1 Mechanical report

`scripts/render_for_reader_review.py <page>` writes two files. The first is the reader's view:
every markdown cell, code cell, and stored output in order, with dropdowns marked and cell ids
shown. The second is a report:

| measure | pass |
| --- | --- |
| `**What this output tells you.**` and any other repeated bold opener | 0 |
| headings or prose that number steps: "Step 7", or a numbered heading such as `## 1. Setup` (`^#+ \d+\.`) | 0 |
| words of prose on the main path (before "Go deeper", excluding dropdowns and code) | at most 2,000; at most 2,600 for interventions, sequential-offers, and sequential-pricing, which carry two or three analyses |
| words inside dropdowns, per dropdown | reported; the accuracy reviewer confirms each dropdown holds only formulas, exact conditions, derivations, and probe numbers (R7), not main-path explanation |
| first occurrence of each 1.3 left-column term in prose outside code and Details | each listed with its cell id; the persona and accuracy reviewers confirm a plain definition at or before it |
| tables in prose | listed with row and column counts; a table with fewer than three rows needs a reason |
| "on this draw" and "X, not Y" counts | reported; the persona judges them as tells |

### 3.2 Answer key and claim ledger (before the first persona round)

The owning thread writes `reviews/x88/<stem>/key.md` in the plans repo: Q7 (below), the correct
answer to each quiz question, and a claim ledger. The ledger lists every scientific claim of the
notebook before the rewrite (cell id and sentence) and its fate: kept, simplified (with the new
sentence), moved to Details, moved to a linked page (named), or dropped (with the reason). A claim
is dropped only when it is redundant or no longer true. The accuracy reviewer approves the key and
Q7 before the first persona round, so the author does not set an easy question.

### 3.3 Persona review (Opus 5.5 medium, isolated)

A fresh Opus medium reviewer gets only the reader's view, the data-scientist card, section 1.4,
and these instructions. It has no repository access. It returns:

1. Flags, each with the cell id, the quoted text, and a class:
   - **blocking**: a term the reader needs and is not given, even if the reviewer knows it from
     elsewhere; a step whose purpose is unclear; an output with no reading, or a reading that does
     not say what to look at; a conclusion not stated in plain words; library vocabulary from 1.3
     without a plain meaning; code the reader would change for their own data with no hint which
     lines.
   - **tell**: an instance of a 1.4 row.
   - **minor**: wording that slows the reader.
2. Answers to the quiz, each citing the cell ids it relies on. An answer with no supporting cell,
   or one that uses knowledge the page does not give, counts as wrong.
   - Q1. What decision or question does this analysis answer?
   - Q2. What is the answer, with its uncertainty, in words a manager understands?
   - Q3. Why is the simple comparison wrong here?
   - Q4. What must be true for the answer to be trusted, and which of those can the data not
     check?
   - Q5. Which lines would you change to run this on your own data?
   - Q6. What should you not conclude from this page?
   - Q7. The page-specific question from the key.
3. The page's structure as the reader would describe it from the headings, any heading that did
   not predict its content, and whether "At a glance" gave the answer without scrolling past code.

### 3.4 Accuracy review (Opus 5.5 medium, full repository)

A second Opus medium reviewer, with repository access, checks every claim in the rewritten prose
against the stored output, the code, the technical reference, and the registered study it cites.
It checks the claim ledger: no claim lost without a reason, no simplification that makes a claim
false, every condition a claim needs still present in plain words or in Details. It confirms
that no main-path explanation hides in a dropdown to meet the word budget. It grades the
quiz answers against the key, using the cited cells.

### 3.5 Pass criteria

| criterion | pass |
| --- | --- |
| mechanical report | every row of 3.1 passes |
| blocking flags | none open |
| tells | none open; a retained instance needs a one-line reason in the PR body |
| quiz | Q1 to Q7 correct and supported by cited cells |
| At a glance | the persona found the answer there |
| accuracy review | no finding open |
| claim ledger | every claim has a fate; every "dropped" has a reason |
| headings | the persona's description of the structure matches the landmarks |
| tests | section 5 passes |

A fix round repeats the persona review with a fresh reviewer, because a reviewer who saw the
earlier version reads the fix as already understood. After three persona rounds without a pass,
the thread reports the open flags to Eric with its recommendation.

### 3.6 Baseline

Item (0b) runs 3.1 and 3.3 on the notebooks with no open X86 branch (b, d, e, g, h, i). The
results (`reviews/x88/baseline/<stem>.md`) give each owning thread its starting list, test the
card and the flag classes, and collect every flag that points at library output rather than prose.
The X88 threads of point-treatment, collaborative, survey, and twins run their own baseline first,
after their X86 PR merges.

## 4. Items, ownership, and how X88 composes with X86

### 4.1 One owner per notebook

Each notebook has exactly one owning thread at a time. While a notebook's X86 item has an open
branch or PR, the X86 thread owns it. When that X86 PR merges, ownership passes to the notebook's
X88 thread, which then owns every later edit to it, including the remaining X86 items:

| notebook | X86 state (coordinator, 2026-10-23 00:15Z) | X88 thread starts when | remaining X86 work it takes over |
| --- | --- | --- | --- |
| point-treatment-tmle (pilot) | (a) in progress | (0a) merged and X86 (a) merged. Its PR also waits until collaborative-tmle's two links to point-treatment anchors are file links: the coordinator asks the X86 (c) thread to make that markdown-only edit in its own branch; if X86 (c) merges first, the pilot makes it under the exception below | (a2) Γ bounds, when X82 part H and study SH merge. If they merge before the rewrite PR, (a2) goes in it; otherwise the same thread lands (a2) as a follow-up PR written to the guide |
| cross-fitting | (b) merged | the pilot merged | none |
| collaborative-tmle | (c) in progress | the pilot and X86 (c) merged | none |
| interventions | (d) merged | the pilot merged | none |
| msm-projections | (e) merged | the pilot merged | none |
| survey-nonresponse | (f) in progress | the pilot and X86 (f) merged | none |
| longitudinal-survival | (g) merged | the pilot merged | none |
| sequential-offers | (h) merged | the pilot merged | none |
| sequential-pricing | (i) merged | the pilot merged | (i2) the band-rank placebo, when X82 part J and study SJ merge; same rule as (a2) |
| twins-causal-inference | (j) in progress (outcome switch to birth weight) | the pilot and X86 (j) merged | none |

A thread that holds a notebook for (a2) or (i2) stays open until that work merges. The X86 plan
and TRACKER record the handover, so no Sonnet X86 thread also picks up (a2) or (i2).

One exception to single ownership: a thread that renames headings may retarget inbound links in
other notebooks' markdown cells (R14 makes them file links). A markdown edit does not change the
execution stamp. The thread brings in main first and touches nothing else in those notebooks.

### 4.2 Items

| item | what | model | waits on |
| --- | --- | --- | --- |
| (0a) | cleverly-tmle PR. (1) `docs/development/writing-for-readers.md`: section 1, the procedure of section 3, the reviewer prompts. (2) `scripts/render_for_reader_review.py` with a unit test. (3) The `CLAUDE.md` change of section 6, the matching edit of `docs/development/contributing.md` "Write documentation", the `tests/prose.py` docstring, and `SENTENCE_WORDS` 25 to 30 (report only). (4) `docs/development/example-notebooks.md` disposed section by section (table 4.3). (5) The X88 roadmap entry, and X69's line "Keep a table where the content is parallel" (`docs/roadmap.md:832`) changed to point at the guide. (6) The eight point-treatment anchor links turned into file links in the notebooks with no open X86 branch (cross-fitting, msm, longitudinal, offers, pricing); collaborative's two links are changed by the X86 (c) thread, or by the pilot if (c) merges first (4.1) | Opus medium writes and reviews | this plan merged |
| (0b) | baseline of 3.6, plans repo only; `reviews/x88/library-output.md` lists the library-output problems, with a recommendation for each: print selected fields (R12) in the notebook, or change the library | Opus medium | (0a) |
| (P) pilot | point-treatment-tmle rewrite, full section 3. The pilot may amend the guide in its PR when a rule does not work in practice; wave B starts after that merges | Opus medium writes and reviews | (0a); X86 (a) merged |
| (B) | the other nine notebooks, one thread each, in parallel under the 4.1 gates | Opus medium writes and reviews | (P) merged; (0b) for its notebook |
| (z) | `docs/examples/index.md` (2.1), the toctree captions, a persona review of the index, and a cross-page check: the reviewer reads the "At a glance" cells and heading lists of all ten notebooks side by side and flags template sameness (1.4) | Opus medium | all of (B) merged |
| (L) | only if (0b) recommends a library change: plain wording of the summary strings the notebooks print (for example `refute(...).summary()`: `rung`, `ok`, `Covered:`). It is a code change with a design note: `src/cleverly/validation/_interpretation.py:1340-1348`, `refute.py:800`, and about eight unit tests assert the strings; the longitudinal-survival code cell `refute-checks` parses `Covered:`; `collaborative_tmle.py:229-230` asserts "This fit differs on method 'TMLE'". It updates those tests, callbacks, code cells, and the prose that quotes the tokens, and re-executes every affected notebook | Opus medium | X82 parts H and J merged (they change the same code); (z), (a2), and (i2) merged or explicitly abandoned, so it is the only writer of the notebooks it touches. Re-executing twins needs network access to raw.githubusercontent.com |

Model choice: the rewrites are judgment work (deciding what a claim can lose and stay true), so
Opus medium writes them, under the project rule "pick the option that is best on its merits,
never a cheaper one that gives poorer results". Every notebook prints selected fields under R12
in the meantime, so no rewrite waits for (L).

### 4.3 How (0a) disposes of `example-notebooks.md`

| section (lines on a9c6f66f) | disposition |
| --- | --- |
| intro, "What a tutorial notebook consists of", the test table (1 to 42) | keep; the reader line points to the guide |
| "The cell outline" (44 to 77) | replace the 14-row outline with the skeleton of section 2 and the cell ids callbacks read; drop the `**What this output tells you.**` rule; keep the no-refusal table |
| "The situation step" (79 to 85) | keep "draw a graph only when it informs"; replace the per-arrow table rule with "say what each arrow and missing arrow assumes, in prose; a table only for four or more arrows" |
| "Comparisons" (87 to 98) | keep the content rules; the comparison goes under "Go deeper" unless it is the page's point |
| "The data step", "The protocol step" (100 to 160) | keep the rules; the protocol prints once, read in plain words (1.3) |
| "Rules for code cells" (162 to 179) | keep; add R12 |
| "Rules for markdown cells" (181 to 202) | rewrite: the reading rules become R5, R6, R10; keep the accuracy rules (seed sweep before "sampling variation", source of repeated-draw numbers, `contrast` for two estimates, sensitivity only where derived, "not defined" only with a source; a support or calibration reading names the fitted model it comes from and what that model cannot see); replace "says on this draw" with R10's one statement plus a plain qualifier where a sentence states a draw-specific relation; R15 replaces the backtick rule |
| concept table (204 to 216) | replace with section 1.3 |
| anchor note (218 to 219) | replace with R14 |
| sensitivity table (221 to 249) | keep the content; the refutation row's "quote the scope sentence" becomes "say in plain words whether a study backs a pass or fail" |
| "The method-evidence step" (251 to 262) | keep; the landmark is "How we know the method works", and the review-probe sentence uses 1.3 wording |
| "Write the callback" (264 to 282) | keep; add: keep markdown cell ids and the `text` graph fence that callbacks read |
| "Convert a tutorial" (284 to 339) | keep as the execution procedure; add the section 3 checks |
| "Share one machine" (341 to 350) | scope to local machines; in the cloud each thread runs `nox -s docs` once before its PR |
| "Do not edit shared files" (352 to 366) | replace the notebook part with the ownership rule of 4.1 and the shared-file rules of section 5. Keep the rule that a thread reports, and does not edit, shared infrastructure: `tests/unit/test_documentation_runtime.py`, `tests/unit/tutorial_semantics/__init__.py`, `tests/documents.py`, `tests/notebooks.py`, `tests/conftest.py`, `scripts/execute_notebook.py`, `docs/conf.py`, `pyproject.toml`, `uv.lock`. The report goes to the coordinator |

### 4.4 Order with X68 and X69

X88 runs before X68 (worked examples) and X69 (documentation review), which stay last. X68's
"review every worked example and update it" is then mostly done; X68 keeps "add examples for
methods without one" and writes them to the guide. X69 uses the guide.

## 5. Per-notebook procedure and test impacts

1. Branch from cleverly-tmle main. Read the notebook, its callback module, the baseline review
   (or run it), and the notebook's X86 row. Write the key and the claim ledger (3.2) and get them
   approved.
2. Rewrite the markdown cells to sections 1 and 2, including every in-prose step number. Change
   code cells only to print what the reading needs (R12), to reorder for the main path (R2), or to
   print the "At a glance" numbers. Keep every code cell id, markdown cell id, and `text` graph
   fence a callback reads. Keep the fits unchanged: same learners, seeds, sizes, and order of
   random draws.
3. Format, lint, execute with `python scripts/execute_notebook.py <path>`, confirm `--check`, and
   confirm line-feed endings, as "Convert a tutorial" says. Diff the stored outputs against the
   pre-rewrite notebook: only intended print changes may differ, and no estimate may move.
4. Update `tests/unit/tutorial_semantics/<module>.py` (table below).
5. Run section 3 to its pass.
6. Run the checks below. Bring in main, rerun `python -m tests.prose --update` and judge, rerun
   the link test, then open the PR, wait for green test jobs, admin-merge, tell the coordinator.

| test or tool | impact | what the thread does |
| --- | --- | --- |
| `test_every_narrated_decimal_matches_a_stored_output` | a prose decimal must match a stored output within half a unit of its last place | round in prose (R6); add a print only when the number is not printed at all |
| `UNPRINTED_DECIMALS` | an entry whose decimal no longer appears in the prose fails (`test_documentation_runtime.py:733`) | remove stale entries; keep the source note for each kept one |
| callbacks that read markdown | `sequential_offers.py` (graph fence, line 184), `sequential_pricing.py` (`_MARKDOWN_IDS`, the graph fence at line 222, and the rule at lines 1368 to 1370 that allows "cap" only in `plan`), `twins_causal_inference.py` | keep the cell ids and fences they read; rewrite assertions for the new prose; keep each assertion that still states a true relation |
| `twins_causal_inference.py:58-64` | asserts that every code cell is followed by a markdown cell starting `**What this output tells you.**` | delete this assertion; it enforces the removed opener |
| `stored_output(NOTEBOOK, cell_id)` assertions | a removed print breaks them | keep cell ids; if a print goes, assert the namespace value instead |
| the execution stamp | any code-cell change needs re-execution | re-execute after the last code edit |
| `test_documentation_links.py` | heading anchors change | R14; retarget inbound links under the 4.1 exception; run the link test over all docs |
| `tests/prose-report.md` | each branch's `--update` makes the others stale | rerun `--update` after bringing in main, immediately before each merge |
| `test_every_published_figure_has_a_non_image_companion` | a figure needs printed values | keep the printed companion |
| fast-tier time | reordering and prints can change it | stay within 1.1 times the time before the rewrite; no new fit |
| `nox -s docs` (`-W`) | `:::{dropdown}` needs `sphinx_design` and `colon_fence` (`docs/conf.py:29`, `:54`) | build the docs once before the PR |

Statistical content does not change in X88. A rewrite that finds a wrong claim fixes it and says
so in the PR body. A fix that needs a code or study change goes to the coordinator first.

## 6. The `CLAUDE.md` change (lands in (0a))

Replace the "Documentation writing" section of cleverly-tmle's `CLAUDE.md` with:

> ## Documentation writing
>
> `docs/development/writing-for-readers.md` holds the rules, and names the reader of each area.
>
> | area | reader |
> | --- | --- |
> | `README.md`, `docs/examples/`, `docs/getting-started/`, `docs/user-guide/`, `docs/index.md`, `docs/workflow.md` | a data scientist who knows Python and regression but not causal inference or `cleverly`, and who wants to run the analysis and explain the result |
> | `docs/technical-reference/` | a statistician who wants the exact estimand, conditions, and evidence. Terms of art and formulas stay; the table stays the main device where rows are compared |
> | `docs/development/` and other pages under `docs/` (`docs/README.md`, `architecture-invariants.md`, `roadmap.md`, `references.md`) | contributors |
>
> The points agents miss most:
>
> - On the data-scientist pages, lead with the answer. Put the main path first and theory after it, or in a Details dropdown.
> - For the data-scientist pages, define each technical term in plain words where it first
>   appears, and do not lean on `cleverly`'s own vocabulary (protocol, identify, nuisance,
>   targeting, rung, registry, review probe). Say what the code does, then give the API name.
> - Keep every statistical claim accurate. Simplify by choosing what to say, not by saying
>   something false. A condition a claim needs stays, in plain words.
> - Write paragraphs of at most six sentences. Use a table only when the reader compares items
>   across the same columns.
> - Remove machine-writing tells: boilerplate openers, narration of the page ("the table below
>   shows"), restated output, repeated caveats, stacked qualifiers, runs of one-idea sentences,
>   em dashes, empty transitions. The guide lists them with examples.
> - Headings are landmarks a newcomer recognizes, not numbered method steps. Link to another
>   page's file, or to a heading that is meant to stay; the link test resolves anchors only
>   against headings.
> - Give evidence for each material claim: a source, a test or artifact, or the condition it
>   needs. Check scientific claims against code, tests, artifacts, and sources.
>
> When you rewrite a whole data-scientist page, run the reader review in the guide before you hand
> off. For any doc change, follow the
> [documentation procedure](docs/development/contributing.md#write-documentation): run
> `python -m tests.prose`, judge every finding, refresh the ledger with
> `python -m tests.prose --update`, and record `accepted: <reason>` for each retained finding in
> `tests/prose-report.md`, keeping existing reasons if they still apply. The fast tier rejects
> unjudged findings and stale ledger rows. No tool here certifies plain language or verifies a
> scientific claim.
>
> Scope is `README.md` and every reader-facing Markdown, RST, or notebook source under `docs/`.
> Generated API pages and `docs/_build/` are not source. Rewrite the text a change touches. Do not
> sweep unrelated pages unless the user asks.

This drops the Simplified Technical English alignment (ASD-STE100) with its "one idea per
sentence", the 20- and 25-word limits, and "write a table when content is parallel". Those rules
produce the choppy, table-heavy prose Eric calls AI smell. The rules that served readers stay:
active voice, one word for one meaning, six-sentence paragraphs, no em dashes, evidence for
claims, and checking claims against sources. The technical reference keeps its terms of art and
its tables.

## 7. Extending to the other docs

The guide, the landmark approach, and the reader review work for any page. After X88's notebooks,
the same procedure applies below, one owning thread per group, each with its own key and review.
These are proposals for later items; each needs Eric's go.

| order | pages | reader | note |
| --- | --- | --- | --- |
| 1 | `README.md`, `docs/index.md`, `docs/getting-started/` (index, installation, quickstart) | data scientist | the first pages a newcomer sees |
| 2 | `docs/user-guide/` (estimands, data design, methods and learners, results assessment, longitudinal, capabilities), `docs/workflow.md` | data scientist, after one example | the most library vocabulary; 1.3 is the starting list |
| 3 | `docs/technical-reference/` | statistician | terms of art stay; tells and R5, R10, R13, R14 apply. Method-evidence pages are generated from study records, so their templates change, not the pages |
| - | `docs/development/` | contributors | the tells apply; no persona review |

X69 (documentation review) can absorb orders 2 and 3 if Eric prefers one row. The default is
separate X88 phase-2 items before X69.

## 8. Acceptance

For each notebook: 3.5 passes; fits and estimates unchanged; the fast suite, the link test over
all docs, and `nox -s docs` pass; the implementation review approves. For (0a): `CLAUDE.md`, the
guide, `contributing.md`, `tests/prose.py`, `roadmap.md` (X69) and `example-notebooks.md` agree,
and no doc cites the removed STE rules. For (z): the index passes its own reader review and the
cross-page check.

## 9. Open questions

None for Eric. Two choices the plan makes, which Eric may overrule:

| choice | default |
| --- | --- |
| drop the STE alignment in `CLAUDE.md` | yes, because those rules produce the prose Eric objects to and he asked for the guidance to change; the technical reference keeps terms of art and tables |
| comparisons and theory move after the conclusion as "Go deeper", except where the trap is the page's point | yes, so the reader reaches an answer first |

## 10. Review remediation (rev 2)

| finding | change |
| --- | --- |
| 1 wrong plain replacements | 1.3: subset, overlap per intervention, support report, double robustness, identify, nuisance list, benchmark split, rung wording |
| 2 persona applied repo-wide | 1.1 readers per area; section 6 table; reader review only for whole data-scientist page rewrites |
| 3 rules still needed; renderer location | R8 six sentences; "check claims" kept (1.2, section 6); R14 and section 6 on anchors; renderer and prompts in cleverly-tmle (3, (0a)) |
| 4 index anchors | 2.1 keeps the three headings |
| 5 (0c) | replaced by (L): Opus, after X82 H and J and after (z); R12 meanwhile; the pilot no longer waits on X86 (j) |
| 6 persona knows the jargon | 3.1 mechanical report; quiz cites cells; card says flag anyway; key and Q7 approved first (3.2) |
| 7 "quickly grasp" | main-path word budget and At-a-glance check (3.1, 3.5) |
| 8 sidebar landmarks | H1 titles lead with the data situation; toctree captions (2.1) |
| 9 example-notebooks.md | 4.3 disposes of each section; roadmap X69 line in (0a) |
| 10 R6 rationale | R6 rewritten |
| 11 test gaps | section 5 step 2, step 3, step 6, and the table |
| 12 tells | 1.4 rows added; (z) cross-page check |
| 13 landmarks | point-treatment Step 7 and msm failure mode on the main path; "each treatment model"; heading levels |
| 14 six notebooks | section 0 |
| 15 stale baselines; handover | 3.6 baseline only for merged notebooks; handover recorded in X86 plan and TRACKER |
| re-review 1 pilot breaks collaborative links | 4.1 pilot gate; (0a)(6) |
| re-review 2 (L) against (a2), (i2) | (L) gate; twins network note |
| re-review 3 path | `validation/_interpretation.py` |
| re-review 4 mechanical gaps | 3.1 numbered headings, dropdown words; 3.4 |
| re-review 5 dropped rules | 4.3 calibration-reading rule; shared-infrastructure report list |
| re-review 6 scope | section 6 and 1.1 rows for other docs pages; first bullet scoped; R13 method names |

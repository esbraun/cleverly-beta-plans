# X88 plan: rewrite the example notebooks for a data scientist who is new to causal inference (rev 1)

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
- This thread plans only. Per-notebook threads do the rewrites.

## 0. What the survey found

| finding | evidence |
| --- | --- |
| The notebooks are long and dense: 4,000 to 7,800 words of prose each, 23 to 40 markdown cells | word counts of every markdown cell, per notebook: point-treatment 4,358; survey 4,012; twins 4,529; longitudinal 5,643; cross-fitting 5,895; collaborative 6,100; offers 6,763; msm 7,320; interventions 7,330; pricing 7,811 |
| The reader meets theory before code. Point-treatment reaches its first fit after a situation table, a five-row graph table, a four-row identification table, a seven-row "why this method" table and a terms table | `point-treatment-tmle.ipynb`, cells `title` and `plan` |
| Library and theory jargon runs through the prose without a plain meaning: nuisance, targeting, influence curve, clever covariate, Riesz representer, $\nu^2$, `cf_y`, `cf_d`, rung `L0`, registry, `Covered:`, protocol fingerprint, review probe, registered study, stacked CV-TMLE (Levy), OAT, plasmode | every notebook; for example the refutation readings of `collaborative-tmle.ipynb` explain why a `Covered:` sentence names a longitudinal row |
| The "AI smell" Eric names has concrete, repeated forms here | section 1.4 lists them with examples from these notebooks |
| Some jargon comes from library output, not from the prose. `refute(...).summary()` prints `rung`, `L0`, `ok -`, and a `Covered: methods ['LTMLE'] ...` sentence that names a row unrelated to the fit | stored output of cell `refutation` in `collaborative-tmle.ipynb` |
| The house rules cause part of the problem. `CLAUDE.md` asks for one idea per sentence, a table wherever content is parallel, and Simplified Technical English. `example-notebooks.md` makes every reading start with `**What this output tells you.**` and fixes a 14-row outline that puts the protocol, identification, and theory before the estimate | `CLAUDE.md` "Documentation writing"; `docs/development/example-notebooks.md` lines 44 to 64 and 186 |
| The headings are method steps, not reader landmarks: "Step 5: design and identification", "Step 10: refutation, what a refit can show", "Step 12: consent exchangeability, how much a recorded cause moves the estimate" | heading list of each notebook |
| Eight cross-notebook links point at heading anchors of `point-treatment-tmle.ipynb` (`#step-4-write-the-protocol`, `#step-6-estimate-the-ate`, `#step-10-sensitivity-what-the-fit-cannot-check`), from five other notebooks. A heading rename breaks them | `grep -rno "ipynb#" docs` |

## 1. The style guide

Item (0a) lands this section as `docs/development/writing-for-readers.md` in cleverly-tmle. It is
written for every reader-facing page, not only notebooks (section 7). The text below is the
content; (0a) may tighten wording but not change a rule without a plans change.

### 1.1 The reader

Write for this person. Every rule below follows from them.

| the reader knows | the reader does not know |
| --- | --- |
| Python, pandas, scikit-learn; fitting and validating a predictive model; train/test splits and cross-validation | causal inference theory: potential outcomes, identification, efficiency theory |
| regression, confidence intervals, p-values, standard errors | TMLE, influence curves, double robustness, positivity as a term, estimands as a term |
| that correlation is not causation, and roughly what a confounder is | `cleverly`'s object model and vocabulary: protocol, design, identify, method, assessment, refute, support labels, evidence registry |

The reader's goal: run this kind of analysis on their own data this afternoon, and explain the
result to a manager who asks "so did it work, and how sure are we?". They skim. They read the
code and the first sentence after each output. They come back to the details only if something
looks wrong.

### 1.2 Rules

| # | rule | why |
| --- | --- | --- |
| R1 | Lead with the answer. Open each notebook with an "At a glance" cell: the question in one sentence, the answer with its interval in plain words, the one caveat that matters most, and a short list of the sections | the reader decides in 30 seconds whether this page is theirs |
| R2 | Put the main path first: data, the naive comparison, setting up the analysis, the estimate, checks, the conclusion. Move theory, comparisons between estimators, and failure-mode lessons into "Go deeper" sections after the conclusion, unless the lesson is the point of the page (section 2 says where) | the reader wants to run the analysis before they learn why it works |
| R3 | Define each unavoidable technical term in plain words the first time it appears, in the sentence that uses it. Link to the reference for the precise version. Use the plain word after that whenever it is accurate | a separate terms table is read once and forgotten |
| R4 | Do not use `cleverly`'s internal vocabulary in prose as if the reader knows it. Name what the code does in ordinary words, then give the API name in backticks: "describe the study (`StudyProtocol`)", "check that the data can answer the question (`study.identify`)". Section 1.3 lists the replacements | library terms are the hardest jargon: the reader cannot look them up elsewhere |
| R5 | After each output, say what to look at and what it means, in two to four sentences. Point at the line or column. Do not restate every number | the reader needs the reading, not a transcript |
| R6 | Quote numbers at the precision a decision needs: an effect to two or three significant figures, a probability to two decimals. Print them at that precision in the code, because the narration test compares prose decimals with stored outputs | 0.0021809 tells the reader nothing that -0.002 does not |
| R7 | Keep every statistical claim accurate. Simplify by choosing what to say, never by saying something false. A condition that the claim needs stays in the sentence, in plain words. Precise statements, formulas, derivations, and probe numbers go in a collapsed `:::{dropdown} Details` block or on the linked reference page | accuracy is not negotiable; density is |
| R8 | Write paragraphs, not tables, unless the reader compares several items across the same columns. A table with one or two rows, or a table of reasons, is a paragraph | the table-per-idea habit is the strongest machine tell in these notebooks |
| R9 | Vary sentence length. Connect related ideas with "because", "so", "but", "which". Keep a sentence under about 30 words, and most well under | one-idea sentences in a row read as a list with full stops |
| R10 | State a caveat once, where it matters, in the strongest true form. Do not repeat "one draw is not a general result" in every reading; say it once in "What we can and can't conclude" and in the evidence section | repeated caveats teach the reader to skip them |
| R11 | Use the program's own words for the data and the decision: "patients", "the navigation offer", "the experience score", "customers", "price". Use symbols ($A$, $W$, $Y$) only inside a Details block or beside a formula | the reader thinks in the business problem |
| R12 | Print only the part of a library summary the reader needs, unless the page teaches the summary itself. Show the full `summary()` once per notebook, and say which lines matter | 40 lines of output bury the two the reading uses |
| R13 | Write headings as landmarks a newcomer recognizes: a question, a task, or a plain noun phrase in sentence case. No "Step N:" prefixes, no theory terms in headings | the sidebar table of contents is the reader's map |
| R14 | Link to another notebook's file, not to its heading anchors. Name the section in words | headings change in this rewrite and later; anchors break |

Rules kept from the current house style: active voice with a named actor; one word for one
meaning; no em dash or ` -- `; evidence for each material claim (a source, a test, a stored
output, or a stated condition); no empty transitions or intensifiers (the `tests.prose` rules).

### 1.3 Library vocabulary and its plain replacement

The left column is the term the prose must not lean on. The right column is how to say it. The
API name may follow in backticks.

| term | say instead |
| --- | --- |
| estimand | "the quantity we want to estimate", "the question as a number". Define "estimand" once if the page uses it more than twice |
| protocol, `StudyProtocol`, fingerprint | "the study description": who is in the study, when follow-up starts, what each option means, what the outcome is. The fingerprint is "an ID that ties each result to the description it came from"; mention it at most once |
| design, identify, identification | "tell `cleverly` which column is the treatment, the outcome, and the variables to adjust for"; "check what the data must satisfy for the answer to be causal" |
| nuisance (models), Q, g | "the outcome model" (predicts the outcome from treatment and covariates) and "the treatment model" (predicts who gets the treatment) |
| targeting, fluctuation, clever covariate | "a correction step that uses the treatment model to remove bias left by the outcome model" |
| influence curve | avoid. "The standard error comes from how much each row moves the estimate" if needed |
| positivity, overlap, support | "overlap: every kind of patient had a real chance of getting either option" |
| double robustness | "the estimate stays on target if either the outcome model or the treatment model is right" |
| cross-fitting, CV-TMLE, folds | "each row's predictions come from models trained without that row, like out-of-fold predictions in cross-validation" |
| truncation, `q_bounds` | "a cap on extreme weights"; "the known range of the outcome (0 to 1 here)" |
| refute, placebo, `random_common_cause`, subset, plasmode, generated outcome | "try to break the result": "shuffle the treatment, so the effect should vanish"; "add a column of pure noise, so the estimate should not move"; "refit on random 70% samples, so the spread should match the standard error"; "replace the outcome with one where we know the answer" |
| rung, `L0`/`L1`/`L2`, verdict, registry, `VERDICT_EVIDENCE`, `Covered:` | "`cleverly` gives a pass or fail only when a simulation study backs this exact setup; here none does, so it shows the numbers and you judge them" |
| sensitivity analysis, robustness value, `cf_y`, `cf_d`, $\nu^2$, Riesz representer, benchmark | "how strong would a missing confounder have to be to erase the effect?"; "a confounder as strong as `discharge_risk` would move the estimate at most this far". Symbols go in Details |
| E-value | "how strongly a missing confounder would need to be linked to both treatment and outcome to explain the effect away" |
| registered study, review probe, method evidence | "a simulation study that checks this method"; "a simulation we ran for this page (script ...)" |
| support label (`supported`, `experimental`) | "`cleverly` marks a result experimental when no validation study covers its setup" |
| ATE, ATT, ATC | "the average effect if everyone got the offer versus no one" (ATE); "the effect among those who actually got it" (ATT). Keep the acronym after the first definition |
| MSM, LTMLE, C-TMLE, OAT, MTP, IPSI | spell out once in plain words ("a trend line across the three schedules"; "a method for treatments that repeat over time"); keep the acronym only where the API name needs it |

### 1.4 Machine-writing tells to remove

The reviewer in section 3 counts these. Each has an example from the current notebooks.

| tell | example now | what to do |
| --- | --- | --- |
| a fixed boilerplate opener on every reading | `**What this output tells you.**` before every output, 9 to 18 times per notebook | start with the finding |
| a table where a sentence fits | "Why this method" tables of feature/choice pairs; one-row "caution / why" tables | write the paragraph (R8) |
| narrating the page instead of the subject | "The table gives the answer and its limits." "The code prints the rows that need attention and three reports." "Name the mechanism before reading the numbers." | delete; let the heading and the code say it |
| restating output digit by digit | "The t statistics are -0.35605 (p = 0.726) and -0.36553 (p = 0.719) on 19 degrees of freedom" | give the conclusion and the one number that carries it (R5, R6) |
| repeated defensive caveats | "One draw is not a coverage result", "One draw shows a pattern, not a property", "A flat curve does not verify positivity", in successive cells | say it once, where it matters (R10) |
| stacked qualifiers | "asymptotically valid under positivity, the declared independence of the rows, and a rate condition on the nuisances" in the main reading | main text: "valid in large samples if both models are reasonably accurate"; the precise condition in Details |
| choppy one-idea sentences in a row | "The arms differ before the offer. The mean `discharge_risk` is 0.226 among offered patients and -0.219 among the others." | join related ideas (R9) |
| generic signposting and summary closers | "The analysis supports one statement." "Each choice below follows from a feature of the problem." | delete or replace with the statement itself |
| lists of what is not concluded, written as a checklist | five-bullet "The analysis does not support these conclusions" | two or three sentences naming the limits a reader would actually reach for |
| inflated or abstract vocabulary | "the mechanism", "the reading", "the configuration", "the law" for the data-generating process | name the thing: "the simulated data", "this fit", "the treatment model" |
| em dashes, `--`, "it is worth noting", "Notably," | already gated by `tests.prose` | keep gated |

### 1.5 The reader-persona card

The reviewer in section 3 receives this card and nothing about the library.

> You are a data scientist with five years of experience. You use Python, pandas and
> scikit-learn daily, you know regression, cross-validation, confidence intervals and p-values,
> and you know that correlation is not causation. You have never studied causal inference
> formally and have never used `cleverly`. You were asked to estimate whether a program worked,
> using observational data, and to explain the answer to your manager by tomorrow. You are reading
> this notebook to learn how to do that. Read it the way you would: skim, read the code, read the
> first lines after each output. Stop and flag every place where you do not know what a word
> means, why a step is there, what an output is telling you, or what to do next.

## 2. Tables of contents: section landmarks for each notebook

Each notebook uses the landmarks below as its level-two headings, in order. "Go deeper" sections
come after the conclusion unless the table marks them as part of the main path, because the page's
lesson is that trap. The owning thread may merge, split, or rename a landmark when the persona
review shows a clearer one; it records the change in its PR body. Code cell ids that a callback
reads stay unchanged. "Was" names today's steps, so the thread can map content.

Shared skeleton:

| landmark | content | was |
| --- | --- | --- |
| At a glance | the question, the answer with its interval, the main caveat, the section list | new |
| The question | the decision, who it applies to, what is compared, in business words; the quantity in one plain sentence | `title`, `plan` |
| The data | what one row is, the columns, the known answer of the simulated data | data step |
| Why a simple comparison misleads | the naive difference and why it is off | association step |
| Set up the analysis | the study description, the roles of the columns, and the conditions the answer needs (each marked "data can check it" or "needs judgment") | protocol and identify steps |
| Estimate the effect | the fit, with each setting explained in a short list | main fit |
| Check the fit | overlap and model checks, in plain words | assessment |
| Try to break the result | the refutation checks | X86 refutation step |
| What if a confounder is missing? | sensitivity | sensitivity step |
| What we can and can't conclude | the answer for the manager, the conditions it rests on, the limits | `interpret` |
| How we know the method works | short: the simulation study that checks the method, and what it does not cover | `method-evidence` |
| Go deeper | page-specific lessons | failure-mode and theory steps |
| Where to go next | next notebook | `where-next` |

Per notebook (H1 title first, then the landmarks; "+" marks page-specific landmarks; "(main)"
marks a Go-deeper lesson that stays on the main path):

| notebook | new title (H1) | landmarks |
| --- | --- | --- |
| point-treatment-tmle | Did the navigation offer improve patients' experience scores? | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; Estimate the effect; Check the fit; + Does capping extreme weights change the answer?; Try to break the result; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Go deeper: + Why it helps to model both the outcome and the treatment (was Step 7); Where to go next |
| cross-fitting | Flexible models without overfitting, when patients share teams | At a glance; The question; The data; Set up the analysis; Estimate the effect with out-of-fold predictions; + Why predicting on the training rows misleads (main); + Patients who share a navigator team (main); + Does the random fold split matter?; Check the fit; Try to break the result; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Where to go next |
| collaborative-tmle | When one variable strongly predicts who got the offer | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate with standard TMLE; + Estimate with collaborative TMLE; + What the staffing variable does to each model (main); Check the fit; Try to break the result; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Where to go next |
| interventions | Comparing three ways to change who gets navigation | At a glance; The three proposals; + Why "offer everyone" does not answer these questions; The data; + Proposal 1: offer navigation to higher-risk patients only (estimate, then "Is there enough data for this rule?"); + Proposal 2: double each patient's odds of an offer; + Proposal 3: raise navigation intensity by half a level (estimate, "The capacity cap changes the question" (main), "Is there enough data for this raise?"); Try to break the results; What if a confounder is missing?; What the results mean for the office; How we know the methods work; Where to go next |
| survey-nonresponse | Estimating an effect when many patients skip the follow-up survey | At a glance; The question; The data; + Who answers the survey; Set up the analysis; Estimate the effect; + What you get from respondents only (main); Check the fit; Try to break the result; + What if non-responders differ in ways we can't see?; What if a confounder is missing?; What we can and can't conclude; How we know the method works; Where to go next |
| longitudinal-survival | Readmission risk over time when some patients die first | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate readmission and death risk by day 30 and 60; + Compare the follow-up plans; + Why treating death as dropout answers a different question (main); Check the fit; Try to break the result; + How much does each recorded variable move the answer?; What we can and can't conclude; How we know the method works; Where to go next |
| msm-projections | Summarizing three visit schedules with one trend line | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate each schedule's average score; + Fit the trend line; + Code the schedules to match the board's question; Check the fit; Try to break the result; What if a confounder is missing?; What the analysis tells the board; How we know the method works; Go deeper: + A trend line is a summary, not a fitted curve; + The weights are part of the question; + A check with a model that cannot miss; Where to go next |
| sequential-offers | Which weekly offer policy brings the most full-price orders? | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Estimate and compare the five policies; + Comparing two policies on the same customers (main); Check the fit (absorbs "Validation: what each check can and cannot show"); Try to break the result; + A dry run on fresh simulated customers; + What if customers who withdraw consent differ?; What we can and can't conclude; How we know the method works; Go deeper: + What the logged offer probabilities buy you; Where to go next |
| sequential-pricing | What happens to renewals and revenue if prices rise 12%? | At a glance; The question; The data; Why a simple comparison misleads; Set up the analysis; + Effect on renewals; + Effect on revenue; + Why one regression cannot answer a month-by-month question (main); + Is there enough data for a bigger price rise?; Check the fit (absorbs the validation section); Try to break the result; + What this analysis cannot check; What we can and can't conclude; How we know the method works; Where to go next |
| twins-causal-inference | Does maternal smoking lower twins' birth weight? (after X86 (j) switches the outcome) | At a glance; The question; + Build the study group from the birth records; Why a simple comparison misleads; Set up the analysis; + Estimate the effect among smoking mothers; + Why we do not adjust for how early the twins were born (main); Check the fit; Try to break the result; What if a confounder is missing?; + Did we adjust for too much?; What we can and can't conclude; How we know the method works; Where to go next |

Item (z) rewrites `docs/examples/index.md` as the examples landing page:

| landmark | content |
| --- | --- |
| Start here | one paragraph: what these examples are, and "start with Did the navigation offer improve patients' experience scores?" |
| Find the example for your problem | one table: "your situation" in plain words ("treatment given once, outcome measured later"; "some outcomes are missing"; "treatment repeats over time"; "you want to compare policies, not just treat-all versus treat-none"), the example, and the trap it shows, in one plain phrase |
| The simulated health program | today's "The program" and "The shared study design", shortened; the design table moves into a dropdown |
| The simulated retailer | today's retailer section, shortened |
| A real-data example | twins |

The toctree order stays as today unless the persona review of (z) shows a better order.

## 3. Validation: the reader-persona review

Each notebook passes three checks before its PR opens. All three run on the branch (project rule:
reviews on branches; open the PR only to merge).

### 3.1 Persona review (Opus 5.5 medium, isolated)

The owning thread exports the executed notebook to text with
`reviews/x88/render_for_persona.py <notebook>` (plans repo; (0a) commits it): every markdown cell,
every code cell, and every stored output, in order, with dropdown content marked. A fresh Opus
medium reviewer gets only that file, the persona card of section 1.5, the machine-writing tells
of section 1.4, and these instructions. It has no repository access, so it cannot fill a gap from
the reference pages. It returns:

1. Flags, each with the cell id, the quoted text, and a class:
   - **blocking**: a term the reader needs and is not given; a step whose purpose is unclear; an
     output with no reading or a reading that does not say what to look at; a conclusion not stated
     in plain words; library vocabulary from section 1.3 used without a plain meaning; code the
     reader would need to change for their own data without a hint which lines.
   - **tell**: an instance of a section 1.4 row.
   - **minor**: wording that slows the reader.
2. Answers to the comprehension quiz, from the notebook alone:
   Q1. What decision or question does this analysis answer?
   Q2. What is the answer, with its uncertainty, in words a manager understands?
   Q3. Why is the simple comparison wrong here?
   Q4. What must be true for the answer to be trusted, and which of those can the data not check?
   Q5. Which lines would you change to run this on your own data?
   Q6. What should you not conclude from this page?
   Q7. One page-specific question the owning thread writes (for example, cross-fitting: "why
   does the team structure change the standard error?").
3. The headings as the reader would describe the page's structure, and any heading that did not
   predict its content.

### 3.2 Answer key and claim ledger (owning thread, before the first persona review)

Before the first persona review, the owning thread writes `reviews/x88/<stem>/key.md` in the
plans repo: the correct answer to each quiz question, and a claim ledger. The ledger lists every
scientific claim of the notebook before the rewrite (its cell id and sentence) and its fate:
kept, simplified (with the new sentence), moved to a Details block, moved to a linked page (name
it), or dropped (with the reason). A claim is dropped only when it is redundant or no longer true.

### 3.3 Accuracy review (Opus 5.5 medium, full repository)

A second Opus medium reviewer, with repository access, checks:

- every claim in the rewritten prose against the stored output, the code, the technical
  reference, and the registered study it cites;
- the claim ledger: no claim lost without a recorded reason, no simplification that makes a claim
  false, every condition a claim needs still present in plain words or in a Details block;
- the persona's quiz answers against the key. A wrong answer is a finding against the notebook,
  not the reader.

### 3.4 Pass criteria

| criterion | pass |
| --- | --- |
| blocking flags | none open |
| tells | none open; a retained instance needs a one-line reason in the PR body |
| quiz | Q1 to Q7 correct against the key, as judged by the accuracy reviewer |
| accuracy review | no finding open |
| claim ledger | every pre-rewrite claim has a fate; every "dropped" has a reason |
| headings | the persona's description of the page structure matches the landmarks |
| tests | section 5 passes |

The thread fixes findings and repeats the persona review with a fresh reviewer (a reviewer that
saw the earlier version would read the fix as already understood). After three persona rounds
without a pass, the thread reports the open flags to Eric with its recommendation.

### 3.5 Baseline

Item (0b) runs the persona review of section 3.1 on all ten notebooks as they are today. The
results (`reviews/x88/baseline/<stem>.md`) give each owning thread its starting list, show whether
the persona card and the classes produce useful flags, and collect every flag that points at
library output rather than prose.

## 4. Items, ownership, and how X88 composes with X86

### 4.1 One owner per notebook

Each notebook has exactly one owning thread at a time. While a notebook's X86 item has an open
branch or PR, the X86 thread owns the notebook and X88 does not touch it. When that X86 PR merges,
ownership passes to the notebook's X88 thread, which then owns every later edit to that notebook,
including the remaining X86 items:

| notebook | X86 state (coordinator, 2026-10-23 00:15Z) | X88 thread starts when | remaining X86 work it takes over |
| --- | --- | --- | --- |
| point-treatment-tmle | (a) in progress | (0a), (0c), and X86 (a) merged | (a2) Γ bounds, when X82 part H and study SH merge. If they merge before the rewrite PR, (a2) goes into it; otherwise the same thread lands (a2) as a follow-up PR written to this guide |
| cross-fitting | (b) merged | after the pilot | none |
| collaborative-tmle | (c) in progress | after the pilot and X86 (c) merged | none |
| interventions | (d) merged | after the pilot | none |
| msm-projections | (e) merged | after the pilot | none |
| survey-nonresponse | (f) in progress | after the pilot and X86 (f) merged | none |
| longitudinal-survival | (g) merged | after the pilot | none |
| sequential-offers | (h) merged | after the pilot | none |
| sequential-pricing | (i) merged | after the pilot | (i2) the band-rank placebo, when X82 part J and study SJ merge; same rule as (a2) |
| twins-causal-inference | (j) in progress (outcome switch to birth weight) | after the pilot and X86 (j) merged | none |

A thread that holds a notebook through a wait (for (a2) or (i2)) stays open and owns the notebook
until that work merges. The coordinator records each owner in TRACKER row 35.

The one exception to single ownership: a thread that renames headings may edit inbound links in
other notebooks' markdown cells (rule R14 makes them file links). A markdown edit does not change
the execution stamp. The thread brings in main first and touches nothing else in those notebooks.

### 4.2 Items

| item | what | model | waits on |
| --- | --- | --- | --- |
| (0a) | cleverly-tmle PR: `docs/development/writing-for-readers.md` (section 1, reusable for every page); the `CLAUDE.md` "Documentation writing" rewrite (section 6); `docs/development/example-notebooks.md` updated to the landmark outline of section 2 (drop the `**What this output tells you.**` rule and the fixed 14-row cell outline; keep the code-cell rules, the no-refusal rule, the sensitivity table, the callback rules); the X88 roadmap entry; the eight inbound anchor links of section 0 changed to file links (only in notebooks with no open X86 branch; the pilot fixes the rest under the exception of 4.1). Plans PR: `reviews/x88/render_for_persona.py` and the reviewer prompts of section 3 as `reviews/x88/PROMPTS.md` | Opus medium writes; Opus medium reviews | this plan merged |
| (0b) | baseline persona reviews of all ten notebooks (section 3.5), plans repo only; a list of library-output wording problems with a fix proposal for each, in `reviews/x88/library-output.md` | Opus medium | (0a) plans part |
| (0c) | cleverly-tmle PR, only if (0b) finds library-output problems worth fixing: plain-language wording of the summary strings the notebooks print (for example `refute(...).summary()`: say "no pass/fail: no validation study covers this setup" instead of `rung L0`, `ok -` and an unrelated `Covered:` row). Numbers do not change. Re-execute every notebook whose stored output changes, in the same PR, with no markdown edits beyond the quoted output tokens | Sonnet medium implements; Opus medium reviews | (0b); every in-flight X86 PR merged (so the re-execution does not collide) |
| (P) pilot | point-treatment-tmle rewrite, full section 3 validation. The pilot may amend the guide (sections 1 and 2) in the same PR when the review shows a rule does not work; the amendment lands before wave B starts | Opus medium writes; Opus medium reviews | (0a), (0c) or (0b) finding none, X86 (a) |
| (B) | the other nine notebooks, one thread each, in parallel subject to the 4.1 gates | Opus medium writes; Opus medium reviews | (P) merged |
| (z) | `docs/examples/index.md` landing page (section 2), persona review of it, and a last read of `example-notebooks.md` against what the ten threads learned | Opus medium | all of (B) merged |

Model choice: the rewrites are judgment work (deciding what a claim can lose and stay true), so
Opus medium writes them, under the project rule "pick the option that is best on its merits,
never a cheaper one that gives poorer results". (0c) is a mechanical wording change, so Sonnet
implements it.

### 4.3 Order with X68 and X69

X88 runs before X68 (worked examples) and X69 (documentation review), which stay last. X68's
"review every worked example and update it" is then mostly done by X88; X68 keeps "add examples
for methods without one" and writes them to this guide. X69 uses the guide for its review.

## 5. Per-notebook procedure and test impacts

1. Branch from cleverly-tmle main. Read the notebook, its callback module, the baseline persona
   review, and its X86 plan row. Write the answer key and claim ledger (3.2).
2. Rewrite the markdown cells to sections 1 and 2. Change code cells only to print what the
   reading needs (R6, R12), to reorder for the main path (R2), or to add the "At a glance"
   numbers. Keep every code cell id a callback reads, and keep the fits unchanged: same learners,
   seeds, and sizes, so no estimate moves.
3. Format, lint, execute with `python scripts/execute_notebook.py <path>`, confirm `--check`, and
   confirm line-feed endings, as `example-notebooks.md` "Convert a tutorial" says.
4. Update `tests/unit/tutorial_semantics/<module>.py` (rules below).
5. Run the persona review, the accuracy review, fix, and repeat to the pass of 3.4.
6. Run the checks below; bring in main; open the PR; green test jobs; admin-merge; tell the
   coordinator.

| test or tool | impact | what the thread does |
| --- | --- | --- |
| `test_every_narrated_decimal_matches_a_stored_output` | prose decimals must match a stored output at the same precision; fewer, rounder numbers in prose need matching prints | print each quoted number at the precision the prose writes |
| `UNPRINTED_DECIMALS` in the callback | an entry whose decimal no longer appears in the prose fails the test (`test_documentation_runtime.py:733`) | remove stale entries; keep the source note for each kept one |
| callback assertions on markdown | `sequential_offers.py`, `sequential_pricing.py`, and `twins_causal_inference.py` read markdown text | rewrite those assertions for the new prose; keep each assertion that still states a true relation of the page |
| callback assertions on stored outputs (`stored_output(NOTEBOOK, cell_id)`) | a renamed code cell id or a removed print breaks them | keep cell ids; if a print is removed, move the assertion to the namespace value |
| `test_every_notebook_has_an_internally_consistent_execution_artifact`, the stamp | any code-cell change needs re-execution | re-execute after the last code edit |
| `test_documentation_links.py` | heading anchors change | R14; fix inbound links under the 4.1 exception; run the link test over every notebook, not only the owned one |
| `tests/prose-report.md` ledger | the rewrite removes and adds findings | after main is in, `python -m tests.prose --update`; judge each finding. Target: no retained finding in the notebook |
| `test_every_published_figure_has_a_non_image_companion` | a figure needs printed values | keep the printed companion |
| fast-tier time | reordering or extra prints can change it | stay within 1.1 times the notebook's time before the rewrite; no new fit |
| `nox -s docs` (`-W`) | `:::{dropdown}` needs `sphinx_design` and the `colon_fence` extension, both enabled in `docs/conf.py` | build the docs once before the PR |

Statistical content does not change in X88. A rewrite that finds a wrong claim fixes it and says
so in the PR body; a fix that needs a code or study change goes to the coordinator before the
thread acts.

## 6. The `CLAUDE.md` change (lands in (0a))

Replace the "Documentation writing" section of cleverly-tmle's `CLAUDE.md` with:

> ## Documentation writing
>
> Write reader-facing pages (`README.md`, `docs/`, notebooks) for the reader in
> `docs/development/writing-for-readers.md`: a data scientist who knows Python and regression but
> not causal inference or `cleverly`, and who wants to run the analysis and explain the result.
> That guide holds the rules; the points below are the ones agents miss most.
>
> - Lead with the answer. Put the main path first and theory after it, or in a `Details` dropdown.
> - Define each technical term in plain words where it first appears. Do not lean on `cleverly`'s
>   own vocabulary (protocol, identify, nuisance, targeting, rung, registry, review probe); say
>   what it does, then give the API name.
> - Keep every statistical claim accurate. Simplify by choosing what to say, not by saying
>   something false. A condition a claim needs stays, in plain words.
> - Write paragraphs. Use a table only when the reader compares items across the same columns.
> - Remove machine-writing tells: boilerplate openers, narration of the page ("the table below
>   shows"), restated output, repeated caveats, stacked qualifiers, runs of one-idea sentences,
>   em dashes, empty transitions. The guide lists them with examples.
> - Headings are landmarks a newcomer recognizes, not method steps. Link to another page's file
>   or a stable anchor, not a heading that may change.
> - Give evidence for each material claim: a source, a test or artifact, or the condition it
>   needs.
>
> Before handing off a rewritten page, run the reader-persona review in the guide.
> Then follow the [documentation procedure](docs/development/contributing.md#write-documentation):
> run `python -m tests.prose`, judge every finding, refresh the ledger with
> `python -m tests.prose --update`, and record `accepted: <reason>` for each retained finding in
> `tests/prose-report.md`. No tool here certifies plain language or a scientific claim.
>
> Scope is `README.md` and every reader-facing Markdown, RST, or notebook source under `docs/`.
> Generated API pages and `docs/_build/` are not source. Rewrite the text a change touches. Do not
> sweep unrelated pages unless the user asks.

This drops the Simplified Technical English alignment (ASD-STE100) and its limits of one idea per
sentence, 20 or 25 words, and "write a table when content is parallel". Those rules produce the
choppy, table-heavy prose Eric calls AI smell. The rules that served readers stay: active voice,
one word for one meaning, no em dashes, evidence for claims. `docs/development/contributing.md`
"Write documentation" and the `tests.prose` module docstring cite the STE rules and the 25-word
limit; (0a) updates both to cite the new guide, and moves the report-only `SENTENCE_WORDS` in
`tests/prose.py` from 25 to 30 to match R9. `tests.prose` keeps its four gating rules.

## 7. Extending to the other docs

The guide, the landmark approach, and the persona review are written for any page. After X88's
notebooks, the same procedure applies to the pages below, one owning thread per group, each with
its own answer key and persona review. These are proposals for later items, not part of X88's
scope; each needs Eric's go.

| order | pages | reader | note |
| --- | --- | --- | --- |
| 1 | `README.md`, `docs/getting-started/` (index, installation, quickstart), `docs/index.md` | the section 1.5 persona | the first pages a newcomer sees; landmark headings matter most here |
| 2 | `docs/user-guide/` (estimands, data design, methods and learners, results assessment, longitudinal, capabilities), `docs/workflow.md` | the section 1.5 persona, after one example | user-guide pages carry the most library vocabulary; section 1.3 is the starting list |
| 3 | `docs/technical-reference/` | a second persona: a statistician who knows causal inference and wants the exact conditions | terms of art stay; the tells of 1.4, R5, R8, R10 and R13 apply. Method-evidence pages are generated from study records; their templates change, not the pages |
| - | `docs/development/` | contributors | the guide applies; no persona review |

X69 (documentation review) can absorb order 2 and 3 if Eric prefers one row; the plan's default is
separate X88 phase-2 items before X69.

## 8. Acceptance

For each notebook: section 3.4 passes; the fits and estimates are unchanged; every claim of the
claim ledger has a fate; the fast suite, the link test over all notebooks, and `nox -s docs` pass;
the implementation review approves. For (0a): `CLAUDE.md`, the guide, and `example-notebooks.md`
agree, and no other doc cites the removed STE rules. For (z): the index passes its own persona
review.

## 9. Open questions

None for Eric. Two choices the plan makes, which Eric may overrule:

| choice | default |
| --- | --- |
| drop the STE alignment repo-wide in `CLAUDE.md` | yes, because the same rules produce the prose Eric objects to, and he asked for the guidance to change |
| theory and failure-mode lessons move after the conclusion, as "Go deeper", except where the trap is the page's point | yes, so the reader reaches an answer first |

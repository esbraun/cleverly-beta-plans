# X107 part (c) answer key: docs/workflow.md

The workflow page runs one analysis end to end on a practice table (a health-program offer, a
yes/no annual check-up, 400 people in 40 households) and routes other questions.

## Q7 (page-specific)

Q7. Why does this page pass `cluster="household"` when household members' offers do not affect
each other's outcomes, and which interval multiplier does this fit use?

Answer: household members have similar outcomes, so their rows are not independent; that is not
interference (the interference unit is the person). Without `cluster=` the interval would treat 400
people as independent and be too narrow. With 40 households this fit uses the usual 1.96
multiplier; with fewer it would use a larger Student t multiplier, below a floor the interval is
labelled experimental, and below three households there is none. (Write down the question;
Describe the data; Report the result and its limits.) Revised after accuracy round 2 to ask the
page-only parts.

## Quiz answers

- Q1. Whether offering the health program changes the chance of completing an annual check-up
  within 12 months, for the population the sampling weights represent: the ATE of offer vs no offer
  (`ATE(reference=0)`). (Opening; Write down the question; Name the quantity you want.)
- Q2. The offer raises the chance of a check-up by about 8 percentage points, 95% interval about
  -8 to 24 points; the interval includes 0, so these data cannot rule out no effect. The
  simulation's truth is about 10 points. Fit reads `supported`. (Opening; Report.)
- Q3. Age and baseline score raise both the chance of the offer and of a check-up, so the raw
  weighted gap (about 15 points) exceeds the true effect. (Report.)
- Q4. Four conditions: well-defined treatment, no interference, no hidden confounding, overlap. The
  data cannot check the first three; overlap is partly probed after the fit, and a clean probe does
  not prove it. (Opening; Check what the answer rests on.)
- Q5. Replace the practice-table dropdown with your own `data`; column names in
  `PointTreatment(...)`; the `StudyProtocol` text; the question object; learners and fold counts
  in `TMLEMethod` (continuous outcome: `q_bounds`, or in-sample with simple models); the covariate
  in `benchmark(covariates=[...])`. (Describe the data; Fit the effect; Check the fit.)
- Q6. Not that the program works (interval includes 0); not that a solved equation means the models
  are right or no confounder is missing; not that an `experimental` result has a checked interval;
  the protocol record is not proof of a complete protocol or ICH compliance. (Write down the
  question; Check the fit; Report.)

## Claim ledger (HEAD -> rewrite)

| before | fate |
| --- | --- |
| estimator cannot rescue an undefined question or implausible identification argument | kept, plain words (opening) |
| state population, strategy, outcome, horizon, contrast; "ATE" insufficient when ambiguous | kept, ATE defined |
| target families list | moved to the estimand table, each row linked |
| StudyProtocol vocabulary sources; not a complete target-trial protocol or ICH compliance | kept; fields defined; protocol now matches the practice table (round 1 finding 10) |
| PointTreatment / LongitudinalTreatment | kept; LongitudinalTreatment in the over-time table |
| column roles are part of the design | kept ("A design object says what each column is for") |
| empty adjustment set; randomized=True still estimates mechanism | kept (Go deeper: Other columns) |
| treatment_probabilities "divides by them"; mechanism_law with unequal weights | simplified: declare and link; the weights caveat is the linked section (round 1 finding 8) |
| object-responsibility table | dropped: library architecture, not needed to run or report an analysis |
| protocol on effect.protocol / result.identified_effect; summary(detail="full") prints it | simplified: "The fitted result keeps it, and summary(detail="full") prints it" |
| typed estimands carry design info; dose policy not read as arm contrast | kept |
| identify lists conditions, probe-ability, methods; detail="full"; effect.identification | kept, with this design's four conditions read |
| capability error rather than a different parameter | kept |
| tmle preset; method object; keywords normalize; MethodConfigurationError | kept |
| continuous outcome q_bounds / refusal / in-sample when unbounded | kept, adds "simple models"; bridge "this page's yes/no outcome needs nothing more" |
| assess contents; Checks pass/fail; Not run note | kept; include_refits now stated for refute and benchmark (round 1 finding 2) |
| solved equation not proof of model correctness or identification | kept |
| per-check calls support(), nuisance_models(), score_equations(), run_all() | replaced by refute + benchmark; the per-check calls are in results-assessment.md (linked) |
| report list; provenance; no git commit; Runtime(run_id) | kept |
| few-cluster regimes | kept, with this fit's regime (normal at 40) |
| binary range-respecting interval; continuous t and skew; df column; no interval at 0/100% | simplified to one sentence with link: "some intervals are built to stay inside the possible range or widened for skew"; df column and the TMLE-only/recorded-component detail live in small-sample scale (round 1 finding 4) |
| joblib complete result; trusted files; compatible environment; VersionMismatchWarning | kept, adds replayability.summary() |
| typed estimands prevent a dose policy being read as an arm contrast | dropped in round 2: abstract; persona flagged it as vocabulary with no plain meaning |
| `inference_status == "few_cluster_plugin"` string | moved to the linked few-clusters section (round 2) |
| fold-evaluated fits use t at every count | kept in the few-households Details block as "an estimate evaluated on held-out folds (`cv_evaluation=True`) at any count" (accuracy rounds 2-3) |
| "for a deferred check" qualifier on the Not run note | restored (accuracy round 2 finding 7) |
| time zero aligns eligibility, treatment and follow-up | restored (accuracy round 2 finding 9a) |
| collaborative TMLE refuses clusters at default settings | added (accuracy round 2 finding 1) |

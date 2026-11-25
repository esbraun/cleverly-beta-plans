# Reader review key: quickstart and getting-started index (X107 part b)

Cell ids are the `L<n>` line ids of `quickstart.reader.md`.

## Q7

Why does the page fit in sample with two linear models, and what do you do differently on your own
data? Answer: the data were simulated from a linear outcome model and a logistic treatment model,
so both learners are correctly specified and an in-sample fit of such simple models keeps the
interval valid; the score has no range that can be declared, so the cross-fitted route (which needs
`q_bounds`) is not available, and an in-sample fit is valid only with simple models. On
your own data: keep the default cross-fitting, use flexible learners (or the default library, with
its cost), and for a continuous outcome pass `q_bounds=(lower, upper)`; a yes/no outcome needs
nothing more ("Estimate the effect", "On your own data", "Why TMLE with these settings").

## Quiz answers

- Q1: how much the mean 30-day transition score would change if every eligible adult were offered
  navigation instead of usual support (the ATE) ("The question and the estimand").
- Q2: about 1.5 points higher, 95% interval 1.42 to 1.60; describes the offer in the discharged
  population ("What the result means").
- Q3: discharge teams chose who got the offer; discharge risk raises both the offer and the score,
  so the raw difference (1.62) mixes the effect with who was offered; the gap 0.12 is confounding
  ("A comparison with a known cause").
- Q4: well-defined treatment, no interference, no hidden confounding, overlap. The data cannot check
  the first three; overlap only partly ("The question and the estimand" table and the summary).
- Q5: the load line (the comment says replace the generator and skip the renaming), the column
  names in `PointTreatment`, the learners and `cross_fit=False` (drop it, use flexible learners),
  `q_bounds` for a continuous outcome ("On your own data").
- Q6: not that the effect is the same for every patient, not that it holds in another plan, not that
  one interval shows coverage, not that the assumptions hold on real data ("What the result means").

## Claim ledger (before -> after)

| before (d30703e) | fate |
| --- | --- |
| situation, columns table, hypothetical strategy for death, counterfactual scores, DAG and arrow table, mediator note | kept |
| ATE definition, difference in means is not the ATE, ATT differs in general, equal here | kept |
| four assumptions table | kept, names changed to the printed ones (part a) |
| identification formula; code identifies before it fits | kept |
| summary lists question, conditions, methods; Q and g definitions; no StudyProtocol, workflow shows one | kept |
| Why TMLE: TMLE fits Q then updates with g; interval valid under three conditions; settings table | moved to "Go deeper"; a plain one-paragraph version sits before the estimate fence |
| "On real data use flexible learners, cross-fitting, declare q_bounds" | expanded into "On your own data" |
| comparison with a known cause (1.62 vs 1.50, gap 0.12) | kept |
| header limits [0.01471, 0.9853]; g kept from 0 and 1; no patient capped; score mapped to [0,1]; estimate 1.513 [1.422, 1.603] contains 1.5 | kept |
| interval explanation, to_frame, support label (part a) | kept |
| check table (truth, equations solved, overlap, canonical study, asymmetric study, omitted-variable) | kept |
| assess runs overlap, model, equations, sensitivity; refits nothing unless asked | kept |
| explanation of Checks / Results / Not run tables, to_frame, status contract link | simplified to two sentences plus a link to results-assessment "Run the assessment battery" (GS-U4); the status-contract link dropped as redundant with that page |
| 0.514 robustness reading | kept; benchmark and bounds added (GS-U2), E-value read |
| what the result means; conclusions table | kept |
| next path list | kept, plus data-design and capabilities |
| index: "If you already have a fit, continue with workflow or results guide" | kept in the closing paragraph, with the routing table added (GS-P1) |

## Round 2 additions to the ledger (after persona round 1 and accuracy review 1)

| claim | fate |
| --- | --- |
| "follows the order of a real analysis" opener | dropped (narration tell); replaced by an at-a-glance opening with the answer |
| causal graph, arrow table, hypothetical strategy for death | moved to a Details dropdown, unchanged in substance |
| estimand and identification formulas | moved to a Details dropdown |
| interval construction, probability limits digits, score rescaling | moved to a Details dropdown; the main text keeps a plain reading |
| check table (truth, equations, overlap, two studies, omitted variable) | moved to a Details dropdown after the readings; the main text reads the assessment output |
| "for a deferred check, the first note gives the call" | restored: "for each check deferred because it is slow or needs an argument" |
| `assessment.to_frame()` sentence | dropped: the linked results guide section covers it |
| methods-learners link in the old Why TMLE paragraph | kept in "Other methods" and "On your own data" |
| DR-TMLE claim | corrected: established only in some cases (such as known treatment probabilities); ordinary TMLE interval holds wherever DR-TMLE's does in every case nameable before a fit |
| collaborative TMLE default interval | added: no interval by default; inference status table linked |
| E-values | called approximate risk ratios; exact values in the Details block |
| in-sample validity needs simple models | stated on the main path in "On your own data" |
| conclusions table | rewritten as one paragraph of limits (checklist tell) |

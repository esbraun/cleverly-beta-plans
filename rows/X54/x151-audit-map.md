# Audit rows X184–X309: which fixes can move registered study records

Status 2026-12-20, first pass from each row's `scope.md` (first step and acceptance criteria).
No row has a fix yet, so this records what each planned fix *can* move, not what it does. The
consolidated replay (`plan.md`, section 3) is the actual gate: it finds every record that moved,
whatever the cause, so a row classed wrongly here costs schedule, not correctness.

Classes:

- **M (moves records):** the fix changes an estimate, standard error, interval, draw or fit
  outcome on a path a registered study fits. The consolidated run waits for it.
- **C (conditional):** M if the row chooses a numerical remedy (a correction, a refusal that hits
  a study fit), not M if it chooses a label or a warning. The row's plan says which; the row
  thread then tells this plan's owner.
- **L (labels and support only):** support rows, reasons, statuses shown to the user. Support
  verdicts are recomputed from committed artifacts by the fast suite, so no study reruns. A
  status column recorded in a study's rows would make it M; the replay checks that.
- **N (new evidence):** the acceptance criteria ask for a new registered study or a new cell.
  That is new compute owned by the row (design review, runners), not a rerun, but it should be
  launched in the same spot-VM waves when ready.
- **D (docs, text, UX, performance):** no record moves. Performance rows (X296–X299) must be
  result-neutral by their own acceptance criteria; the replay confirms it.

## M: fixes that move records (the consolidated run waits for these)

| row | sev | fix | registered studies it can move |
| --- | --- | --- | --- |
| X184 | S1 | survival estimates keyed by distinct arm, cause, contrast and horizon | survival studies that read several horizons or causes from one result (point-treatment-survival*, continuous-survival-*, survival-*, continuous-time-survival) if a study reads through the colliding lookup |
| X187 | S2 | clustered conditional centring invariant to arm labels, ATT/ATC masks | clustered point fits: clustered-tmle, clustered-unequal-cvtmle, few-cluster-*, case-control (shares X151's variance code; coordinate) |
| X200 | S3 | stable mutual-adjustment order in exposure ranking | none: merged in #1242, and the ranking study already lists its candidates in the new order (8 replays identical) |
| X202 | S2 | treatment weights routed through screened and nested pipelines | weighted studies whose learners are pipelines (weighted-tmle, learned-weighted-tmle, replicate-weight-tmle, known-mechanism-sample-weights, two-phase) |
| X203 | S2 | exact latent tie sampler in continuous-survival sensitivity | refuter-calibration-continuous-survival and any study of `simulated_confounding` on continuous survival with ties (seeded draws can change) |
| X228 | S3 | one variance for standardizing repeated multiplier draws | repeated-band studies: band-t-reference, band-t-reference-held-out, default-simultaneous-bands, repeated-crossfit-tmle, refuter-calibration-band (overlaps X151 I11) |
| X290 | S1 | supported dose-response interval undercoverage (tail risk) | dose-response studies (dose-response-npcausal and the dose-band studies) if the remedy changes targeting or smoothing |

## C: conditional on the remedy the row chooses

| row | sev | what decides it |
| --- | --- | --- |
| X185 | S1 | rare-cost ATE intervals: a label/withheld support is L; a skew or tail correction moves continuous-outcome point studies |
| X199 | S1 | blip identification refusal: M for structural-nested-mean* if a registered fit becomes refused |
| X231 | S1 | SNMM near the information floor: warning is L; changed intervals move structural-nested-mean* |
| X237 | S1 | in-sample ATE with many covariates: label is L; an inference change moves in-sample continuous ATE studies |
| X238 | S1 | population ATE with few responding sites: label is L; a variance change moves sampled-site studies |
| X190 | S2 | default `assess()` redraw cost: a change to the default redraws moves draws in the learner-assessment studies outside `MUST` |
| X201 | S3 | selective-trial solver record: if `auto` resolves to another solver, adaptive-tmle-selective moves |
| X231, X303, X307 | S1/S3 | a new warning or status on a fit path moves studies that record warnings or statuses (below) |

**"Warning only" is not L for studies that record warnings or statuses.** The hazard-* studies
record `unexpected_warnings`, learned-rule-* and learned-regimen-* record `solver_warnings`,
deep-ltmle-stack and cumulative-bound-rate record `record_status`, parametric-gformula records
`inference`, and drtmle-one-wrong records `exit_reason` (review 1). An L row that adds a warning or
status on their fit paths is C. The replay catches it either way.

## N: rows that ask for new registered evidence

X185, X186, X207, X216, X217, X218, X219, X220, X221, X224, X237, X238, X264, X276, X286, X287,
X288, X290 (each "requires matching evidence" or "registered evidence on both stress laws" before
it can claim support; a row may also choose to withhold support and run nothing).

## L: labels and support scope only

X186, X191, X192, X194, X195, X196, X199 (if refusal misses study fits), X204, X205, X206, X207,
X210, X211, X212, X215, X216, X217, X218, X219, X220, X221, X222, X223, X224, X225, X227, X229,
X231 (if warning), X233, X234, X235, X239, X240, X243, X244, X245, X246, X247, X251, X252, X253,
X254, X255, X256, X259, X264, X265, X267, X269, X270, X271, X272, X273, X274, X275, X276, X277,
X278, X279, X282, X283, X284, X286, X287, X288, X291, X292, X300, X302, X303, X304, X305, X307,
X309.

## D: docs, text and performance

X188, X189, X193, X197, X198, X208, X209, X213,
X214, X226, X230, X232, X236, X241, X242, X248, X249, X250, X257, X258, X260, X261, X262, X263,
X266, X268, X280, X281, X285, X289, X293, X294, X295, X296, X297, X298, X299, X301, X306, X308.

A row in L or D whose change touches a fit path and merges after C carries a replay witness in
its PR (`plan.md` section 7).

X236, X241 and X258 refresh published numbers from the committed records. They should land
**after** the consolidated run registers, or they refresh numbers that are about to change.

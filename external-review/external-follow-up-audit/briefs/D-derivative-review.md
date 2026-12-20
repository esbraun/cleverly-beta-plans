# D independent derivative C-TMLE review

Pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Single deterministic public-label
check in `probes/D/derivative_review.py`. No study imports, study runs, simulations
for performance, or timing claims. No Monte Carlo error or coverage test applies.

## Execution

The process-group check includes derivative-review. Use the src-only checkout,
locked dev environment, eight vCPU and 32 GiB worker, single thread, minimum 3 GiB available.
Reserve one hour. Verify the exit code and empty stderr, clean library and no surviving processes.
Coordinator verifies both uploads and hashes, commits and pushes all checkpoints to the audit
branch, reconciles any interruptions and confirms retirement of the worker and disk. No restart
of a started case.

Run from the audit directory in a fresh approved GCP worker on the clean plans commit
containing the job arm, brief and script. Use `bash briefs/short.sh derivative-review "$(git rev-parse HEAD)"`.
Allow a few minutes for 14 public requests and the script's eight-minute timeout.
Use the launcher's environment record `runs/wave-derivative-review.txt` and its two
immutable uploads (environment, derivative-review). Return the record, JSONL, status,
time and stderr unchanged. Keep the session active, checking progress in the foreground
through completion. Report a timeout or error with the retained partial output. No
seed substitutions, retry of a completed case or changes to this design.

## Prespecified checks

Use one n = 2,000 sample from each published calibration law. All have four independent
standard normal covariates, main-term logistic outcomes and logistic or multinomial
assignment. The script implements the coefficients in `tests/studies/ctmle_derivative_laws.py:211-241`.
The three-arm draw uses seed 420613. The in-sample and five-fold stacked fits share the
primary draw, seed 420614. The missing-outcome draw uses seed 420615 with logistic MAR.
The cluster draw uses seed 420616, 100 equal groups of 20, and separate Gaussian copulas
for treatment and outcome with correlation 0.5. All fits use seed 0, ten inner folds,
internal lasso CV, the study's logistic outcome and response learners where applicable,
shrink 0.995, 100 targeting iterations allowed, tolerance 1e-10, propensity bounds
(0.025, 0.975) unless specified, and pointwise 95% intervals. Omit the unused treatment
learner as directed in `docs/user-guide/methods-learners.md:103-112`.

1. Each design's measured ATE (1 vs 0) should have a finite interval, read
   `supported`, and cite the corresponding C10 row and `ctmle-derivative`. The same
   three-arm data with `RiskRatio` and bounds changed to (0.1, 0.9) should lose support
   on truncation. The binary in-sample `RiskRatio` should be experimental since its
   row covers P1 alone. These controls distinguish target-family and truncation gates.
2. Inspect both direct three-arm relative targets, both arms compared with 0, and
   separately the two `ratio()` outputs for 1 vs 0 from a counterfactual-means fit.
   Compare the same-arm direct and derived point values to the corresponding ratio
   of risks or odds from that fit. Check the recorded names, intervals, labels, cited
   rows, warnings, reasons and limits. A direct supported RR or OR citing C10.multi_arm
   with a finite interval and no qualifying disclosure confirms the target mismatch.
   Treat any downstream propagation as a consequence of the same row.
3. Read each design's individual mean labels on its own terms. Under the audit's
   estimand-specific standard they should be experimental. ATE 2 vs 0 is recorded
   as unscored separately because arm relabeling could justify transfer within ATE.
   It does not independently trigger a finding. Label all unresolved calls as such,
   including any errors in a zero-status process. If controls fail, withhold conclusions
   on that branch pending inspection. A refusal, experimental output or a qualifying
   study covering the particular target refutes that example. No single draw establishes
   bias or interval calibration.

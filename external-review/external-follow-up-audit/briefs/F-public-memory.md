# F public memory comparisons

Only the sole coordinator may launch this short fixed check, using the budget launcher on a fresh expiring private GCP worker of at most 8 vCPUs and 32 GiB. After independent review the coordinator supplies the full clean pushed plans SHA on external/follow-up-audit-2026-12-19. Use the pinned editable library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. No local execution, study processing, design changes or retries for a different answer.

From the audit directory run the standard dispatcher once with the supplied SHA.

~~~sh
bash briefs/short.sh f-memory "$PLANS_SHA"
~~~

Dispatcher arm for integration by coordinator

~~~sh
f-memory)
    mkdir runs/F-public-memory
    one f-memory runs/F-public-memory/check 480 probes/F/public_memory.py
    test "$(cat runs/F-public-memory/check.status)" = 0 ;;
~~~

One native thread per library and one fit worker. Expect under three minutes and 2 GiB for the probe, allow 480 seconds. Keep the 3 GiB MemAvailable guard and GNU time record. Poll in foreground every minute through completion, keeping the runner session active. Back up the environment and the complete part privately via the dispatcher, verify checksums and have the coordinator commit and push checkpoints, partial logs and final outputs as available. Keep runs/wave-f-memory.txt and runs/F-public-memory/check.{jsonl,stderr,status,time}. Inspect snapshots, launch logs and branch after interruption. Resume only an unstarted part. Preserve all failures and report any incomplete started part to the coordinator. No raw frames leave the worker.

## Fixed checks

Seed 6431, one 1,200-row fixture regenerated for each call. No simulation verdict, replication or MCSE. Each family must refuse one byte with its own memory exception and return a predicted minimum strictly below 1 GiB. Compare the public default against that prediction as an explicit byte limit. Only the budget changes. Use two seeded folds and require the actual held-out assignments to agree. Compare ordered parameter names, support labels, inference status and warning classes, messages, order and counts exactly. Compare estimates, variances, standard errors, both interval endpoints, p-values, row influences and scores at absolute tolerance 1e-10. Reject nonfinite, empty or reshaped values. A changed final entry by .01 in every numeric comparison, changed status, extra warning and rotated fold assignment must register. A failed control or absent path is inconclusive. Preserve numerical mismatches for investigation separately from warnings and refusals.

* Continuous survival has two causes, random censoring plus administrative end 3, and horizons .65 and 1.4. A forwarding observer around the original walk records actual block count, resident argument and replayed steps without changing inputs or results. Require multiple natural blocks, at least two accepted steps, all resident and no replay by default, fewer resident and positive replay at the limit. Compare initial plug-ins, final standardized scores, cutoff, convergence, accepted steps and halvings. Inspect convergence even on exit zero. This checks cache residency under a public limit, not peak RSS compliance.
* Point TMLE with logistic regressions checks both risks, ATE and RR, initial and final mean scores, solve status and iterations. Require a moving score. This and discrete survival check admission guards only.
* Discrete LTMLE bins the uncensored event clock at 1, 2, 3 with administrative end 3. Two causes, held baseline treatment with known probabilities, two static arms and iterated means. Compare initial and targeted predictions, clever covariates and both normalized node scores. Independently reconstruct the four arm-by-cause fits from original times and assignments. Use the single baseline propensity on followers still event-free entering each node, zero continuation after either cause, and zero terminal continuation. Compare each node's weight and response on observed rows, the first prediction mean and the centered mean plus summed weighted residuals against retained fit quantities. Repeating the baseline denominator and carrying past a competing event must each change a row by more than tolerance for every fit.

Inspect all three blocks, stderr and status even on failure. The script continues to subsequent families after a traceback and returns nonzero for any failed block. These checks address fixed inputs and public estimator entry points only. They do not establish calibration, cover all chunking implementations or verify study-layer forwarding.

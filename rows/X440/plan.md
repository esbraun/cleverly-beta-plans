# X440 · Overlap after an odds tilt
## 1. Boundary
At 07e3ea451 restore an existing S3 report. No change to draws, equations,
estimates, inference, deciding rows, warnings, labels or thresholds. No new
caution or reason under cautions §§4–5. No study or screen.
## 2. Trace
estimator.py:16621 retains the tilt declaration. At :5330 X439 attaches
observed laws only beside policies. ipsi.py:161 already skips untilted plans.
regimen.py:813 sets policy. gformula.py:2646–2687 stores it and builds both
products and clever weights after simulation. validation/longitudinal.py:1024
indexes it for assignment, then reads weights and clipping for support,
run_all and assess. Trace indirect readers too with evidence/build/readers.py
and a source inventory. Summary and estimates need no stage assignment.
Saved results retain the fit. Refuters and bootstrap rebuild it, planning
counts refits. Check these predictions on BASE and after repair.

| BASE case | support, run_all, assess | summary, saved fit, refits |
| --- | --- | --- |
| Tilt only or one such plan among others | bare IndexError | runs |
| Tilt plus policy in one plan | runs | runs |
| Policy alone | runs | runs |
| Missing final outcome without censoring | clear fit refusal | clear fit refusal |
| Tilt with censoring or discrete survival | bare IndexError | runs |

Verify the matrix including individual reader results in the report.
LTMLE and sequential baselines resolve declared tilts or refuse estimated
ones, SDR refuses, IPSI attaches and cancels internally. Continuous time
refuses. Check sibling paths before editing.
## 3. Implementation in order
1. Replace the filter in _run_gformula with tilted_plans(data, plans,
   mechanism) once per draw. Keep tilt factors on simulated histories.
2. Use X439's existing diagnostic copy after masks in _regimen_fit.
   With every tilt attached the copy can key on has_tilt alone if needed.
   Divide observed q by natural g, keeping censoring and bounds. Preserve
   existing meaningful refusals. Do not invent diagnostics.
## 4. Tests
Extend test_gformula_policy_tilt.py with a tilt-only two-visit law.
A has chance 1/3 and B has chance (1+L)/3. Odds factors 2 and 1/2
give q of 1/2 and 1/5 or 1/2. Check observed prefix products, assignment,
maximum weight and effective size against hand values and declared LTMLE.
Exercise aggregate readers. Mutate attachment away, divide by q, and
misplace a visit separately. Each test run must fail before restoration.
## 5. Invariance
Compare at least eight fits to BASE including declared and fitted laws,
untouched policy, mixed and static plans, multiple plans, censoring,
survival, weights and clusters. Compare bytes of estimates, curves,
intervals, labels, statuses and warnings, and unchanged diagnostics.
Probe strata, repeats, missingness, bootstrap, save, refits and replay.
## 6. Registration
Scan study definitions for consumers without drawing any registered key.
## 7. Documentation and checks
Clarify observed and simulated histories in the reference and guide.
Review routing, tiers and budget. Stage release text with handoff.
Run static, lint, typing, affected and memory checks under the local cap.

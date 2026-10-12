# X30 progress (cloud session c0f706)

Work branch `claude/project-thread-c0f706` in both repos. Plan: `X30-plan.md` rev 2 (reviewed).

## Linear-remainder check (AGENT-BRIEF rule; plan's orchestrator note)

Recorded from `PLAN-SCREEN-LINEAR-REMAINDER.md` (row X30, "no"): every `derivative` fit ships
`influence_curve` only under condition (ii), both nuisances consistent, so no interval rests on
a remainder linear in one nuisance's error. The screen's recommendation is adopted for step 9:
the F18 sentence on the collaborative reading names the linear term.

## Sequencing

X16 is not merged (its thread started 2026-10-12, and X16 itself waits on X29). X30 reuses
X16's `_l1_logistic.py`, default grid, `lambdas=`/`treatment_candidates=` validation and
`PropensityArrays`. So the work splits:

| part | depends on X16 | state |
| --- | --- | --- |
| `derivative_columns` (`fluctuation/submodel.py`) | no | done, cad65040 |
| `_derivative_update` seam (`estimators/_ctmle_derivative.py`) | no | done |
| seam witnesses W1 (a-e), W2, W3, W4, W5, seam refusals | no | done, 20 tests |
| mutations at the seam | no | done (below) |
| R witness fixture `tests/canonical/ctmle_derivative_witness` | no (block A uses R's glmnet) | scripts done; run queued (TRACKER queue item 5) |
| `cv_penalty`, partner rule, `treatment_partner`, `_derivative_nuisances`, strategy plumbing, status, refusals 2.4, `CTMLEDerivativeFit`, retarget, OVB/VI, methods.py, W6-W11, M4/M5/M9-M11/M13 in production code | yes | after X16 merges |
| study laws `tests/studies/ctmle_derivative_laws.py` and the law-only design checks | no | done, a8ae0808 (15 tests) |
| study modules, penalty pair, seeds, cells, budget, docs, roadmap | yes | after X16 merges |

The X16 thread was told (cross-session message) which X16 names X30 reuses and which messages
X30 widens.

## Mutations at the seam (each once, serially, from a sha256-verified backup)

Runner: a scratch script that copies the file, applies one edit, runs
`tests/unit/test_ctmle_derivative.py`, restores and checks the hash. Log in the session scratch.

| id | mutation | result |
| --- | --- | --- |
| M1 | drop the derivative columns | 13 of 20 fail (transcription, W1 a-e, W2, W3, W4, W5) |
| M2 | `dh_a` without the square | 8 fail (transcription, W1 a-e, W5, collinear refusal) |
| M3 | JCvdL (33) as printed, two columns | 13 fail (transcription, W1 per arm, W2, W3, W4, W5) |
| M6 | drop the counterfactual derivative block | 2 fail (transcription, W4) |
| M7 | swap the arm keys of the counterfactual block | 2 fail (transcription, W4) |
| M8 | omit `1/pi` from the derivative column | 1 fails (W1b) |
| M12 | C-LASSO (6) as printed, two columns | 12 fail (transcription, W1 per arm, W3, W4, W5) |

M4 (partner unbounded) and M5 (mechanism unbounded in the ratio) were checked against the fixture
design on simulated R outputs: block B moves `Q1W*` by 0.056 and block C by 0.013, far above the
`1e-6` tolerance. They are rerun on the real fixture and on the production bounding code after
X16.

## Deviations from the plan (to carry into the PR body)

1. **`target_weights=True` is refused under `derivative`.** Each treated row loads `h_a` and
   `dh_a`, and `weighted_form` refuses rows that load two columns (it cannot keep two scores in
   one scalar weight). The plan's `_derivative_update` sketch said "weighted_form if
   target_weights", which cannot work. New message `DERIVATIVE_TARGET_WEIGHTS_REFUSAL`; it joins
   the 2.4 table (21 messages).
2. **The forced non-convergence uses `tol=0`, not `max_iter=1`.** Each outer iteration of
   `solve_fluctuation` runs a full inner Newton solve (up to 50 steps), so `max_iter=1`
   converges. W8's non-convergence case passes `max_iter=1, tol=0.0`.
3. **The seam uses the solver's own `targeted` fit**, not `apply(initial, sub, epsilon)`. The
   logistic solver shrinks after every Newton step, so recomputing from the endpoint `epsilon`
   is not the same transformation (`Fluctuation.carried` docstring). Identical when no shrink
   acts, which the fixture asserts.
4. **Fixture inputs.** The treatment law is `0.6 W1 + 0.4 W2 - 0.3 W3` (milder than first
   drafted) so no counterfactual prediction reaches the 0.005 shrink bound; block B's crossing
   factor is 3.0 (87 crossing rows in the simulation against a floor of 20). The fixture also
   writes `versions.csv` (package versions, `bound`'s namespace, `glmnet.control` settings, the
   glmnet self-gap) and keeps the verbatim-pass arrays beside the tight-pass ones.

## Cloud environment notes

`dockerd` starts in the cloud container, but image builds cannot reach p3m.dev or CRAN (proxy
403), so the R image cannot be built here. The fixture run is queued for the local thread.

## Study laws (a8ae0808)

`W = (W1..W4)` iid normal; `W1` instrument, `W2`, `W3` confounders, `W4` outcome only.
`logit Qbar = c_a + 0.6 W2 + 0.5 W3 + 0.7 W4`; treatment score `0.6 W1 + 0.5 W2 - 0.4 W3`.

| law | truth | design number |
| --- | --- | --- |
| primary | ate 0.1014 | EIF SD 0.9999 (1e6 draws); truncation share 3.5e-5; main-terms KL gap 3.3e-5 |
| alternative (power) | ate 0.0751 | EIF SD 1.0005 (error 0.0002); power 0.918 at n = 2,000; pass probability 1.0 at 1,200 reps |
| sharp_null | ate 0 | `Qbar` reads `W` |
| outcome_correct | ate 0.1014 | `0.8 W1 W2` logit term; main-terms KL gap 0.046 (floor 0.01) |
| three_arm | ate[1-0] 0.1014, ate[2-0] 0.1614 | truncation share 4.1e-4 |
| missing_outcome | as primary | observed share 0.733 |
| clustered | as primary | 100 x 20, copula rho = 0.3; marginals recovered at 1e5 rows |

Calibration cells at 2,400 replicates pass with probability 0.977 under perfect calibration.

## Blocked here

- Step 7 (check locators against the published versions): arXiv, Europe PMC, eScholarship and
  the Wayback Machine all return proxy 403 in this cloud environment. Do it locally or in a
  session whose network policy allows the paper domains.


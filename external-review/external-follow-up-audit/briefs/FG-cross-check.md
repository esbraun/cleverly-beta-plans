# F and G supplemental fixed checks

Hold for independent preflight and coordinator release at a clean pushed revision on `external/follow-up-audit-2026-12-19`. Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. These are two fixed numerical and membership checks from the [validity review](../reviews/validity-gap-0311.md), each on one new sample. There is no simulation verdict, MCSE, study rerun, comparator run or local execution.

## F · Which rows did each final model see?

[Probe](../probes/F/fold_replay.py). The [previous pair](../F-public-memory-results.md) checked fold equality and fitted numbers. A training leak common to both paths could survive those checks. Use its continuous law at n = 1,200, data seed 85361 and fit seed 85362. Retain its unused binary outcome draw, competing causes, independent censoring, administration at time 3, horizons .65 and 1.4, two outer folds, step .3, tolerance .001 and maximum 50 iterations. Use one logistic propensity and one main-terms Cox model per hazard with tracing subclasses. One member per library and an explicit propensity exclude inner selection predictions. The Cox subclass causes real calls to `cumulative_hazard` during rebuilding. The exact built-in type caches factors instead (`src/cleverly/survival/_chunked.py:1322–1371,1395–1411`). Limit conclusions to these learners and the measured route.

* Require a one-byte refusal before any nuisance fit with predicted minimum between 1 byte and 1 GiB. Change only the budget from default to this minimum. Both walks must use multiple blocks and take at least two steps. Require every block kept and no replay by default, fewer kept and positive replay under the cap, identical outer labels, and eight fitted models on each path. The resident comparison still uses blocks.
* The unchanged continuous covariate x must uniquely identify every row. Match fit responses against the source treatment, two cause indicators through 1.4 and censoring strictly before 1.4 (`survival/engine.py:488–507,1966–2022,2052–2064`). For each model require positive and negative examples. Assign its fold by greatest intersection of predicted rows with a held-out set, then require exact equality and the exact opposite training set without duplicates. Require finite predictions and a within-call range above 1e−8 on the propensity or last cumulative hazard for each arm. Check both arms separately for each hazard.
* Require zero overlap and zero missing or extra units on every role, fold and applicable arm. Require one ordered propensity call per fold. Forward the walk and `_Walker.fresh` unchanged and tag each construction. Every build must predict the exact ordered held-out slice for each applicable hazard, once per arm. After an accepted step, rebuilds must cover all nonresident units on both folds for each hazard and arm, with zero training overlap. Count propensity once only. Other hazard calls, including the engine's determinism check, enter the full membership check.
* Substitute the other fitted model's actual training IDs for each comparison. Require overlap with **all** predicted units, including every replayed unit separately. Unexercised paths, missing roles or ineffective controls are inconclusive. Inspect any unexpected membership against row coding and the original calls before alleging leakage. Record warnings and convergence separately. Do not expand this observation to other learners, inner selection, support, convergence or calibration.

Expect **33 JSONL records** comprising start, guard, two path records, 28 role records (2 paths × 2 folds × [1 propensity + 3 hazards × 2 arms]) and end.

## G · Does the confidence limit hit the requested null?

[Probe](../probes/G/tilt_root.py). [iQuit](../probes/G/iquit.py) checked point crossings, [X176-F3](../probes/R/final_slice.py) checked null selection and [tilt scope](G-tilt-scope.md) checked evidence language. This check compares the numerical confidence-limit search with independent bisection over the public table. Both read the library's intervals. It cannot establish interval validity or calibration.

Use the binary MAR law from `tests/studies/missingness_tilt_law.py:116–132` at n = 4,000, data seed 57381, fit seed 57382. Use the in-sample TMLE recipe in the tilt scope brief, with all five targets, 95% intervals, seeded logistic learners, and one job. Require missing observations in each arm. Read ATE with explicit multipliers {0: 0, 1: 1} throughout. This treated-only direction is descriptive. Check ordered finite rows, positive SEs and enclosing limits at the requested γ. Require the γ = 0 row to agree with the parent point, SE and limits to absolute 1e−10 and relative 1e−9.

For all three searches use `tipping_gamma(..., use_ci=True, search=(-2., 2.))`. Define the nulls from the public baseline before searching, per `src/cleverly/sensitivity/missingness.py:1820–1866`.

| Null | Expected |
| --- | --- |
| Baseline lower limit minus .005 | Negative crossing of the lower limit |
| Baseline upper limit plus .005 | Positive crossing of the upper limit |
| Halfway between baseline point and upper limit | Exactly zero, strictly inside and over .001 from the point |

Require increasing limits on the 17-point grid from −2 to 2 by .25, a strict bracket on the appropriate half and strict monotonicity in all 21 bisection refinements per crossing. Require the reported root to be more than .01 from zero and either search boundary. Compare to the independent midpoint within 1.01e−4 in γ (library solver tolerance 1e−4 plus the final half-width below 5e−7). Read the public limit at the reported γ and at γ ± .01. Require absolute residual at most 1e−5 at the root and signed residuals below −1e−5 and above 1e−5 on its two sides. Replacing the limit by the point or opposite bound must fail and move the residual magnitude above .001. Moving the reported γ by +.01 must fail. A nonmonotone or unbracketed case, absent interval or ineffective control cannot clear the search. Retain refusals, warnings and discrepancies for inspection, including any qualification on the direction. No replacement threshold or grid.

Expect **7 JSONL records** comprising start, parent, grid, two crossings, inside and end. A full comparison makes three searches and 45 direct tilt calls for 65 rows (17 grid, 42 midpoint and six local evaluations). Keep just the final bracketing pairs and local rows alongside the grid.

## Mechanical capsule

Coordinator only. Follow the [VM guide](../../../guide/study-vm.md) for preview, spend, slot and unused private prefix checks. Use one fresh private GCP VM with eight vCPUs, 32 GiB and a one-hour lease. From this audit directory run once on the approved plans revision.

```bash
bash briefs/short.sh fg-cross-check "$REV"
```

Coordinator to include the job in process-group cleanup and dispatch in sequence with source-only locked Python 3.13 dev environment, one native thread per library, one fit job and the 3 GiB available-memory stop.

```bash
mkdir -p runs/F runs/G
one f-fold-replay runs/F/fold-replay 480 -I probes/F/fold_replay.py "$root"
one g-tilt-root runs/G/tilt-root 360 -I probes/G/tilt_root.py "$root"
```

Expect a few minutes of probe time. Poll in the foreground every few minutes through termination. Verify clean library status, no surviving children, hashes for the environment and two parts, both exit statuses, stderr, timing, complete record counts, warnings, every check and both end records. A zero exit alone conveys no verdict. Retain `runs/wave-fg-cross-check.txt` and each named output prefix's JSONL, status, stderr and time files. The coordinator commits and pushes each verified checkpoint including partials. After interruption reconcile all existing deposits and logs before resuming only unstarted work under separate review. Preserve all failures. No replacement runs, individual data exports or changes to the declaration. Verify VM and disk removal.

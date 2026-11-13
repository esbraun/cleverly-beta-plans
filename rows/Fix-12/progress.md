# Fix-12 progress

One dated entry per step, newest last.

- 2026-11-13: row opened.
- 2026-11-13: claimed by cloud thread "Check Markov-window history drop in LTMLE" (mcn8p3).
  Source of the defect: X70 (b1) implementation review, finding 1 note and Re-review "Remaining"
  (`rows/X70/impl-review-b1.md` on plans branch `claude/project-thread-tkiwcw` at 8b61775).

## Mechanism (cleverly-tmle main d25c4631)

On a held design (`treatment="A"`, one decision held over every node), `is_held_node(t)` is true
for `t > 1`, and both window builders skip identity nodes because "the node-1 block already holds
them":

- `LongitudinalData.history_design` (`src/cleverly/longitudinal/data.py:3456-3461`), used by every
  treatment, censoring and competing mechanism design, starts the arm loop at
  `max(1, window_start(t) - 1)`.
- `_window_outcome_design` (`src/cleverly/longitudinal/sequential.py:2729-2754`), the outcome
  regression design, starts at `_outcome_arm_start` = the same.

Once `t - k > 2` the loop starts after node 1 and every node it visits is an identity node, so the
held treatment leaves the design. The arm of every window node is the held treatment, so the
restriction's own text ("the last k + 1 nodes") keeps it; dropping it pools the later regressions
and censoring factors over the arms.

A static plan hides the outcome side (the arm is constant among followers), but not the censoring
side. A rule `A = d(W, L1)` or a stochastic policy at node 1 loses the arm on both sides.

## Exact-law probe

`probe_held_window.py` (this folder; run from the cleverly-tmle root with `.venv/bin/python`,
`--cens` adds censoring). Law: W, L1, A (held), L2, L3, Y, binary, probabilities from
{0.2, 0.45, 0.75}; `L_t` reads `(W, L_{t-1}, A)`, `Y` reads `(W, L3, A)`, retention at nodes 2
and 3 reads `(W, L_t, A)`. Every nuisance reads W, the node's own covariate and the held arm, so
order 0 holds with the arm in the window. Weighted rows realise the law exactly; `CellMeans` is the
oracle; "wrong" is an intercept-only learner. Regimens: never, always, rule `A = 1 - L1`, policy
`P(A=1) = 0.7 - 0.4 L1`. Errors are estimate minus truth.

Without censoring, order 0 (order None is exact, <= 1.5e-15, everywhere):

| estimator | mechanism | outcome | never | always | rule | policy |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| LTMLE | saturated | saturated | 2e-16 | 2e-16 | 7.5e-13 | 1e-16 |
| LTMLE | wrong | saturated | 2e-16 | 2e-16 | **-1.83e-2** | **-1.47e-2** |
| LTMLE | saturated | wrong | 2e-16 | 2e-16 | 1e-15 | 0 |
| SDR | any | any | <= 2e-16 | | | |
| SequentialGComputation | | saturated | 2e-16 | 2e-16 | **-1.81e-2** | **-3.18e-2** |

With treatment-dependent censoring, order 0 (order None exact everywhere):

| estimator | mechanism | outcome | never | always | rule | policy |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| LTMLE | saturated | saturated | 2e-16 | 2e-16 | **+1.25e-2** | **+1.33e-2** |
| LTMLE | wrong | saturated | 2e-16 | 2e-16 | **-7.31e-3** | **-3.54e-3** |
| LTMLE | saturated | wrong | **+1.14e-2** | **+1.29e-2** | **+1.21e-2** | **+1.23e-2** |
| SDR | saturated | saturated | 2e-16 | 2e-16 | **+1.30e-2** | **+1.37e-2** |
| SDR | wrong | saturated | 2e-16 | 2e-16 | **+1.24e-2** | **+1.27e-2** |
| SDR | saturated | wrong | **+1.13e-2** | **+1.30e-2** | **+1.23e-2** | **+1.27e-2** |
| SequentialGComputation | | saturated | 2e-16 | 2e-16 | **-7.16e-3** | **-2.09e-2** |
| SequentialIPW | saturated | | **+1.14e-2** | **+1.29e-2** | **+1.21e-2** | **+1.23e-2** |

Reading: with every learner right and the restriction true, `SequentialIPW` is biased for every
regimen, and every estimator is biased for the rule and the policy. A static plan on `LTMLE`/`SDR`
survives only through the outcome side. The miss is 1 to 3 percentage points on a mean near 0.5,
which is above one SE at n of a few thousand.

Reachability: the data layer refuses `markov_order` on a held design only when it has no
time-varying covariate (`data.py:1318`). G57's key is the four-node non-held design, so a held
fit carries no support row (experimental). The registered `option-markov-order` study uses the
non-held four-node law, so the fix cannot move it. The hazard path's version is refused by X70's
H32 (not yet on main).

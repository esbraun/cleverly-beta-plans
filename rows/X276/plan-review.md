# X276 plan review

**Verdict: amend then implement.** Plan rev 1, read at plans commit `6e41accc`. Code read at
cleverly-tmle `8777b639`.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 1 |
| minor | 5 |
| nit | 0 |

The fits below ran on monkeypatched hooks written from section 4 of the plan (1 thread, seeds of
`/tmp/x276` where named). "Patched" means those hooks.

## Verified claims

| claim | verdict |
| --- | --- |
| `_support_engine` and `_boundary_kind` are class constants (`drift.py:1663`, `1667`), read at `_support.py:2774` and `estimator.py:7097`, `7125`, `10882`, `11645` | true |
| An empty guard runs native's block, and the result has no drift record (`drift.py:2001`, `2063`) | true |
| Under the hooks the whole support key, every estimate, standard error, label and row equal native's, with 1 and 10 folds, 5 horizons, n = 1,000. `rmst("a1", 3)` and `truncation_curve` at 0.01, 0.05 and 0.45 are equal too | true (own run: `key eq True`, `all est eq True`, `rmst eq True`, `curve eq True`) |
| F1: an empty estimated fit reads `G51.estimated` | true (`proto-boundary-0.txt`, `proto-trunc-0.txt`) |
| F2: truncation and constant-node statuses differ from native's | true (`proto-trunc-0.txt`, `proto-boundary-0.txt`) |
| F3: the wide panel censored at visit 1 reads supported on `G51.declared` | true (`node1.py`: three supported targets; held factors are the treatment and nodes 2 to 5 only) |
| F3 repair: the fit loses every row, and the control without visit-1 censoring keeps `G51.declared` | true (own run) |
| `_estimated_censoring` agrees with the nodes the drift record treats as estimated | true on the panels run (`(1,)` and `()`). `_retains_every_eligible_unit` (`sequential.py:2940`) reads positive weight, and weighted data are refused |
| The study scored both arms and the difference with every mechanism declared | true (`known_*` rows in `survival-dr-tmle.md`; `law.ESTIMANDS` in `result_rows`) |
| Point `DRTMLE` keys `guard` (`_support.py:2418`); partial guards are refused (`drift.py:1832`) | true |
| `_summary.py:90` reads `result.drift` | true |
| No study fits an empty survival guard, and both study keys stay as they are | true (`survival_dr_tmle.py:226`; its containers declare all factors or none) |
| The empty declared fit withholds its interval at a constant node for a sound reason | **false**, finding 1 |
| The two notes are the only class-name readers that need a change | **false**, finding 2 |

## Findings

1. **major. The empty declared fit keeps fault F2 at a constant node.** Section 2 keeps
   `_boundary_reach` at `"drift"` when every factor is declared, and T3 pins it.
   - The fit then warns "This fit is a drift-corrected survival TMLE: its curve subtracts
     residual-regression terms at each node". Under the patched hooks, that is the tail of the
     warning on `law.sample(1000, 90432, trial=True)` without its visit-1 events. Section 1 calls
     this reason false of an empty fit and lists it as the fault. It is still false here: the fit
     subtracts nothing.
   - Native reports an interval on the same data with identical estimates. For arm 1 its standard
     error is 0.02869, against a plug-in 0.02819 without the node term.
   - The plan's reason is that the interval would borrow `G51.declared`. The library documents the
     opposite rule: "a supplemented estimate carries the support label its fit already has"
     (`longitudinal-tmle.md`, "A node with no event"), and the study `boundary-node-ltmle` measured
     the supplement on hazard `LTMLE`, which is the algorithm this fit runs.

   Remediation: return `"drift"` only when `self.guard` is set, and otherwise call `super()`. Change
   the scope table and T3 so that the empty declared fit equals native on status, interval and
   `variance_source` at a constant node. If the owner prefers to withhold, add a separate
   `BOUNDARY_NODE_OUT_OF_REACH` key with a true sentence. Do not reuse `"drift"`.

2. **minor. Two more readers of the class name are missed.** `_longitudinal_axes`
   (`validation/_interpretation.py:578`) and `path_method` (`_interpretation.py:827`) take
   `type(estimator).__name__`. The verdict-evidence scopes match on it, for example the hazard
   E-value limit at t = 5, whose scope is `methods={"LTMLE"}` (near line 2420). Own run: native gives
   `LTMLE` and the empty fit gives `SurvivalDRTMLE`, so an empty in-sample fit cannot read evidence
   that native reads. The error is on the safe side.
   Remediation: map an empty guard to `"LTMLE"` in one helper that both readers use, with a parity
   check in T8, or list the two readers as out of scope with that reason.

3. **minor. The vocabulary step cannot work as written.** `SUPPORT_QUALIFIERS` is looked up by the
   exact name (`_summary/_estimates.py:197`), so an entry `estimated_censoring` never matches
   `estimated_censoring@1`. No `known_censoring` entry exists there either. The fallback
   `SUPPORT_KNOWN_FACTORS` already gives correct words. Own run: "differs in which treatment and
   censoring mechanisms are declared known".
   Remediation: drop the entry, extend the comments at `vocabulary.py:560` and `_estimates.py:200`,
   and assert the plain text in T4. Add `test_summary_contract.py` and `test_support_key.py` to the
   run list.

4. **minor. The docs list is incomplete.** These passages in `longitudinal-tmle.md` are missing:
   - near line 2117, which says what the support key names. It must state `estimated_censoring@t`;
   - "A node with no event", which gives the supplement's reach as an `LTMLE` fit and must include
     the empty guard.

   `scope-and-refusals.md:153` and `inference.md:805` say "drift-corrected", which stays true.
   Remediation: add both passages to section 8.

5. **minor. The retained jackknife and refit refusals give a false reason on an empty guard.** The
   text says "the drtmle construction is not" a finite-dimensional smooth fit
   (`estimator.py:7097`, `7125`; `/tmp/x276/jack.txt`). An empty guard has no such construction.
   Keeping the refusal is right, since it withholds and grants nothing.
   Remediation: say in section 2 that the text is known to be inexact for `guard=()`, and either
   correct the wording for that case or record it as a follow-up.

6. **minor. T1 omits derived estimates.** `rmst()` and `rmtl()` are available on an empty fit and
   refused on a corrected one (`estimator.py:3265`, `3560`), and they read the matched row.
   Remediation: add one `rmst` parity assertion to T1. It holds today under the hooks.

## Row checks

- **a. `G51.declared` for the empty declared fit: justified.** At the default cap the largest gap
  between the two fits is 9.1e-6 SE at n = 1,000 and 8.1e-7 SE at n = 200. A cap of `max_iter=1`
  gives 0.051 SE at n = 1,000 (3 iterations: 3.9e-4 SE), and the corrected loop then warns that it
  did not converge. The key holds no iteration cap for any hazard fit, so this is no new gap. A
  bound that clips a declared product is refused on all three fits (`proto-declared-1.txt`). A
  constant node is finding 1.
- **b. Native rows read by an empty fit: no finding.** The block, the floors
  (`longitudinal_floor_family` reads `_estimator`) and the key are native's. Weights, replicates,
  repeated splits, bands and later covariates are refused. With `horizons=None` an empty fit reports
  fewer horizons than native can, and each reported one is native's.
- **c. F3: real, and the qualifier is the right repair.** `G51.declared` needs
  `known_censoring@2` to `@5`, so an undeclared visit among those already fails to match. Visit 1 is
  the only gap. A tilted declaration needs weights, which are refused. Declared censoring with an
  estimated treatment is refused (`DECLARED_CENSORING_REFUSAL`). Fold-level constants occur only at
  estimated factors, which the qualifier now marks.
- **d. State read by the hooks: no finding.** `guard` is set once in `__init__`, and the refit
  template copies it. Classification runs after the preflight on the prepared panel, and a replay
  reads the stored key and `boundary_reach`. A refit from the stored template records no key, on
  native too.

## Other checks

- Theory and linear remainder: no finding. The empty fit fits no reduced regression.
- Mutation controls: no finding. Each named mutation breaks a stated assertion. The
  `_boundary_reach` mutation also needs the declared case once finding 1 is applied.
- Existing tests: with the hooks patched in, 137 tests pass and 1 fails in
  `test_survival_drtmle.py`, `test_known_node_support_keys.py`, `test_boundary_node_variance.py`,
  `test_longitudinal_memory_guard_drift.py` and `test_scope_survival_drtmle.py`. The failure is
  `test_boundary_node_variance.py:583`, which the plan names.
- Studies: no finding. No run or rerun is needed.
- Nuisances: no finding. The qualifier reads the design, not a learner.
- Adopted recommendations: agree with keeping `G51.declared`, but not with its constant-node
  exception (finding 1). Agree with keeping the two refusals, with finding 5.

## Commands and outputs

The scratch scripts are deleted. Each run used `.venv/bin/python`, `OMP_NUM_THREADS=1`. `S` is
`tests.studies.survival_dr_tmle`, `T` is `tests.unit.test_survival_drtmle`.

- Constant node (finding 1), on unpatched main: `f = S.law.sample(1000, 90432, trial=True)`, drop
  rows with `time == 1` and `event == 1`, `S.container(f, treatment=True, censoring=True)`,
  `S.settings("known")`, `max_iter=200`. Arm 1: native 0.45204846, SE 0.028694802,
  `influence_curve`, no row; empty 0.45204846, plug-in SE 0.02819304, `constant_node_plugin`,
  `G51.declared`. The patched empty fit gives the same status and row as unpatched.
- Iteration cap (check a): the same law without the drop, at n = 1,000 (seed 90432) and n = 200
  (seed 5), `max_iter` in 1, 2, 3, 200. Largest `|empty - corrected| / SE` over the three targets:
  0.0508, 0.00492, 3.89e-4, 9.1e-6, and 0.0124, 1.02e-3, 7.93e-5, 8.07e-7.
- Parity (verified claims): `T.container(T.sample_frame(1000, 5))`, `T.glm()` learners,
  `horizons=[1, 2, 3, 4, 5]`, `max_iter=200`, folds 1 and 10, patched. Every comparison printed
  `True`.
- F3: `/tmp/x276/node1.py` unpatched printed `supported`, `G51.declared` for all three targets. The
  patched fit printed `experimental`, `None`, with `estimated_censoring@1` in the key. The same panel
  without the units censored at visit 1 printed `supported`, `G51.declared`.
- Class name (finding 2): `_interpretation.path_method` and `fit_configuration(...).method` printed
  `LTMLE` on native and `SurvivalDRTMLE` on the empty fit.
- Tests: `pytest -q -p plug -p no:cacheprovider` on the five modules above, where `plug` applies the
  hooks: `1 failed, 137 passed in 29.39s`.

## Remediation (plan rev 2)

| finding | decision | section changed |
| --- | --- | --- |
| 1 | adopted: the statuses follow the guard alone | 2, 4, 5 (T3, mutations) |
| 2 | adopted: one helper for both readers | 4, 5 (T8) |
| 3 | adopted: no vocabulary entry, comments and a text assertion | 4, 5 (T4, run list) |
| 4 | adopted: both passages | 8 |
| 5 | adopted: a true refusal text for the empty guard, instead of a follow-up | 2, 4, 5 (T6), 8 |
| 6 | adopted | 5 (T1) |

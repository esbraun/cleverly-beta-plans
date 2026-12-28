# Batch M: plan review

**Verdict — Revise before implementation. Split X373 from the batch.**

**Counts — 1 blocker, 4 major, 3 minor.**

| Row | Verdict |
|---|---|
| X358 | Major, minor — confirmed on both working-model routes. The proposed allowance has a blind spot. |
| X367 | no finding |
| X370 | Major, minor — omission is the right fix. The mixed-node reason and categorical witness need work. |
| X371 | Blocker — a later attachment path escapes the fix. |
| X373 | Major — confirmed library defect. Separate it from the result-neutral repairs. |
| X375 | Major — the proposed check can change refusal precedence. |
| X376 | Minor — the refusal change is sound. One acceptance check is missing. |

## Findings

### X371 — Blocker

**`longitudinal/estimator.py:9150–9165, 11398–11480`, `inference/results.py:2474–2492`**

`_with_restricted` runs after bootstrap attachment. It builds restricted means and differences with their own derived bootstrap marks, then adds their draws to the existing `BootstrapResult`. The proposed per-name storage will have no entries for these names. A withheld restricted mean can therefore still return an ordinary-looking interval, including after saving and loading.

**Smallest change.** Extend the marks alongside the draws in `_with_restricted`, using each finished derived summary. Test a restricted name with a nondefault mark through both interval readers and serialization. Update the plan's claim that `longitudinal/estimator.py` needs no edit.

### X373 — Major

**`learners/_threads.py:246–278, 337–412`, `tests/unit/test_threads_per_fit.py:122–138`**

The user-facing gap warrants the rank increase. Refreshing the controller changes the thread count actually seen by a learner. Parity against an explicitly refreshed controller compares two corrected executions and cannot establish parity with the old execution. The existing spy can already make predictions depend on that count.

There is also a synchronization gap. `_controller()` returns before `_acquire()` takes `_STATE_LOCK`. One thread can obtain the old controller, another rebuild it, and the first establish the root snapshot with the old one. A subsequent overlapping entry can then limit a newly discovered pool that the root cannot restore. Deferring replacement based on a check of `_STACK` alone does not prevent this.

**Smallest change.** Separate X373 now. Make controller selection and root establishment atomic under the existing fork-compatible lock order. Test that interleaving with two controllers, distinct pool sets and a thread-sensitive learner. Compare stale, corrected and explicitly refreshed executions. Retain the ordered module reproduction and inspect every relevant pool.

### X358 — Major

**`inference/bootstrap.py:762–805, 931–1003`, `msm.py:748, 820–827, 2579`**

The retained design and two collections of replicate records confirm the cause. Charging all replicates once is correct. The proposed fixed 320 bytes per coefficient includes key storage, but MSM term names are arbitrary strings used verbatim in reported names. Fresh, sufficiently long names can exceed that allowance and its margin. Varying only the coefficient count misses this case.

The same retained objects exist on ordinary and projection bootstraps. The projection's 16-byte term covers only the arrays. Keeping those routes outside X358 is reasonable, but the plan should acknowledge the remaining exposure.

**Smallest change.** Include the size of the generated coefficient names in the working-model allowance, or establish a conservative bound for the supported names. Add a long-name measurement and a test that distinguishes equal coefficient counts with substantially different key sizes. Record the neighbouring routes separately.

### X370 — Major

**`validation/_weight_longitudinal.py:108–123, 909–912, 1477–1497`, `validation/_learner_longitudinal.py:746–765`**

Replacing `IW_MTP` with the first calculation-blocking reason is correct. A dose ratio cannot supply the full redraw law. But `IW_MIXED_NODE` says categorical cells are tested. The classifier route has no categorical factor, and `_mixed_members` also returns without a member when the factor is unavailable. The proposed fix can expose a false explanation on a previously failing diagnostic.

**Smallest change.** Select the reason according to whether the categorical cell members exist. Use the density-ratio explanation otherwise. Test mixed nodes on both routes and verify the actual cell members alongside the omission reason.

### X375 — Major

**`longitudinal/regimen.py:1383–1420, 1463–1469, 1508–1529, 1570–1588`**

An entry check using `declares_fold_average` can raise the new mass error before the existing outcome-tuner refusal. Its `any()` also short-circuits, so an earlier fold-average regimen can hide a later invalid combination of targets. This conflicts with the plan's promise to preserve declaration refusals.

**Smallest change.** Complete the existing declaration-only checks across the regimens before checking mass, then resolve or count tuners. Test zero mass combined with an outcome-reading tuner and with a later mixed-target declaration, in both preview and fit. The proposed point check already has a suitable position after its declaration checks.

### X358 — Minor

**`estimators/tmle.py:3378–3407`, `longitudinal/estimator.py:9568–9588`, `longitudinal/_memory_guard.py:2982–2987`**

The budget-boundary test is underspecified. Point preview reports the forecast and never refuses. Longitudinal public preview runs the guard. A common refusal expectation would change existing behavior. A boundary calculated entirely from the implementation's own forecast also passes with the old underestimate.

**Smallest change.** Specify separate preview expectations and assert an independently calculated minimum increase beyond worker saturation before testing the budget boundary.

### X370 — Minor

**`plans/rows/X370/evidence/probe.py:10–17`, `validation/_weight_longitudinal.py:440–462`**

The six-plan reproduction uses `keep, keep` for its categorical control. Both maps are identities, so their ratios are one and their conditional variance vanishes. This cannot supply the proposed nonzero descriptive witness. The six cases also do not exercise either missing-matrix precedence change.

**Smallest change.** Add a nonidentity categorical map with a nonzero descriptive result and targeted missing-matrix cases after `IW_MTP`. Retain the identity case as a control.

### X376 — Minor

**`estimators/ctmle.py:3323–3343`, `tests/unit/test_causal_study.py:2809–2821`**

The distinction between sample and training-complement failures agrees with the neighbouring checks. The proposed successful control establishes that fitting remains possible. The scope additionally requires bit-for-bit preservation.

**Smallest change.** Compare the admitted control's estimates and interval values against the unchanged path under the same split and seed.

## What I could not check

This was a read-only source review. I did not execute the probes, tests or mutations, independently reproduce the allocation peaks or native-pool readings, or verify numerical and serialization parity. The proposed regression tests are described in the plan, so their sensitivity is assessed from the existing code paths.

# X360 `RieszLTMLE` crashes on a policy regimen instead of refusing it

Opened on 2026-12-28 from the plan of [X355](../X355/plan.md). Confirmed on cleverly-tmle main `6c3037ae`. This page is the short plan: a builder needs nothing else.

## Finding

`RieszLTMLE` (`src/cleverly/riesz/longitudinal.py`) fits static regimens and fixed rules. The study route, `method="riesz_tmle"`, refuses everything else before any learner, through `cleverly.riesz.adapters.CATALOG`. The class itself does not. Its `_preflight` repeats only R-X4, R-L1 and R-D4.

| regimen, given to the class | today, both representers | study route |
| --- | --- | --- |
| a known policy (`Stochastic`) at any visit, also with full support | `KeyError: 1.0`, after learners were fitted | R-G3 |
| a modified policy (`ModifiedPolicy`) | `KeyError: 1.0` | R-G6 |
| `LearnedRegimen()` | **a fit**, and with `AnalyticRepresenter()` an interval (.6622, standard error .0198) | R-G7: no audit of this value |
| static regimens with `msm=` | **an empty result**: no estimate, no error | R-G4 |
| an odds tilt (`Incremental`) with a fitted treatment model | refused by `LTMLE`'s own check | R-X1 |

Rank S3: the common case is a crash with an unclear message and not a wrong number, and users of `CausalStudy` do not meet it. The two rows in bold are silent, so they belong in the fix.

## Reproduction

[evidence/probe.py](evidence/probe.py) runs in under a minute. Its output on main is [here](evidence/output-main-6c3037ae.txt).

```python
half = Stochastic(lambda h: np.tile([0.5, 0.5], (len(h), 1)), "half", density_kind="known")
RieszLTMLE({"x": DynamicRegimen("p", (half, half))}, n_folds=2, random_state=0).fit(
    frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], []]
)
```

## Cause

`fit_regimen_riesz` targets each visit with one column under the key `_REGIMEN_ARM`. It then calls the shared `_targeted_step`. For a plan with a policy node that function calls `_targeted_policy` (`longitudinal/sequential.py:5071`), which reads one column per treatment level, and the key of the first level is missing. `_recursion` returns no working-model fit, so `msm=` yields nothing.

## Expected behavior

The class refuses what the study route refuses, with the same records, before any learner:

| declared | record in `riesz/_refusals.py` | test |
| --- | --- | --- |
| `msm=` | `R_G4` | `self.msm is not None` |
| a learned regimen | `R_G7` | `getattr(item, "learned", False) is True` |
| a tilt | `R_X1` | `declares_tilt` |
| a modified policy | `R_G6` | `declares_mtp` |
| a known policy | `R_G3` | `declares_policy` |

The `declares_*` functions are in `longitudinal/regimen.py`. Check in this order, because `declares_policy` may also hold for a modified policy. Add the checks to `RieszLTMLE._preflight`, where R-X4 and R-L1 are raised, and extend its docstring. A tilt that `LTMLE` refuses first may keep that message. A trial of these checks on a scratch copy, with a wrong record for `msm=`, refused every case and left the numbers of the static regimen and the rule as they were.

Supporting a policy is not part of this row: roadmap item R2 tracks it, and it needs the density-valued representer.

## Acceptance

1. In `tests/unit/test_riesz_refusals.py`: each case above, given to the class with both representers, raises `CapabilityError` with the text of its record. A learner that fails when it is fitted shows that none ran. Include a policy at the first visit only and at the last visit only.
2. A tilt with declared treatment probabilities, which `LTMLE` accepts, is refused with `R_X1`. Not probed yet.
3. Continuous and mixed treatment nodes: `CATALOG` leaves them out, and the class was not probed. If it fits or crashes there with a static regimen, refuse with `no_adapter_refusal`.
4. `test_riesz_longitudinal.py` passes unchanged. No study reruns: `riesz_regimen` uses static regimens and a fixed rule.
5. Docs: `python -m tests.docs_impact` as usual, and a release note, since a learned regimen that fitted before now refuses.

# E fixed check of cross-fitting advice

**Confirmed S3, seam, RESULT.** Both summaries of a successful continuous-outcome fit suggest `cross_fit=True` without saying that the analyst must know and declare finite outcome bounds. Changing that option alone on exactly the same data reaches a correct refusal. The original Gaussian outcome has no finite range to declare. The refusal explains how to proceed, so the demonstrated cost is an avoidable dead end. All five [prespecified calls](reviews/E-plus-confirm-challenge.md#fixed-check-for-the-guidance-proposed-for-a-separate-worker) met the [review criteria](reviews/E-plus-second-preflight.md#go-for-e-plus-guide).

## Public behavior

The [fixed probe](probes/E/plus_guide.py) used one excluded stage-zero w25 frame, 500 rows and 25 adjustment variables. The second outcome Yᵦ = 0.5 + arctan(Y)/π has known bounds [0,1]. It changes the estimand and serves only to test whether the suggested option is available.

| Call | Outcome | `cross_fit` | Requested `q_bounds` | Observed result |
| ---: | --- | --- | --- | --- |
| [1](runs/E-plus-guide/guide.jsonl#L2) | Y | False | omitted | One fold, supported T01.continuous. Both summaries print `in_sample_flexible` and suggest cross-fitting without the prerequisite. |
| [2](runs/E-plus-guide/guide.jsonl#L3) | Y | True | omitted | Fit raises `CapabilityError` with `invalid_declaration` for missing `q_bounds`. |
| [3](runs/E-plus-guide/guide.jsonl#L4) | Yᵦ | False | (0,1) | One fold, experimental, same advice in both forms. The full summary separately explains the lack of study coverage. |
| [4](runs/E-plus-guide/guide.jsonl#L5) | Yᵦ | True | (0,1) | Supported T02.continuous, ATE 0.025360152659150148. Fitted cross-fitting enabled, 10 folds. Both summaries report out-of-fold predictions and omit `in_sample_flexible`. |
| [5](runs/E-plus-guide/guide.jsonl#L6) | Yᵦ | True | omitted | Removing only the declaration restores the same fit-time refusal as call 2. |

Both refusals explain that deriving a scale from all outcomes would use held-out rows. Both alternatives ask for known support or an in-sample fit if the range is unknown. Calls 3–5 isolate the need to **declare** known bounds even when every observed value is inside (0,1). The printed suggestion works in call 4 because call 3 already supplied them.

Calls 1 and 3 show the warning in `summary()` and `summary(detail="full")`. Their `to_frame()` tables omit that advice. The captured Python warning lists for fitting and rendering are empty throughout. Call 1's full settings show a fitted prediction range of [−5.265, 5.285]. Those empirical endpoints do not supply the missing declaration. Conversely, calls 3 and 4 record null `result.config.q_bounds` because [0,1] gives identity scaling. See [result configuration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L8183-L8218).

## Reproduction and integrity

The [worker brief](briefs/E-plus-guide.md) used the [recorded environment](runs/wave-e-plus-guide.txt) at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The exact dispatch from the audit directory on the prepared worker was

```sh
bash briefs/short.sh e-plus-guide d3d163d4713a3d089aa17b710da72e0d8d433e53
```

The two original-outcome calls reduce to the following at that revision, using the [generator](probes/E/plus_pilot.py#L52-L69) and the same fresh learners as the worker.

```python
from probes.E.plus_pilot import DummyClassifier, Ridge, TMLE, generate

frame, names, _, _, fit_seed, *_ = generate("w25", 0, 712713)

def fit(cross):
    return TMLE(
        outcome_learner=Ridge(alpha=1),
        treatment_learner=DummyClassifier(strategy="prior"),
        estimands=("ate",), reference=0, random_state=fit_seed,
        simultaneous=False, cross_fit=cross, n_jobs=1,
    ).fit(frame.copy(deep=True), outcome="Y", treatment="A",
          covariates=list(names)).single()

result = fit(False)
print(result.summary())
print(result.summary(detail="full"))
fit(True)  # CapabilityError
```

The [seven records](runs/E-plus-guide/guide.jsonl) contain one start, calls 1–5 in order and one completion. The recorded seed prefix is `[20261219,505,0,0,712713]` and the fit seed is `3971449926`. Original and bounded fingerprints match start to finish and within each outcome group. Every copy's `after` matches its input and every source reports unchanged. The predictor and treatment fingerprint is identical across all five calls.

The results landed at `4566c63538226b28a523966d088694bfe66683bb` and the environment at `405c1c53f5dc75aeb2ed6dfcf53a805a5f9f8d24`. [Status](runs/E-plus-guide/guide.status) and [timed exit](runs/E-plus-guide/guide.time) were zero, stderr empty, elapsed 6.00 seconds and peak RSS 301,836 KiB. This review used the deposited records without rerunning the calls. Worker cleanup and private backup verification belong to the coordinator's operational record.

## Scope and disposition

Keep the narrow-interval caution. Qualify the [printed suggestion](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_summary/vocabulary.py#L648-L652) with the [continuous-outcome rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L6051-L6089). Explain that cross-fitting requires genuinely known finite bounds supplied in advance. Without them this route is unavailable. Do not suggest using observed extrema.

Count this guidance once. [X150-F7](../library-audit-2026-12-06/findings/X150-F7.md) concerned the pre-fit methods table. These calls reach a separate post-fit message directly. EFA-054 concerns supported interval coverage and would remain a separate question even with accurate advice. This check establishes the public messages and reported fold configuration only. It neither reconstructs individual fold predictions nor measures warning frequency, calibration or any benefit of cross-fitting for the original outcome.

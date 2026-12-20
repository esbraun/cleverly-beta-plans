# R-128 independent review of exact-time survival inputs

**Retain one S3, confirmed, seam / SURV.** The direct fit refuses an unsupported text baseline with a raw conversion error. The expected behavior is a `DataError` naming the covariate. This is the surviving X170 example of X163-F1. The observed fit returned no estimate. The evidence supports neither a numerical finding nor a demand to add categorical encoding.

Static review of [the proposed finding](../R-long-panel-results.md#r-128-direct-continuous-time-survival-fitting-raises-a-raw-error-without-naming-the-text-covariate), archived source and deposited output at [library pin][pin] `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. No new execution. [Worker provenance](../runs/wave-long-all.txt#L1-L18) gives plans `aafd64606630fabbc2c7f0a25ada24eee5810dc2` and source 0.2.11.

## Evidence and control

The [driver](../probes/R/long.py#L110-L120) selects [law.py lines 1–40][law] and [p02_edges.py lines 7–16, 18–42 and 55][edge] from plans `3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9`. The two blob IDs match [the receipt](../runs/R-long/views.jsonl#L9-L12). The command and compact seeded reproduction in [R-long-panel-results](../R-long-panel-results.md) identify the same direct call. At n = 600 and seed 3 it adds `x3 = np.where(f["x1"] > 0, "hi", "lo")` to the original x1 and x2. The fit uses horizons 1 and 2, seed 0, no cross-fitting and a single main-effects Cox model in each hazard library.

* Observed at line 11, the logged class and message are `ValueError` and `could not convert string to float: 'hi'`. The harness catches exceptions and records `type(exc).__name__`. The [zero status](../runs/R-long/views.status), empty stderr and final marker mean the harness completed. The failure is in stdout. There is no traceback or warning record for the failed call.
* The numeric control fits the original frame and baseline x1, x2, with the same settings. It ran without warnings. It **drops x3**. It does not compare a numeric recoding of x3, hold design width constant or check any estimate. The direct cast explains the failure independently of learner behavior. The point and discrete survival results at lines 3–8 use separate fixtures. They cannot verify exact-time study preparation.

## Contract and counterevidence

The [guide's direct example][guide] shows `ContinuousSurvivalTMLE(...).fit(..., baseline=["x"])`. The [technical reference][intro] covers the engine and the study route. Its [“What is refused” table][contract] specifies “`DataError` naming the column” for a text or category covariate and tells the user to encode indicators first. The direct method's `baseline : sequence of str` describes the **names**. It conveys no promise to fit text values. Discrete-time encoding and the point-treatment adjustment rules do not expand this method's input domain.

There is a real wording conflict. The [paragraph below the table][summary] omits the text row from its list of data errors and says “The other rows raise `CapabilityError`”. The explicit row is more specific. It agrees with the study implementation, the targeted unit test and the historical disposition. A plain `ValueError` satisfies neither reading. [Both named exceptions][errors] subclass `ValueError`, so a broad handler catches the failure while a handler for `DataError` or `CleverlyError` misses it. Someone with several text baselines sees an example value without the field name or corrective instruction. Clarify that paragraph together with the validation fix.

## Source adjudication

* [Direct engine][engine] lines 1058–1059 and 1076–1077 pass the same frame to `_container` from `fit` and the private `_planned_fits`. At lines 1093–1107 existing names and valid time and event columns get through to `frame[name].to_numpy().astype(float)` inside `column_stack`. The finiteness check only runs after conversion succeeds. [Cost checking][cost] can plan before fitting. [The quiet planner][quiet] handles package errors and lets other exceptions escape. The receipt need not distinguish which invocation first reached the shared cast. Avoid describing the private planner as a separately observed public failure.
* [Study construction][study] calls `design.prepare(data)`. For [continuous TimeToEvent][prepare] this leads to [ContinuousSurvivalData.from_frame][container] and `refuse_non_numeric(frame, names[3:], "a continuous-time survival fit")`. The [guard][guard] accepts numeric and boolean covariates and otherwise raises a named `DataError` with encoding advice. This predicts a message naming `x3`. [The unit test][test] checks that container with text W. It never calls the direct fit. The study behavior here follows from source, without a new matched run.
* A float-convertible category or text label could get past the direct cast as a magnitude. The guard explicitly anticipates this case. This record does not establish a completed fit, changed estimate, support label or a misleading analysis on those inputs. A controlled comparison would keep the same third covariate under numeric, text and categorical storage, include numeric-looking labels, and check both paths before nuisance fitting. Prefer sharing the guard to merely catching float conversion failures.

## Severity and history

[Protocol §§4, 5 and 9](../../external-follow-up-audit.md) allow incomplete fixes and identify a raw error on a likely input and inconsistent siblings as S3. Text baselines are plausible but expressly refused here. The error class and diagnostic matter at runtime. There is no observed crash on the documented numeric workflow, silently changed target or returned result. The original major rating covered a broader longitudinal failure.

[X163-F1](../../library-audit-2026-12-06/findings/X163-F1.md#L45-L50) explicitly recorded the same X170 p02 witness and routed the named refusal to the X163 fix. Keep the prior row partly reproducing. Do not count this as a new close variant, infer an intervening successful fix, or reopen all discrete-time failures. [X170-F1](../../library-audit-2026-12-06/findings/X170-F1.md) treated missing columns, empty baseline, empty arm, no events and fold counts in that script. It has no text-covariate repro. [EFA-014](../../external-follow-up-audit-findings.md#efa-014-two-distinct-event-times-can-return-the-same-supported-risk-and-interval) concerns time-key collisions. No other current finding identified with this cause.

[pin]: https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
[law]: https://github.com/esbraun/cleverly-beta-plans/blob/3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9/rows/X170/probes/law.py#L1-L40
[edge]: https://github.com/esbraun/cleverly-beta-plans/blob/3b49d2bad7b3adad1c8da6cda6f9cab484b20eb9/rows/X170/probes/p02_edges.py#L7-L55
[guide]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival-exact-times.md#L299-L315
[intro]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L1-L12
[contract]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L1062-L1068
[summary]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L1093-L1101
[errors]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/exceptions.py#L147-L168
[engine]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/engine.py#L1026-L1117
[cost]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_cost_check.py#L416-L445
[quiet]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_cost_check.py#L315-L345
[study]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/study.py#L7176
[prepare]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/study.py#L2319-L2333
[container]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/data.py#L102-L132
[guard]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/utils/frames.py#L237-L267
[test]: https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_longitudinal_text_covariates.py#L293-L300

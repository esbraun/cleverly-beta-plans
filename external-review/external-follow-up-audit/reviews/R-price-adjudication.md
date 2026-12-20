# Independent review of LTMLE cost disclosure

**Report one S3 documentation contradiction. Keep X163-F10 open under its original identifier.** The [0.2.11 release notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/development/release-notes-0.2.11.md#L163-L166) explicitly identify the holdout failure and open finding. [X138's handoff](https://github.com/esbraun/cleverly-beta-plans/blob/251857bbd2d5599d0267abddac1e5afbc23a1aac/rows/X138/progress.md#L89-L91) distinguishes the merged machinery from the missing calibrated prices. The incomplete cost statement is already known. The old finding said the longitudinal page gave no cost note. The current page gives a useful note but adds a false claim about what the software will do for the user. Correcting that claim requires no change to calibration or estimation.

Under [§§4, 9–11](../../external-follow-up-audit.md), the contradiction qualifies because it appears at the point of use and the code cannot deliver the promised behavior. The adjacent historical timing and direct link to accurate advice reduce the risk. The distinction changes how a user budgets a run, exceeding cosmetic wording drift. The preflight did not measure a new hours-long fit or establish that an all-core threshold was exceeded. There is no new S2 claim. This is a static review of the [deposited evidence](../R-mid-cat-results.md#x163-f10--default-cost-disclosure), archived route and pinned source.

I found no matching entry in the [current findings](../../external-follow-up-audit-findings.md), [December library findings](../../library-audit-2026-12-06/findings/), [deep review](../../codex-deep-review-findings.md) or [November](../../scaling-assessment-2026-11-14.md) and [December](../../scaling-review-2026-12-03/README.md) scale reviews. EFA-083 addresses which learners a cumulative-bound study tested. EFA-047 addresses the number of columns in a C-TMLE search. [X153-F2](../../library-audit-2026-12-06/findings/X153-F2.md) concerns search work and [X179-F1](../../library-audit-2026-12-06/findings/X179-F1.md) concerns diagnostic refits. Neither asserts this guide's new promise about an ordinary longitudinal fit. Independent serial-work warnings still operate, as the [collaborative survival preflight](../runs/R-res-mid/search.jsonl#L7-L13) shows.

### R-131: The LTMLE guide promises a runtime estimate and warning unavailable in 0.2.11

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** scale
- **Area:** DOCS
- **Component:** Estimators over time, default LTMLE learners and `CausalStudy.planned_fits`
- **Location:** [Longitudinal TMLE, the default](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal-estimators.md#L26-L32), `docs/user-guide/longitudinal-estimators.md:26–32` at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

**What is wrong.** Immediately after describing a five-time-point fit at 100,000 people and 100 covariates, the guide says “`planned_fits` prices such a fit before you run it, and the fit warns first when it would take more than an hour even on every core.” Neither learner-time feature is active for this ordinary LTMLE call.

**Why it is wrong.** The linked [Know what the default learners cost](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/run-time-and-memory.md#L68-L92) and [release notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/development/release-notes-0.2.11.md#L163-L166) explain that the model failed its holdout check. The [price table](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_cost.py#L615-L622) is empty (`COSTS: dict[tuple[str, str], MemberCost] = {}`). Missing entries [return `NotPriced`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/_cost.py#L667-L669). With no priced rows, [`default_core_hours`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_planned_fits.py#L467-L483) returns `None`. The [cost check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_cost_check.py#L367-L390) returns before computing the hour threshold for this fit, which has no separate search or serial work. The promise cannot be rescued by interpreting “prices” as a fit count. The same sentence specifies an hour threshold.

**Reproduction.** The following is a trimmed preview of the [archived route](https://github.com/esbraun/cleverly-beta-plans/blob/251857bbd2d5599d0267abddac1e5afbc23a1aac/external-review/external-follow-up-audit/probes/R/res_mid_routes.py#L116-L158). From the plans repository's `external-review/library-audit-2026-12-06` directory with the pinned library, use `python -` with this input. No model training is needed.

```python
import cleverly
from harness.data import make

frame, truth = make("longitudinal", n=100_000, p=100, categorical="codes", seed=0)
study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**truth.design))
target = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
plan = study.planned_fits(target, random_state=0, n_jobs=1)
print(plan.total_fits, plan.exact, plan.default_core_hours, len(plan.serial_work))
```

The [actual default record](../runs/R-res-mid/default.jsonl#L8-L14) gives `200 False None 0` for those fields. The 200 is an upper count of top-level fits. The 1,265,829,786 bytes in the notes are a memory extrapolation. The promised runtime estimate is absent. The receipt does not record the full unpriced-member breakdown.

The [declared driver command](../briefs/R-res-mid.md#mechanical-assignment) was `bash briefs/short.sh rmid-cat-a 251857bbd2d5599d0267abddac1e5afbc23a1aac all`. The archived default builder passed `None` for all four learner roles. It recorded zero warnings at plan and estimate entry, reaching the intentional stop at [`_fit_preflighted`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L7843-L7849) after the [decorated fit's cost check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/longitudinal/estimator.py#L7691-L7696) and before training. The [L0 control](../runs/R-res-mid/cheap.jsonl#L8-L14) was also unpriced and silent, as expected for custom learners. The recorder's `priced=1` [counts a returned plan](../probes/R/res_mid.py#L84-L93) even when hours are absent. The historical one-thread timeout alone does not prove that this eight-CPU run would exceed an hour with every core busy. The evidence against the conditional warning promise is the disabled code path.

**Impact.** An analyst following the longitudinal guide might use the absence of a warning as evidence that an overnight or interactive run fits their time budget. The guide does give the historical five-hour lower bound and a faster CatBoost example, and its link contains accurate advice. Neither gives a time estimate for the analyst's own panel. The issue affects scheduling and resource decisions. There is no evidence of a changed numerical result.

**Suggested fix.** Keep the historical comparison, state that 0.2.11 counts fits but cannot warn on default-learner time, and point users to `unpriced_members`, `unpriced_fits` and a representative timing with matching thread settings.

**Related.** [X163-F10](../../library-audit-2026-12-06/findings/X163-F10.md) remains open under X138. This entry covers only the contradictory documentation added to the longitudinal guide.

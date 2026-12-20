# A · BRR refusal adjudication, supplement 142

**Recommend a separate S3 for the refusal text.** EFA-095 already mentions the two-fold cap. Keep its catalog observations there, replace its pending pooled check with the alternate-fixture evidence below and cross-reference R-134. A repair to `MethodAvailability.only` would leave the reported exception unchanged for callers going straight to planning. Conversely, correcting the refusal would leave the catalog gap. The misleading advice is reproduced on the prior map, while the supplement checks the other remedy.

The original and supplement use the same paired-PSU structure, but different rows, seeds, weights, covariates, outcomes and method declarations. The second comparison cannot isolate a single setting on the original input. The supplement proves a pooled preview is possible in this design class. No fit, inference or validity claim follows. The argument against adding observations is exact for the fixed design and requires no extra data trial. Ordinary splits with three or more folds may genuinely have sparse arms. Keep their remedies separate.

---

### R-134: Foldwise DR advises collecting rare-level observations when BRR permits only two folds

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** POINT
- **Component:** DR-TMLE planning with stratified BRR replicate weights
- **Location:** [src/cleverly/estimators/_strata.py:421–438](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_strata.py#L421-L438) appends [learners/crossfit.py:137–141](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L137-L141), “Either {remedy}, or collect more observations at the rare level.”

**What is wrong.** The planner correctly refuses a foldwise reduction when only two outer folds exist. It names arm 0 and offers both pooled reduction and more observations at a rare level. In this design the two folds exhaust the sample for every arm. Adding observations to the same PSUs cannot make the foldwise request feasible.

**Why it is wrong.** The [survey guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/data-design.md#L662-L668) states that stratified BRR caps the folds at two. [The fold draw](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/tmle.py#L7434-L7448) delegates to [PSU balancing](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/learners/crossfit.py#L1441-L1475), which sets `resolved = int(min(n_folds, min(sizes)))` using positive-weight PSU counts. All 16 strata here contain two such units. [DR checks the requested count](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L887-L901) against three. After the draw the [planner](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L1238-L1246) instead checks trainability outside each fold pair. For labels 0 and 1, `(assignment != 0) & (assignment != 1)` is false everywhere, even with perfect balance in each arm. Changing seeds, requesting additional folds or adding rows within the design cannot change this. The [fit path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/drtmle.py#L1085-L1094) shares the check. Only planning was observed.

**Reproduction.** The original command from the audit directory was `bash briefs/short.sh a-availability-resume 9c50a48bd218f18bf150519512e48953f9def45e`. With map seed 72115197, use the [960-row frame](../probes/A/availability.py#L76-L98) and [Hadamard weight helper](../probes/A/availability.py#L373-L380). The following condenses the [recorded declaration](../probes/A/availability.py#L535-L539) with those helpers in scope.

```python
import cleverly as c

SEED = 72115197
f = brr(fresh())
rep = c.ReplicateDesign(columns=BRR, type="BRR", strata="stratum", degf=16)
design = c.PointTreatment(outcome="Y", treatment="A", adjustment=("u", "v"),
                          cluster="psu", weights="w", replicates=rep)
effect = c.CausalStudy(f, design=design).identify(c.ATE())
effect.planned_fits(method="drtmle", random_state=SEED)
```

Both [checkout](../runs/A-availability-resume/map-source.jsonl#L49) and [wheel](../runs/A-availability-resume/map-wheel.jsonl#L49) return `DataError`, code `invalid_declaration`, ending “Either fit with reduced_crossfit='pooled', or collect more observations at the rare level.” Expect the two realized folds, the three-fold minimum and the applicable pooled alternative. The same record's ordinary TMLE plan shows two outer folds. The four unrelated outer map errors are excluded.

The [supplement](../briefs/A-availability-supplement.md) used `bash briefs/short.sh a-availability-supplement 43cafadcab43c9ce8f36f5cb39e2291454003b7e`, seed 72116243 and [1,280 different rows](../probes/A/availability_supplement.py#L30-L51). With the same PSU pairing and [DRTMLEMethod(reduced_crossfit="pooled")](../probes/A/availability_supplement.py#L157-L161), [checkout](../runs/A-availability-supplement/source.jsonl#L12) and [wheel](../runs/A-availability-supplement/wheel.jsonl#L12) both returned two outer folds, one repeat, two arms and a nonexact plan of 616 fits including up to 612 reduction fits. Neither reported warnings or input changes. This separate fixture did not test default DR again.

**Impact.** A survey analyst can pursue costly data collection within the sampled primary units without changing the refusal. The request stops safely and one usable alternative is already named. No incorrect estimate or unsupported coverage conclusion was observed.

**Suggested fix.** Check the realized fold count before testing individual arms, explain the design cap and the three-fold requirement, and describe pooled reduction as a different construction that allows a fold's data into its own reduced regressions. Reserve rare-level advice for genuine support failures.

**Related.** [EFA-095](../../external-follow-up-audit-findings.md#efa-095-the-methods-table-omits-settings-needed-to-start-a-valid-plan) concerns the missing catalog hint and flags this design in a qualification. EFA-094 concerns method availability including adaptive IPTW. EFA-096 concerns clustered collaborative TMLE. None repairs the leave-two-out error text. The earlier X151-F2 replicate-type swaps and X154-F4 adaptive IPTW fit-count issue are different failures.

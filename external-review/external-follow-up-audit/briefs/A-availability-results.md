# A · Method availability and public planning

- Library checkout `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, wheel `cleverly[all]==0.2.11`, release guide at [v0.2.11](https://github.com/esbraun/cleverly-tmle/tree/5535a74b62a626d1de2b75dcd0d9d20686870487/docs).
- [Declaration](A-availability.md), [recovery](A-availability-recovery.md), [cases](../probes/A/availability.py), [driver](../probes/A/availability_recovery.py), [environment](../runs/wave-a-availability-resume.txt). Release `9c50a48bd218f18bf150519512e48953f9def45e`, evidence through `c67f86c2d06257935c23ea2027ddeda7eabf7d0a`.
- Public planning only. The observations establish declarations, configuration gates, signatures and model counts. No fitted treatment effects, rates, inference or memory enforcement were tested.

**Decision.** Retire A-107 as a release mismatch in the comparison. Both builds reveal the same gaps in the methods table. The most consequential is a fixed continuous-dose question for which six methods are advertised and only the parametric g-formula plans. The other five correctly refuse. Distinguish unavailable methods, missing settings and misleading error text. Keep the earlier sampling-design finding linked.

| Provisional | Severity | Confidence | Lens | Area | Disposition |
| --- | --- | --- | --- | --- | --- |
| A-108 | S3 | confirmed | seam | LONG | The catalog lists methods ruled out by the declared treatment or sampling design |
| A-109 | S3 | confirmed | seam | RESULT | The catalog omits settings needed for a valid default plan |
| A-110 | S3 | confirmed | seam | POINT | The clustered C-TMLE refusal rules out a strategy that preserves the cluster |
| A-111 | S4 | confirmed by inspection | seam | DOCS | The refusal reference sends users to the wrong object |

## Reconciliation

The recorded command was `bash briefs/short.sh a-availability-resume 9c50a48bd218f18bf150519512e48953f9def45e`. Each part used `"$py" -u -B -I probes/A/availability_recovery.py "$mode" "$kind" "$REV" "$root"` from the audit directory. The paths below are the reproduction records. Do not relaunch an attempted part.

| Packet | Cases / lines | Status | Seconds / KiB peak RSS |
| --- | ---: | ---: | ---: |
| [Runtime source suffix](../runs/A-availability-resume/runtime-source.jsonl) | 13 / 15 | 0 | 6.13 / 263852 |
| [Runtime wheel](../runs/A-availability-resume/runtime-wheel.jsonl) | 28 / 30 | 0 | 6.21 / 209384 |
| [Map source](../runs/A-availability-resume/map-source.jsonl) | 77 / 79 | 2 | 17.46 / 313300 |
| [Map wheel](../runs/A-availability-resume/map-wheel.jsonl) | 77 / 79 | 2 | 16.60 / 282212 |

All four have end records and empty stderr. Status 2 flags four errors caught by the outer case handler in each map. The map itself finished. No reported mutation, warning or new profile stop. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and scikit-learn 1.10.0 agree. The guide hashes refer to the checkout in both installations. The differing study and methods hashes match each install's A-narration record. Both runtime inputs use seed 72115173, 960 rows, hash prefix `bc6b0de14d61`, changed `4f0d7533a290`. Both maps use 72115197, 960 rows, `489e9c32426b`, changed `d2c59400ba7a`. Map manifests agree at `98dac87e329856ec760d2dbd5eb122409e886d1191f803babf59ca913b82c91d`.

- The driver verified [the first deposit](../runs/A-availability/runtime-source.jsonl) at `f8b0684f2dd` and [second preflight](../runs/A-availability-recovery/runtime-source.stderr) at `45bc356f168`. Original lines 2–15 contain fourteen complete source results. Line 16 stopped on `trial/default/object` at covariate preprocessing. Construction succeeded. No public plan returned. The second attempt stopped before any case on a tuple/list comparison and has zero JSON lines. Both failures belong to the harness.
- The suffix excludes exactly those fifteen source labels and begins with `trial/default/keyword`. It ends at `dose/budget/keyword`. The scheduled manifest matches the wheel at `8cc2cfd65f27bdd58aea675585846c79afbea60294f32071ba10ddc6f2ed2a14`. The actual suffix manifest starts `2b73b74b9c9a`. There are **27 paired runtime observations and one unpaired wheel observation**. Neither the wheel's successful trial object nor the separate map's object fills the source gap.
- The sentinel tripped. The permission check accepted one tuple and rejected seven changes. Source recorded five 768-row basis transformations on each of the nine trial runtime requests, fifteen on the map trial's three accepted calls and five on pooled. None elsewhere. Wheel recorded none and had a different transformer blob.

## A-107 · Build differences resolved against the release

The earlier [A-107](../A-narration-results.md) forecast is partly borne out behaviorally. Source plans a 1 GiB budget for ordinary binary point TMLE as well as both Riesz cases and trial. Wheel refuses all four. This reverses the prediction that the ordinary point budget would be a shared positive control. Both ordinary default plans succeed and −7 bytes gives a typed invalid declaration on both. The wheel's valid-budget error explains the absence of this guard, distinct from invalid size. Neither error means the available memory was exceeded.

| Probe and lines | Result |
| --- | --- |
| Original source and wheel 2–7 | Point defaults 20 fits, 360 candidates. Both 1 GiB spellings plan on source. The wheel accepts the object but refuses at planning, as it does for the flat keyword. |
| Original source and wheel 8–15 | Point Riesz defaults 730 / 180, wide Riesz upper bound 1,480 / 720. Source keeps both under the budget. Wheel rejects each budget at method construction or keyword planning. |
| Suffix 2–10, wheel 16–25 | Default keyword and one thread plan 75 / 1,350 on both. Wheel rejects trial memory and jobs at construction or keyword planning. Four jobs alone and with one thread name `runtime.n_jobs`. Source plans all nine, five folds, ten searches. Predicted peak 624,064 bytes for serial, 1,346,135,808 for four jobs, without a joint budget-and-jobs test. |
| Suffix 11–14, wheel 26–29 | Both dose defaults and both overrides failed identification on both builds. No statement about the dose budget translation follows. |
| Both maps 76 | Wheel lacks `ContinuousLongitudinalTMLE.planned_fits`. Its bound fit signature also lacks `resolution` and `strict`. Source reaches its planner and refuses the sample. |

The checkout's `settings.md:157–159`, `run-time-and-memory.md:139–148,241–259`, `trial-with-external-data.md:201–202` and `survival.md:317–321` describe newer behavior. The [release settings](https://github.com/esbraun/cleverly-tmle/blob/5535a74b62a626d1de2b75dcd0d9d20686870487/docs/user-guide/settings.md#L157-L159) omit trial jobs, include trial threads and restrict point budgets to continuous-dose MSM. The [release memory guide](https://github.com/esbraun/cleverly-tmle/blob/5535a74b62a626d1de2b75dcd0d9d20686870487/docs/user-guide/run-time-and-memory.md#L216-L235) lists the eligible methods. The release trial and survival pages lack the four-job and direct-planner instructions. [Pages deployment](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/.github/workflows/pages.yml#L3-L16) normally follows the published commit and also allows manual updates. The actual live deployment was not checked. No release-doc defect established. Keep this distinction even if the supplemental dose comparison finds another build difference.

## Maps and controls

Line numbers apply to **both** map files. Of 68 study declarations, three deliberate negatives stopped before a catalog (17 missing continuous MSM, 33 discrete dose curve, 40 multilevel incremental mediation). Three positive fixtures failed before a catalog (32, 67–68). The remaining 62 yielded 744 named planning checks per build. The end indices agree on the same **21 default mismatches across nine declarations**, all available with no `only` note. All unavailable-name comparisons passed, including the contextual method/estimand prefix, code, alternative and roadmap. Every completed catalog has the twelve names, consistent records and a matching frame. The tested row drops, changed cells and refusal mutations did not pass. The deliberate scalar-tilt challenge skipped mutation controls. The 21 flags are a screen, not 21 findings.

| Lines | Observations and disposition |
| --- | --- |
| 2–16, 18–30 | All twelve class names resolve, four extension protocols and five codes present. The nine arm questions, multi-arm contrast, plans, MSM, learned values and shifts produced catalogs. The ATE default has 20 fits, explicit and flat logistic settings 8 each. Natural course 0. Unknown name refuses. Direct Riesz without splitting gives an inference gap. |
| 31 | One deliberate invalid declaration. Scalar odds on three levels fails at planning with a named correction. Explicit factors at 30 plan. Keep as a negative control. |
| 34–39, 41 | Per-arm OAT projection note matches its refusal and 40-fit remedy. Basis-free EP plans 120, fixed sieve 20 and no split refuses. Binary mediation and known chances plan. |
| 42–43 | Eight X7 blockers, four per design. See A-108 and the older X147-F8 below. |
| 44–47 | Missing outcome C-TMLE and DR, missing policy TMLE, and continuous-outcome Riesz supply four unannounced default blocks. Controlled direct effect plans. |
| 48–49 | Clustered derivative plans 10, BRR derivative 2. The advertised derivative condition works. Two additional BRR default failures involve adaptive IPTW and DR. |
| 50–55, 57–61 | Fixed, rule and dropout plans, trends, odds, repeated and panel calls. Wide fixed contrast named/default TMLE 60, SDR 80, g-computation 6, IPW 2, parametric g-formula 4, analytic Riesz with weighted submodel 60. The continuous covariate note names the missing law, normal declaration plans 4. Counts alone cannot show estimator equality. |
| 56, 62–66 | Five fixed-dose mismatches and one separable default. Grid collaborative 40, DR 50, one-step hazard 50, competing hazard 90. Exact times list only TMLE. |
| 69–70 | Both populations list only ATMLE. Trial omission, object and name plan 75. Corroborates EFA-067. |
| 71–78 | Score and paired-score bindings pass, missing column produces the expected signature TypeError. Learned regimen, structural and blip bindings succeed without public planners. Static assessment inventory and fourteen callable chart exports were read. Live capabilities and rendering remain outside this check. See below for ranking and irregular visits. |

## Provisional findings

Use the recorded map command above and seed 72115197 for each reproduction. In the extracts, `f` is the unaltered [fresh frame](../probes/A/availability.py#L76-L97) in map mode. The following is the common public comparison condensed from the executed cases.

```python
import cleverly as c
def inspect_plan(f, design, target, name, **settings):
    effect = c.CausalStudy(f, design=design).identify(target)
    row = next(r for r in effect.available_methods() if r.name == name)
    print(row.available, row.only, row.reason)
    return effect.planned_fits(method=name, random_state=72115197, **settings)
```

### A-108 · Methods advertised for an incompatible treatment or sample

- **Severity** S3, confirmed, seam, LONG. Applies to the study catalog.
- **Location** [Methods, learners, and cross-fitting](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L11-L13) promises a reason for each method that cannot fit. [Capabilities, Why a request can be refused](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/capabilities.md#L193-L209) says the record is available before fitting. `src/cleverly/study.py:8529–8556,8562–8566,8581–8608` returns `True, None` for ordinary non-tilt regimens without checking the fixed continuous assignment. `longitudinal/regimen.py:1964–2007,2051–2063` later rejects it.
- **Reproduction** Map 56. Use `LongitudinalTreatment(outcome="Y", treatment=("d","d2"), continuous_treatment=("d","d2"), baseline=("u","v"), time_varying=((),("L",)))` and `RegimeContrast({"low": (1.4,1.4), "high": (2.6,2.6)}, reference="low")`. TMLE, SDR, IPSI, g-computation and IPW each list true, no condition, no refusal. All five then raise `CapabilityError(different_estimand)` naming low and d. Parametric g-formula gives four fits as described at `longitudinal-estimators.md:473–477`. The binary fixed contrast at 51 is a positive control.
- **Why and impact** The same declaration already rules these five routes out. Switching to a modified policy changes the question, as the error itself says. A reader choosing a method from the table can miss the usable fixed-dose option. The refusal is appropriate. No silent change or wrong fitted answer was observed.
- **Other design gates** Lines 42–43 report all five ordinary arm methods on two-phase and case-control ATE. Only TMLE plans, 70 and 20 fits respectively, or 7 and 2 in sample. The other four raise `implementation_gap`, X7, at `estimators/two_phase.py:140–145` as documented in `scope-and-refusals.md:107`. [X147-F8](../../library-audit-2026-12-06/findings/X147-F8.md) already records six of these cases, across C-TMLE, DR and adaptive IPTW. Riesz extends the same problem to two more. Line 49 adds adaptive IPTW under BRR. `study.py:8485–8506` accepts the arm target and `inference/replicate.py:222` redirects to a TMLE. These are related availability failures. They have no connection to the X151 sparse-arm coverage problem.
- **Suggested fix** Reuse the deterministic design and regimen gates in the catalog, retaining the method that accepts a fixed dose and exposing the other methods' existing records. Keep X147-F8's old sampling cases as residuals.

### A-109 · Required settings absent from the methods table

- **Severity** S3, confirmed, seam, RESULT.
- **Location** [MethodAvailability](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/methods.py#L340-L358) defines `only` as the needed setting and says “None when the default fits.” `study.py:7934–7939` allows a particular configuration to refuse. The gap here concerns the default and an already declared condition. `study.py:8043–8059,8073–8116` handles separable competitors and scale for three point engines, then constructs `MethodAvailability("tmle", tmle, tmle_reason, only=scale_needed if tmle else None)`. It omits the separable requirement.
- **Reproduction** Line 66 uses `TimeToEvent(time="t", event="event", treatment="A", baseline=("u","v"), grid=(1,2,3,4), causes={1:"relapse",2:"death"})` and a contrast between never (0) and `cleverly.longitudinal.Separable(arms={"relapse":1,"death":0}, first="death")` at horizon 4. Only TMLE is listed available, with no setting. Its default redirects to hazard targeting. The same effect with `survival_model="hazard", targeting="one_step"` returns an exact 90-fit plan. [Separable effects](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/survival-competing-events.md#L91-L96) and `longitudinal/separable.py:136–153` name this route.
- **Second paired example** Line 45 on the frame with Y missing when D is zero, continuous d and `missingness="D"`, uses `ModifiedTreatmentPolicyEffect((Shift(0.,cap=None), Shift(.17,cap=2.7)))`. TMLE lists no condition and refuses under X53. `cross_fit=False` plans four fits. Both Riesz paths plan, 40 analytic and 730 direct. This confirms the actual X53 boundary in `capabilities.md:180–185` and `estimators/tmle.py:6022–6023`. The issue is the missing hint.
- **Additional flags** Line 44 missing binary ATE defaults refuse for C-TMLE (X51) and DR (F21), without the per-arm OAT or in-sample guidance in the catalog. See `estimators/tmle.py:6141–6152` and `estimators/drtmle.py:1824`. Line 47 Riesz on a continuous outcome refuses for missing bounds but `riesz/adapters.py:445–447` returns `MethodAvailability("riesz_tmle", True, None)`. [X150-F7](../../library-audit-2026-12-06/findings/X150-F7.md) concerned the other three methods. Their bounds and no-split fixes now work. Do not transfer the no-split remedy to direct Riesz, which refuses it. The generic targeting issue is already EFA-072. These three specific remedies were not tested here.
- **BRR qualification** Line 49 foldwise DR fails the leave-two-out check at `estimators/_strata.py:421–438`. The realized two folds are consistent with the BRR cap at `data-design.md:665–667`. Foldwise DR needs three (`estimators/drtmle.py:891–898`). More observations in the same two PSUs per stratum cannot restore a third fold. Verify the suggested pooled alternative before promising it. Retain this as a conditional case, without extrapolating ordinary random fold failures to a catalog defect.
- **Impact and suggested fix** Analysts cannot tell which available path will actually start. Add the applicable method-specific restrictions to `only` and require each suggested configuration to preview on the same design. EFA-066 concerns the placement of an existing indicator, a separate problem.

### A-110 · Clustered C-TMLE refusal overstates the restriction

- **Severity** S3, confirmed, seam, POINT.
- **Location** [Cluster guard](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/ctmle.py#L4470-L4493) only fires for `self.strategy != "derivative"` but begins “C-TMLE has no clustered result.” It advises dropping the cluster or switching to ordinary TMLE. `study.py:8089–8096` and [Methods, two fold layers](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L1151-L1155) name the exception.
- **Reproduction** Line 48. `PointTreatment(outcome="Y", treatment="A", adjustment=("u","v"), cluster="psu")`, ATE, `method="collaborative_tmle"`. The table correctly says derivative only. Default planning raises the quoted error, then describes selection. Passing `CollaborativeTMLEMethod(strategy="derivative", lambdas=(.027,.014))` keeps the cluster and plans ten fits. With BRR line 49 it plans two.
- **Impact** The first sentence and suggested alternatives may lead users to discard their cluster structure or overlook the advertised derivative option. This is a misleading refusal. The selector itself should still refuse. No interval was tested.
- **Suggested fix** Name the selected strategy and offer the derivative route where eligible. Retain the ordinary clustered TMLE alternative. Related to the cluster condition implemented in X147-F8's catalog family, independent of EFA-003.

### A-111 · The refusal reference names the wrong receiver

- **Severity** S4, confirmed by inspection, seam, DOCS.
- **Location and reproduction** [How to read a refusal](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/scope-and-refusals.md#L35-L39) and `docs/roadmap.md:1397` name `CausalStudy.available_methods()`. At the pin, `git grep -n 'def available_methods' e42b72ba6b8aea7dde178f4c02ab8eb85654a62e -- src/cleverly/study.py` locates the sole definition at 7919 under `IdentifiedEffect` (7402), outside `CausalStudy` (7121). The 62 catalogs used that identified object. The wrong receiver was not executed.
- **Impact and suggested fix** Readers looking up a refusal before identification have no such method on the study. Show `study.identify(target).available_methods()` and note that an error can prefix the method and target to the condition (`study.py:5531–5559`). Related to EFA-066 only by subject.

## Unresolved controls and targeted supplement

- **Dose** Both fixtures set support (1, 3), outside the actual observed ranges [1.00247, 2.99863] and [1.00076, 2.99958]. `policies.md:353–354` requires an interior margin. Treat the eight runtime stops and two map stops as fixture failures. Use a fresh explicit interior interval with anchors outside it for valid defaults and budget translation.
- **Wide survival** Lines 67–68 retain L after first events on 491 and 222 histories respectively. Both installations correctly refuse. Make fresh single and competing event histories with all subsequent risk-set inputs masked and absorbing outcomes encoded according to the design.
- **Ranking** Line 72 tries the wrong import, `c.TMLE`. The guide imports from `cleverly.estimators` at `rank-exposures.md:15`. The guide cell including the planner already ran successfully in [source](../runs/A-1/source/16.json) and [wheel](../runs/A-1/wheel/16.json), lines 35–46. A fresh candidate set with the documented import can check counts and the unexecuted negative binding.
- **Irregular visits** Line 76 priced time 2 before the earliest possible event at 3. Source correctly stopped on undefined inference. Choose interior event times before the first horizon for both regimens. On wheel inspect the missing interface and skip its absent method. These are separate from the four outer errors.
- Use a separate short paired GCP declaration for these gaps and the missing setting remedies above. Keep previous packets intact. No repeat of any attempted declaration, no model training and no statistical extrapolation.

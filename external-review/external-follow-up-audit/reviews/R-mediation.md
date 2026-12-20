# Independent review of X162-F1 and adjacent mediation labels

Library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The fixed-input check in
[`R-mediation.py`](R-mediation.py) uses seed 819 and 2,000 observations per fit. It compares
labels, estimates, standard errors, interval endpoints and influence curves. It makes no
repeated-sampling claim.

## What would refute the finding

The earlier X162-F1 concerns the result methods. Their repair is visible in
`src/cleverly/estimators/mediation.py:514–528,571–607` and the tests at
`tests/unit/test_mediation_result.py:147–175`. The user guide promises an experimental label
for natural risk ratios, derived functions and uncalibrated block ratios
(`docs/user-guide/mediation.md:168–181`). On one natural fit the check compares its reported
`nie_rr` with the ratio of blocks (1,1) and (1,0), through both result methods and both
general functions. A mismatch in operands, inference scale or curves would defeat this
comparison. An identity function on `nie_rr` tests whether an already experimental input
keeps its label. A second design with binary Z checks the three interventional risk ratios
and their reciprocals, an odds ratio, two effect inputs, a mixed pair and a self-ratio.

## Evidence and scope

The study's S law has a binary treatment-affected confounder Z. Sv retains it, S-cont
changes the outcome, and S0 removes Z and its terms. The study chooses the natural engine
when Z is absent (`tests/studies/_mediation_static_law.py:3–19,189–199,945–970`).
`tests/studies/mediation_static.py:517–525` includes ratio cells only for S. The committed
`tests/canonical/mediation_static/properties.csv:11–28,50,56,62` confirms that S0 has
blocks and differences while S has the three calibrated ratios. See also
`docs/technical-reference/evidence.md:654–657`,
`docs/technical-reference/method-evidence/mediation-effects.md:450–454,563` and
`docs/technical-reference/mediation.md:17–20,67–72,380–391`.

The indexed API accepts `InterventionalMediation(scale="ratio")` without Z. Its
identification assumptions differ from natural mediation. In that design the statistical
functional and computation coincide. The check changes only the estimand class on the same
study. `src/cleverly/study.py:6676–6689` records the confounder separately from the class.
The two static fits share `estimators/mediation.py:1135–1154` and the selected nuisance and
targeting paths depend on Z (`estimators/_mediation_nuisance.py:312–346`,
`estimators/_mediation_targeting.py:368–375,520–525,603–615`, under `src/cleverly/`).
Without Z the pseudo-outcome omits the mixture over Z and the influence curve drops its
Z term. Yet `estimators/mediation.py:127–134,1411–1424` classifies the fit by functional
and scale without asking which branch ran. The same omission affects the ratio method
at lines 584–596. A study covering ratios on the no-Z branch would refute this concern.

Both generic functions are exported by `src/cleverly/inference/results.py:79,86`.
`docs/technical-reference/inference.md:435,642` describes the helpers and names
`smooth_contrast`. The two functions are absent from the supported API inventory
(`docs/api/index.md:7–9`, `docs/api/object-index.rst:348–356`). They use
`combine_support` at `inference/results.py:891,1654`. A supported mediation block has
no row id, so `src/cleverly/_support.py:294–311` checks no row and returns the combined
input support. This is a different path from the indexed result methods.

## Disposition after the GCP checks

**S1 confirmed, new scope gap related to X162-F1.** The user guide permits declaring a
confounder “if there is one” and then requesting interventional risk ratios
(`docs/user-guide/mediation.md:38–39,81–86`). This path reaches the indexed estimands and
result class (`docs/api/object-index.rst:33,76–79`). The following figures come from
[`medreview.jsonl`](../runs/R-policy/medreview.jsonl), seed 819. For every pair the
estimate, standard error and both endpoints agreed exactly, and the largest absolute
influence-curve difference was zero.

| No-Z ratio | Natural label | Interventional label | Estimate | 95% interval |
| --- | --- | --- | ---: | --- |
| Direct | experimental | supported | 1.391422 | 1.232204–1.571214 |
| Indirect | experimental | supported | 1.297155 | 1.224379–1.374256 |
| Total | experimental | supported | 1.804890 | 1.611090–2.022002 |

The interventional fit's `result.ratio()` also marked the indirect ratio supported.
The [second check](../probes/R/mediation_scope.py) used the study's own S0 generator and
truth learners at seed 440062 and n = 2,000. Its [output](../runs/R-policy/medscope.jsonl)
shows the same label split, zero maximum gap across the three sets of reported numbers
and a gap above 0.00001 after reversing the pairing. The total ratio was 1.679727
(1.523033–1.852541), also supported via the interventional result method. The S control
with Z retained support for all three calibrated ratios and marked the odds ratio
experimental.

The strongest objection is that interventional and natural effects require different
causal assumptions. That matters for interpretation, but supplies no interval calibration
for the no-Z computation. The study explicitly switches engines with Z, the implementation
drops nuisance fits and an influence-curve term, and S0 measures no ratio. A user can
receive the assurance “The registered mediation-static study measures this configuration”
on an unmeasured branch. This establishes a label defect only. Coverage remains unknown.
Condition both fit-time and post-fit ratio support on the presence of Z until a registered
no-Z ratio calibration exists. Preserve the measured blocks and the causal interpretation.

**Original indexed X162-F1 case fixed.** On the natural fit, `nie_rr`, `result.ratio()`
and `result.contrast()` all read experimental. With Z, all six ordered pairs of distinct
blocks reduce to the measured three ratios and their reciprocals. Mirrored endpoints
multiplied to one to displayed precision and the log influence curves summed to zero.
Two effects or one effect plus a block raised an explicit level-scale error. The odds ratio
and mediated fraction read experimental. A block divided by itself gave the deterministic
identity 1 with interval [1, 1]. These observations give no evidence of an arbitrary
effect-pair bypass.

**Related lower-level exposure confirmed.** Both generic helpers rebuilt the natural
indirect ratio from the two supported blocks and returned supported with an explicit
study claim. The numbers agreed with the native result within 1e-12 and the maximum
absolute influence-curve difference was below 9e-16. The same smooth helper preserved
experimental on an identity map of the native ratio. The S0 check reproduced the
unearned label for the total ratio. This isolates the remaining X162-F1 mechanism.
Require evidence for a new derived quantity when its input support has no row id, while
preserving explicit licenses for the estimator's measured effects. Report this exposure
alongside the indexed finding with its narrower scope. Neither helper belongs to the
indexed API, so the direct calls alone do not demonstrate another serious defect on
the documented mediation workflow.

**Separate documentation discrepancy, S3 confirmed.** The [import check](../runs/R-policy/imports.jsonl)
found both helpers callable in `cleverly.inference.results` and neither on
`cleverly.inference`, where `docs/technical-reference/continuous-time-survival.md:354`
places them. The parent exposed `make_estimate` and the fabricated control was absent
in both modules. Point readers to the result methods or use the correct module and state
the helpers' scope. This check concerns name resolution only.

# Auxiliary estimators and the TMLE comparison

Source review for [protocol §§3, 5 and 6](../../external-follow-up-audit.md), pin
`e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Paths below are relative to that library
checkout. This note describes source paths and predicted behavior. No fit, plot, coverage
study or timing cell was run by the reviewer.

## Where users find the distinction

The three baseline methods are longitudinal. `src/cleverly/study.py:8581–8620` rejects a
point functional for all three, as do the method descriptions in
`src/cleverly/methods.py:3559–3568,3611–3619,3690–3698`. The point weighting route here is
adaptive IPTW. In the consolidated scale inventory, “Auxiliary point IPW and outcome
regression” should not be read as a pair of available standalone point methods.
`docs/user-guide/methods-learners.md:17–24,267–269` names the default TMLE and calls
sequential g-computation and IPW reference estimators.

| Route | Reader guidance | What the result source renders |
| --- | --- | --- |
| Sequential g-computation | `docs/user-guide/longitudinal-estimators.md:3–15,101–109,135–155` and `docs/technical-reference/sequential-baselines.md:5–20` recommend comparison with LTMLE and explain reliance on outcome models. | `src/cleverly/longitudinal/estimator.py:12959–12976` describes an untargeted fit. `src/cleverly/_summary/vocabulary.py:824–829,3786–3789` states the model condition and points to LTMLE and SDR. |
| Sequential IPW | The same guide and reference give the analogous mechanism condition. `docs/user-guide/survival-fitting.md:302–325` explains why agreement cannot validate a model. | `src/cleverly/longitudinal/estimator.py:13207–13223` and `src/cleverly/_summary/vocabulary.py:830–835,3790` distinguish mechanism weighting. The model warning points to LTMLE and SDR. Fully declared known factors skip that warning because they require no fitted mechanism. |
| Parametric g-formula | `docs/user-guide/longitudinal-estimators.md:422–437,468–478` and `docs/technical-reference/parametric-gformula.md:5–20,199–213` describe forward simulation and correct specification of all models used. The guide directs readers to LTMLE or SDR for robustness. It also identifies fixed continuous doses for which LTMLE is unavailable. | `src/cleverly/longitudinal/estimator.py:13507–13523` and `src/cleverly/_summary/vocabulary.py:836–840,3791–3794` describe model dependence, simulation error and no update. The inferential note omits an explicit LTMLE comparison. A universal redirect would be inappropriate for fixed doses. |
| Adaptive IPTW | `docs/user-guide/methods-learners.md:207–221,230–242` distinguishes the reduced regression and point-only example. `docs/technical-reference/adaptive-iptw.md:13–18,60–61,365–398` compares with TMLE and distinguishes known mechanisms, estimated weights and the complete-data observed mean alone. | `src/cleverly/estimators/iptw.py:1065–1081,1094–1129` selects statuses. For an estimated mechanism, `src/cleverly/_inference_status.py:1190–1228` explains withholding and directs the user to TMLE or DR-TMLE. The known-mechanism fit has no equivalent generic reminder of the auxiliary role. `src/cleverly/estimators/_point_summary.py:119–130,149–174,1326–1350` and `src/cleverly/_summary/vocabulary.py:199–202,217–221` identify adaptive IPTW even though the result class is shared with TMLE. |

The longitudinal summary uses the longitudinal name map and attaches the model warning
when any estimate supplies inference. See `src/cleverly/longitudinal/_summary.py:71–75,82–103,125–127,730–731,993–1002,1315–1317,1344–1359`.
For non-GLM regressions read by these baselines, the standard status path withholds
the interval and directs users to GLM, LTMLE or SDR
(`src/cleverly/longitudinal/estimator.py:5208–5223`,
`src/cleverly/_inference_status.py:1388–1394`,
`src/cleverly/_summary/_estimates.py:367–401`). The complete non-GLM refusal text at
`_inference_status.py:1395–1424` discusses g-computation, IPW and structural models,
omitting forward simulation. The g-formula reference explains the dropped score blocks
more precisely. This is a guidance limitation. No inference error was established.

Both frames assemble rows via `ParameterEstimate.to_dict()`
(`src/cleverly/estimators/base.py:1516–1549`,
`src/cleverly/longitudinal/estimator.py:4055–4078`,
`src/cleverly/inference/influence.py:2487–2515,2718–2727`). Status, support and
diagnostic column names convey uncertainty. The frames lack a general fitted-method
column or the summaries' comparison guidance. The auxiliary role is clearer in the
guides than in a detached export. A shared interval column or support label alone does
not establish a false assertion of equivalent robustness.

## Two candidate findings for public replay

### Forest comparisons label longitudinal baselines as TMLE

**S3 likely, seam, PLOT.** `src/cleverly/plotting/_forest.py:202–222` accepts
`LongitudinalResult` and promises each method's short name in a multi-result comparison.
`src/cleverly/longitudinal/estimator.py:13089,13327,13610,8128–8139` assigns
`gcomp`, `ipw` and `parametric_gformula` to `fitted_method`. The plot calls
`vocabulary.method_short_name` at `_forest.py:79–82,110–115,327–331`, then draws
`row.label` at line 553. The table in `src/cleverly/_summary/vocabulary.py:215–234`
omits all three keys and returns `METHOD_SHORT_NAMES["tmle"]` on a miss.
The separate longitudinal table at lines 3359–3370 distinguishes them.

A reader comparing the three reference estimates for the same plans can receive repeated
“TMLE” labels without any targeted fit. No shift of point estimates is predicted. Use the
longitudinal name map for longitudinal fits and avoid silently defaulting unknown engines
to TMLE. Single results without a prefix, explicit labels and adaptive IPTW are outside
this failure. SDR and IPSI share the missing short names but are outside this replay.

### The adaptive IPTW adjustment summary describes the wrong model for one-step

**S3 likely, seam, RESULT.** `docs/technical-reference/adaptive-iptw.md:80–96` separates
step 2 using the initial model from step 5 using the last tilted model. The implementation
does so at `src/cleverly/estimators/iptw.py:750–763,782–793,1622–1665,1997–2013,2122–2127`.
The public record under `result.extra["adaptive_iptw"]` exposes
`summary(detail="full")` at lines 676–692 and 2194–2210.
`src/cleverly/estimators/_method_summary.py:908–926` selects the right numerical column
for each form, yet lines 947–951 always say the adjusted estimate “uses the treatment
model after the last round.” Lines 873–876 correctly distinguish the forms in the main
result's method details. A user tracing the one-step estimate from the adjustment table
would try to reproduce it from the wrong propensity. Branch the Settings sentence on
`fit.form`. Both forms are computed, so the presence of a round count is legitimate.

## Verification boundary and duplication

The [probe](../probes/C/auxiliary.py) and [brief](../briefs/C-auxiliary.md) specify the
public replay. Use the same three fitted objects for automatic versus explicit figure
labels. Compare both adaptive forms on identical inputs, checking the reported arm
means against each recorded pair, retaining both full texts and warnings. The two tests
exercise different downstream code. They make no claim about interval calibration or
model correctness. No results are assumed here.

The [report](../../external-follow-up-audit-findings.md) through EFA-050 has a separate
dose-band note issue (EFA-021) and a structural-model assessment redirect (EFA-050).
Earlier X180-F1–F7 address other plot paths. X154-F4 and X154-F8 concern cost, and
X166-F2 concerns constructor refusals. None covers these two causes. No new ID is
assigned here. The review is limited to the cited source, public guides and proposed
controls. It does not clear other plots, loaded results, support rows or comparator studies.

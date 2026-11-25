# X108 (g): refusal reasons stated in the tutorial notebooks

Checked on branch `claude/x108-pr6` at main `8394abfb`. Each site was read in full in its
notebook. Where possible, each refusal was reproduced by running the notebook's code cells in one
namespace and then calling the refused entry point on the page's own fit. Otherwise the raising code
was read. Scratch scripts and logs: `/tmp/claude-0/-home-user/a912841e-41e4-5c14-9e2b-3cd75180e589/scratchpad/x108g/`
(`run.py`, `post-<stem>.py`, `out-<stem>.log`, `site3.py`). The weekly-outcomes, model-based-over-time and
discharge-to-readmission messages come from the earlier `ref-*.log` probe logs, which called these
entry points on the pages' fits.

## Grep terms

Markdown cells of `docs/examples/*.ipynb` matching `refus`, `not defined`, `no derivation`,
`is not derived`, `has no bound` or `has no derivation`. That gives 28 sentences.

A wider `no bound` search also hits `schedules-and-intensity` `sensitivity-reading` ("dose raises
have no bound yet"). It is not one of the 28 sites and was not judged here.

## Verdicts

| # | page | cell | stated reason (short) | code's reason and source (file:line or message) | verdict |
| --- | --- | --- | --- | --- | --- |
| 1 | collaborative-tmle | sensitivity-heading | bound refused for the collaborative fit, which has no model of the offer given all three characteristics | ran `collaborative.sensitivity.omitted_confounding(...)`: "the omitted-variable bound has no nu^2 estimate for a 'collaborative_tmle' fit. The working mechanism conditions on a function V of W ... the fitted outcome regression under 'oat'" (X82). `sensitivity/omitted_variable.py:319` | correct |
| 2 | collaborative-tmle | interpret | `strategy="oat"` refuses a grouped design | ran it with `cluster="day"`: "C-TMLE has no clustered result. No reviewed result covers clustered inference for the outcome-adaptive mechanism" (X51, F22). `estimators/ctmle.py:4204-4218`. Every strategy except `"derivative"` refuses | correct (no reason stated; the fact matches) |
| 3 | discharge-to-readmission | identify-heading | a patient who left follow-up between two checks is refused, because moving that day onto either check biases the risk | reproduced with an off-check grid: "censoring time(s) between grid points ... cannot be ordered against that interval's events, so the risk at the grid times is not identified from these rows". `longitudinal/data.py:1648-1657` | correct |
| 4 | discharge-to-readmission | simulated-confounding-reading | team fit refused for three reasons: day-90 outcome only for followed patients, early readmission measured after the first decision, teams | first rule hit on `team_result`: "replays censoring on a survival or competing-risk fit only. On a censored end-of-study fit, a unit whose censoring the replay removes has no outcome" (F13). The later-covariate rule (`_LATER_COVARIATE_REFUSAL`) and the cluster rule (`_CLUSTERED_REFUSAL`, X66 (k)) also apply. `sensitivity/_simulated_confounding_longitudinal.py:80,105,131,243-257` | correct |
| 5 | dose-response | where-next | pointer to the reference | none | pointer |
| 6 | longitudinal-survival | refute-limits | negative control refused: a fake event outcome would have to keep the same patients at risk, and no such replacement exists | ran it on `contrast_fit`: "a negative-control outcome on a survival or competing-risk fit must be an absorbing indicator process that keeps the risk sets, and no such replacement is written" (X82). `validation/refute.py:1312-1319` | correct |
| 7 | longitudinal-survival | refute-limits | E-value, bound and simulated confounding have no derivation for an event outcome with two decisions | E-value and bound: "no longitudinal sensitivity derivation is registered ... per-period latent law ... sequential g-formula target" (F16), `sensitivity/evalue.py:680`, `omitted_variable.py:287`. Simulated: "replays a survival or competing-risk fit whose treatment is one baseline decision held over every node" (F13), `_simulated_confounding_longitudinal.py:71`. The bound is refused for every over-time fit; the E-value and the replay run on a one-decision event fit (discharge page) | correct |
| 8 | model-based-over-time | sensitivity-heading | no bound for a hidden cause to change an answer over time | robustness_value and evalue on every fit: F16 "no longitudinal sensitivity derivation is registered" | correct |
| 9 | population-impact | refutation-reading | hidden-confounder simulation refused because the offer changes who answers (F12) | ran on `ate_fit` and `gain_fit`: "moves the treatment of a missing-outcome fit only under a declared response mechanism that reads the covariates alone: pass observation_reads=(...)" (F12). `_simulated_confounding_request.py:167-180,1391-1396`. An outcome-only grid (treatment strength 0) ran on `ate_fit` | imprecise |
| 10 | separable-effects | refute-reading | checks that plant a known effect refuse a supplement plan | ran `dummy_outcome`, `simulated_outcome`, `plasmode` on `contrast_fit`: "has no generated process for a fit with a Separable regimen; its truth would need each cause's hazard under the two treatment components" (X91). Refused for the plain `high dose vs no pill` estimand too. `validation/refute.py:2511-2519` | imprecise |
| 11 | separable-effects | evalue-reading | no E-value for the supplement plan; made-up-confounder check refused because that confounder would shift both events | E-value on the supplement risks: "regimens ['high dose with supplement'] are not static arms, and the E-value of a regime contrast has no derivation here" (F34), `sensitivity/evalue.py:585-595`. Simulated: "The latent shifts the event of every cause, so it is a common cause of both events, which breaks the dismissible-component conditions" (X91), `_simulated_confounding_longitudinal.py:88` | correct |
| 12 | separable-effects | where-next | pointer | none | pointer |
| 13 | sequential-offers | refutation-reading | `refute` refuses a control that equals an adjustment column | ran with `tenure`: with `negative_control_kind="pre_treatment"`, "the pre-treatment control equals the adjustment column 'tenure'". With the default `negative_control_kind=None` the same call **ran**. `validation/refute.py:1321-1339` | imprecise |
| 14 | sequential-offers | refutation-reading | generated-outcome checks draw a Gaussian, so refuse a 0-or-1 outcome; plasmode also needs binary treatments without logged probabilities | all three ran: "cannot replace an original outcome family='binomial' with the registered 'gaussian' process" (X82), `validation/refute.py:2546-2553`. Plasmode's own structure rules (declared known mechanism, non-binary node) at `refute.py:2370-2385` | correct |
| 15 | sequential-offers | sensitivity-heading | no bound on a hidden cause of withdrawal for treatments over time | `missingness_tilt(result)`: "no longitudinal missingness-tilt adapter is implemented" (F16), `sensitivity/missingness.py:154`; robustness_value F16 | correct |
| 16 | sequential-pricing | plan | plain 12% rise refused: price outside the declared band | ran it: "is not identified under the declared support: at node 'price_1' the policy ... assigns 1924 row(s) at risk a dose outside the declared support" (Díaz et al. Assumption 1). `interventions/policy.py:2677` | correct |
| 17 | sequential-pricing | sensitivity | no bound yet for a plan that changes prices over time | robustness_value: F16 message | correct |
| 18 | sequential-pricing | other-estimators | `IPWMethod` estimates no density ratio for such a rule; a fixed price on a continuous price cannot be estimated at the usual rate | ran both: "IPW of a modified treatment policy needs the density ratio of the shifted law at each node, which SequentialIPW does not estimate" (`longitudinal/estimator.py:494`); "A static dose on a continuous treatment is not pathwise differentiable ... so no regular estimator of it exists" (`longitudinal/regimen.py:1926-1931`) | correct |
| 19 | sequential-pricing | skipped-checks | empty baseline refused (X63 part c) | ran it: "baseline= is empty. A longitudinal fit needs at least one baseline covariate, because the package fits no intercept-only nuisance design. X63" (`longitudinal/data.py:1865`). Roadmap X63 row (c) is that item | correct |
| 20 | sequential-pricing | skipped-checks | Gaussian draw does not fit the 0-or-1 renewal; for revenue it draws outside 0 to 10 | ran all three on both fits: renewal "cannot replace an original outcome family='binomial'"; revenue "draws a Gaussian outcome, whose support is the whole real line, and this fit declares q_bounds=(0.0, 10.0)" (`validation/refute.py:2556-2563`) | correct |
| 21 | sequential-pricing | skipped-checks | E-value has no derivation for a month-by-month target (F16) | ran: "no longitudinal sensitivity derivation is registered for an E-value" (F16). The simulated-confounding sentence that follows also matches (`_LATER_COVARIATE_REFUSAL`, F13) | correct |
| 22 | survey-nonresponse | refutation-reading | simulation refused unless response depends on the characteristics alone (`observation_reads=`) | ran on `full`: same F12 message as site 9 | correct |
| 23 | trial-with-external-data | interpret | every sensitivity analysis, refutation and truncation refused: no bound derived, each refit picks its own description | ran: "no bound is derived for an adaptive working-model fit"; "each perturbed refit selects its own working model"; "a refit at another treatment bound selects its own working model". `_trial_family.py:32-45`; every sensitivity entry point calls `refuse_augmented_trial` | correct |
| 24 | weekly-outcomes | interpret | no bound on a missing confounder for a repeated outcome | robustness_value and evalue on every fit (including the separate end-of-study fits): F16 "per-period latent law ... sequential g-formula target". The cause is treatments over time, not the repeated outcome | imprecise |
| 25 | weekly-outcomes | sensitivity-heading | no bound for a repeated-outcome answer | same as 24 | imprecise |
| 26 | weekly-outcomes | sensitivity-reading | replay refused because a weekly outcome is a time-indexed process for which the shift is not defined | `result` and `sdr_result`: "has no replay for a repeated outcome. Each node's outcome enters the next node as a covariate, so it depends on the latent given the perturbed treatment, as a time-varying covariate after the first node does" (F13). `_simulated_confounding_longitudinal.py:62-69` | wrong |
| 27 | weekly-outcomes | sensitivity-reading | incremental fit refused: no rule for how a hidden cause enters the doubled odds | `nudge_result`: "An IPSI fit tilts a mechanism that reads the earlier perturbed nodes, and no contract names how the latent enters that tilt" (F13). `_simulated_confounding_longitudinal.py:45-52` | correct |
| 28 | weekly-outcomes | sensitivity-reading | bound, robustness value and E-value have no derivation for treatments repeated over time | F16 messages on every fit | correct |

Counts: 20 correct, 5 imprecise, 1 wrong, 2 pointer.

## Replacements

### 9. population-impact `refutation-reading` (imprecise)

The code refuses only the cells that flip recorded offers. It runs them once you declare that
answering depends on the recorded characteristics alone, and it runs outcome-only cells without that
declaration. The page leaves out that condition.

Replacement: "Its limits hold here too: these data record no outcome before the offer that the offer
cannot change, so no negative-control check runs. The hidden-confounder simulation
(`simulated_confounding`) flips some recorded offers, and `cleverly` refuses that unless you declare
that answering depends on the recorded characteristics alone (`observation_reads=`). Here the offer
changes who answers, so that declaration would be false
([roadmap item F12](../roadmap.md#f12-missing-outcome-simulated-confounding-replay))."

- Roadmap: F12.
- Assertable substring: `moves the treatment of a missing-outcome fit only under a declared response mechanism that reads the covariates alone`

### 10. separable-effects `refute-reading` (imprecise)

The page gives no reason, and it limits the refusal to the supplement plan. The code refuses the
whole fit that holds a separable plan, including its plain high-dose comparison.

Replacement: "Checks that plant a known effect (`dummy_outcome`, `simulated_outcome` and `plasmode`)
refuse any fit that includes the supplement plan, even for its plain high-dose comparison. Their
true value would need the chance of each event under each part of the pill separately, and the
generated outcomes do not describe that."

- Roadmap: X91.
- Assertable substring: `has no generated process for a fit with a Separable regimen`

### 13. sequential-offers `refutation-reading` (imprecise)

The code refuses a control equal to an adjustment column only when it is declared as measured
before treatment (`negative_control_kind="pre_treatment"`). With the default
`negative_control_kind=None`, `refute(result, tests=("negative_control_outcome",),
negative_control_outcome=tenure)` ran. The page's conclusion still holds, because a column the fit
adjusts for is not a valid control, but the refusal needs that declaration.

Replacement: "The data record only `tenure`, which the fit adjusts for, so it cannot serve as a
control. Declared as a measure taken before the offers (`negative_control_kind="pre_treatment"`),
`refute` refuses it, because leaving an adjusted-for column out of the control's fit would raise a
false alarm by construction."

- Roadmap: none named.
- Assertable substring: `the pre-treatment control equals the adjustment column 'tenure'`

### 24. weekly-outcomes `interpret` (imprecise)

The bound is refused for every fit with treatments over time, including the separate end-of-study
fits on this page. The repeated outcome is not the condition.

Replacement: "`cleverly` has no bound on a missing confounder when treatments repeat over time
(roadmap F16)."

- Roadmap: F16.
- Assertable substring: `no longitudinal sensitivity derivation is registered`

### 25. weekly-outcomes `sensitivity-heading` (imprecise)

The cause is the same as at site 24.

Replacement: "`cleverly` has no bound on how strong a hidden cause must be to change an answer when
treatments repeat over time, so the code drops one recorded covariate at a time and reports how far
each effect moves, in standard errors."

- Roadmap: F16.
- Assertable substring: `no longitudinal sensitivity derivation is registered`

### 26. weekly-outcomes `sensitivity-reading` (wrong; finding WO-S2)

The code does not say that the shift is undefined for a time-indexed outcome. It says that each
week's outcome becomes a covariate for the next week, so once the replay changes a code, the later
outcomes depend on the made-up confounder. That is the same obstacle as any covariate recorded after
the first treatment.

Replacement: "The simulated hidden-confounder replay has no version yet for a weekly outcome, so
`cleverly` refuses it for this fit. Each week's orders become part of the record that the next
week's code and model read, so once the replay changes a code, the later orders would also depend
on the made-up confounder (roadmap F13)."

- Roadmap: F13.
- Assertable substring: `has no replay for a repeated outcome`

## Notes

- Sites 2 and 11 state a refusal and are accurate. Site 2 gives no reason. Site 11 gives no reason
  for its E-value half (code: the supplement plan is not a fixed arm, F34).
- Site 7 is accurate as written. Readers should know that the bound (F16) is refused for every fit
  with treatments over time. The E-value and the replay are refused here because of the second
  decision; a one-decision `TimeToEvent` fit supports both.
- Site 4 lists three reasons. The code raises only the first rule it meets (censoring), but all
  three rules apply to the team fit, so listing all three is accurate.

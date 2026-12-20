# Independent challenge of T01.binary and T02.binary interval support

Reviewed against `cleverly-tmle` `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Recommend **two S1 validity findings in SUPPORT** under audit §§3, 6 and 9. Each concerns the evidence for a specific interval. Neither comparison measures coverage, shows a numerical error or challenges how the nuisance models were chosen.

## Preflight for the literal reproduction

Approved before the independent repeat. Use the unchanged [bootstrap probe](../probes/D/boot_targets.py) and [band probe](../probes/D/band_targets.py) once each on GCP in the same locked Python 3.13 environment with one native thread and the same library pin. Use fresh output paths and preserve all records. No study regeneration or seed changes. The coordinator operates the VM. From the audit directory with `root` pointing to the pinned checkout, the literal calls are

```bash
timeout --foreground -k 10 600 "$HOME/work/env/bin/python" -u -B -I probes/D/boot_targets.py "$root"
timeout --foreground -k 10 600 "$HOME/work/env/bin/python" -u -B -I probes/D/band_targets.py "$root"
```

Apply the [bootstrap](../briefs/D-boot-targets.md) and [band](../briefs/D-band-targets.md) criteria unchanged. Check the six and eight records, respectively, including exceptions even on exit zero. Require the controls, correct target identities, finite ordered limits, identical folds and common marginal results for the band, and inspection of both summaries and all warnings. An explicit evidence qualification, missing result or failed control would defeat a claim of silent extension on that request. These fixed samples assess labels. A second run tests reproducibility only and adds no independent sample for a coverage estimate.

## T01.binary grants both arm means the ATE bootstrap label

The [original records](../runs/evidence/boot-targets.jsonl) use one 1,000-row sample of the study's point law, sample seed 78035 and fit seed 78036. The only change between the four in-sample, single-target fits with saturated cell means is the requested estimand. All four return the intended influence-curve estimate on T01.binary. Each point matches empirical standardization exactly and fails the reversed-arm comparison. All 200 draws are finite for each target, with no failures or diagnostic, boundary or floor flags. The count is the finite count by `src/cleverly/inference/bootstrap.py:336–375`.

| Singleton | Percentile 95% limits, rounded | Object and export bootstrap label | Expected scope |
| --- | --- | --- | --- |
| ate | [0.220584, 0.332434] | supported | measured |
| ey0 | [0.335800, 0.404100] | supported | unmeasured |
| ey1 | [0.598733, 0.687186] | supported | unmeasured |
| rr | [1.555356, 1.964134] | experimental | outside P1 |

The arms have empty limits on their support records. The summaries warn about flexible learners on the training rows. They say nothing about extrapolating the ATE calibration to either arm. The RR summaries do flag the missing bootstrap validation. No Python warnings were emitted.

**Evidence challenge.** The bootstrap has its own evidence label under `docs/user-guide/inference.md:57–70` and `docs/technical-reference/inference.md:1396–1405`. The study names the point ATE in `docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md:40,77,108–114`. The sole point cell in `tests/studies/canonical_full_refit_bootstrap.py:48–55,81–91` used 200 refits on each of 4,000 samples. Its committed coverage is 0.93775 at n = 1,000 (`tests/canonical/full_refit_bootstrap/properties.csv:6`). The runner fits `estimands=("ate",)` and extracts that one bootstrap (`tests/studies/full_refit_bootstrap_properties.py:284–298,325–334`). The other mean cells use longitudinal laws. The ordinary means in `tests/canonical/tmle3/summary.csv:5–6` use analytic intervals (`tests/studies/canonical_tmle.py:239–260`). Even the separate known-mechanism bootstrap reads only ATE (`tests/studies/known_mechanism_properties.py:179–194`).

**Strongest objection.** The grouping is intentional. `src/cleverly/_support_rows.py:346–355` explicitly grants P1 and `tests/unit/test_support_review_fixes.py:252–283` protects ATE and excludes other families. The guide describes a similar setup (`docs/user-guide/reading-output.md:237–263`). Yet `src/cleverly/_support.py:1903–1915,3014–3032,3463–3477` groups the two means with their difference. `src/cleverly/inference/results.py:2001–2018` extracts the draws by name and grants support without that name. An equal shift to both means in each refit leaves every ATE draw unchanged while shifting both arm intervals. A check on the difference alone cannot detect that error. This is a logical limitation of the check. No such shift is alleged in the code. Restrict the percentile label to the measured target or register separate arm calibrations.

## T02.binary grants seven-member evidence to larger joint bands

The [original records](../runs/evidence/band-targets.jsonl) start with the registered default fit, sample seed 78037, n = 1,000 and fit seed 0. The seven members are ate, att, atc, ey1, ey0, rr and or. All comparisons use the same ten 100-row validation folds, two logistic learners, default automatic bounds, Mammen multipliers, logit band scale, normal reference and alpha 0.05.

| Change | Draws | Band label | Critical value | Largest common endpoint change |
| --- | ---: | --- | ---: | ---: |
| None | 10,000 | supported | 2.372622 | — |
| Add ey_obs | 10,000 | supported | 2.455609 | 0.027766 |
| Add par | 10,000 | supported | 2.381025 | 0.002798 |
| Add paf | 10,000 | supported | 2.380388 | 0.002586 |
| Add all three | 10,000 | supported | 2.460021 | 0.029250 |
| Draw control, original seven | 9,999 | experimental | 2.372635 | 0.000004 |

Each point has influence-curve status and T02.binary support. All requested point and band names are present. The deleted-member and shifted-fold controls distinguish the changes. Maximum error across the seven shared estimates, SEs and pointwise limits is zero. All four extensions move common endpoints past the predeclared 1e−8 threshold. Both summaries describe the 95% joint claim over eight or ten rows, with no qualification of the extension. The 9,999-draw control loses only band support, explicitly because of draw count. No stored or emitted warnings occurred.

**Evidence challenge.** `docs/user-guide/inference.md:265–272` requires a simulation of that band for that kind of fit. `src/cleverly/_support_rows.py:356–374,9338–9348` maps the band to `default_fit`. `tests/studies/default_bands.py:57–59,97–104,345–365` defines its seven names. The property study uses `tuple(result.estimates)` in its coverage event (`tests/studies/default_band_properties.py:187–198,278–291`). `tests/canonical/default_bands/properties.csv:14–15` records joint coverage 0.951667 over 2,400 samples and pointwise-control coverage 0.86625.

The closest counterexample is the same study's ten-member `ordinary_binary` band (coverage 0.95375 over 2,400 samples, lines 36–37). It uses `cross_fit=False` (`tests/studies/canonical_tmle.py:43–49,239–260`). `src/cleverly/_support_rows.py:9453–9465` explicitly puts that cell under `UNMAPPED_BAND_CELLS` and identifies T01.binary. The ten cross-fitted targets in `tests/canonical/tmle3_cvtmle/summary.csv:2–11` were measured individually with fixed propensity bounds and simultaneous inference off (`tests/studies/canonical_cvtmle.py:133–139,177,203–221,257–271`). Neither cell measures this expanded cross-fitted band.

**Strongest objection.** The same multiplier method can be applied to more members. Wider limits are expected. But the maximum in `src/cleverly/inference/multiplier.py:730–736,788–796` and the event that every band covers its truth depend on the included columns. Individual coverage does not determine the probability of that intersection. `src/cleverly/estimators/tmle.py:5159–5181` computes the band on those columns, then passes the fit classification and member support objects to `_support.py:4777–4809`. The T02 row admits P4 for pointwise inference and lacks a band-specific family restriction. The option and draw checks cannot detect the addition. Two other routes show how to qualify changes in membership. C11 explicitly states its extrapolation and excludes unmeasured families (`_support_rows.py:2619–2629`). A public-layer subset receives experimental status (`docs/technical-reference/inference.md:1635–1645`). Check the actual joint membership before granting band support or register the expanded family. Retain the individual labels.

## Earlier work and limits

X182-F2 concerned stale citations. Its p03 probe asked whether each inference kind had any passing cell. Both kinds here do. X182-F5 varied propensity truncation. X149-F1/F2/F4 concern helper arguments and clustered resampling, X150-F3 a repeated-fit refusal, and X164-F1/F3 longitudinal bootstrap replay. EFA-024 varies refit count for ATE. It can be fixed independently of the P1 grant at 200 draws. EFA-023 concerns dose, EFA-027 a control's power, EFA-045/046 repeated-band helpers, and EFA-088/089 derived contrasts and table export. No earlier deep or scaling finding located addresses these grants.

The §4 scope, hard-stop, natural-extension, evidence and runtime pages supply no applicable exemption. F2 concerns adaptive or cross-fitted bootstrap nuisances. The T01 exceptions at `tests/studies/evidence/support_dispositions.py:1144–1173,1542–1546` concern cross-fitted or clustered resampling. The mapping checks in `tests/unit/test_band_cell_mapping.py:1–11,100–140` require a positive cited cell for the row. They do not require every requested family to be in it.

## Final decision after independent GCP reproduction

**Retain D-034 and D-035 as separate S1 confirmed validity findings in SUPPORT.** I checked the coordinator's [GCP environment](../runs/wave-support-target-review.txt) at plans revision `d3ad7db8981` and the results committed at `dae27763d33` against the originals through `d07929fd5a2`. The library pin, package versions and single-thread settings match. Both scripts are unchanged. Both reruns exited zero with empty stderr, all expected records and no caught exceptions. The committed JSONL files are byte-for-byte identical to the originals, including both summaries, controls, warnings and full-precision limits.

| Finding | Independent output | Records | Shared Git blob of original and repeat |
| --- | --- | ---: | --- |
| D-034 | [Bootstrap](../runs/target-review/boot.jsonl) | 6 | `1a3ec4510ea74b178db4d1b9e2a15dee40c04d36` |
| D-035 | [Band](../runs/target-review/band.jsonl) | 8 | `093e8d56aa503d6bea0355ea91ddb52a325ea6a8` |

D-034 reproduced unqualified support for both arm intervals at 200 usable refits, alongside a supported ATE bootstrap and experimental RR bootstrap. D-035 reproduced support for each of the four expanded bands, unchanged folds and marginal results, and changed common band limits. Only the 9,999-draw control withdrew band support.

The tables, evidence distinctions and interpretation in [D-targets-results.md](../D-targets-results.md) agree with both runs. The pending-review language can be retired. These fixed-seed repetitions establish reproducibility of the support claims. They supply no independent coverage estimate.

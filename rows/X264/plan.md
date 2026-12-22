# X264 Withhold uncalibrated density placebo verdicts
Rev 2, 2026-12-22

## 0. Sources read

Library anchors refer to `bd9cb302d16ffbb8e61541a8710fbd8e29763fac`. Paths under validation below start at `src/cleverly/validation/`.

- [Scope](scope.md) and `external-review/external-follow-up-audit/` (review `reviews/G-density-refute.md`, “Attempts to disprove the finding”, and `probes/G/density_review.py`, original, observe and main). At audited `e42b72ba6b8a` both density reports at 20 refits passed, both at 19 were descriptive. Of 158 traced refits all 78 density refits used conditional density. These are historical observations. The base trace below is static. Confirm against the current branch before implementation.
- `docs/technical-reference/method-evidence/refuter-calibration-band.md:27–31,71–84,148–153` gives the classifier-only restriction and passing size and power cells. `tests/studies/refuter_calibration_band.py:43–51,555–577,679–687` fixes that route in both designs and flattens configuration by dataclass field. `docs/technical-reference/validation-methods.md:4008–4049,5432` describes the draws and public rule.
- `docs/roadmap.md:225ff,364ff`, `docs/architecture-invariants.md:10ff`, `docs/development/contributing.md:273ff` and plans `guide/science.md:14–25,57–69` govern eligibility and independent checks. `docs/development/testing-strategy.md:249–259`, `docs/development/method-benchmarking.md:626ff` and `guide/studies.md:264–301` govern affected evidence and sizing. This corrects an internal evidence boundary. No new paper result is invoked.

## 1. Scope

Restrict the PJ1 and LJ1 band-rank placebo t verdict to a verified classifier ratio for the original and every contributing refit. Keep the diagnostic available. Use the existing descriptive L0 path with this explanation, adapting the second sentence to the observed gap.

> This placebo decision requires a classifier density ratio in the original fit and every placebo refit. The original fit used conditional density estimation.

For a refit say “A placebo refit used conditional density estimation.” For missing or unrecognized provenance say “The ratio method could not be verified for the original fit [or a placebo refit].” Preserve additional unmet conditions, including draw count. No exception or new refusal code. X263 owns changed learners. Leave all other evidence rows, parent estimates and support, warnings, geometry refusals and numerical behavior intact.

## 2. Theory

PJ1 targets the point policy contrast up versus natural course. LJ1 targets the three-node regimen contrast up versus natural. Under the corresponding band-rank placebo laws the study contrasts have reference zero. This identifies the centering value alone. The dispersion across draws sharing the observed sample and fitted nuisance procedures determines how the t decision behaves. Estimating a conditional density changes that procedure. Neither the exact null nor a rate condition on another classifier licenses its rejection rule. Require positive evidence of the measured route even when the observed t would pass. Identification, influence curves, remainders and intervals of the parent fits are unchanged. No new linear remainder, H1/H2 case or interval claim arises.

## 3. Implementation

1. Read the actual `result.config.ratio_route.route` defensively, accepting only the known string values, otherwise unknown. `src/cleverly/_ratio_route.py:169–183` resolves explicit choices and automatic defaults. A continuous policy normally selects classifier, while density bins force density. `src/cleverly/estimators/tmle.py:3953ff,4129–4170,8654` and `src/cleverly/longitudinal/estimator.py:8171ff,8352ff,10636–10672,10877ff` retain the resolved estimator for refits. Read each returned configuration too. Requests, learner names and experimental support cannot establish the route.
2. In `_interpretation.py:225–289,362–451,541–595` carry the resolved parent route on FitConfiguration (optional trailing field default unknown). In `CalibrationScope` (993–1108,1196ff) add an optional frozen set of ratio routes, with the usual normalization, mismatch, description and plain equivalents (3249ff,3330ff). Restrict only `_band_rows` (1682–1750) to the classifier singleton. Require the same axis in containment (3450ff) for the band study, including the joint categorical match for both size and power. In `tests/unit/test_refuter_calibration_band_registry.py:39–67` recover legacy provenance from the independent fixed study declaration, pinned by real fit controls for both designs. Never fill from the row under test or silently infer classifier for ordinary missing metadata. Check flat configuration consumers for schema assumptions. Preserve legacy artifact reads and avoid rewriting fixtures.
3. `refute.py:7111–7138,7186–7240` currently drops route at the return of the local refit. Collect it alongside each band draw, retaining the same ordered numeric pairs for the reading and record. In `_refute_checkpoint.py:47ff,288,771ff,849–918` add optional route metadata to SharedDraw and propagate it on fresh and loaded band draws via a band-specific typed path. Keep other draw contracts and generator state unchanged. Accepted legacy records lacking provenance count as unknown. Do not bypass existing checkpoint compatibility checks. Require exactly one verified route per contributing pair. A callback observing fresh fits alone misses resumed draws.
4. At the placebo-only `_resolve` call (4610–4622,7240), combine the original and draw checks. Pass an effective route of classifier only on unanimous confirmation, otherwise density if observed or unknown. Retain which source failed for the explanation. Keep the parent configuration immutable. In `_interpretation.py:3091–3126` ensure a different nearest row cannot hide the route failure for these designs, including simultaneous count mismatch. Carry the reason through technical and plain resolution and the record's withholding/conditions where needed (`refute.py:5075–5123,7241ff,7336ff`). Keep other withholding reasons. Let the existing license check decide whether to populate passed. Never suppress the numerical reading or edit only printed text.

## 4. Tests and falsification

- Extend the band registry unit tests. Starting with each passing configuration, vary only the route across classifier, density, missing and unrecognized. Check containment rejects unrestricted or widened scope and independently missing or density size or power provenance. Removing either row restriction must fail. Keep the exact-null and deliberately broken-law checks in `tests/unit/test_band_placebo.py:107–130,280–302` unchanged. No new sign, mask or counterfactual term.
- Use the fixed probe's laws, supports, five folds, point LinearRegression with P_Q_BOUNDS and panel GLM outcome and pseudo regressions. Point n=2400, data/fit/refute seeds 4103/4201/4303, target `ate_policy[up vs natural course]`. Panel n=2800, seeds 5101/5209/5303, target `ate_regimen[up vs natural]`. Reuse each fitted result at 20 and 19 with the same refute seed and only placebo requested. Keep explicit density with LogisticRegression(max_iter=2000), its matched classifier comparison, and the published QuadraticLogistic classifier controls. Only the latter establish the positive learner control. With ratio=None, test automatic classifier without density_bins and automatic density with valid density_bins. Confirm actual routes, holding other qualifying axes fixed. Run heavy traces on GCP. Keep permanent targeted public regressions for both designs and counts.
- Independently pair every returned psi and plugin SE with the selected refit estimate and verify route and actual density/classifier calls as in observe. Compare original to that exact parent target, never another arm. Compare statistics, reference p, arrays, failures, warning contents/counts, parent support, inference and estimates before and after on matched inputs. Verify the 19 control independently of the route. Published classifier at 20 keeps its L2 decision, at 19 stays descriptive.
- For each exclusion assert L0, no decision, test and report passed=None and bool(report) raises TypeError. Check scope, conditions, evidence, withheld, to_frame and default and full summary for the unmet requirement and absence of any affirmative calibration or pass/fail claim. Inject one density or unknown refit into classifier metadata and the converse parent-only failure with fixed nondegenerate readings on each side of rejection. Test fresh, partly resumed and fully resumed draws including missing route. Pin an unrelated placebo and a second test in a mixed report against accidental global suppression. Run targeted registry, band, checkpoint and reporting tests only.

## 5. Studies

`refuter-calibration-band` is unaffected. Its primary, size and power fits explicitly use classifier, and the draw laws, numerical t rule, thresholds and measured configurations retain their decisions. Other refuter studies and parent estimator studies are unaffected because the restriction applies solely to these two evidence rows. Verify this classification in implementation review and the PR, including the flat configuration reader. No study defect or invalidated passing cell, no recorded-before change, no new positive claim. Zero study CPU-hours. No ladder, replication gate, comparator, red-cell decision or runner brief applies. Fixed regressions cannot estimate operating characteristics.

## 6. Plots and assessment

Only the two existing placebo readings change eligibility. No new result class, method, engine, option, target family, estimand or support key. Plots consume unchanged numerical results. All other refutation, validation and sensitivity operations retain their scopes. No KINDS, plot matrix or exemption edit.

## 7. Documentation

Clarify automatic resolution, required verification and continued descriptive output in both technical-reference pages above (limitations line 152 and band paragraph/table lines 4049 and 5432). In the Result section of `docs/technical-reference/method-evidence/refuter-calibration-band.md:81–85`, explain that the registry check combines the configuration recorded in `cells.csv` with the classifier ratio fixed by the study declaration in `tests/studies/refuter_calibration_band.py:565,577`. The historical table has no ratio column and records no individual refit routes. Preserve the learner wording delivered by X263. No X264 entry exists in the library roadmap. Close via the plans tracker.

## 8. Sequence

Confirm the fixed base trace, obtain plan review and resolve findings. Build on main including X263 (`43e9bc039e3`). The ratio criterion is independent. Pin failing controls, implement provenance and containment, then reporting and docs. Compare matched traces, review implementation including shared test changes, remediate and run targeted checks before a merge-ready PR and green CI. X218 owns the existing main repair.

## 9. Open questions

None. Keep unknown routes descriptive even when the requested setting would usually select a classifier.

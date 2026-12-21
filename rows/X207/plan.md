# X207 Condition percentile bootstrap support on usable refits
Rev 1, 2026-12-21

## 0. Sources read

The governing contract is [scope.md](scope.md), EFA-024. In the plans repository at
15200826eef7 see `external-review/external-follow-up-audit/reviews/D-bootstrap.md`
(Evidence and attempts to refute, Independent reproduction) and `D-bootstrap.py:10–34`.
The earlier audit at e42b72ba is a label check. Repeating that script unchanged at
cleverly-tmle **fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd** gave the following
results. All public repository anchors below refer to that commit.

| Requested | Finite | Failed | Percentile limits at 95% | Bootstrap support |
| --- | --- | --- | --- | --- |
| 3 | 3 | 0 | 0.26929526, 0.33632033 | supported, T01.binary |
| 200 | 200 | 0 | 0.26055455, 0.37423457 | supported, T01.binary |

Both had empty limits on the support record. Both gave an ATE of 0.31271497 and a
supported influence-curve interval of [0.25060310, 0.37098886]. No coverage inference
follows from one sample.

The evidence below comes directly from the declarations, measurement code and committed
records in §5. No new published result is needed. The calculation in §2 follows from
the interpolation in `src/cleverly/inference/bootstrap.py:336–376`. Apply
`docs/roadmap.md:224–242,335–403` (eligibility, classification and completion),
`docs/architecture-invariants.md:10–80` (independent checks and learner neutrality),
`docs/development/contributing.md:90–102,182–209` (checks and summaries),
`testing-strategy.md:101–120,216–234` and `method-benchmarking.md:9–22,625–670`
in that directory (changed computations determine reruns). See also plans
`guide/science.md:15–26,58–70` and `guide/studies.md:246–267` for extension,
remainder and sizing rules.

## 1. Scope

Narrow the evidence claim on **attached two-sided full-refit percentile intervals**.
Keep the present configuration, family, status, assumption and derived-input checks.
An eligible target retains support only at its registered setting, currently 200 requested,
200 finite target estimates, zero failed refits and 95% confidence. Require all four.
An unregistered row has no default allowance. This rule cannot confer support.

For an otherwise eligible mismatch return the same computable interval with
`bootstrap.support.label == "experimental"`. Use a reason like
“Experimental percentile interval. This estimate has 3 usable refits out of 3 requested
at 95% confidence. The study checked a two-sided 95% interval with 200 requested refits.
Support requires all 200 to be usable.” For losses add the failed count and explain
that restricting to successful finite values may select the refits. For fewer than two
finite values state “Fewer than two finite estimates remain, so no percentile limits
can be computed.” Keep the existing missing numerical limits. Keep the all-failed
exception, invalid input refusals and failure warnings. No new fit refusal.

Use the established experimental label, which allows an interval of uncertain calibration.
The independent diagnostic flag governs whether an SE and CI may be shown at all.
Keep diagnostic names and reasons where already required. In particular do not trigger
the selector-specific “declared” explanation. Preserve all point and analytic quantities,
their support and the level requested by the caller. No changes to resampling, quantiles,
learners, family definitions, BCa, bands, survey replicate weights or other uses of
bootstrap samples. Single-tail quantiles remain descriptive outputs with no separate
validation claim.

## 2. Theory

For the binary witness write Q(a,W) = E[Y | A=a,W] and g(a|W) = P(A=a | W).
Consistency, conditional exchangeability and positivity identify the ATE as the
mean of Q(1,W) − Q(0,W). The influence curve is that difference minus the ATE plus
[I(A=1)/g(1|W) − I(A=0)/g(0|W)] times [Y − Q(A,W)]. The arm remainder is the mean
of (1 − g0/g) times (Q − Q0), differenced between arms. This product has no
estimated-index linear remainder. X207 introduces no estimating equation or new
H1, H2 or known-mechanism exception. Every other target retains its existing
identification, curve, remainder and withholding conditions.

For m finite draws and tail probability p = alpha/2 the zero-based lower rank is
(m − 1)p and the upper rank its reflection. At m=3 and 95% the weights on the
minimum and middle are .95 and .05. At m=20 the lower rank is .475 at 95% and
.95 at the guide's 90%. At m=200 and 95% it is 4.975, with about five draws per
tail. More draws can improve numerical precision. Neither increasing m nor matching
m times p proves the same finite-sample coverage. Other levels change the quantiles.
Losses may be informative even if the surviving count equals 200. Hence no minimum-B
extrapolation, equivalent tail-count rule or per-fit failure allowance inferred from
a study-wide average. The rule describes evidence scope, without claiming worse
coverage beyond it or conditional coverage given complete success.

## 3. Code

Paths here are relative to `src/cleverly/`.

1. Keep `_support.py:3447–3555` as the provisional row/kind check. Add one private
   mapping from the six row IDs in §5 to their measured requested count and alpha,
   with the cell references alongside. Pin its keys exactly to the registered
   percentile rows. Use a shared finalizer in `inference/results.py` taking the
   provisional Support, actual interval kind, alpha used for the limits,
   BootstrapResult and drawn BootstrapSummary. Look up the matched row, fail closed
   on missing settings for affirmative records, and check the four conditions above.
   Compare alpha to .05 allowing only representation error (absolute tolerance
   1e−15, zero relative tolerance), never a rounded display percentage. A reason
   must distinguish a near miss even if the usual level display rounds to 95%.
   Keep row and limits on demotion, preserve assumption sentences, remove affirmative
   boilerplate and study slugs from experimental evidence per `_support.py:190–216`.
   Keep existing experimental reasons and roadmap IDs intact. Never use an
   unsupported family's failure as evidence for a supported setting.
2. Call inside `inference/results.py:1988–2055` after existing reason composition,
   per estimate. Read config.alpha_sig, not the estimator's targeting alpha.
   Entry points are `estimators/tmle.py:4866–4887` and
   `longitudinal/estimator.py:10017–10086`. Use drawn.n_replicates, which counts
   finite estimates, independent of replicate SEs. The loop at
   `inference/bootstrap.py:882–920` drops failed fits and fills missing target
   entries with NaN. Requested minus failed therefore cannot replace this count.
3. Reapply after `combine_support(..., kind="derived")` at
   `inference/results.py:1726–1774`. Count the finite transformed values on aligned
   rows, including losses in the function itself. Use the original request and
   actual global failures for reporting. The synthetic derived n_failed includes
   target losses, so distinguish them from failed fits. Retain the weakest input
   label and restrictions, including missing or unclassified support. Never promote
   an experimental input, even when the final function returns all finite values.
   Preserve `study.py:4440–4459` narrowing and test it keeps the attached decision.
4. Carry actual requested count and level on BootstrapSummary
   (`inference/influence.py:2893–2964`, all constructors in
   `inference/bootstrap.py:336–376`). Keep n_replicates as usable. Make requested,
   failed and target losses distinguishable without double counting. Keep bare
   BootstrapResult.interval unclassified. In `inference/influence.py:2685–2690,2783–2796`
   export bootstrap_support_reason, bootstrap_n_requested, bootstrap_n_usable,
   bootstrap_n_failed and bootstrap_level alongside bootstrap_support for percentile
   rows. Check projection into frames, dictionaries and JSON, and same-version save/load.
5. Replace the misleading global usable heading at `estimators/_point_summary.py:523–598`
   with accurate per-target counts (retain a common count only when all agree).
   This table also serves `longitudinal/_summary.py:1335–1338`. Render the actual
   qualification with names, grouping identical notes, including when another
   diagnostic applies. Use the note vocabulary at `_summary/vocabulary.py:421,759`.
   Cover the single estimate, bootstrap record and compact text at
   `inference/_summaries.py:149–192,490–558,572–600` and
   `inference/influence.py:543–560`. Do not reconstruct requested from usable plus
   failed. Preserve global failure notes. Where a bootstrap interval appears, show
   its experimental status and make its reason available in the same report.
6. Separate continuous-time path `survival/result.py:645–658,744–798` always labels
   experimental and withholds above 1% failures. Its in-sample study uses 500
   (`tests/studies/continuous_survival_bootstrap.py:85,168–169`). Preserve its
   reasons, jump warning, withholding and band. Never route it through a 200 rule.

## 4. Tests

- In the existing bootstrap modules reproduce §0 with the discrete law in
  `tests/discrete_law.py`, 1,000 rows sampled with seed 18633, both CellMeans,
  in sample, ATE only, simultaneous off, one job, fit seed 18634. Compare 3 vs
  200 through direct fit and equivalent CausalStudy estimation. Assert count,
  reason, label, limits by independent interpolation, and equal point, influence
  curve, analytic limits and support. Use rounding-tolerant checks. Verify short
  and full reports, single estimate and standalone summary, dict, frame, JSON
  where offered and restored results. Check no bootstrap and raw draws too.
- Use fixed nonconstant aligned draws through actual attachment for 0/1 finite,
  2, 3, 20, 199, 200, 201 and 1,000, levels 90%, 95%, 99%, a small genuine
  deviation and 1−.95 as alpha. Include 1,000 at 99% (same expected tail count).
  Cross the settings with each row in §5 using representative classifications.
  Assert only the eligible complete setting survives. Remove a mapping and require
  demotion. Independently verify the mapping against declarations and margins.
- Force one thrown refit, all failures, and 201 requested with one failure leaving
  200. Separately drop one target key, inject NaN and ±infinity, and make only
  replicate SEs nonfinite. Test two eligible targets in one fit with 200 and 199
  usable and correct distinct labels, counts and notes. Test disjoint missing
  indices and an aligned function nonfinite on one otherwise finite row. A
  requested-only, global-success-only or parent-only decision must fail.
- Keep independent negatives at the measured setting for T01 risk ratio and mixed
  families, cross-fitting, missing row, cluster floor, boundary and declared
  diagnostics. Check derived mixed parents, continuous survival, BCa and bands.
  Retain the kind-removal and synthetic BCa-license controls. In
  `tests/unit/test_ltmle_bootstrap.py:383–406,505–524` and
  `test_bootstrap_intervals.py:304–324` move positive controls to complete 200
  (use deterministic attached draws for expensive fits), explicitly test small-B
  demotion, and vary only kind or parent in each mutation. Keep
  `test_support_review_fixes.py:253–283` as a family check. Review shared summary
  pins, export schemas and documentation examples for necessary updates only.
  Record shared edits in the PR and verify no gate weakened or exemptions added.

## 5. Studies and evidence boundary

The runtime inventory of `registered_rows()` with kind `bootstrap` is exhaustive below.
All three committed `tests/canonical/<directory>/manifest.json` records give
`configuration.margins.alpha = .05`. Counts are inner refits. The cells name what
was measured directly. Existing row-family generalization remains separate from
these measurements. Do not claim that every member or derived function was simulated.

| Row and _support_rows.py line | Directory and positive target | Declaration and reading in tests/studies |
| --- | --- | --- |
| T01.binary P1 only, 354–362 | full_refit_bootstrap, boot_ate_point_tmle, binary ATE | canonical_full_refit_bootstrap.py:48–57,81–91 and full_refit_bootstrap_properties.py:236–258,268–298,322–334 |
| T31, 2005–2012 | known_mechanism, ate__known_g__q_wrong__percentile, ATE with known g and misspecified Q | canonical_known_mechanism.py:102 and known_mechanism_properties.py:74–76,180–204 |
| T49.in_sample and T50.in_sample, 4109–4124,4147–4174 | projection_compositions, insample_2k / insample_crr_2k, difference / log-ratio intercept, W1 and W3 | projection_compositions.py:76,354–375,656 and projection_compositions_properties.py:127–154 |
| G01, 5353–5359 | full_refit_bootstrap, boot_ey_end_of_study and boot_ate_end_of_study, always mean and always vs never | canonical_full_refit_bootstrap.py:81–85 and full_refit_bootstrap_properties.py:322–334 |
| G11.nodes4, 5506–5517 | full_refit_bootstrap, boot_risk2_survival, boot_risk4_survival and boot_rmst_survival, always risks at 2 and 4 and RMST through horizon 5 | canonical_full_refit_bootstrap.py:86–88 and full_refit_bootstrap_properties.py:65–66,318–334 |

The committed properties.csv positive T01 cell has coverage .93775 over 4,000 samples
and zero lost refits. Its shrunken control tests excessive precision. T31 reports
.954 over 500 samples of size 500. The two projection groups use n=2,000 and have
zero lost share. G01 and G11 have aggregate lost shares .0000075 and .00251625.
Neither these shares nor a study-wide failure cap calibrate a particular incomplete
fit. Cross-fitted and clustered reports grant no new license. Preserve all study
declarations, artifacts, controls, red-cell readings and verdicts. Recompute existing
verdicts from committed artifacts in targeted tests. No result-determining change,
new study, comparator, new power calculation or rerun. Budget 0 study CPU-hours.
Any expansion would first need applicable evidence and independent pre-run design
review including sizing, controls and pass probabilities.

## 6. Plots and assessment

No new estimator, option, result class, method, engine, target family, estimand,
support key, KINDS entry, matrix entry or exemption. Check `plotting.bootstrap`
(`plotting/_diagnostics.py:1366–1371,1582–1596,1677–1696`) in
`tests/unit/test_plotting_diagnostics.py` with attached 3 and 200 and bare draws.
Check the attached experimental note and reason and unchanged descriptive histogram.
All other plots, refutations, validations and sensitivities remain unchanged because
the data, resampling, estimates, analytic inference and operation eligibility they
consume are unchanged. No new refusal or capability.

## 7. Documentation

Update `docs/user-guide/inference.md:52–90,528–598` including the 20-draw 90% example,
and `docs/user-guide/reading-output.md:237–263`. Explain why a few hundred can be
useful despite the narrower measured setting. Give the rank illustration, actual
loss handling and independent analytic label. Document fields, derived counts and
the distinction between experimental and diagnostic in
`docs/technical-reference/inference.md:615–636`. Reconcile bootstrap descriptions in
`docs/technical-reference/longitudinal-tmle.md` and link the three existing
method-evidence pages (full-refit-bootstrap-and-derived-contrasts, known-treatment-mechanism,
projection-compositions). Keep generated evidence intact. Update affected API
docstrings and review docs-impact hits. X207 is a private audit row with no public
roadmap entry to delete. X55 and F2 stand.

## 8. Order and dependencies

No dependency on another row. Review this plan, pin failing witnesses, implement
attachment and derived checks, then reporting, documentation and integration checks.
Run targeted modules above plus support surfaces, summary, serialization, projection,
continuous survival and applicable committed verdict checks. Run Ruff, mypy, prose,
docs impact and docs build per project rules. Review implementation and shared pins,
remediate and verify before opening the merge PR. Require green CI.

## 9. Open questions

None blocking. Keep the exact registered count and level. For other settings recommend
returning the experimental interval with the concrete reason, leaving the user's
chosen refits and analytic interval intact.

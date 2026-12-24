# X311 Label the simultaneous band of a targeting curve
Rev 2, 2026-12-23

| Review finding | Decision | Change |
| --- | --- | --- |
| [1](plan-review.md), minor | Adopt | Section 1 now names 95% as the nominal level. Section 0 retains the measured 95.55%. |

## 0. Sources read

Library anchors refer to cleverly-tmle 90c893ccf2d. The question in [scope](scope.md) concerns the evidence for the existing half-sample band. No new paper result is needed.

- `tests/studies/targeting_curves.py:73,509-546,708-728,865-908` defines the draw count, groups and actual readout. H supplies both S and S_B to the fit and checks S alone. Coverage reconstructs the limits from the primary critical value and SE. Rejection reads the stored limits.
- `docs/technical-reference/method-evidence/targeting-curves.md:115-119,178-182` reports H joint coverage 0.9555 (0.9482 to 0.9621) against 0.92 to 0.98. Reading pointwise intervals jointly gives 0.7617 (0.7472 to 0.7757). N and U report null rejection 0.0423 and 0.0407. P reports power 0.8738.
- `docs/technical-reference/conditional-effects.md:541-560` describes the existing configuration checks and replicates. `docs/roadmap.md:225,364-375,647,2049-2059` and `docs/architecture-invariants.md:10-49` delimit acceptance, the paired reporting cell and pending comparator. The reporting cell concerns a difference with no band.
- `src/cleverly/targeting_curves.py:121-161,1231-1256,1432-1496,1634-1657,1685-1750` confirms the defect. A single critical value per score sets all its limits, while each row gets only its own codes and the shared configuration codes. The curve status pools even quantities outside the family.

## 1. Scope and decision

Give each computed TOC band a separate evidence label, repeated on its members and reported wherever the band is shown. Keep every existing status, reason, estimate, interval, critical value, withholding decision and refusal unchanged. No new refusal or public option.

Use `supported` only when all the following hold.

1. The fit matches H's configuration at the resolution of the existing targeting status. It uses external scores, continuous outcome, estimated mechanism, binary treatment, complete iid unweighted evaluation rows and cross-fitting. Require the two-score pooled fit and its primary score. The pooled fluctuation spans both sets of columns, so dropping the second score can change even the first estimate. H did not check the second band's coverage. Match roles, never literal column names. State this evidence boundary without suggesting that score order determines validity.
2. The checked grid below one equals the nine default fractions in order, alpha equals 0.05 and the fit uses 2,000 half-samples. Match the normalized values, including a grid supplied without 1. Changing the family changes the maximum, changing alpha moves its quantile, and changing draws changes the empirical quantile procedure. Keep the registered settings as the boundary of the empirical claim.
3. All nine member rows are supported. Reuse the existing 200 top-row floor and cut checks. One experimental member makes the entire band experimental. Do not import reasons from areas, groups, gain, the structural endpoint, another score's rows or the paired difference.

For a finite band failing any condition use `experimental`. List all distinct applicable reasons in stable order, naming offending shares and the actual setting where useful. Include the measured alternative. For example, “The top 10% has fewer than 200 rows. The study checked joint coverage with 2,000 half-samples. This fit used 50.” Avoid saying the whole configuration was unstudied when only joint coverage is missing. A supported reason should say “The targeting-curves study checked joint coverage of the nominal 95% band over the nine fractions from 10% through 90% for the primary external score in a two-score fit.” Give the observed rate separately if quoted.

## 2. Statistical basis

The TOC compares the average treatment effect among the top q share with the overall effect. Joint coverage means every truth lies in its interval on that score's fixed grid below 1. A weak coordinate participates in the same maximum even on rows whose own intervals have evidence. Conversely all pointwise checks together cannot certify the maximum, as H's control demonstrates. U and N measure size, equivalent to one minus coverage under their particular all-zero truth, with only an upper size gate. That cannot establish two-sided calibration under varying effects. P measures detection only. B, K, S and the paired comparison supply no substitute joint calibration.

Support records evidence for a configuration. State the H law, n = 2,000 and the limits of extrapolation. As for point statuses, do not assert that the current law, learners, fold count or exact n were tested. No new estimator, identification step, influence curve or remainder. The label is deterministic reporting after inference. The linear-remainder check and H1/H2 withholding choices do not arise.

## 3. Code

Paths here are under `src/cleverly/`.

- In `targeting_curves.py:938-958,1033-1086,1585-1670` append `band_support`, `band_support_reason`, `band_support_evidence`, `band_support_limits` to COLUMNS and initialize each to None in add. Keep the existing numeric NaNs. The complete schema reaches estimates, rows, area and to_frame. Check any consumer iterating columns for numeric assumptions.
- At `:1432-1478,1672-1814` retain the row indices for this score's TOC below 1. After those rows exist, classify once from the configuration, score role, normalized grid, alpha, draw count and actual member states. Use each score's own finite critical value and banded rows. The public critical value belongs only to the primary score. Leave all four fields null for absent bands and nonmembers, including TOC(1). Do not filter rows before computing the maximum or touch draw generation or endpoint arithmetic.
- Build a private `Support` (`_support.py:216-249`) with evidence tuple containing `targeting-curves` on success, empty evidence on failure absent an applicable roadmap owner, and limits specifying H's scope and grid-only coverage. Use the serialization in `inference/multiplier.py:556-628` with support prefix `band_support` (equivalent to band_columns prefix `band`). Factor the four scalar values into a shared private helper accepting Support if needed. Preserve semicolon joins, including empty strings on members. Avoid constructing a fictitious multiplier fit.
- In `_summary/_targeting.py:66-79,136-165,210-231` and `_summary/vocabulary.py:5285,5305` extend the existing targeting_band note with the primary band's label and reason read from the table in short and full summaries. Keep level, grid count and critical value. Identify the score. Only describe a band whose limits are displayed.
- In `plotting/_targeting.py:212-217,308-325,340-354` record the drawn score's band label and reason alongside the grid-only statement when drawing brackets. Follow `plotting/_core.py:842-868` via plotting.notes(fig). Keep note text off the canvas. Keep the row warning separate. Neither gain nor difference draws a band.

## 4. Checks

Extend `tests/unit/test_targeting_curves.py` and `test_plotting_targeting.py` with deterministic witnesses. Use the existing summary fixtures (`tests/unit/summary_fixtures/targeting.py:53-84`) and exercise both summary details.

- Reproduce the scope law at n = 1,000. Require only 0.1 experimental among subunit TOCs, finite limits and identical experimental band fields including the small-share reason on all nine rows. Isolate this failure with 2,000 draws in the classifier test so the fixture's 50 draws cannot mask a missing member check.
- Positive H-shaped two-score case with 200 rows at the first cut. Pin the exact reason, evidence, limits and serialization against the multiplier convention. Independently change 200 to 199, tie one later cut, reverse which score has a bad cut, vary a nonmember status, and check isolation. Test a supported primary beside an experimental comparison, then a withheld primary beside a finite comparison. Test both score selections where exposed.
- Mutate one input at a time on otherwise eligible records. Cover single score, secondary role, binary, split, known mechanism, every configuration flag at `:911-923`, changed level, draw count above and below 2,000, shorter grid and same-length shifted grid. Appended 1 is neutral. All-pointwise-supported cases must still fail the appropriate band gate. Pin multiple reasons and their order.
- Check 49 versus 50 top rows, few clusters, zero spread and a grid containing only 1. Check null fields on all unbanded rows and quantities across frame backends. For fixed nonzero draws independently reconstruct the studentized maximum and endpoints for each score and compare all old numeric columns with the pre-change fixture including NaN locations. Verify unchanged status strings and paired results.
- Match summary and figure notes to stored label and reason on supported and experimental fits. Check withheld, gain and difference views for no spurious support statement. Preserve grid mark coordinates, no visible notes and summary vocabulary checks. Run targeted targeting, design, plotting, summary and serialization tests plus multiplier table tests if factoring. No exemption or threshold edits anticipated.

## 5. Studies

No study or rerun, zero study CPU hours. Existing Python property evidence is sufficient for the narrow claim. H, N and U used 6,000 replications at n = 2,000. P used 800 at n = 1,000. Comparator runs pending. Leave declarations, gates, reporting owner, artifacts and evidence registry untouched.

## 6. Plots and assessment

The targeting TOC view changes only its notes as checked above. All other plots and refutation, validation and sensitivity operations are unchanged because the added fields describe already computed limits and supply no new estimation input. No new result class, fitted method, engine, family, estimand, support key, sweep kind or plot matrix entry.

## 7. Documentation

Update `docs/user-guide/conditional-effects.md:392-411` with the mixed-share example and where to read notes. Update `docs/technical-reference/conditional-effects.md:541-560` with the exact gate, H's two-score design and distinctions among coverage, size and power. Update TargetingCurve and targeting plot docstrings for the four columns, nulls, score scope and notes. Check rendered API pages and refresh affected summary snapshots only. X311 has no library roadmap entry to remove. Preserve X92 and its existing reporting owner.

## 8. Order

Independent fix after plan review. Pin the regression and pre-change numbers, implement classification and serialization, then summaries, plotting and docs. Run targeted checks and review the diff for numerical identity and evidence boundaries before the merge PR. No dependency on another row.

## 9. Open questions

None. The decision to limit positive evidence to H's actual pooled design is explicit in section 1.

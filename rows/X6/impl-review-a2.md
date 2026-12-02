# Implementation review: X6 (a2) t reference (de258149, docs and summary-contract edits of 498019ba)

Scope checked: `git diff de258149~1 de258149`, and in 498019ba only `docs/` and
`tests/unit/test_summary_contract.py`. I ran these targeted files, and all pass:
test_continuous_survival_early_interval, test_summary_contract -k survival_continuous,
test_interval_reference, test_small_sample_reference, test_small_sample_scale,
test_continuous_survival_variance, _functionals, _bootstrap, _refute, test_replicate_weights,
test_test_tiers. I also ran probes of my own (outputs quoted below) on `_fits(0, 300)`.

What holds up, checked by reading the code and by probes:

- The interval and the test use the same df on every symmetric path. On range-logit both read
  `_curve_df()`. On the identity fallback for psi outside its bounds both read `_test_df()`.
  On the policy branch `PolicyVariance.interval` and `.test` both get the same df. Probe: a risk
  moved to psi=1.2 gives the test p = 0.0500 at its own lower limit.
- `interval_reference` returns the t df at other levels and margins and at a moved psi/SE
  (probe: df 5.0 at level 0.8 and 0.99 with margin 0.01).
- Clustered estimates, `reference_df` estimates, skew_t, MOVER for unflagged estimates and
  longitudinal results are unchanged. `_curve_df` is `None` whenever `n_clusters < n` or
  `reference_df` is set. Only survival `build` sets the flag, and the combinators set it only
  when every input carries it.
- Stored ratios, RMST and RMTL, `ratio()`, the stored-RMST negation, and contrasts with
  `scale="ratio"` or a transform all read the normal reference while `CURVE_T_FUNCTIONALS` is
  False (probe). The contrast of two risks keeps the flag on both variance paths.
- `effective_df` is now non-None on flagged estimates. Its consumers are the skew_t path (not
  reachable: survival `outcome_family` is None), `df_cell`, `to_dict`, `interval_reference` and
  the summary wording. The multiplier band reads only `reference_df`, so the band's critical
  value and half-widths do not move.

## Findings

1. **major**: an influence-curve-path `contrast()` of two risks silently changes from MOVER to the
   identity t interval. The docs say the interval "keeps its scale" ("on the scale it already
   uses").
   - Where: `src/cleverly/inference/influence.py:1507` (`or self.curve_t_reference` in
     `_mover_arms`); docs at `docs/technical-reference/continuous-time-survival.md:302-304`;
     the field docstring at `influence.py:1234-1239` ("the scale it already uses ...
     `interval_scale` keeps its name").
   - Failure: on `variance="influence_curve"`,
     `fit.contrast(lambda x: x[0]-x[1], [cif[1,1@0.5], cif[0,1@0.5]])` gets components from
     `_difference_of_means`. Before this change it read `"mover"` with
     ci (-0.1384, -0.0147). It now reads `"identity"` with ci (-0.1287, -0.0058). That is a
     different interval scale and a different centring, and the MOVER note disappears from the
     summary. Neither the docs nor the commit message mention it.
   - The new behavior is arguably the right one: it matches the stored `ate_regimen` and the
     switched path, whose `_derive` rebuild drops the components. But the plan (3.1) and the
     docs promise the old scale.
   - Fix: state the exclusion in the field docstring, in `_mover_arms`'s docstring and in "The
     t reference" section. For example: "a contrast that would have read MOVER reads the
     identity t, as the stored difference does". Add an assertion that compares this contrast
     with the stored `ate_regimen` interval. The test already asserts `"identity"`, so pin it
     deliberately.

2. **major**: the band non-nesting is not documented, and an existing sentence is now false.
   - Where: `docs/technical-reference/inference.md:52-53` ("that band's slice contains the
     pointwise interval whenever its critical value is at least z") and the containment table at
     `inference.md:1199-1213` (an `"identity"` member "contains the pointwise interval when
     ĉ ≥ 1.96"). `continuous-time-survival.md` has no band sentence. Plan 3.3 and 7 require
     one.
   - Failure: on a continuous-survival risk with ν = 5 the pointwise half-width on the logit
     scale is t_{5} = 2.57 SE. A sup-t band with ĉ between 1.96 and 2.57 is then narrower than
     the pointwise interval, yet the docs say it contains it. The same holds for a flagged
     identity-scale difference against the table row.
   - Fix: add a row or sentence: a member with `curve_t_reference` is contained only when
     ĉ ≥ t_{max(ν,5)}, otherwise not nested. Qualify `inference.md:52-53`, and add the
     sentence to "The t reference".

3. **minor**: the claim "Where the curve is sparse ν is close to 2/r²" is inaccurate.
   - Where: `docs/technical-reference/continuous-time-survival.md:309-310`.
   - Facts: `satterthwaite_df` = 2m/(κ_m − 1) over the m non-zero rows, centred there.
     `variance_rel_sd` r = sqrt((κ_n − 1)/n) over all n rows (`sparse.py:350`). When no term
     of the curve is exactly 0, m = n, the centring agrees, and ν = 2/r² exactly at any
     sparsity. Probe: every flagged estimate of the 300-unit fit matches 2/r² to 1e-14, for
     example 15.2601 against 15.2601 and 3.5240 against 3.5240. They differ only when the curve
     has exact zeros, which sparsity does not govern.
   - The same paragraph says the interval "widens only where few rows carry the curve". In fact
     it widens everywhere by t_ν/z, about 3% at ν = 40.
   - Fix: "ν = max(2/r², 5) with r the relative standard deviation above (equal when no term of
     the curve is exactly 0); the widening t_ν/z is largest where few rows carry the curve".

4. **minor**: stale public and private docstrings in `influence.py`.
   - `effective_df` (`influence.py:1416-1421`) still says an unclustered estimate gets `None`
     unless the family is `"gaussian"`. numpydoc renders this docstring, and it omits the
     flag's branch.
   - `_range_scale` (1472) says "with the normal reference".
   - `_wald_interval` (1755-1757) says "mapped back, with the normal reference".
   - `_plugin_wald_test` (1868-1876) does not mention the curve t.
   - `make_estimate`'s `curve_t_reference` (2926-2928) omits the floor of 5.
   - Fix: add the `curve_t_reference` branch to each.

5. **minor**: transform handling is inconsistent with the plan and with `transform_estimate`.
   - Where: `src/cleverly/survival/result.py:1413-1416`.
   - Failure: `fit.contrast(lambda x: x[0], [risk], transform=Transform.logit())` reproduces the
     risk's own logit interval but with z, while `fit[risk].ci` uses t_ν. Meanwhile
     `cleverly.inference.results.transform_estimate(fit[risk], T)` keeps the flag (results.py:917).
     The same quantity gets two references. Plan 3.1 lists the transform path among those that
     take the df, and clears only ratios and restricted means.
   - The ratio gate can also be bypassed: `contrast(lambda x: x[0]/x[1], ..., scale="level")`
     of two risks keeps the t.
   - Fix: either keep the flag on transformed contrasts of risks (clear only for
     `scale="ratio"`), or document the rule and test it. Neither the transform clearing nor the
     ratio-via-level bypass has a test.

6. **minor**: test gaps where a mutation survives.
   - Location: `tests/unit/test_continuous_survival_early_interval.py`.
   - (a) `test_reporting_names_the_t` asserts `"df" in text`. The curve_t note itself contains
     "df" ("the df column shows them below 250"), so dropping `curve_t` from `df_column`
     (`_estimates.py:218`) or from `df_cell` (`_estimates.py:165`) still passes. Assert the
     column header and one row's df cell, for example `f"{estimate.effective_df:.1f}"` on that
     row.
   - (b) Nothing exercises the policy branch df (`influence.py:1901`), the outside-bounds
     identity fallback, or `interval_reference` at another level, margin or psi. A mutation
     that sets `None` on the policy branch survives. Add a hand-built flagged estimate with a
     `PolicyCovariance`, and one with psi outside bounds, each checking that the test inverts
     the ci.
   - (c) The plan's bit-identical goldens (plan 6: TMLE binary mean, clustered mean, skew_t,
     longitudinal risk ci, discrete-grid survival) are reduced to flag checks plus one
     hand-built normal mean. The skew_t case asserts only `interval_scale`. Consider pinning
     `ci` for the skew_t and longitudinal cases.
   - (d) Nothing tests `median_estimates` or `transform_estimate` propagation. Both are
     unreachable from survival today, so this is low priority.
   - The nonzero witness itself is sound: df < 30, the ratio to the hand q/z holds to 1e-10,
     and the ratio is above 1.02. The witness's df is the floor (5.0), but
     `test_a_risk_reads_the_logit_t_at_the_curve_df` covers the unfloored df.

7. **minor**: the docs quote numbers measured under the normal reference as if they describe
   the current interval.
   - Where: `continuous-time-survival.md:191-195` and the evidence and early-time paragraphs.
     Examples: "coverage 0.932 for treated cause 2", "SE ratios 0.990 to 1.038 and coverage
     0.932 to 0.961".
   - These records were written before the t. The new section does not say that the committed
     coverages predate it, and plan section 5 regenerates them.
   - The "no mechanism" paragraph (lines 314-317) states a measured fact ("with the true
     standard deviation the identity interval covers") with no in-repo evidence. Its source is
     the plans repo's exploratory scripts.
   - Fix: add one sentence saying the committed records read the normal reference until their
     regeneration (link the roadmap). Cite or drop the true-SD claim.

8. **nit**: the summary note can point at a column that is not shown.
   - Where: `_summary/_estimates.py:410-418`, `vocabulary.py:673-677`.
   - The `curve_t` note is added whenever an estimate is flagged, but the df column appears only
     if some df < 250 (or a t reference exists). On a large fit, such as W3 at 4,000 units, the
     note says "the df column shows them below 250" with no column. The note also claims the
     interval is "wider ... where events are few", which holds regardless.
   - Fix: add the note only when the df column shows, or word it like `skew_widened`.

9. **nit**: wording of other estimators' tests changes, and the formatting is fragile.
   - Where: `src/cleverly/inference/_summaries.py:283`.
   - `reference_text(test.reference_df)[3:-3]` slices "t, 7.3 df" to get the number. It is
     fragile, and it rounds the replicate design df of non-survival tests in the full test
     summary (previously printed raw, for example 7.345678 becomes 7.3). The change is harmless,
     but it falls outside continuous survival.
   - Fix: factor a `df_text(df)` helper and use it in both places.

10. **nit**: `_skew_reference` does not exclude `curve_t_reference`.
    - Where: `influence.py:1534-1543`.
    - A flagged estimate with `outcome_family="gaussian"` (from `shared_family`, or from
      `replace`) would take skew_t, which contradicts the field docstring ("the interval stays
      symmetric"). No builder reaches it today.
    - Fix: add `or self.curve_t_reference` to the guard, or document the precedence.

11. **nit** (on 498019ba): the `WIDER_THAN_WIDTH` edit is needed and does not game the test.
    - Where: `tests/unit/test_summary_contract.py:242-276`.
    - Measured: all 10 survival_continuous (fixture, detail) pairs are narrowest at 83 (WIDTH
      78). The width comes from the new df column next to "[-0.315, -0.068]" and
      "experimental". The assertion is still an equality, so a fixture that later fits would
      fail the test, and the comment's "83" is accurate.
    - The real cost is that every realistic continuous-survival summary now prints 83 columns:
      ν exceeds 250 only at very large n, so the column almost always shows. Accept it, as for
      SNMM, or consider dropping the df column's precision ("%.0f") to win back width.

verdict: changes needed

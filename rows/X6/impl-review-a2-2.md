# Repeat implementation review: X6 (a2) t reference (origin/main...HEAD, de258149..64b2ec2a)

**Verdict: approve with fixes.** The code is correct and needs no change before the study runs. One
item is a merge gate (M1). The rest are minor fixes to docs and tests and two nits.

What I ran. All of these pass: test_continuous_survival_early_interval (+ _design: 46 passed, 2
skipped), test_continuous_survival, _functionals, _variance, _concrete, _refute, _causes,
_bootstrap, _assessment, test_interval_reference, test_small_sample_reference,
test_small_sample_scale, test_test_tiers, test_summary_contract (survival / causes / bootstrap),
test_documentation_prose. Ruff check, ruff format and mypy are clean on the changed files. I also
ran probes of my own on `_fits(0, 300)` (`/tmp/claude-0/a2/review2/probe.py`).

## The first review's findings

| # | status |
| --- | --- |
| 1 MOVER to identity t on the IC-path contrast | Fixed. The field docstring, the `_mover_arms` docstring and the "t reference" section state it. `test_a_contrast_on_the_influence_curve_path_reads_the_stored_difference` pins equality with the stored `ate_regimen` and that unflagging restores `"mover"`. |
| 2 band non-nesting | Fixed in substance: `inference.md:53-54`, a table row at `inference.md:1215`, and a paragraph in continuous-time-survival.md. The new row is imprecise about band scale (m2). |
| 3 "close to 2/r²" | Fixed. The ν = 2/r² identity is stated with its condition. I checked algebraically that the displayed formula equals 2m/(κ−1). |
| 4 stale docstrings | Fixed (`effective_df`, `_range_scale`, `_wald_interval`, `_plugin_wald_test`, `make_estimate`). |
| 5 transform / ratio-via-level | Resolved by choice: a transformed contrast keeps the t, consistent with `transform_estimate`. `x0/x1` with `scale="level"` keeps it, which is documented ("whatever function it computes"). Only `scale="ratio"` clears it. Tested. |
| 6a summary df test | Fixed: the table's df cell for the sparsest risk is asserted. |
| 6b policy branch / outside-bounds / other level | Partly fixed. Other level and moved psi are tested. The policy branch is still untested (m1). |
| 6c goldens | Not done. The skew_t and longitudinal cases still check flags and scale names, not `ci` (m3). |
| 6d median / transform_estimate | Not tested. Neither is reachable from survival. Accepted. |
| 7 pre-t numbers / true-SD claim | Fixed. The section now says the committed coverages predate the t. The true-SD claim is replaced by a cited correlation. I recomputed it from `variance-rows.csv.gz` (treated cause 2, first-quartile risks, estimate vs switched SE): 0.676 to 0.766 over the five cells, matching "0.68 to 0.77". |
| 8 note without df column | Fixed (`curve_t and df_column`). |
| 9 `[3:-3]` slice | The slice is removed. A related wording nit remains (n1). |
| 10 `_skew_reference` guard | Fixed. |
| 11 WIDER_THAN_WIDTH | Accepted as before. |

## Fresh review: what holds up

- **df agreement between interval and test.** It holds on every path. On the range-logit path
  both read `_curve_df()`. On identity, log and transform both read `_test_df()`
  (`reference_df`, else the curve's df). On the policy branch, `PolicyVariance.interval` and
  `.test` get the same df on each scale, and the policy half-width stays normal in both.
  `WaldTest.reference_df` and `interval_reference.df` are `_test_df()`, so an unflagged estimate
  is unchanged. My probe: the full test summary of the sparsest risk reads "t, 5 df", p = 0.05 at
  each limit (tested).
- **Flag setting in `build`.** `q < K and scale != "ratio"` sets the flag on risks and risk
  differences only. Restricted means (`q >= K`, built as `"level"` and `"difference"`) and stored
  ratios follow `CURVE_T_FUNCTIONALS`. The test that every stored rr, rmtl and rmst is unflagged
  would catch a mutation that flags all targets.
- **Propagation.** `smooth_contrast`, `ratio_contrast` and `transform_estimate` keep the flag
  only when every input has it, and so do `median_estimates` and the switched rebuild in
  `_derive`. `_ratio` and a `scale="ratio"` contrast clear it through `_functional_t`, which reads
  the module global at call time, so the monkeypatch test is meaningful. The stored-RMST negation
  copies `stored`. Contrast tests on both variance paths kill a mutation that drops the copy in
  `_derive` or in `smooth_contrast`. My probe: `transform_estimate(risk, logit)` and
  `contrast(..., transform=logit)` give the same ci, both equal to the risk's own ci to 3e-13.
- **The study rebuilds the interval independently.** It forms the interval from its own
  `max(small_sample_df, DF_FLOOR)` and the normal ci of `replace(estimate, curve_t_reference=False)`,
  so a change to the floor or the df in the library stops the run (gap > 1e-9). It records the
  statistic, so it works under either value of the flags.
- **Reporting.** `df_cell`, the df column, the note, `estimate_reference_text`, `to_dict`'s
  `effective_df`, and the WaldTest summary all name the t. My probe confirmed the table shows
  "5.0" in the df column with note [3], and the estimate summary header reads "t, 5 df".
- **Docstrings.** numpydoc form (`curve_t_reference : bool`, `curve_t_reference : bool,
  default=False`). The field is documented under Parameters in field order.

## Findings

### M1. major (merge gate): `CURVE_T_RISKS = True` ships before any verdict, and the tie test skips

- Where: `src/cleverly/survival/result.py:67`, and
  `tests/unit/test_continuous_survival_early_interval_design.py:361-370`.
- Failure scenario: the branch is merged, or rebased into PR A2, before the pilot and the
  primary run are committed. Every continuous-survival risk and difference then changes its
  default interval without the study that, by plan 4.2, decides it. The flag's own comment says it
  is "set from the ship rule". `test_the_shipped_flags_are_the_committed_verdicts` skips while
  `SHIP_FILE` is absent, so nothing in the fast suite notices. The docs also describe the t as
  shipped. The other continuous-survival records (`continuous-time-survival`, `-causes`,
  `-functionals`, `-concrete`, `refuter-calibration-...`) still describe the normal interval
  (plan 5).
- I accept the staging (the study measures the candidate through the shipped path), and I raise
  this only so the gate is explicit.
- Fix:
  - Keep the PR unmerged until `SHIP_FILE` and the plan-5 regenerations are committed.
  - Make the skip state the pre-run condition, so it cannot silently outlive the run: in the skip
    branch, assert `study.PRIMARY_REPLICATES == study.PENDING_REPLICATES` and call
    `pytest.skip`, or `pytest.fail` when the declaration is no longer pending.
  - If the verdict is `ships=False`, flip the flag, and mark the t tests in
    `test_continuous_survival_early_interval.py` to monkeypatch it (they assume True today).

### m1. minor: the policy branch's df still has no test

- Where: `src/cleverly/inference/influence.py:1905-1911`.
- Failure scenario: a mutation back to `None if scale is not None else self.reference_df` on the
  policy branch passes every test. A flagged estimate with a `PolicyCovariance` would then report
  a t interval and a normal-reference p-value, so the test would no longer invert the interval. No
  survival path builds such an estimate today, but `make_estimate` takes both keywords.
- Fix: build one hand-built flagged estimate with `policy=` (and bounds `(0, 1)`), and assert
  `wald_test(null=ci[0]).pvalue == alpha` and `test.reference_df == effective_df`.

### m2. minor: the new containment row ignores the band scale

- Where: `docs/technical-reference/inference.md:1215`.
- The row says a curve-t member's band contains the pointwise interval when ĉ ≥ t
  "on the member's own scale". ContinuousSurvivalTMLE's `band_scale` defaults to `"logit"`
  (`multiplier.py:345`), and `_range_transform` (`multiplier.py:1293`) puts a bounded (−1, 1)
  difference's band on the range-logit scale, while its pointwise t interval is identity.
  Under `band_scale="identity"`, a risk's band is identity and its pointwise interval is logit.
- Failure scenario: in either case the two are not nested for any ĉ, as the row above says for
  binary-outcome members, yet a reader of this row expects containment at ĉ ≥ t.
- Fix: "a risk under `band_scale="logit"`, or a difference under `"identity"`: contains it only
  when ĉ ≥ t_{max(ν,5)}; otherwise not nested". The continuous-time-survival paragraph says "only
  when", which is true as a necessary condition. Optionally add the same qualifier there.

### m3. minor: the "six decimals at ν > 10⁴" claim depends on the standard error

- Where: `docs/technical-reference/continuous-time-survival.md:312-313`, and the test
  `test_a_large_df_reads_the_normal_interval_to_six_decimals`.
- t_{10⁴, 0.975} − z ≈ 2.4e-4, so the endpoints move by about 2.4e-4 × SE on the inference
  scale. The test passes only because its SE is about 0.0022 (n = 200,000). A risk with SE 0.02
  at ν = 1.2e4 differs in the fifth decimal.
- Fix: state it relatively ("the half-width is within 0.012% of the normal one"), or drop the
  sentence. Make the test assert the half-width ratio against t/z rather than an absolute 1e-6.

### m4. minor: plan 6's goldens for the other estimators are still reduced to flag checks

- Where: `tests/unit/test_continuous_survival_early_interval.py:155-172` and `:239-247`.
- The skew_t case asserts only the scale name, and the longitudinal case only the flag. A shared
  core change that moved `ci` for those (for example, `_curve_df` returning a df when the flag is
  False) would pass these tests. The broader suite may catch it, but nothing here pins it.
- Fix: assert `ci` and `wald_test().pvalue` of the skew_t estimate against the hand formula, or
  against a value captured on origin/main. Do the same for one longitudinal risk and its contrast
  against `replace(..., curve_t_reference=False)`, which is trivially equal; better, against
  origin/main numbers.

### n1. nit: the full test summary prints the raw float df

- Where: `src/cleverly/inference/_summaries.py:283`.
- `f"a t distribution with {test.reference_df} degrees of freedom"` prints "5.0", or
  "15.260123456789012" for an unfloored curve df. Before this change, an unclustered reference
  was rarely a non-integer float. The header uses `reference_text` and reads "t, 5 df".
- Fix: use the same formatting as `reference_text`: `int(df) if df.is_integer() else round(df, 1)`.

### n2. nit: `to_dict` and `df_cell` gate differently

- Where: `influence.py:2210-2213` (`_curve_df() is not None`) and `_summary/_estimates.py:164-166`
  (`curve_t_reference and effective_df is not None`).
- The two gates agree on every reachable estimate. On a hand-built flagged clustered estimate with
  few clusters, `df_cell` shows `reference_df` first, so the outputs agree anyway, but the
  `curve_t` note would claim a curve df where a cluster df applies.
- Fix: gate the note on `estimate._curve_df() is not None` too. This is cosmetic: continuous
  survival takes no clusters.

## Counts

blocker 0, major 1 (a merge gate, not a code defect), minor 4, nit 2.

## Round 3 (d719f676, `git diff 64b2ec2a..d719f676`)

**Verdict: approve.** There is no blocker and no major left. Each item is checked below.

What I ran:
- Both early-interval test files: 48 passed, 2 skipped (the readings are not committed).
- test_replicate_weights and test_learned_rule_intermediate, the other tests whose assertions
  read the test wording: 257 passed.
- ruff check and ruff format on the changed files: clean.

- **M1, verdict-tie skip: resolved as a test.** The skip now asserts that the study's slug is not
  in `registry.registered()`. Registration is the step that commits the readings, so the skip
  can no longer outlive the run. Merging before the run is still possible, so the PR must still
  wait for the run, but that is now only a sequencing rule for the PR, and the test now
  enforces the tie.
- **m1, policy branch: resolved.** I confirmed with a spy and a probe
  (`/tmp/claude-0/a2/review2/probe3.py`):
  - Both cases reach `PolicyVariance.test` with `usable=True` and the curve's df (5.21).
  - With the branch mutated to `df=None`, the `default_wins` case gives p = 0.011 at the
    interval's limit instead of 0.05, so the mutation is killed.
  - `policy_wins` passes either way, as it should: there the normal policy half-width is the
    wider one, so the df does not matter.
  - Residual nit: the identity-scale side of that branch (`else self._test_df()`) is still
    untested. Only a hand-built unbounded flagged estimate with a policy reaches it.
- **m4, skew golden: resolved.** I exported `src/` at 3950cfd5 with `git archive` and ran it
  separately. It gives `skew_t (-1.3290216611140018, 2.4460769849238613)`, exactly
  `SKEW_GOLDEN`. Leaving the longitudinal case as a flag check is reasonable.
- **m2, band table: resolved.** The split by band scale matches `_range_transform`:
  - The default `band_scale="logit"` puts the band of a (−1, 1) difference on the range-logit
    scale.
  - `"identity"` puts a risk's band on the identity scale.
- **m3, large-df claim: resolved.** t_{10⁴, 0.975} − z = 2.37e-4, so "less than 2.5e-4 standard
  errors on the interval's scale" holds for every ν > 10⁴. The test still uses an absolute 1e-6
  on a small-SE example. It is true but weak; a nit only.
- **n1, df wording: resolved.** `:.4g` prints "5" and "25.73" (probe).
  - New nit: a df at or above 10⁴ prints in scientific notation, for example "1.234e+05 degrees
    of freedom". A curve df that large occurs on large continuous-survival fits.
  - Fix, optional: use `reference_text`'s formatting, or `f"{df:,.4g}"` capped as in `df_cell`
    ("250+").

Remaining: nits only (the identity-side policy test, the weak large-df test, `.4g` on very
large df, and n2 from round 2).

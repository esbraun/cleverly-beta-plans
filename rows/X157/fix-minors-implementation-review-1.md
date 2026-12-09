# X157 minors (F4, F5, F8, F9): implementation review 1

Verdict: **approve after fixes 1 to 3**. The four fixes are right in substance. All 8 new tests fail
on `origin/main`'s `src`, so each one has a real control. Two refusal and wording gaps remain, and
one name helper is not shared. Reviewed `origin/main...claude/x157-minors` at `e0957a8c`.

Verified (no action):
- F8 scope. `_axis == "ipsi"` is exclusive: `matches_axis` refuses off-axis estimands, so no mixed
  fit exists. CTMLE (`ctmle.py:4233`), DRTMLE (`drtmle.py:1055`), AdaptiveIPTW (`iptw.py:384`),
  RieszTMLE and two-phase/case-control (`two_phase.py:1063`, OPTION_REFUSAL) all refuse
  `incremental=`. So the skipped `phase_two` filter cannot matter, and no ipsi fit reads `g_bounds`.
  The missingness and intermediate loop still runs after the `if/elif`, so `delta=` fits keep that
  warning.
- F9 definition. `max_b g_b >= 1 - 1e-6` is the correct K-level condition: at `g = e_a`,
  `q_a = delta_a / delta_a = 1`. A row such as `[0.5, 0.5, 0]` is correctly not counted. A
  three-level separated probe warned at 95.8%. `Propensity.values` is the untruncated out-of-fold
  mechanism (`_nuisance.py:198`). The new field is a hashable float with a default, so it does not
  affect hashing, equality, serialization or the summary-coverage fixture. These pass: 316 tests
  across the new file, the categorical declaration, summary coverage, load diagnostics, ipsi exact
  laws, incremental, serialization and the repeated-outcome ipsi mutations; also `test_documentation_prose`.
- F5. `_factor_label` keeps `:g` only when it round-trips, and otherwise uses `repr`, the shortest
  round-trip string. Distinct floats therefore get distinct labels. The mapping form calls
  `_check_factor` on every value, so the bool refusal applies there too. Every DELTAS in tests,
  studies and notebooks is 0.5, 1, 2, 2.5, 0.4, 1.7, 0.43 or 6. All of these round-trip under `:g`, so
  no committed name changes.
- F4. Bool treatment is still accepted (probe: fits, `rr 0.5` = 0.522). `"no"/"yes"` and
  categorical labels now raise the levels `DataError`.
- The test edit in `test_categorical_incremental_declaration.py` is legitimate. The original test
  already fails on `origin/main` with "CountingLogistic is a classifier, but the outcome family is
  'gaussian'". `CountingLinear` keeps `Counting.calls == 0` and both message assertions. Say so in
  the PR body as a fix to an existing failure on main.

Findings:

1. **Minor: F4 is incomplete for string labels "0" and "1".** `float("0")` succeeds, so a treatment
   of `"0"/"1"` strings passes `_check_tilt_treatment`. It then fails later with an unrelated error,
   "policy 'rr 0.5' maps 600 rows ... to values that are not levels of the node (first: 0)". The
   finding's disposition was to refuse a *non-numeric* treatment. Fix: treat any `str`/`bytes`
   level (or an object/categorical treatment dtype) as uncoded before the float cast, for example
   `if any(isinstance(l, (str, bytes)) for l in levels): coded = None`. Add `"0"/"1"` to the F4 test
   as a parametrized case.

2. **Minor: the F9 warning and note are false for a declared mechanism.** Known probabilities must
   lie strictly in (0, 1), but `1 - 1e-7` is admitted. With it, a known-mechanism incremental fit
   warns "100.0% of units have an *estimated* treatment mechanism ... under an overfit treatment
   model it is an artefact of the fit". The note `degenerate_mechanism` says "fitted ... Check that
   the treatment model is not overfit". Fix: branch on `nuisance.treatment_mechanism == "known"`, as
   the truncation branch does with `kind`. For a declared mechanism, either skip the warning (the
   collapse is then the design) or word it without "estimated" or "overfit". Give the support row
   a flag, or pass the wording through, so the note matches. Pin it with a test on a
   `1 - 1e-7` declared mechanism.

3. **Minor: default names and truth keys now disagree.** `CausalDGP.incremental_truth`
   (`datasets/synthetic.py:270`) still builds `f"odds x{delta:g}"`. So for a factor that `:g` does
   not round-trip (for example 1/3), the truth key is `odds x0.333333` while the estimate is
   `odds x0.3333333333333333`. `tests/e2e/test_ipsi.py:131` and
   `test_learner_assessment_longitudinal.py:151` copy the same pattern (harmless with today's
   deltas). Fix: in `incremental_truth`, use `Incremental(delta).name` or `_factor_label`, not a
   second format. `RiskRatioTilt`'s default `x{factor:g}` (`policy.py:402`) has the same collision
   as F5. Out of scope, but worth one line in the PR body or a follow-up.

4. **Nit: no K>2 witness in the share test.** `test_f9_the_share_counts_rows_with_one_level_at_one`
   uses K = 2 only, where "max ≥ 1 - tol" and "min ≤ tol" agree. The F9 finding's own wording,
   "within 1e-6 of 0 or 1", would be the wrong K>2 rule and would pass. Add `[0.5, 0.5, 0.0]` (not
   degenerate) and `[1 - 1e-9, 1e-9 / 2, 1e-9 / 2]` (degenerate) rows.

5. **Nit: the note fires at any share > 0, but the warning fires above 5%.** One degenerate row in
   10,000 prints a warning-kind note reading "for 0.0% of rows". Either gate the note at
   `DEGENERATE_WARN_SHARE`, or print the count and use `"<0.1%"`.

6. **Nit: the identity is only approximate at the tolerance.** At `g = 1 - eps`,
   `q - g ≈ (delta - 1) eps (1 - g)/...`, which grows with delta. For `delta = 1e6` and `eps = 1e-6`, the
   other level's `q` is 0.5, not `1e-6`. The docstring says "every tilt leaves such a row's
   mechanism as it is", and the technical reference makes a similar claim. Both should say "for
   factors with `delta * 1e-6` negligible", or state the exact case `g = 1` only.

7. **Nit: the user guide overclaims slightly.** `policies.md` says an incremental fit "never warns
   about truncation bounds". A `delta=` fit still warns when missingness probabilities fall below
   the nuisance bound. Say "never warns about bounds on the treatment probabilities". The
   `degenerate_share` docstring is wrapped at about 50 columns; rewrap it to 100.

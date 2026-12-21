# X184 Preserve distinct survival horizons
Rev 2, 2026-12-20

## 0. Sources read

Library anchors below are at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. Source paths
without a root are under `src/cleverly/`. The audit is in the plans repository.

- `rows/X184/scope.md` and `external-review/external-follow-up-audit-findings.md:323–340`
  specify EFA-014. Under `external-review/external-follow-up-audit/`, read
  `probes/B5/journey.py:12–46` for the law and influence-curve route,
  `adjacent_status.py:5–19` in the same directory for default variance and filtered rows,
  `reviews/B5-adjacent/observe.py:11–39` for the pre-storage oracle, and
  `B5-continuation.md` with `probes/B5/horizon_identity.py:7–30` for the sign reversal.
- `external-review/codex-deep-review-findings.md:385` (CDR-004) motivates exact lookup.
  In `external-review/library-audit-2026-12-06/findings/`, `X157-F5.md` and
  `X159-F4.md` show why rounded factors and ambiguous generated names need separate checks.
- `CLAUDE.md` (Compatibility), `docs/roadmap.md:224–241,363–375`,
  `docs/architecture-invariants.md:174,903–910`, `docs/development/contributing.md:90–100`,
  `testing-strategy.md:216–232` and `method-benchmarking.md:625–646` in that directory
  set the interface, test and evidence rules. Applied `guide/science.md:15–26,58–70` and
  `guide/studies.md:246–267`. No new scientific claim or outside theorem is needed.

## 1. Scope

Restore a one-to-one mapping from fitted coordinates to public names for both continuous-time
results, including restricted means, initial estimates, uncertainty, diagnostics, truth keys,
exports, saved results and plotted selections. Keep the mapping interface. Each name must be
stable across fits with different sets of horizons. Do not merge close times, disambiguate by
position, accept rounded aliases or migrate old objects. Discrete node indices, the observed
event grid, coarsening, nuisance fits, targeting and inference rules stay unchanged.

The row replay at the pinned commit used B5's 2,000 people, seed 51219 and no cross-fitting.
Both switched and influence-curve variance gave 12 of 12 single-time selections matching
their own objects with a ten-second gap and 6 of 12 with a one-second gap. Storage and frame
export fell from 16 to 8 entries including ratios, initial estimates from 12 to 6. Load kept the
loss. The switched matrix had eight targets but only four unique names. Treated relapse at
1,209,600 seconds moved from 0.080032048 to 0.119964236 and its difference from −0.079952750
to −0.120045435. The fit had computed both values correctly.

## 2. Theory

For arm a, cause j and declared time t the result reports the targeted cumulative incidence
F(a,j,t), the treated minus reference difference and, when defined, their ratio. RMTL integrates
the incidence to tau. RMST subtracts the sum of those integrals from tau. Preserve each
coordinate's own influence column, covariance gradient, limits and support. The single-event
survival view complements levels and negates differences with reversed limits. Identification,
censoring assumptions, estimating equations and remainders are unchanged. This reporting step
fits no reduced regression on an estimated index, adds no linear remainder and ships no new
interval. H1/H2 restrictions and new withholding decisions do not arise.

## 3. Code and interfaces

1. Both constructors already normalize to positive, finite, strictly increasing floats
   (`survival/engine.py:847–856`, `survival/longitudinal.py:795–801`). Encode each such time
   with `repr(float(t)).removesuffix(".0")`. The decimal parses to that exact float, so two
   distinct accepted times cannot have the same token. Integer days stay readable.
   Use one private helper in a lightweight shared module, with a local import if needed to
   avoid pulling the estimator into dataset initialization. At `survival/result.py:856–962`
   use it in level, contrast and restricted names. The key encodes the family, ordered arm
   or pair, applicable cause and exact time. Keep the single-cause convention. Build forward
   from these fields. The regex at 824 and reconstruction at 1265–1279 diagnose untargeted
   risks only. Display formatting never determines an index.
2. In `survival/longitudinal.py:571–592,805–812`, immediately after reading regimes,
   check uniqueness of their string labels before choosing even the default reference.
   Raise `MethodConfigurationError` naming the duplicate and requiring distinct labels
   after conversion to strings. Preserve input order. Otherwise the reference permutation
   at `survival/longitudinal_result.py:1040–1044` can drop a regime while the initial slot
   map at 481–488 keeps the last occurrence from `longitudinal.py:2376`.
3. At `survival/result.py:1039–1196` guard generated names before any write to gradients or
   estimates, including the restricted levels and differences. Validate covariance target
   uniqueness too. Apply the same guard in `survival/longitudinal_result.py:1079–1144`
   before storing levels, differences and positive-risk ratios. A shared check at the start
   of each nested build against the output mapping suffices for estimates. For genuine label
   collisions, e.g. arm/cause splits ("a, b", "c") and ("a", "b, c"), raise
   `ValueError` with “Duplicate survival parameter {name!r}. Choose distinct arm and cause
   labels that give unique parameter names.” Allow punctuation when unambiguous. This is
   input validation, with no refusal of a valid close horizon or new capability status.
4. In `survival/result.py:1488–1514` separate support from naming. For risk RR only, if
   one validated arm is `self.arms[0]`, look up exactly the other arm over that reference
   at the validated cause and time regardless of requested order or custom name. Copy
   its support in either direction when present. Never probe the opposite spelling.
   Forward RR keys are unique even allowing for omitted ratios because the stored
   differences check every such inner string. With no entry, two non-reference arms,
   odds or complements, keep the combination of ratio support and both actual inputs.
   Always derive values and uncertainty in requested order. Pair-specific reasons depend
   on followers and visit caps (`survival/longitudinal_result.py:354–362,1060–1077`).
5. Reserve the ordinary spelling for forward risk RR against the reference and stored
   restricted levels and differences. For every other ratio and each reversed restricted
   difference (1946–1963), check the ordinary default on demand against all other
   coordinates of that head at that time. Generate candidates forward with `contrast_name`
   or `restricted_name` across all applicable causes (None for single cause and RMST),
   all ordered pairs of distinct arms and, for restricted heads, every level. Include
   non-reference pairs regardless of positivity. Apply this rule to RR and OR in both
   risk and survival views where defined. Distinct heads and final time tokens cannot
   collide. Compare original fields, keeping both arms separate. Stream the candidates.

   Keep unambiguous punctuation unchanged. On a match to a different coordinate use
   `derived:` followed by the Python repr of (head, first arm, second arm, cause or None,
   exact time token), a tuple of strings or None. The prefix is disjoint from ordinary
   heads and quoted fields preserve delimiters and order. Two colliding derived outputs
   thus both get distinct names. Keep derived outputs outside the stored mapping.
   Explicit ratio names are display text only. Reject a name masking a different stored
   estimate with `ValueError`, allowing the exact forward risk RR its own key.
6. Keep the existing name producers shared by `survival/engine.py:1293–1305,2417,3233`
   (multiplier bands, targeting output, bootstrap draws), `survival/result.py:741–802`
   (bootstrap attachment), `survival/diagnostics.py:598` and
   `survival/longitudinal_diagnostics.py:225`. Check the inverse risk index and derived
   covariance reads at `survival/result.py:1242–1254,1281–1325`, curve and band lookup
   at 1348–1405, contrast and ratio checks at 1407–1520, initial mapping at 1676–1696,
   restricted selection and reversal at 1925–1973. Longitudinal results share these risk
   readers and construct initial keys at `survival/longitudinal_result.py:476–503`.
   Preserve the order of matrix columns, iteration and rows. No serialization change is
   needed at `survival/result.py:1522,2106,2255,2340`,
   `survival/longitudinal_result.py:756,766,987` or `estimators/serialize.py:77–93`.
7. `datasets/exact_times.py:122–203` promises fit keys for arbitrary horizons. Use the same
   exact token in every truth write and read, including death prevention and restricted
   contrasts. Keep the truth calculations independent. Update the study reader in §5.
8. Keep summary and plot text separate from indexing. Use distinguishable time text in
   `_summary/_continuous_survival.py:17–18,126` (also used at
   `_summary/_continuous_longitudinal.py:50`), `plotting/_continuous_curve.py:344,397–422`
   and target labels in `plotting/_continuous.py:134,204,219,351,758,776`. Reuse the
   round-trip token for display there. Replace the first approximate match at
   `plotting/_continuous.py:124–138` with exact equality for overlap. Keep the last-time
   default and existing DataError for an absent time. Calibration's integer index stays
   an index. Do not change numeric plot coordinates.

## 4. Tests

- In `tests/unit/test_continuous_survival.py` reproduce B5 in a self-contained fixture.
  Use all four combinations of spacings 10 and 1 and default switched and explicit
  influence-curve variance. Capture the ordered objects returned by `make_estimate`
  before insertion. Independently enumerate control then treated, relapse then death,
  earlier then later, followed by difference and ratio interleaved per cause and time.
  Use literal expected integer time strings and the declared arm order. Never key the
  oracle by the generated names. Assert each lookup is its own object, including all four
  ratios. Match all 12 unique curve rows by arm, cause, scale and numeric time to their
  own psi, SE, both limits and support, then repeat for each singleton selection.
  Check the nonzero first relapse difference against the two captured levels. Require
  earlier treated relapse near .08 and later near .12. Avoid last-digit pins.
- Check all 16 frame and dict entries, 12 initial values against the record and every
  loaded key and value after save/load, including singleton curves. Confirm eight distinct
  switched targets in array order, one-hot risk gradients, signed differences and derived
  contrast variance. Test same-time ratios and rejection across times. The old formatter
  fails even if the two estimates have equal support. Use the continuation counts
  (3,3,1,3) versus (2,2,7,3) with two deaths per time per 50 for a default cross-fit
  witness requiring negative then positive relapse differences and corresponding CIs.
- Add focused tests in the existing continuous survival functionals, bootstrap and
  continuous longitudinal modules. Exercise adjacent tau on both arms and directions,
  RMTL and RMST against their own built values, single-cause survival signs and limits,
  longitudinal levels, ratios, differences, initial values and bands. Use distinct
  synthetic per-key bootstrap draws and verify attachment and band endpoints. Check
  multiplier coverage of exactly the curve names. Force duplicate names in both builders
  and assert the guard fires. Include a real delimiter collision and an unambiguous control.
- Reject `{1: 0, "1": 1, "z": 0}` at construction with default reference and with
  reference "z". For three unique regimes and a non-first reference, give the record
  unequal initial risks. Check every level and signed initial difference by original
  slot, result order and targeted values after permutation.
- With reference "a" and regimes "b vs a" and "a vs b", use distinct positive risks and
  different follower or cap reasons. Check both orders of each risk RR with default and
  custom names against the correct stored support including its reason and the requested
  quotient. The reverse of the first must have a distinct name from the forward second.
  Assert the latter still resolves to its own object. Reject a masking custom name.
  Repeat with an unrelated reference "z" added so both colliding pairs are derived.
  Check distinct labels and combined input support, including OR and survival views.
  With reference "a" and other arms "b", "b vs a" and "a vs a", the non-reference
  ratio of "b" over "a vs a" spells like the stored "b vs a" over "a". Verify the
  non-reference fallback even with a custom label and a distinct stored reason.
- For binary arms "a" and "a vs a", check both ratio orders and both RMTL and RMST
  differences at a targeted tau. Require distinct names, nonzero opposite differences,
  negated influence, reflected limits and identical support. Include a punctuation
  control with no collision and assert the ordinary literal names.
- Test adjacent representable floats, a small exponent, ordinary integer and fractional
  days, and an untargeted neighbor. Assert token round trips and stable single-fit names.
  In `tests/unit/test_datasets_exact_times.py` compare both close horizons with separate
  singleton truths, all 34 two-cause entries with both restrictions and eight single-cause
  entries without restrictions. Assert exact keys independently of the shared formatter.
  Include the study join (§5) and rendering checks (§6).

## 5. Studies

No new study or rerun, zero CPU-hours. This is a deterministic association error.
The study grid in `docs/technical-reference/method-evidence/validation-grid.md` includes
continuous survival, causes, functionals, variance, early intervals, bootstrap, longitudinal,
refutation and calibration. Under `tests/studies/`, the fixed grids in
`continuous_survival_law.py:58`, `continuous_survival_causes_law.py:202–203`,
`continuous_survival_variance_law.py:184`, `continuous_survival_early_interval_law.py:327–331`,
`continuous_survival_functionals_law.py:33–35` and `continuous_time_longitudinal_law.py:93`
have distinct short decimals or integer days. Their keys stay identical. Bootstrap and
refutation reuse the survival law, as do the weight and learner checks
(`_inverse_weight_families_laws.py:54`, `_learner_assessment_families_laws.py:512`).
Longitudinal calibration uses day 20 (`longitudinal_calibration.py:162`).

One join needs a code change. `survival_calibration_continuous.py:173–184,351–353,736–760`
fits law C at 1.295446. The published study ID ends in 1.29545. Keep that record ID for
the scenario, truth map and output row. Use `contrast_name("ate_regimen", "1", "0", None,
TARGET_TIME[scenario])` for the fitted and initial estimate reads only. The local study
delegates to this reader (`survival_calibration_local.py:295,652–660`). Both fit a single
time. The same numeric column, truth, seed and artifact schema survive. Add a unit test in
`test_survival_calibration_continuous_design.py` alongside the record pin at 560, with a
stub fit exposing only the exact key, distinct initial and targeted values, and the unchanged
output ID. Exercise the local delegate too. Do not rewrite manifests, pins or evidence.
No calibration claim, controls, comparator, replication sizing or red-cell rule changes.
If any actual study input or verdict can move, stop for design review before a run.

## 6. Plots and assessment

Draw the public continuous curve via `plotting/_curves.py:447` and check the two distinct
x values, plotted y values, tick labels and support notes against the captured rows.
`plotting/_continuous_curve.py:49–128` joins causes and bands by parameter and reads
restricted means through the result. Test overlap at the second of two close times with
distinct retention columns and reject an absent neighbor. Check summary text and weight
and calibration time labels. Run targeted existing assessment and refutation tests,
including E-value selection (`sensitivity/evalue.py:653` reads the risk index), and
verify a mixed-time pair cannot pass. Refits consume the same names. Other operations
read the same records, arrays or existing capability checks. There is no new result class,
method, engine, option, family, estimand, support key, refusal route, KINDS entry or
matrix exemption. Existing matrix coverage is at `tests/unit/test_plotting_result_matrix.py:466–478`.

## 7. Documentation

Update `docs/technical-reference/continuous-time-survival.md:29–30,565` and
`continuous-time-longitudinal.md:3–11` in that directory, both result docstrings and the
truth helper docstring. Show how to select by numeric time and reuse the returned
`parameter` for direct lookup, with 1209600 and 1209601 as the example. Explain label
uniqueness after string conversion, exact overlap selection and when derived ratios or
reversed restricted differences receive distinct labels. Document the custom name guard
and which names index stored estimates. Check `docs/api/datasets.md` and the plotting API
through docs impact. No X184 entry exists in the pinned public roadmap.

## 8. Order and dependencies

No row dependency. Land and independently review this revision. Pin failing witnesses,
fix construction and matching consumers together, then verify selection, exports,
plots and study joins. Run targeted pytest modules and selectors above, Ruff, mypy, prose,
docs impact and docs build. Leave the full suite to CI. Review the implementation and
remediate before opening the library PR for merge. No shared exemptions or lower floors.

## 9. Open questions

None. Use exact round-trip names consistently across fits and preserve the separate study
record identifier.

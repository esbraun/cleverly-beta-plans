# X163 findings review (LTMLE end-of-study, regimes, MSMs, panel ingestion)

Reviewer run at cleverly-tmle `7fec4e78`, venv `.venv`, cwd the clone. Every claim below was rerun; the
scripts are in `/tmp/x163review/` (q1 to q15).

## Verdicts on the filed findings

### X163-F1 (major): string or categorical covariate crashes every longitudinal fit. CONFIRMED, severity right, with two corrections

- Rerun `p05_edges.py`: `object` string covariate gives `ValueError: could not convert string to float: 'hi'`.
  A pandas `category` gives `ValueError: Cannot cast str dtype to float64`. Both are raw narwhals
  errors with no column name. The point container on the same columns fits.
- More inputs that crash (q11, q4): pandas `string` and `string[pyarrow]` covariates, and
  `from_long_panel` with a string column in `baseline=` or in `time_varying=`.
- Whether the docs require numeric covariates: no. A grep of `docs/user-guide/longitudinal*.md`,
  `docs/technical-reference/longitudinal-tmle.md` and `src/cleverly/longitudinal/*.py` finds no
  statement that longitudinal covariates must be numeric. The only related text is
  `longitudinal-estimators.md:373`, which is about the g-formula's `covariate_types=` for
  time-varying columns. So nothing lowers this to a docs issue. It is a crash on a likely input
  (a segment or region column in customer data, which the long-panel docs describe). Major fits
  the table.
- Point encoding: confirmed. The `CausalData.from_frame` docstring at `causal_data.py:490-492`
  says "Non-numeric covariate columns are one-hot encoded with the first (sorted) level dropped",
  and `_encode_covariates` at `:2855` does it.
- Citation fix: F1 cites `docs/user-guide/data-design.md` as the promise. That page says nothing
  about encoding. The promise is the `CausalData.from_frame` docstring (above), plus the
  sibling-consistency expectation.
- Amendment (q11, q12): a pandas `Categorical` with **integer** categories does not crash. It is
  silently read as its numeric codes. `pd.Categorical([10..50])` gives the same estimate as float
  codes (0.390363) and a different one from explicit dummies (0.392435). History names stay
  `('W1','W2','R')`. The point container one-hot encodes a categorical dtype. The F1 fix has to
  key on the dtype (categorical counts as non-numeric, as narwhals `is_numeric()` reads it), not
  on whether a value can be cast to float. Otherwise the silent case survives the fix. Add this
  to F1's repro and fix direction rather than filing it separately. On its own it would be minor:
  a sibling inconsistency, with no change of estimand under a flexible learner.
- The other direction is a minor inconsistency, for X147 rather than X163. An `object` column
  holding floats fits in LTMLE, but the point study refuses it ("covariate 'X' has 1775 levels").

### X163-F2 (minor): a non-string column name is reported as missing. CONFIRMED, minor right

Reran it: `DataError: columns not found in the frame: ['1']; available: [..., 1]`. The error
names a column the frame holds. Minor (an unhelpful error on a likely input) is right.

### X163-F3 (nit): `contrast(names="...")` iterates a string. CONFIRMED, nit right, root cause and owner wrong

- Reran it (q13): `r.contrast("always","never")` and the more realistic
  `r.contrast(fn, "ey_regimen[always]")` both split the string into characters. The KeyError
  lists the valid names, so nit is fair.
- The root cause is not in `longitudinal/estimator.py`. It is the shared
  `select_estimates` (`src/cleverly/inference/results.py:93`, `tuple(names)`).
  `TMLEResult.contrast(fn, "ate")` fails the same way (q14: `unknown parameter(s) ['a','t','e']`).
  So do `covariance(names="...")` and every other caller of `smooth_contrast`: mediation, survival,
  blip, structural, atmle. Re-home the finding, or cross-reference it, to the row that owns
  `inference/results.py`, so that it is fixed once for every result family.

## Coverage issues

1. **Perfect separation: the verdict rests on a false premise. Should be a finding of this row.**
   Coverage says the regularised learner hides the violation ("fitted g stays above 0.14, max
   weight 7") and that the library cannot see it. q6 refutes this. With `A1 = (W1 > 0)`, the
   default `LogisticRegression` reaches coefficient 10.9 and fitted P(A1=1) from 1.9e-16 to 1.0.
   The weights are small only because the summary and the truncation warning read **followers'**
   weights. A follower always received the arm it was likely to get. The units where g(plan arm)
   is about 0 are non-followers and are never scored. The library has those probabilities. The
   `PositivityWarning` in `estimator.py:~10109` reads only scored rows. Results:
   - Two-node fit (G01/G02): ATE 0.167 in sample and 0.179 cross-fitted, SE about 0.018, label
     `supported`, **zero warnings**. The estimand is not identified; the number is an
     outcome-model extrapolation.
   - Point TMLE on the same node and data (q7) warns: "69.6% of units have an estimated treatment
     probability outside the truncation bounds". One-node LTMLE on the same data: no warning.

   Proposed **X163-F4**: minor by the letter of the table (class correctness/diagnostic: the
   sibling warns, LTMLE is silent, and C3 names perfect separation). There is a case for major: a
   `supported` estimate of a non-identified quantity with no signal, on the default path. The fix
   is a node-level positivity check of g(plan arm | H_t) over every at-risk unit, as the point
   family does. Routing it to X177 is fine only if X177 files it. As written, "not filed" leaves
   it unowned.
2. **One extreme weight: the routing reason is wrong.** Coverage says the issue is not filed
   because "the plug-in variance and the label rule are shared with point fits". q8 shows they are
   not:
   - At Kish n of 1.4 and 1.0, the point TMLE does not return an SE. It crashes with a raw
     `ValueError: g_bounds='auto' needs at least 3 observations`. That is a separate point issue,
     a leaky error, for X151 or X147.
   - LTMLE (one node) returns SE 0.0008 at Kish 1.0. The two-node G03 fit in p05 returns SE
     0.0015 labelled `supported`, though `WeightingWarning` and `SparseInfluenceWarning` fire.

   The LTMLE variance path is its own code. Either file it here (minor, since warnings fire), or
   confirm that X151 filed both behaviours. "Reported" is not a disposition.
3. **"n below the fold count: pass, DataError" is mis-evidenced.** The probe used n=5 with
   `n_folds=2`. That hits the n>=10 minimum, not n < n_folds. q15 shows the real behaviour:
   n=200 with `n_folds=250` warns ("reducing n_folds from 250 to 200") and fits leave-one-out.
   n=12 with `n_folds=20` refuses because no unit follows the regimen in a fold. The behaviour is
   acceptable, but the coverage line should say "warns and reduces", with the right probe.
4. **`g_bounds` raised to 0.2 reads supported, routed to X182:** acceptable, because the point
   family keys it the same way.
5. **Unverified passes.** None of the pass verdicts I reran failed: string and boolean treatment
   labels, polars and Arrow inputs, the long-panel refusals, `to_frame`, the median rule. The
   inventory row P20 still says "pending" for jackknife, known mechanisms and Markov order, while
   coverage marks them pass via p13. Make the two files consistent.

## Extra surface I checked (no defect unless stated)

- **3-arm string treatment, 3 regimens, non-first reference, cross-fitted** (q1): estimates and
  contrasts are consistent. The label is `supported` through G08 (3,3 levels, complete). The
  summary's "followed" counts match a count by hand (q5: 868, 641 and 302 exactly). Dynamic rules
  that return string labels work.
- **Rule outputs** (q3): bool, int and numpy outputs agree. Wrong length, a scalar, NaN, an
  unobserved level, a string '1' on a float column, 0.5 and an unknown reference are all refused
  clearly. The unknown reference raises `KeyError`, not `DataError` (nit).
- **Labels** (q3): a regimen label containing `" vs "` gives `ate_regimen[a vs b vs never]`,
  which reads as ambiguous. Nit, not filed. Names are built from the index, never parsed, so no
  lookup breaks.
- **Long panel** (q2, q4): dates, timezone-aware dates (the zone is dropped from
  `decision_times`, cosmetic), timedeltas, negative times, and string times with `times=` all
  work. Missing time or unit, mixed-type ids, gaps and non-sortable labels are refused as
  documented.
- **`repeats>1`** (q10): the reported psi and SE equal median(psi_r) and
  sqrt(median(var_r + (psi_r - med)^2)) exactly, at R=3 and R=4. The R=4 odds ratio is the
  geometric mean of the two central draws, which is the median on the log inference scale, as the
  docstring states. Bootstrap columns appear in `to_frame`.
- **Panel ingestion scale** (q9, information only): `from_long_panel` takes 3.5 s at 20k x 5 and
  22 s at 100k x 5, with 50 baseline and 50 time-varying columns, roughly linear.
  `to_long_panel` takes 3.8 s. Peak RSS is 2.46 GB for a 420 MB frame. Below every threshold.

## Summary

- F1: confirmed, major. Fix its promise citation, and extend the repro and fix to string dtypes
  and to the silent integer-categorical case.
- F2: confirmed, minor.
- F3: confirmed, nit. Its root cause is the shared `inference/results.py:93`; re-home it.
- New: X163-F4, perfect separation silent under `supported` while the point family warns (minor,
  arguably major). The extreme-weight routing claim is false: either file it here or make sure
  X151 owns it. The point crash at Kish n < 3 is a separate point issue to report.

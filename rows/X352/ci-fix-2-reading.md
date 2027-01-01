VERDICT: clear — 0 blockers, 0 majors, 1 minor

Minor — tests/unit/test_mediation_static_design.py:1709-1710 accepts widening on the wrong side.
The width check passed all six upper-only mutations, even with the lower limit fixed at its old value.
Keep the width check and add this line for the six fixed draws, which all have negative acceleration.

```python
assert refit.loc[indirect, ["ci_lower", "ci_upper"]].mean() < refit.at[indirect, "estimate"]
```

1. Both mediation-incremental rows matched byte for byte after redirecting write_screen to scratch.
   tests/canonical/interval-audit-screen.csv:168 — independently comparing logit distances gave 59 candidates,
   59 moved, no floor or band crossings by exact 99% coverage intervals, no flips or joint controls.
   The largest change was mediation_robustness/S_q1+h1__de_x2, from 3,559 to 3,819 of 4,400 (0.059091).
   tests/canonical/asymmetric-audit-screen.csv:168 — current bypasses counting at tests/studies/evidence/asymmetric_audit.py:1228-1239.
   All zero and blank fields follow from that exemption. tests/canonical/mediation_incremental/manifest.json:9-10
   confirms the clean 5047b1ab run. The X352 label is declared metadata and cannot be inferred from replicates.

2. On S/iie and S0/nie replicates 0–2, the patched test rejected each separate +0.001 change to another
   lower limit, the indirect estimate or its SE, and restoration of the committed symmetric interval (6/6 each).
   It also accepted reversed skew and symmetric t limits (6/6 each). The added line passed all six clean draws
   and rejected all 42 mutations with the existing checks. It checks direction only. All 12 clean endpoints
   matched the formula in tests/unit/test_skew_interval.py:46-69, which tests both signs on synthetic curves.
   Estimate and SE alone omit the curve’s degrees of freedom and acceleration. tests/unit/test_policy_ratio_interval.py:189-198
   checks scale and containment for iie, leaving the direction on these study rows worth checking here.

3. Yes. tests/studies/evidence/asymmetric_audit.py:164-168,228 dates “shipped” to the original interval rules.
   Static remains current for that audit. tests/canonical/recorded-before.md:263 matches the static manifest digest,
   names X352’s indirect limits and records unchanged verdicts after refitting the affected draws.

4. Static passed 144 selected cases. Interval had 16 passes, 259 failures and 12 setup errors. Asymmetric had
   42 passes and 4 failures. Both mediation screen tests passed. All 275 failures and errors were checkout gaps,
   with 258 explicit refusals and 17 missing-file errors across five paths marked S. Full-checkout results remain unverified.
   Five cases were excluded to avoid other registered draws, including the pilot rung. Only the six permitted keys were refitted.

Commands and last lines

- `git rev-parse HEAD` → f4b8a40a29f69c95f28249d14ceddbcd89634284
- `python -c "import cleverly; print(cleverly.__file__)"` → src/cleverly/__init__.py
- From tmle with E pointing to plans’ `rows/X352/evidence/ci-fix-2`, `python $E/screens.py` → both exact 59 59 0.059091 crossings 0 flips 0
- `python $E/faults.py` → symmetric_t passes patched / added 6 0
- `$T = 'tests/unit/test_interval_audit.py','tests/unit/test_asymmetric_audit.py','tests/unit/test_mediation_static_design.py'`
- `python -m pytest -q -n 2 -p no:cacheprovider --collect-only --basetemp=../tmp/x352r2c1 @T` → 482 tests collected in 33.12s
- `python -m pytest -q -n 2 -p no:cacheprovider --basetemp=../tmp/x352r2t1 --tb=line @T -k 'not stratified_scan and not necessity_control_survives and not every_property_group_fits and not witness_draw_writes and not engine_pilot_fits'` → 263 failed, 202 passed, 6 warnings, 12 errors in 155.13s
- `python -m pytest -q -n 2 -p no:cacheprovider --basetemp=../tmp/x352r2a1 --tb=short -rA tests/unit/test_interval_audit.py tests/unit/test_asymmetric_audit.py -k 'not stratified_scan and not necessity_control_survives'` → 263 failed, 58 passed, 6 warnings, 12 errors in 90.97s
- `git ls-files -t -- tests/canonical/tmle3_stratified/interval-audit.parquet` → S tests/canonical/tmle3_stratified/interval-audit.parquet
- In plans, `python tools/plans_check.py` → plans-check: 0 error(s), 5 warning(s) (pre-existing archive references)

Added when the reading was checked (same minor, counts unchanged)

- The width check at lines 1709-1710 has no tolerance. With the skew rule switched off in the library, the
  refitted symmetric interval is wider than the committed one by 2e-17 to 6e-17 on 3 of the 6 draws and passes there.
  Each law still fails on another draw, by rounding alone. A tolerance on both checks settles it:

```python
assert width[0][indirect] > (1 + 1e-6) * width[1][indirect]
lower, upper = refit.loc[indirect, ["ci_lower", "ci_upper"]]
centre = refit.at[indirect, "estimate"]
assert centre - lower > (1 + 1e-6) * (upper - centre)
```

- On the six clean draws the width ratio is 1.027 to 1.570 and the ratio of the two arms 1.042 to 1.394.

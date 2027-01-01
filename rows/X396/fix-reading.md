VERDICT: clear — 0 blockers, 0 majors, 0 minors
No finding in a78ef735 against b825d47a. No fix needed.

**1. Weighted credit** — `tests/unit/test_hidden_flag.py:472–493`
From plan §2, W = 2+3+5+1 = 11. Rows 2 and 3 establish shared followers but have zero gap, so both loads of 9 drop out.
Rows 0 and 1 each have unit absolute gap at both levels. Level 0 has no followers, so with z = 1.959963985 its contribution U = [5/(11z)]² = .0537846635593.
Level 1 has two zeros. The heavier prefix gives 3×.975 = 2.925, below 5(1−√.025) = 4.20943 for both. Tied predictions keep both.
Thus F = [5(1−√.025)/(11z)]² = .0381210761450. Credit = [(.5)²+(−1.5)²]/121 = 2.5/121.
U + max(0,F−credit) = **.0712445826795** in either order. The loads are synthetic inputs to the credit calculation.
At (2,2) credit is 52/121 > F. `np.inf` in the expectation stands for saturation only. It checks the group floor and preserves U, without testing infinite inputs or zero mechanism probability (all .5).

I changed `src/cleverly/inference/_hidden.py:324–346` in memory and compared the new test with earlier cases across the three files.

| Change | New | Earlier |
| --- | --- | --- |
| Omit weights, .3125/121 | Yes | None |
| Use weights once, .875/121 | Yes | None |
| Square the weighted sum, 1/121 | Yes | Only `test_hidden_variance_refits.py:315,388`, both reduced forms and stochastic replay |
| Reverse both policies | No | None. The groups exchange signs and the squared difference is invariant. |
| Swap only cut owners | No, identical orders | Same refit cases as for the pooled sum |

Only the two weight faults escaped all earlier checks and failed the new one. Weighted replay excludes treated followers in the differing rows (`test_hidden_variance_refits.py:424–428`).
Reversing stored contrast records instead fails `test_adaptive_iptw_repeats.py:889` at five repeats. Removing the floor fails both new and earlier tests.

**2. Leverage** — `src/cleverly/inference/results.py:891–910` is true. For `_paf(True, 3)` in `tests/unit/test_policy_ratio_interval.py:77`, take PAR.
In units of 10⁻⁶, base B = 1.342690051, complete median C = 1.820135734 and multiplier m = 1.000945152.
Stored and one-name variance = C+(m−1)B = 1.821404781 (`influence.py:5067–5071`). Here the unscaled joint diagonal also equals C.
Public `covariance(["par","paf"])` gives mC = 1.821856039 for PAR. Both direct and repeated identity bands use the stored SE for width (`multiplier.py:1829,2015`).
`src/cleverly/estimators/base.py:1133–1142` and `docs/technical-reference/inference.md:2040–2052` warn of selection differences. The latter separates bands from covariance and explains base scaling at 315–318. Neither spells out mC versus C+(m−1)B there.

**3. Slopes** — `results.py:1355,1461,1595` covers the sole caller. Both gradient paths in `delta.py:866–899` return a float64 vector. Integer indexing works for either declared type.
`python -m mypy --follow-imports=skip --cache-dir=nul src/cleverly/inference/results.py` on each tree ended with `Found 11 errors in 1 file (checked 1 source file)`.
Same nine unused ignores and two missing annotations (values, vector) after line shifts. Skipping imports masks the original argument error, so this cannot verify full mypy.

`python rows/X396/evidence/fix-reading/read.py` gave `control failed []` and ended with `reversed stored pair failed 5 889` as intended.
Verified `cleverly.__file__` in both trees. Called 13 selected test cases directly with in-memory faults. No full suite or registered draws. No missing study file affected these checks.
`python tools/plans_check.py` ended with `plans-check: 0 error(s), 5 warning(s)`. All five concern missing archive commits.

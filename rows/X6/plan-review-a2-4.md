# X6 (a2) plan review 4

**Verdict: implement.** Fold the three minor fixes and the nit below into rev 5 or into PR A2's
declaration. None of them changes a gate's verdict on the committed fits.

Plan read: `rows/X6/plan-a2.md` rev 4 at plans `c075bff` (diff against rev 3 at `64e9ef4`). Code
read at cleverly-tmle `3950cfd5`. This is a narrow repeat review. It checks findings 1 to 7 of
`plan-review-a2-3.md` and the edited text (Summary, 2.2, section 0, 3.1 Setting and test object,
4.2). Unchanged sections were not re-reviewed.

Counts: 0 blocker, 0 major, 3 minor, 1 nit.

Every number was reproduced by running `exploratory/a2/review2/c1.py` and then
`exploratory/a2/review3/c4.py` unchanged, with seed 7 and B = 300. The two extra computations
below (binomial power at 0.986 and 0.988, and the t's mean $q/z$ by cell and quartile) were
one-off commands on the same `d.parquet`. Their outputs are quoted here, and the scratch
directory has been deleted.

## Previous findings

| finding | status | note |
| --- | --- | --- |
| 1 (major, time-indexed comparator) | fixed | The Summary now claims "beats a constant widening". 2.2 and the Summary quote the per-quartile factor's gain over global, 0.0009 (0.0003, 0.0013), and the t's gain beyond time, 0.0008 (0.0001, 0.0014). Both reproduce. 4.2 drops "early-only widening cannot pass". Two wordings overstate how far the per-quartile factor falls short (new findings 2 and 3) |
| 2 (major, harm control power) | fixed | The control is pegged at 0.99. Power 0.92 at 2,000 reproduces (0.9875: 0.93 at 4,000; 0.985: 0.91 at 10,000). The 1.10 control is now called an instrument check, and 0.0147 against 0.0063 reproduces. The review's other request, to compute power at the run's coverage bound rather than at the pilot's point estimate, was not adopted (new finding 1) |
| 3 (minor, placebo) | fixed | All-row numbers: placebo 0.0075, comparator 0.0076, t 0.0059, and $E(\text{placebo}) - E(t)$ = 0.0016 (0.0009, 0.0022). All reproduce. The powered half has been added, and "power" is now defined only for controls that must fire. No finding |
| 4 (minor, median quartile) | fixed | Median quartile 0.0014 (0.0002, 0.0019) reproduces. First quartile 0.0008 (−0.0004, 0.0021) is unresolved, as "so does a constant" says. The citation is now `review3/c4.py`, which exists in `exploratory/a2/`. The upper quartile, 0.0001 (−0.0004, 0.0010), is not mentioned. That omission is harmless. No finding |
| 5 (minor, flag by target) | fixed | `build` (`survival/result.py:1028`) takes `q`. Risks and differences pass `k < K`, and the `restricted` loop passes `q = K + r` (1104-1105). So "$q < K$" separates them. The stored ratio is `q = k < K` with scale `"ratio"`, and the plan excludes it by name. `_ratio` calls `_derive` at 1442, and both return paths (1450 stored rr, 1458) come after it, so clearing after `_derive` covers both. `rmtl()` and `rmst()` return the stored estimate or the negation through `_restricted` (1851-1896). Clearing there is redundant given `build`, but harmless. The negation (1884-1896) is where the plan says. No finding |
| 6 (minor, 0.929 to 0.940) | partly | The comparator range reads 0.929 to 0.940, which is correct. The t's range still reads "0.943 to 0.954", and V3 is 0.9546 (nit 4) |
| 7 (nit, citations) | fixed | Section 0: `make_estimate` def 2802, `median_estimates` def 3248. 3094 and 3395 are lines inside the `ParameterEstimate(` calls that open at 3074 and 3377, which is close enough. `WaldTest(` is at 1897-1907. No finding |

## New findings

### 1 (minor). The harm control's power is quoted at the pilot's point estimate, and 0.99 is not robust to pilot error at 2,000 to 4,000 fits

**Evidence.** The control is set so that the *pilot's* coverage is 0.99. At 1,000 fits that
coverage has an SE of about 0.003. Exact binomial power, where the control fires when the 99%
lower bound is above 0.98:

| true coverage | 2,000 | 3,000 | 4,000 |
| --- | ---: | ---: | ---: |
| 0.990 | 0.92 | — | 1.00 |
| 0.988 | 0.70 | 0.89 | 0.96 |
| 0.986 | 0.40 | 0.60 | 0.73 |

Review 3 said 0.99 "stays robust to a pilot error of ±0.004 at 4,000 or more". At 0.986 that
does not hold (0.73). The failure is safe, because a control that does not fire voids the run.
It can, though, void a run of 2,000 to 4,000 fits that sized itself on the pilot's 0.92.

**Remediation.** Compute the control's power at a pessimistic run coverage, either the pilot's
one-sided 90% lower bound for the row or a fixed 0.988, and state it. Alternatively, peg the
factor at a pilot coverage of 0.995.

### 2 (minor). 4.2's "a factor per quartile can come close" understates it: it would pass the clause

**Evidence.** On the committed fits, $E(\text{comparator}) - E(\text{per-quartile})$ = 0.0009,
99% (0.0003, 0.0013). Its lower bound is above 0, so the per-quartile factor passes the
comparator clause, as the t does (`c4.py`). The plan's claim is scoped correctly ("beats a
constant widening"). The sentence describing the gate is not.

**Remediation.** Write: "A factor per quartile of the same width would also pass it (0.0009,
0.0003 to 0.0013 on the committed fits). The t's gain over that factor is reported (4.1), not
gated, because the factor is not a rule a user can apply."

### 3 (minor). "Most of that gain" is about half

**Evidence.** Against the width-matched global factor, the per-quartile factor recovers 0.0009
of the t's 0.0017 (53%). The t's remainder beyond time is 0.0008. The Summary says "gets most of
it" and calls the remainder "small". 2.2 says "most of the t's gain". The two parts are nearly
equal, and their intervals overlap.

**Remediation.** Write "about half of it" in the Summary and in 2.2, and drop "small".

### 4 (nit). The t's range at treated cause 2 is 0.943 to 0.955

2.2 still reads "0.943 to 0.954". V3 is 0.9546, and review 3's finding 6 asked for 0.955.

## Checks with no finding

- **Law dependence of the per-quartile factor.** This supports the Summary's reason that a factor
  per quartile "depends on the law". The t's own mean $q/z$ by cell (first, median, upper
  quartile) is V1 1.064/1.034/1.022, V3 1.080/1.042/1.029, V4 1.048/1.023/1.016 and
  V7 1.053/1.027/1.019, a spread of 0.032 at the first quartile.
- **4.2 benefit against the comparator:** a constant of the same width is the comparator itself,
  so "spread evenly cannot pass it" holds trivially. The clause's power (0.76 at 2,000 and 0.99
  at 4,000) is unchanged from review 3, and 4.4 sizes the run on it.
- **Placebo control, powered half:** its effect, 0.0016, is the same size as the comparator
  clause's 0.0017. 4.4's rule, that each control reaches 0.90, sizes it the same way.
- **The "Controls" preamble:** power is now required only of controls that must fire. That fixes
  the undefined power of the must-fail half.

## Remediation (rev 5)

| finding | adopted? | note |
| --- | --- | --- |
| minor 1 | adopted | harm control pegged at 0.995, power at the pilot's lower 90% bound |
| minor 2 | adopted | 4.2 says the per-quartile factor would pass |
| minor 3 | adopted | "about half" in the Summary and 2.2; law dependence 1.048 to 1.080 quoted |
| nit | adopted | both readings of treated cause 2 named |

# X6 (a2) plan review 2

**Verdict: amend then implement.**

Plan read: `rows/X6/plan-a2.md` rev 2 at plans `06c4137` (diff against rev 1 at `a0a8d32`). Code
read at cleverly-tmle `3950cfd5`. Exploratory output read: `explore7.py` and `explore7.out`.

Counts: 1 blocker, 3 major, 5 minor, 1 nit.

Scratch checks are in `/tmp/claude-0/a2-review2/`: `c1.py` (run it first; it writes `d.parquet`),
`c2.py`, `c3.py`. They read `variance-rows.csv.gz` with the venv's python, drop V2, set
$S = \max(\mathrm{IC},\mathrm{PV})$ when $r > 0.125$, and use `explore7.py`'s coverage rule
(logit for a level, identity for a difference) with ν = max(2/r², 5). Each row is a scenario,
estimand and quartile flag (24 first-quartile, 48 later rows). Paired bootstraps resample
replicates within a scenario, with all rows of a replicate kept together.

## Previous findings

| finding | status | note |
| --- | --- | --- |
| B1 | partly | Rev 2 declares a comparator and a family-level clause, but the comparator is width-matched over a different family from the one the clause reads. See N1 |
| M1 | fixed | 2.1, 2.3, Summary and 7 drop the mechanism and state the IC path's 13/24. No finding |
| M2 | partly | The coverage control is aimed at the coverage clause (fixed). The harm control is powered (fixed, but see N9). The comparator control cannot fail. See N2 |
| M3 | fixed | 4.3 declares 0.25 and no lower, conservative rows count as failing, red cells gate nothing |
| M4 | fixed | 3.2 and row 1 of 5 freeze the floors |
| M5 | partly | Both screens are listed, and concrete and refuter-calibration are resolved. The screens' bootstrap rows have no df to read. See N6 |
| M6 | partly | The propagation rule is stated, but it misses the default path's rebuild in `_derive`, and one cited site is not a combinator. See N3 |
| M7 | partly | Ratios and restricted means are read and have their own clause, but the restricted means have no first-quartile rows, and the clause has no margin or power. See N4 |
| m1 | partly | The estimate-side sites are listed. The test-side sites read a `WaldTest`, which has no flag. See N7 |
| m2 | fixed | 13% to 23% (`check4.py`) |
| m3 | fixed | No finding |
| m4 | fixed | The 3.4 table matches the code readings of review 1 |
| m5 | fixed | The nuisance and remainder statements are present. The design review checks that the laws are held |

## New findings

### N1 (blocker). The comparator is width-matched over all rows, but the benefit clause reads only the first quartile, so the clause rewards width there

**Evidence.**

- 4.1 fixes the comparator at "the t's mean critical value over the gated cells' fits". 4.2's
  benefit clause reads $E$ over "the first-quartile risks and differences" only. On the committed
  fits the t's mean $q/z$ is **1.038 over all rows**, **1.061 at the first quartile** and 1.026
  later (`c1.py`). The plan's own comparator, "global 1.038 (the t's mean critical value)" in 2.2,
  is the all-row value. At the rows the clause reads, the t is therefore 2.2% wider than its
  "width-matched" comparator, and those rows under-cover. The sentence "the comparator has the
  t's mean width" (4.2) is false for that family. This is B1's failure again, at a smaller scale.
- The margin is mostly width (`c1.py`, `c2.py`, paired 99% at 6,000 fits per cell):

  | comparator on the first-quartile family | $E(\text{comp}) - E(t)$ | 99% |
  | --- | ---: | --- |
  | 1.038 (as declared) | 0.0023 | (0.0012, 0.0031), passes |
  | 1.061 (matched on this family) | 0.0008 | (−0.0003, 0.0021), fails |
  | 1.075 (best single factor here) | 0.0004 | (−0.0007, 0.0023), fails |

  At the matched factor the clause's power at the end of the run is about 0.2 at R = 2,000,
  4,000 and 6,000 (`c2.py`: share 0.16, 0.23, 0.23). So the clause is passable only in the
  mismatched form. Matched, 4.4's rule (power 0.90 at a multiple of 400) cannot be met at any
  affordable size.
- A factor indexed by time alone, with no ν (1.061 at the first quartile, 1.026 later), reaches
  $E$ = 0.0098 at the first quartile, the same as global 1.06 (`c1.py`). Within the first
  quartile, ν's allocation adds 0.0005 to 0.0008. That is not resolvable.
- The allocation the plan claims is real across quartiles, and there the comparator is matched.
  Over all 72 gated rows at the all-row factor, $E(1.038) - E(t)$ = **0.0017, 99% (0.0010,
  0.0022)**. Against the time-indexed factor it is 0.0008, (0.0002, 0.0013) (`c3.py`).
- The same mix-up is in the text. 2.2 says the global factor "of the same mean width reads 0.929
  to 0.931" at treated cause 2, but that factor is matched over all rows and is narrower there.
  The Summary says the best global factor reaches 0.0098 at the first quartile, but 1.07 and 1.08
  reach **0.0095** (`c1.py`; `explore7.py` scanned only 1.038, 1.06, 1.10 and 1.15). See N5.

**Remediation.**

1. Define the comparator and the clause on one family. Recommended: $E$ over every gated risk and
   difference row at all three times, and the comparator's factor equal to the t's mean $q/z$
   over the fits and rows of that same family, on the inference scale. Write in the declaration
   which targets, times and scale enter the mean. On the committed fits this passes at 6,000
   (0.0017, lower bound 0.0010). Size it in the pilot.
2. Add the time-indexed factor (the t's mean $q/z$ per quartile) as a reported comparator. Say in
   2.2 and in the docs that within one quartile the t is indistinguishable from a constant, and
   that its value is allocation across times and laws.
3. Keep "benefit against the shipped interval" on the first-quartile family as the second clause.
4. Correct 2.2 and the Summary (N5).

### N2 (major). The comparator control cannot fail and does not test the separation it names

**Evidence.**

- 4.2 says global 1.10 "must read a larger $E$ than the t over the later rows". On the committed
  fits it reads 0.0147 against 0.0044 (`explore7.out`). Any factor of 1.07 or more over-covers the
  later rows (`c1.py`: 0.0098 at 1.07, 0.0116 at 1.08). The control reads the over-coverage of a
  deliberately wide interval. It says nothing about whether the benefit clause separates
  allocation from width, and no plausible implementation error makes it fail.

**Remediation.** Use a placebo with the t's exact width distribution and no allocation: permute
the fits' critical values $q_\nu$ across the fits and rows of the benefit family, with a fixed
seed. The benefit clause, with the placebo in place of the t, must fail. On the committed fits the
permuted $q$ reads first-quartile $E$ 0.0112 to 0.0116 against the comparator's 0.0113 and the
t's 0.0090 (`c1.py`, three seeds), so it fails as it should. State its power in the pilot.

### N3 (major). The propagation rule misses the default path, and one cited site is not a combinator

**Evidence.**

- Under the default `variance="switched"`, `_derive` does not return `run(...)`. It rebuilds the
  estimate with an explicit `make_estimate(...)` call that names each field it carries
  (`outcome_family=derived.outcome_family`, `reference_df=...`, `range_interval=...`;
  `src/cleverly/survival/result.py:1261-1279`). A new field is dropped there unless that call
  forwards it. 3.1 says the flag is "never" handled in `_derive`. Read literally, `contrast()`,
  `ratio()` and every smooth function on the default path lose the t.
- `influence.py:3094` is inside `make_estimate` (its `ParameterEstimate(...)` call; the function
  starts at 2802). It is not a derived-estimate builder, and it has no inputs to agree on. The
  combinators are `smooth_contrast` (`results.py:668`, construction at 763), `transform_estimate`
  (842/915), `ratio_contrast` (1383/1497) and `median_estimates` (`influence.py:3248`, 3395).
  `_difference_of_means` (`results.py:772-797`) uses `replace` and keeps any field.
- The only propagation test in 6 runs under `variance="influence_curve"`, which is the path that
  does work through `run`. No test covers the default path's `contrast()`. The exact-law test
  reads the stored difference, which `build_estimates` builds directly.

**Remediation.**

1. In 3.1, `make_estimate` gains the keyword. Each combinator passes "all inputs carry it", and
   `_derive`'s rebuild forwards `derived`'s value, as it forwards `outcome_family`. That is
   copying, not setting, so the longitudinal result still never gets the flag.
2. Correct the site list to the functions above.
3. Add a test that `contrast()` and `ratio()` under the default switched variance carry the t,
   with a mutation that drops the forward at `result.py:1261`.

### N4 (major). The ratio and restricted-mean clause can pass on absence of evidence, and the restricted-mean family is empty

**Evidence.**

- 4.1 gives each fit "a restricted horizon at the last target time". The RMST and RMTL then exist
  at the upper quartile only. Yet 4.1 also says each cell reads them "at each of its three
  times". 4.2's restricted-mean clause reads "$E(\text{shipped}) - E(t)$ over their
  first-quartile rows", which is an empty family, so the clause is either undefined or vacuous.
  The t would then ship on `rmst()`/`rmtl()` on the harm clause alone.
- For ratios the clause is non-inferiority with a margin of 0 and no power: it passes whenever
  the paired interval straddles 0, which an underpowered run guarantees. 4.4 sizes the benefit
  clauses and the controls, not this one.

**Remediation.**

1. Either declare restricted horizons at all three target times (and add the cost to 4.4), or
   read the restricted means on the rows they have and say so.
2. Give the clause a declared margin, for example
   $E(t) - E(\text{shipped}) \le 0.005$ at the 99% upper bound, as in the later-row harm part.
   Give it a power from the pilot.
3. If the clause cannot reach that power, keep the normal reference on those targets, which is
   1.1's default.

### N5 (minor). The Summary's "at best 0.0098" is not the best single factor

**Evidence.** `c1.py` scans factors from 1.00 to 1.12 on the first-quartile family: 1.06 gives
0.0098, 1.07 gives 0.0095, 1.08 gives 0.0095 and 1.09 gives 0.0104. The t reads 0.0090. The gap
is not resolved at 6,000 fits per cell (N1 table, 1.075).

**Remediation.** Quote the full scan, or the all-row comparison: t 0.0059 against the best global
0.0075 at 1.03 (`c1.py`, "all E"). Rephrase "beats any single widening factor" as a statement
across quartiles.

### N6 (minor). The screens' two bootstrap rows have nothing to recompute from

**Evidence.**

- Each screen holds a row for `continuous-survival-bootstrap` and `-cross-fitted`
  (`interval-audit-screen.csv` moved groups 8 and 12; the asymmetric screen's are out of scope).
- Their `replicates.parquet` stores no `variance_rel_sd` and no df. The columns are
  `implementation ... std_error, ci_lower, ci_upper, inference_scale, covered, initial_estimate`.
- 5 says the seven rows of each screen recompute "from the regenerated rows ... reading
  `effective_df`", but 5 also says these two studies are not rerun. The fast tier recomputes
  every screen row (`tests/studies/evidence/interval_audit.py` docstring).

**Remediation.** State the rule for those two rows. Either they are screened under the normal
reference with a `SCREEN_REASONS` entry ("Wald rows reported, no curve stored; the gated rows
are bootstrap intervals"), or the screen's t applies only where a row carries `effective_df`.

### N7 (minor). The test-side reporting reads a `WaldTest`, which carries neither the flag nor ν

**Evidence.**

- `_summaries.py:255-260` and `:280-285` key on `test.interval_scale` and `test.reference_df`.
- `_plugin_wald_test` builds the `WaldTest` with `reference_df=self.reference_df`, which is
  `None` here, and `interval_scale=self.interval_scale`, which is `"range_logit"`
  (`influence.py:1893-1903`). `WaldTest.to_dict` emits both (`:616-618`).
- 3.1's "the reporting sites read the flag (or `effective_df` ...)" cannot apply to these sites:
  the test would print "normal" while it inverts a t interval.

**Remediation.** Add a field to `WaldTest` (the df of the t it inverts), and list
`influence.py:1893-1903` and `to_dict` in 3.1. Test the wording in 6.

### N8 (minor). The flag on the stored ratios and restricted means is not conditioned on 4.2

**Evidence.**

- 3.1 sets the flag in `build_estimates` and on the stored-RMST negation
  (`result.py:1884-1896`).
- If ratios or restricted means do not ship, only "`ratio()`, `rmtl()` and `rmst()` clear the
  flag on their output". But the stored `rr_regimen`, `rmtl_regimen` and RMST estimates sit in
  `result.estimates`, and `summary()` and `to_frame()` read them directly.

**Remediation.** Say that `build` sets the flag by scale (level and difference always; ratio and
restricted means only if 4.2 ships them), and that the negation at 1884 copies it from `stored`.

### N9 (minor). The harm control fires trivially, and one coverage-control row is undefined

**Evidence.**

- A fixed $t_3$ widens by $t_{0.975,3}/z = 1.62$, so its coverage is about 0.999 under normality
  (`python -c` in the scratch: miss rate 0.0015). It fires the first harm part at any row, so
  "the size rises until it is not [underpowered]" is vacuous.
- It does not exercise the later-row part ($E(t) - E(\text{shipped}) > 0.005$).
- "The sparsest cause in ... W2" is undefined: W2 changes the hazard's shape and the censoring,
  not one cause's rate.

**Remediation.**

1. Use a control near the margin: a per-row factor that puts the pilot's coverage at about 0.985
   at the named row.
2. Add a later-row control, for example global 1.10, which reads 0.0147 against the shipped
   0.0063 (`explore7.out`), for the 0.005 part.
3. Name W2's control rows.

### N10 (nit). $E$ is non-smooth at rows near 0.95

$|\mathrm{cov} - 0.95|$ has a noise floor of about $0.8\sqrt{0.95\cdot0.05/R}$ at a calibrated
row. A percentile bootstrap of it is biased there. The subsampled mean difference at the matched
factor is 0.0011 at R = 2,000 against 0.0010 at 6,000 (`c2.py`). The bias is small, but say in
the declaration that the pilot's power is computed at the run's R. Alternatively, read squared
error, or the signed shortfall below 0.95 plus the excess above.

## Checks with no finding

- 3.1's estimate-side sites (`effective_df` 1406-1420, `_range_scale` 1442-1465,
  `_interval_limits` 1751-1790, `_plugin_wald_test` 1851-1906, `interval_reference` 2733-2755,
  `to_frame` 2174) are where the plan says, and the changes are implementable there.
- `build_estimates` has one caller (`survival/engine.py:1803`). A continuous fit has no clusters
  (`engine.py:2417-2420`) and no repeats, so `effective_df`'s clustered branch and the median
  combination do not interact with the flag.
- The longitudinal result never calls `build_estimates`, so a copy-only rule keeps it
  bit-identical.
- Records: the eight studies that use `ContinuousSurvivalTMLE` under `tests/studies/` are all in 5
  (`continuous_survival`, `-causes`, `-functionals`, `-variance`, `-concrete`, both bootstrap
  studies, `refuter_calibration_continuous_survival`). Concrete has no screen row. Apart from N6,
  the table is complete.
- Docs (7): `docs_impact` will also list `scope-and-refusals.md` and `validation-methods.md`,
  which mention the estimator. No finding beyond that.

## Remediation (rev 3)

| finding | adopted? | section changed | note |
| --- | --- | --- | --- |
| N1 | adopted | Summary, 2.2, 4.1, 4.2 | comparator's width matched on the clause's own family (every gated risk and difference at all three times); time-indexed comparator reported; first-quartile clause kept against the shipped interval only |
| N2 | adopted | 4.1, 4.2 | permuted-critical-value placebo replaces the factor-1.10 control |
| N3 | adopted | 3.1, 6 | `make_estimate` keyword; combinator site list corrected; `_derive`'s switched rebuild forwards the flag; tests on both variance paths with mutations |
| N4 | adopted | 1.1, 4.1, 4.2, 4.4 | restricted horizons at all three times; functionals clause with margin 0.005 and power 0.90, else normal reference |
| N5 | adopted | Summary, 2.2 | full scan quoted (0.0095 at 1.07-1.08); all-row comparison 0.0059 against 0.0075 |
| N6 | adopted | 5 | screen t applies only where a row carries a df; bootstrap Wald rows keep the normal reference with a `SCREEN_REASONS` entry |
| N7 | adopted | 3.1, 6 | `WaldTest` carries the df |
| N8 | adopted | 3.1, 6 | flag set by scale through `CURVE_T_FUNCTIONALS`; negation copies it |
| N9 | adopted | 4.2 | near-margin harm control; later-row control at 1.10; W1 and W2 control rows named |
| N10 | adopted | 4.2 | powers computed at the run's size |

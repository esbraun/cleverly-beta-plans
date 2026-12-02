# X6 (a2) plan review 3

**Verdict: amend then implement.**

Plan read: `rows/X6/plan-a2.md` rev 3 at plans `64e9ef4` (diff against rev 2 at `06c4137`). Code
read at cleverly-tmle `3950cfd5`. This is a narrow repeat review: findings N1 to N10 of
`plan-review-a2-2.md`, and the sections their fixes touched (Summary, 2.2, 3.1, 4.1, 4.2, 4.4, 5,
6). Unchanged sections were not re-reviewed.

Counts: 0 blocker, 2 major, 4 minor, 1 nit.

Scratch checks are in `/tmp/claude-0/a2-review3/`. `c1.py`, `c2.py` and `c3.py` are copies of
`exploratory/a2/review2/`. `c4.py` is new. Run `c1.py` first, because it writes `d.parquet`, which
`c4.py` reads. All of them read `variance-rows.csv.gz` and drop V2, so each check uses 4 cells ×
18 targets = 72 rows (24 first-quartile rows). In `c4.py` the quartile is the rank of the target
time within a cell. Bootstraps resample replicates within a cell, keeping all rows of a replicate
together, with B = 300.

## Previous findings

| finding | status | note |
| --- | --- | --- |
| N1 | fixed | The comparator is matched on the clause's own family (all 72 rows, t's mean $q/z$ = 1.038). Paired difference 0.0017, 99% (0.0010, 0.0022) (`c3.py`; `c4.py` at another seed gives (0.0008, 0.0023)). On the committed fits the clause has power about 0.76 at 2,000 fits per cell and 0.99 at 4,000 (`c4.py`). The time-indexed comparator is reported, and the first-quartile clause runs against the shipped interval only. The clause's description overstates what it excludes (new finding 1) |
| N2 | fixed | On the clause's family the placebo reads 0.0075 against the comparator's 0.0076. $E(\text{comp}) - E(\text{placebo})$ = 0.0001, 99% (−0.0003, 0.0004), so the placebo fails the clause as required, and the t beats the placebo by 0.0016, (0.0009, 0.0022) (`c4.py`). The numbers quoted in 4.2 are on the wrong family (new finding 3) |
| N3 | fixed | Sites checked: `make_estimate` 2802; `smooth_contrast` 668/763; `transform_estimate` 842/915; `ratio_contrast` 1383/1497; `median_estimates` 3248/3395; `_difference_of_means` 772-797 (`replace`); the rebuild in `_derive` at `result.py:1261-1279` names each field. `_influence_view` (`result.py:814-824`) uses `replace`, so the flag reaches `run(view)` on the switched path. Tests now cover both variance paths, each with a mutation. No finding, apart from the clearing site (new finding 5) |
| N4 | fixed | Restricted horizons at all three times. The `restricted` loop in `build_estimates` (`result.py:1090`) takes several horizons. The functionals clause is non-inferiority with margin 0.005 and power 0.90, and an underpowered run fails safe (normal reference). 4.4 sizes the clause. No finding |
| N5 | fixed | 0.0095 at 1.07 to 1.08, 0.0059 against 0.0075 at 1.03, and the placebo's 0.0112 to 0.0116 all reproduce (`c1.py`). The new sentence "within one quartile" does not hold at the median quartile (new finding 4) |
| N6 | fixed | Each screen has a `SCREEN_REASONS` (`interval_audit.py:473`, `asymmetric_audit.py:230`). The rule "t only where a row carries a df or $r$" is implementable. No finding |
| N7 | fixed | `WaldTest` carries the df, `to_dict` emits it, and `_summaries.py` reads it. The construction is at `influence.py:1897-1907`, not 1893-1903 (nit 7) |
| N8 | partly | The negation copies the flag from `stored`, which is correct. "`build` sets it by scale" cannot separate restricted means from risks, and the site that clears it on `ratio()` is not named (new finding 5) |
| N9 | partly | The W1 and W2 control rows are named, and a later-row control was added. The near-margin harm control at about 0.985 cannot reach power 0.90 at an affordable size, and it is fragile to the pilot's estimate (new finding 2) |
| N10 | fixed | Every power is computed at the run's size. No finding |

## New findings

### 1 (major). The comparator clause does not exclude early-only widening, though 4.2 says it does, and the Summary's "and laws" is not gated

**Evidence.**

- 4.2 says of the comparator clause: "Neither widening alone nor early-only widening matched on
  the same rows can pass it unless the t's allocation is better." It compares the t with one
  global constant. An early-only (time-indexed) widening of the same mean width, with factors
  1.061, 1.031 and 1.021 by quartile, would pass it on the committed fits: $E(\text{global}) -
  E(\text{time-indexed})$ = **0.0009, 99% (0.0003, 0.0013)** (`c4.py`). The time-indexed factor
  reads E = 0.0067 against the global factor's 0.0076.
- The clause can therefore pass on time allocation alone. That is consistent with the claim
  "beats any single widening factor". It does not support the Summary's "its allocation across
  times **and laws**". The part beyond time is t against time-indexed, 0.0008, 99% (0.0001,
  0.0014) (`c3.py`, `c4.py`). It is barely resolved at 6,000 fits per cell, and the study only
  reports it (4.1).

**Remediation.** Either:

- correct the sentence in 4.2 to "a constant widening of the same mean width cannot pass it",
  and write the claim in the Summary, in 2.2 and in the docs as "beats a constant; most of the
  gain is allocation across times, and the remainder over a time-indexed factor is reported"; or
- gate "and laws" with a second clause, $E(\text{time-indexed}) - E(t) > 0$, sized in the pilot.
  On the committed fits its lower bound is 0.0001 at 6,000, so it would likely need a larger run.

The first option is recommended.

### 2 (major). The near-margin harm control needs about 10,000 fits per cell, and its target comes from a 1,000-fit pilot

**Evidence.**

- For the control to fire the first harm part, the 99% lower bound of the coverage of the factor
  must exceed 0.98. With exact binomial power at a true coverage of 0.985 (`c4.py`):
  - power 0.27 at 2,000 fits, 0.53 at 4,000, 0.72 at 6,000 and 0.91 at 10,000;
  - at 0.9875: 0.93 at 4,000;
  - at 0.99: 0.92 at 2,000.

  With "if one falls short, the size rises", this control alone sets the run at about 10,000
  fits per cell. 4.4's estimate of 150 to 300 CPU-h assumes no more than the variance study's
  6,000.
- The factor is fixed so that the *pilot's* coverage is about 0.985. At 1,000 fits that
  coverage has an SE of about 0.004. If the run's true coverage is 0.981, power is near 0 at any
  size. The run is then void because of pilot noise, or the size-raising rule does not terminate.
- The added later-row control (global 1.10) is harmless but vacuous. The later-row part is a
  non-inferiority bound that fails whenever the run is imprecise, so it fires in the fail-safe
  direction regardless of power. Only the first harm part can pass for want of power, and only
  its control matters.

**Remediation.** Peg the control at a pilot coverage of 0.99, which has power 0.92 at 2,000 and
stays robust to a pilot error of ±0.004 at 4,000 or more. Alternatively, fix it at 0.9875 and
state the size it implies. Compute its power at the run's coverage bound, not at the pilot's point
estimate. Drop the 1.10 control, or say that it checks only the wiring.

### 3 (minor). The placebo control quotes numbers from the wrong family, and "power 0.90" is undefined for a control that must fail

**Evidence.**

- 4.2 supports the placebo control with "0.0112 to 0.0116 on the first-quartile family against the
  comparator's 0.0113". The clause it controls now reads all 72 rows. There the placebo reads
  0.0075, the comparator 0.0076 and the t 0.0059 (`c4.py`).
- A control that must *fail* is satisfied by an underpowered run, so "a power of at least 0.90"
  has no meaning for it. The informative and powered statement is that the t beats the placebo:
  0.0016, 99% (0.0009, 0.0022) on the committed fits.

**Remediation.** Quote the numbers for the clause's family, in 4.2 and in 2.2's new paragraph. Add
"$E(\text{placebo}) - E(t)$ lies above 0" as the powered half of the control.

### 4 (minor). "Within one quartile the t is no better than a constant" is false at the median quartile

**Evidence.** Each quartile against a constant at the t's own mean $q/z$ for that quartile
(`c4.py`):

| quartile | $E(\text{const}) - E(t)$ | 99% |
| --- | ---: | --- |
| first | 0.0008 | (−0.0004, 0.0021) |
| median | 0.0014 | (0.0002, 0.0019) |
| upper | 0.0001 | (−0.0004, 0.0010) |

2.2 cites `review2/c1.py` for "within one quartile", but `c1.py` computes this only at the first
quartile.

**Remediation.** Write "at the first and upper quartiles" in the Summary and 2.2, or "at the
first quartile", which is the one `c1.py` checks. Cite `c4.py`'s scan, or a copy of it in
`exploratory/a2/`.

### 5 (minor). "`build` sets it by scale" also sets it on restricted means, and the site that clears it on `ratio()` is unnamed

**Evidence.**

- The restricted means go through `build` with scale `"level"` (`range_interval=True`) and
  `"difference"` (`result.py:1104-1131`), the same scales as the risks. Only the stored ratio has
  its own scale (`"ratio"`). Set by scale, the flag would land on every RMTL and RMST whatever
  `CURVE_T_FUNCTIONALS` says.
- `ratio()` builds through `ratio_contrast`, whose inputs, the risks, carry the flag. Under 3.1's
  copy rule the ratio carries it, and `_derive` forwards it. 3.1 says a derived ratio "clears it
  unless `CURVE_T_FUNCTIONALS`" but names no site. The natural one is `_ratio` after `_derive`
  (`result.py:1442-1450`), not the generic `ratio_contrast`. 6's test with the constant false
  would catch both, so the impact is low.

**Remediation.** Key the setting on the quantity rather than the scale: risks and their
differences always, and the ratio and the `restricted` loop's estimates only under the constant.
Name `_ratio` as the clearing site.

### 6 (minor). 2.2's "global factor of the same mean width reads 0.929 to 0.931" at treated cause 2 is 0.929 to 0.940

**Evidence.** Treated cause 2 at the first quartile, at 1.038 (`c4.py`):

| cell | global 1.038 | t | shipped |
| --- | ---: | ---: | ---: |
| V1 | 0.931 | 0.954 | 0.921 |
| V3 | 0.929 | 0.955 | 0.920 |
| V4 | 0.933 | 0.943 | 0.925 |
| V7 | 0.940 | 0.949 | 0.931 |

The line itself is unchanged, but rev 3 makes 1.038 the declared comparator, so the line now
describes it. The t's range rounds to 0.943 to 0.955, not 0.954 (V3 reads 0.9546).

**Remediation.** Write 0.929 to 0.940 for the comparator, and 0.943 to 0.955 for the t.

### 7 (nit). Stale code citations

- Section 0 still lists "the derived-estimate builders 3094 and 3395". 3094 is inside
  `make_estimate` (N3). It should list the combinators named in 3.1.
- 3.1 gives `WaldTest`'s construction as `influence.py:1893-1903`. It is at 1897-1907.

## Checks with no finding

- **Benefit against the shipped interval** (first quartile): 0.0148 against 0.0090, with a wide
  margin. It can fail only through a real loss of benefit.
- **Harm, first part:** it can pass for want of power. Its control, once powered (finding 2),
  covers this. The later-row part and the functionals clause both fail safe when imprecise.
- **Coverage control:** the rows are now named. W1's treated cause 1 is the sparse cause by
  construction (4.1). It is aimed at 4.3's coverage clause, which needs precision to *pass*.
  A wrong-reason pass would be an under-covering row that passes, and 0.85 s exercises that.
- **3.1 sites** other than those in findings 5 and 7 are where the plan says. `SCREEN_REASONS`
  exists in both screens.
- **5:** the screen row rule is complete.
- **6:** the propagation, `WaldTest` and constant-false tests match 3.1.
- **Numbers reproduced** in the Summary and 2.2's new paragraph:
  - 0.0059, and 0.0075 at 1.03;
  - 0.0095 at 1.07 to 1.08;
  - the difference 0.0017 with 99% interval (0.0010, 0.0022);
  - the placebo's 0.0112 to 0.0116 on the first-quartile family.

## Remediation (rev 4)

| finding | adopted? | section changed | note |
| --- | --- | --- | --- |
| Major 1 (time-indexed comparator) | adopted | Summary, 2.2, 4.2 | claim is now "beats a constant widening"; the per-quartile factor and the t's gain beyond time are quoted; the per-quartile factor stays reported, not gated, because it is fitted per law and is not a rule a user can apply |
| Major 2 (harm control power) | adopted | 4.2 | pegged at 0.99 (power 0.92 at 2,000); global 1.10 called an instrument check |
| placebo numbers and powered half | adopted | 4.2 | all-row numbers; t must beat the placebo with power 0.90 |
| median-quartile claim | adopted | 2.2 | corrected (0.0014, 0.0002 to 0.0019) |
| flag by target, `_ratio` site | adopted | 3.1 | set by target ($q < K$); `_ratio`, `rmtl()`, `rmst()` clear it |
| 0.929 to 0.940 | adopted | 2.2 | corrected |
| nit (3094, 1897-1907) | adopted | 0, 3.1 | corrected |

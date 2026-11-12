# Fix-3 plan review 2 (rev 2) and design review of `small-sample-wald`

**Part A, plan re-review: amend then implement.**
**Part B, study design review: amend then run.** The two blockers are fixed by reclassifying one cell and
adding held-out laws. The added laws need a short design re-review before the declaration commit.

Counts (both parts): **2 blocker, 9 major, 4 minor, 1 nit.**
Part A: 0 blocker, 7 major, 2 minor, 1 nit. Part B: 2 blocker, 2 major, 2 minor.

Reviewed: `rows/Fix-3/plan.md` rev 2 against cleverly-tmle `1136744`; `rows/Fix-3/plan-review.md`
(rev 1 review); `rows/Fix-3/exploratory/` scripts and `.out` files; the planner's parquet inputs in
`.../scratchpad/fix3/` (read only); Fix-2 plan rev 2 (`a023772:rows/Fix-2/plan.md`, rows R1, R2, D6, D7);
`guide/studies.md`, `guide/science.md`; the coordinator's relay on the out-of-range trigger (finding A1).

Checks were run from `/home/user/cleverly-tmle` with `.venv/bin/python`. Scripts are in
`rows/Fix-3/exploratory/review2/`
(`rare_ate.py`, `fam.py`, `lmsm.py`, `lmsm_refit.py`, `witness.py`, `lev.py`, `oor.py`). Every number
below is copied from their printed output, and the output is quoted where it is used. `D` stands for
`/tmp/claude-0/-home-user/2bf8a9fd-18b9-5a4b-b74a-ac8292602c8e/scratchpad/fix3`.

## Rev 1 findings: resolved?

| # | rev 1 finding | resolved | note |
| --- | --- | --- | --- |
| 1 | not-sticky rule launders statuses | yes | no df status; builders set status; `__post_init__` never touches `inference`; T7b, T7c. The status must still be split (A1) |
| 2 | `composite-high-arm` closes on fresh draws | yes | paired-gain clause; owner stays a standing record |
| 3 | withheld-as-miss carries over-coverage | yes | lower leg withheld-as-miss over R, upper leg shown-only over S. The mixed rule is conservative on both legs: withholding can only lower the lower leg and cannot touch the upper. No finding on the rule. Its application to `rare_ate` is wrong (B1) |
| 4 | band membership vs Fix-2 | yes, subject to A1 | matches Fix-2 D7 (a) for the constant cell. The out-of-range trigger needs its own status and band rule (A1) |
| 5 | sizing | **no** | the computation is right (0.962 reproduced), but it sizes `rare_ate` at 0% withheld when the plan's inheritance rule withholds 1.57% (B1) |
| 6 | logit exclusion misread | yes | re-weighed on merit |
| 7 | rule chosen on diagnosis draws | **no** | the "fresh" laws chose rev 2's rule, so they are now diagnosis laws (B2) |
| 8 | n = 500 / 1,000 cells cannot fail | yes | reported, with claim text (wording nit, A9) |
| 9 | harness counts floored fits | **partly** | `covered` is fixed through `plugin_interval = (nan, nan)`. `rejected` reads `_plugin_pvalue()`, which the plan leaves unspecified (A5). The audit's neutral rule is still under-sized (A6) |
| 10 | non-H1 masking control | yes | second remedy; law L cells exist (`drtmle_one_wrong.py:389`, committed 0.964 / 0.968 / 0.789) |
| 11 | missing sites | yes | each site has a decision and a test (OVB detail: A8) |
| 12 | owner dispositions | yes | |
| 13 | docs list | yes | 250-df threshold: `t_250/z - 1 = 0.0048` (fam.py) |
| 14 | Kish signature, Fix-8 order | yes | |
| 15 | reason text vs sources | yes | |
| 16 | one-sided under skew | yes | |
| 17 | centring | yes | |
| 18 | Kish control power | yes | `kish control P(upper>.98) at p=.974 R=2000: 0.7829` |
| 19 | directory count | yes | |
| 20 | data-dependent withholding | yes | |
| 21, 22 | nits | yes | |

## Code claims spot-checked at `1136744`

No finding: `parameter_bounds` (`influence.py:151-172`); `stamp_inference` (`:555-565`);
`has_t_reference`, which reads only `reference_df`, so the band gate is untouched by
`small_sample_df` (`:615-629`); `minimum_reference_df` (`:648-669`); `_wald_interval`,
`_map_null`, `_plugin_wald_test` (`:814-889`); `Transform.range_logit`, which is `2 atanh` on `(-1, 1)`
(`delta.py:157-191`); `DEFAULT_BAND_SCALE = "logit"` (`multiplier.py:240`); `reported_inference`
(`schema.py:46-76`); `calibration_coverage` (`registry.py:59`); `REPLAYED` (`replay_committed.py:80-81`);
`replicate_row` writes `covered` from `plugin_interval` and `rejected` from `reported_pvalue`
(`properties.py:518-531`); the four OVB reference sites (`omitted_variable.py:2689, 2709, 2797, 3410`).

Bounds are set where the plan assumes. `tmle.py:6033` sets them for TMLE, and the DR-TMLE, composite,
multi-arm MAR and stratified DR-TMLE fits inherit them. `longitudinal/estimator.py:4136, 4161` sets them
for LTMLE means and differences, so E1 also reaches LTMLE. Logit MSM coefficients carry none. One fit of
each owner configuration printed:
`composite {'ey[high]': (0.0, 1.0), 'ate[low vs high]': (-1.0, 1.0)}`,
`marma {... (0.0, 1.0) ... (-1.0, 1.0)}`, `sdr {... (0.0, 1.0) ... (-1.0, 1.0)}` and
`logit msm bounds None`.

---

## Part A: findings

### A1. MAJOR: one status, two triggers. Split `"constant_arm_cell_plugin"` and add `"out_of_range_plugin"`

Evidence. Plan 1.2 (around line 190) gives `"constant_arm_cell_plugin"` a second trigger: "An estimate
whose value lies on or outside its `bounds` takes it too", and every contrast built from such an
estimate inherits it. T18 pins this ("an estimate on its bound without a constant cell also takes the
status"). The two triggers need different behaviour:

- **Band.** Under Fix-2 D7 (a), a constant cell refuses the fit's band (`"constant_arm_cell"`). An
  out-of-range estimate today refuses only the logit band: `_refuse_out_of_range`
  (`multiplier.py:789-806`) acts when `band_scale="logit"`, and `out_of_range` returns `()` for an
  identity band (`:777-778`). The fit's default band skips itself (`tmle.py:2336`). An identity band is
  still built. One status forces one of these rules onto both cases.
- **Reason text.** The constant-cell `reason` says "a treatment arm it reads holds a single observed
  outcome value". That is false for an out-of-range estimate with no constant cell, so the refusal
  would explain the wrong thing (CLAUDE.md: refuse and explain what is missing).
- **Rates.** The exploratory scripts flag a "constant cell" when the estimate lies within 1e-3 of a bound
  (`fresh_an.py` docstring, `scale_compare.py` line 34). That conflates the two triggers in every
  constant-cell rate the plan reports.

Pointwise behaviour at or beyond a bound is sound only if the status catches it first. `oor.py` printed:

```text
mean psi=0.999999999999: f=27.63104323789236, se_f=100002212.22105029, interval=(0.0, 1.0), warnings=0
mean psi=1.0: f=inf, se_f=inf, interval=(nan, nan), warnings=0
mean psi=1.0: f=inf, se_f=inf, interval=(nan, nan), warnings=0      # psi = 1 - 1e-17 rounds to 1.0
mean psi=1.02: f=nan, se_f=-0.004901960784313721, interval=(nan, nan), warnings=0
```

On or beyond a bound the map returns `(nan, nan)` silently, with no warning and no refusal. Without a
status, `ci` would show a NaN interval as if it were supported. Just inside a bound, an SE larger than
the distance to the bound gives the whole range `(0, 1)`. That interval covers and is harmless, but its
endpoints are the closed bounds. A value within float precision of a bound (`1 - 1e-17`) is on the
bound.

Remediation (agreed by Fix-3 per the coordinator):
- Use two statuses. `"constant_arm_cell_plugin"` is set by the constant cell only.
  `"out_of_range_plugin"` is set when an estimate lies on or outside its bounds in float arithmetic
  (`not low < psi < high`), and contrasts and ratios built from such an estimate inherit it. Each status
  has its own `StatusRecord` and text. The out-of-range text says the logit-scale interval is undefined
  at or beyond the range, and that the plug-in SE remains as a diagnostic.
- Band (record with Fix-2): a constant cell refuses the band (`"constant_arm_cell"`). An out-of-range
  member keeps today's rule: the logit band is refused or skipped and the identity band is still built.
  Say which SE the identity band uses for a member whose pointwise interval is withheld.
- Precedence: if both triggers fire, the constant cell wins, because it is the cause.
- Tests: split T18 into the two triggers. Add a unit test that the range-logit path is never evaluated at
  or beyond a bound, so `ci` never returns `(nan, nan)` under a shown status. Test `psi = 1 - 1e-17` and
  `psi = high` exactly, and the near-bound full-range case (endpoints equal the bounds, coverage
  unaffected).
- The design test and the study rows report the two rates separately: constant cells from
  `constant_outcome_cells` on the data, out-of-range from the estimate.

### A2. MAJOR: contrast inheritance is not reflected in the plan's own evidence

Evidence. Plan 1.2: "A contrast or ratio that reads such an estimate takes this status too." The
exploratory columns for `ate` never apply it, because `const` is computed per estimand (`fresh_an.py`,
`scale_compare.py`). `witness.py` on the ladder fits, with the arm-1 constant cells counted as misses for
`ate[V=2]`:

```text
l500  ... ate[V=2] range-logit: all 0.9435 ; with inherited arm-1 constant cells as misses 0.8570 ; covers among const 173/218
l1000 ... ate[V=2] range-logit: all 0.9440 ; with inherited arm-1 constant cells as misses 0.9370 ; covers among const 14/32
```

`rare_ate.py` on `D/fresh_rare.parquet`:

```text
arm-1 constant share 0.015666666666666666 47
rare ate range-logit: all shown 0.9533 | withheld-as-miss (inherit arm-1 const) 0.9407 | shown-only (non-const) 0.9556 | coverage among arm-1 const fits 0.809
```

The table in 2.8 (boundary `ate[V=2]` rev 2 0.944 / 0.944; rare `ate[V=2]` 0.953) therefore describes a
rule that is not the plan's. The inheritance is also not free: at a constant cell the contrast's own
interval covers 0.79 (n = 500) and 0.81 (rare). That is below nominal, so withholding is defensible,
but the plan gives no evidence for it.

Remediation. Recompute every contrast row of 2.8 under inheritance. State the inheritance's own evidence
(contrast coverage at constant cells, the numbers above) in 1.2. Feed the corrected withheld shares into
the sizing (B1).

### A3. MAJOR: the scale rule for differences rests on a mechanism that does not apply to them

Evidence. Section 2.4 justifies the normal reference on bounded targets by the coupling of the estimate
with its SE: the plug-in variance is "close to a function of the estimate itself". For a difference
that is false. The variance of `ey[1] - ey[0]` is not a function of the difference, and near 0 the map
`2 atanh` has slope 2 and is close to the identity. For a difference away from ±1, the rule is therefore
in effect "identity scale, normal reference, no t". A continuous-outcome difference with the same df
gets the t. The evidence for normal on differences is three exploratory readings: boundary `ate[V=2]`
(df 23 to 76), `rare_ate` (df 25) and `mar_multi_arm_ate` (df 778, uninformative). The composition
falsifier (5.3) reads only `rare_ey0`, a mean.

Remediation. In 2.4 and 2.6, state that differences take the normal reference as an evidence-based
choice, not as an instance of mechanism 1. Extend the composition falsifier to a bounded difference with
a small df, and gate that difference on a held-out law (B2). Alternatively, give bounded differences the
capped t on the `atanh` scale, and test that choice instead. Decide on merit and declare before the run.

### A4. MAJOR: the moment-df t over-covers a working-model coefficient on which the normal interval is calibrated

Evidence. `logit_msm_v2_a` is predicted at 0.970 under the capped t, against 0.9533 for the identity
normal interval (`scale_compare.out`). The plan's prediction uses an all-rows df. A refit of the
1,500 rev 1 seeds with the shipped carrying-rows df (`lmsm_refit.py 1500`) reproduces it:

```text
R 1500 carrying rows m: median 399.0 n 2000 statuses ['influence_curve']
median nu carry 30.1 all 29.2
nu_carry capped-t coverage 0.9700
nu_all capped-t coverage 0.9700
normal 0.9533 SE ratio 0.963 robust ratio 1.001 excess kurt 0.8
```

On these draws the normal interval is calibrated, the estimate is close to normal (excess kurtosis 0.8,
robust SE ratio 1.00), and the t adds 0.017. That is the same size of over-coverage for which 2.5 rejects
Kish (0.9675 against 0.9535 on `student`). The heavy curve terms drive the df down without a matching
noise in `sigma_hat`, which is the dependence that Kauermann-Carroll and Fay-Graubard assume away. The df
falsifier (5.3) reads only lower legs, so over-coverage by the moment df can never falsify it, while
over-coverage was the reason given for rejecting Kish.

Remediation. Weigh this reading on merit in 2.4 and 2.5. Either restrict the t to the targets where the
evidence supports it, or keep it and state the working-model over-coverage as a measured limit. Make the
df falsifier symmetric: if a gated unbounded cell's shown-only upper leg exceeds 0.98 while the normal
interval passes both legs on the same fits, the df rule is falsified for that target class, with a stated
PR 2 consequence. Part B finding B3 covers the cell.

### A5. MAJOR: the `rejected` column under the new statuses is unspecified

Evidence. `replicate_row` writes `"rejected": int(reported_pvalue(estimate) < alpha)`, which reads
`estimate._plugin_pvalue()` (`schema.py:80-98`, `properties.py:531`). Plan 1.2 specifies only
`plugin_interval -> (nan, nan)` and `plugin_std_error` (the plug-in number). A constant-cell fit has an
SE near 1e-4 (`witness.py`: `median se at const 8.00e-05`), so its plug-in p-value is about 0 and every
power cell would count it as a rejection. A power cell or a rejection-based control could then pass on
withheld fits, a gate passing for the wrong reason. The 5.6 audit's "rejected recomputed" rule has the
same gap.

Remediation. Under both withheld statuses (A1), `_plugin_pvalue()` returns `nan`, so `rejected = 0`:
what the user receives is no test. Extend T6 to `rejected == 0`, and state the rule beside the
`plugin_interval` sentence of 1.2.

### A6. MAJOR: the audit's "neutral" rule understates the worst-case shift

Evidence. Section 5.6 calls a study neutral when every unbounded estimand has `nu >= 250` in at least 19
of 20 refits, and quotes a worst-case shift of "coverage +0.0014". That shift is the shift at `nu = 250`
(`fam.py`: `coverage shift at nu=250: 0.0011`). It ignores the fits allowed below 250 and the sampling
error of 20 refits. `fam.py` printed `CP 99% upper on 1/20: 0.317`, and the coverage gain of a t5 over a
z interval for a normal statistic is `t5: 0.0398`. A study passing the rule can thus carry up to about
0.32 × 0.040 ≈ 0.013 of coverage shift, and a matching rejection shift. That is enough to flip an upper
leg near 0.98 or a power cell near its floor.

Remediation. Bound the share of fits below 250 by its 99% upper limit from the refits, and compute the
worst case at the smallest df observed, capped at 5. Size the refits so that bound flips no committed
verdict, or classify the study as moved.

### A7. MAJOR: neutral studies keep artifacts that measure the old interval, so 6.3's support claim does not hold

Evidence. Section 5.6 recomputes bounded rows "with no refit", and a neutral study "keeps its committed
rows, with a page line". The plan does not say where the recomputed `covered` and `rejected` values live.
The fast tier recomputes verdicts from committed artifacts (CLAUDE.md, "Tests and tooling"), so it would
keep recomputing identity-normal verdicts. Section 6.3 says "no support row rests on an interval it did
not measure". For neutral bounded studies that is false unless the recomputation is itself a committed
artifact that the fast tier reads.

Remediation. Commit the recomputation per study (for example `interval-audit.csv` with
`covered_shipped` and `rejected_shipped` per committed row), and have the fast tier recompute the
shipped-interval verdicts from it. Otherwise, regenerate those studies.

### A8. MINOR: omitted-variable sites

Evidence. `omitted_variable.py:2689, 2709` take the reference for limits whose curve combines the
estimate's curve with the bias term's curve. The plan reads `effective_df` from the estimate's curve
alone. For bounded targets, `effective_df` is `None`, so their OVB bounds stay on identity normal while
the reported CI moves to the range-logit scale. The bound at zero confounding then no longer equals the
reported CI.

Remediation. Compute the df from the combined curve the limit uses, or state why the estimate's df is
used. For bounded targets, state on the sensitivity page that the bounds keep identity normal, and test
the stated relation at zero strength.

### A9. MINOR: claim-limit wording (6.1)

Evidence. The text says "withheld in about 11% and 2% of samples" at n = 500 and 1,000. The exact
probabilities are 0.104 and 0.011 (`empty_cell_prob.out`), and the observed rates 0.109 and 0.016.

Remediation. Use the exact figures ("about 10% and 1%"). Once A1 is in, add the out-of-range share.

### A10. NIT

`t/z - 1` is about `1.21/nu` at `nu = 250` and `1.29/nu` at 20 (`fam.py`:
`[1.216, 1.24, 1.286]`), not a flat 1.24. `stream_seed` takes a `StudyRecord`, not a slug
(`tests/studies/evidence/seeds.py:58`). The `logit_msm_v2_a` pass probability is 0.621 exactly (`fam.py`),
not 0.63.

---

## Part B: design review of `small-sample-wald`

Pass-probability recomputation (`fam.py`, exact binomial, no Monte Carlo):

```text
cell p=.95 w=0: 0.99822  w=.0003: 0.99784  w=.0157: 0.4933
R=1600 cell: 0.98872  R=2400: 0.99973
R=4000 cell: 1.0
12 two-sided cells (plan assumption, rare_ate w=0): 0.9785  x leverage cov: 0.9785
nonh1 one-sided p=.95 R=2000: 0.9982  two estimands: 0.9965
family as plan (one nonh1 clause, gain .987, SE .9999): 0.964
family with two nonh1 clauses: 0.9623
family with rare_ate at w=.0157 (inherited constant cells): 0.4755
logit_msm pass at p=0.964: 0.9627 / 0.967: 0.8571 / 0.970: 0.6214 / 0.973: 0.3087 / 0.976: 0.0855
predicted: boundary_mean 0.9999, logit_msm 0.6214, id_a 0.9532, id_w 0.9999, comp 0.9947, mar 0.9697,
           rare_ey0 0.9998, rare_ate (w=.0157) 0.8440, st_ey1 0.9999, st_ate 0.9937, ln06 0.9427
product at predicted readings (rare_ate with inheritance): 0.451
normal control P(lower<.92) p=.9247: 0.9654
b>=8 threshold: 0.005**(1/7), 0.005**(1/8): 0.4691 0.5157  P(Pois(21)>=8): 0.999605
```

The plan's arithmetic reproduces at 0.962, with both law L clauses counted. R = 1,600 fails
(0.98872^13 ≈ 0.86). The boundary paired-gain power 0.987 and the `student_ey1` threshold `b >= 8` check
out. The family figure is nevertheless wrong, because of B1.

### B1. BLOCKER: `rare_ate` is gated, but under the plan's own rule it is withheld on 1.57% of fits; pass probability 0.49

Evidence. `rare_ate` reads arm 1 of the stratum, and the plan's inheritance withholds it on every fit
where that arm is constant: 1.57% of fits (`rare_ate.py`: `arm-1 constant share 0.0157 47`; exact
0.0154, `empty_cell_prob.out`). The sizing uses `w = 0` for it (`rev2_sizing.py`,
`"fresh_rare ate[V=2] (range-logit)": (.9533, 0.0, 2000)`). At perfect calibration with `w = 0.0157` the
cell passes with probability 0.4933, and the family with 0.4755. The plan's own rule (5.1: a cell whose
predicted withheld share exceeds 0.5% is reported) makes `rare_ate` a reported cell, for the reason it
gives for `rare_ey1`. The family product of 0.962, and the claim that R = 2,000 meets the 0.95 rule, are
wrong as declared.

Remediation. Move `rare_ate` to `reported`. Gate a bounded difference only on a law whose exact
constant-cell probability for every arm the contrast reads is below 0.5% (held out, B2). In the design
test, compute each cell's withheld share from every arm its estimand reads, with each trigger separately
(A1), and recompute the family product. Do not change R or the margins.

### B2. BLOCKER: the "fresh" laws chose rev 2's rule, so the out-of-sample cells and the falsifiers re-measure the selection laws

Evidence. Rev 2's opening says the four laws were simulated to test rev 1's rule and that they "showed
two things". On that basis rev 2 changed the rule. `rare` decided the scale (range-logit 0.957 against
identity plus t 0.929) and the rejection of logit plus t (0.966 to 0.974). `student` and the lognormal
laws decided cap rather than floor, and moment df rather than Kish (`fresh_an.out`). The registered
cells `rare_ey0`, `rare_ate`, `student_ey1`, `student_ate` and `lognormal06_ey1` use the same laws on new
seeds, labelled "out of sample". 3,000 (`rare`) and 2,000 (`student`, `lognormal06`) exploratory fits
already fix their readings to about ±0.005. Every falsifier of 5.3 reads one of these cells. The scale
falsifier needs `rare_ey0` or `rare_ate` to fail its lower leg, but the predicted 0.956 and 0.953 make
that probability about 0 (`fam.py`: predicted pass 0.9998), so it can fire only on seed noise. That is
rev 1 finding 7 again, one revision later.

Remediation.
- Relabel the four laws "diagnosis laws, fresh seeds" in 5.2 and on the evidence page.
- Before any simulation on them, declare at least two held-out laws, with exact or closed-form truths
  and predicted df and withheld shares computed analytically, not by simulating the rule. Make them
  differ in mechanism. Candidates: a bounded mean near 1 in a sparse arm of a multi-arm point-treatment
  TMLE; a bounded difference with small df and `|psi|` well away from 0; a skewed continuous outcome of
  another shape (gamma, or zero-inflated); a stratified working-model coefficient on a new law (tests
  A4).
- Put the scale, df (two-sided, A4) and composition (A3) falsifiers on the held-out cells, and recompute
  the family product.
- Run no exploratory fit of the candidate rules on the held-out laws.

### B3. MAJOR: `logit_msm_v2_a` is predicted to fail with probability 0.38, and its declared red reading contradicts the guide

Evidence. The predicted shown coverage is 0.970 on 1,500 fits, reproduced under the shipped df (A4), so
the exact pass probability is 0.621. The 99% interval of that prediction (about 0.959 to 0.981) gives
pass probabilities from about 0.96 to below 0.09 (`fam.py`). Under the guide, sizing at perfect
calibration (0.998) satisfies the sizing rule. The cell, however, is not a sizing problem: it is a
designed reading of a rule property. The declared red reading sends a shown-only upper-leg red to the
standing-record owner `F3-conservative`. `guide/studies.md` ("Red cells") allows a finite-sample owner
only when the coverage is "consistent with 0.95"; any other red is a defect suspect, and an unfixed
defect never ends as an owner row. A red at 0.97 or above is not consistent with 0.95. As declared, the
study would route its most likely red to the owner the guide forbids. The family at the predicted
readings is 0.45 (0.55 in the plan, before B1), and the plan does not state that designed chance of a
red row.

Is a 37% to 38% designed fail chance acceptable? Not as declared. The fix is not R: a smaller R widens
the upper bound and raises the pass probability (gaming), and a larger R lowers it. Do this instead:
- Resolve A4 on merit before the declaration, and keep the cell two-sided.
- Declare the upper-leg red on this cell as the df-rule falsifier for working-model coefficients, with
  its PR 2 consequence (for example, those targets stay on the normal reference). Do not route it to an
  owner.
- If the plan keeps an over-coverage owner, restrict it to reds whose 99% coverage interval contains
  0.95, which is the guide's condition.
- State the designed chance of a red row, recomputed after B1, in the declaration.

### B4. MAJOR: the leverage pair has no computed power, and the family product counts an unsupported 1.0

Evidence. `leverage_in_sample_control` (must fail: SE-ratio upper bound below 0.93) has no predicted
ratio. Section 5.3 defers it to "50 fits" of smoke. At 50 fits the SD of an SE ratio is about 0.1, too
coarse to compute power. Section 5.4 still counts "the three must-fail controls 1.0 each". The guide
requires each power cell's exact-law power to reach its declared floor before the declaration commit.
`leverage_crossfit`'s SE leg (0.9999) assumes a true ratio of 1 and normal kurtosis. `lev.py`, on the
in-sample fits of the same estimand (`D/strat_in.parquet`), printed:

```text
R 3000 SE ratio 0.992  est excess kurtosis -0.03 skew -0.22
R=4000: approx sd(ratio) 0.0114; P(99% lower >= .93) at ratio 1: 0.9998; at ratio .97: 0.8207
resampled (ratio rescaled to 1), R=4000: pass 1.000 over 200 sets
```

The kurtosis assumption holds on this estimand. A cross-fitted forest whose true ratio is 0.97 would pass
with probability about 0.82, and that ratio is not measured.

Remediation. Smoke at least 200 fits per arm of the pair before the declaration. Compute in the design
test the control's power at the smoke reading, and the positive cell's pass probability at its smoke
ratio and coverage. Declare both, and replace the 1.0 in the family product.

### B5. MINOR: `trigger_off_control` cannot tell the trigger on from off

Evidence. `witness.py`:

```text
l500 const fits 218 of 2000 | range-logit covers among const: 0 identity covers: 0
   trigger-off (all shown) logit coverage 0.8475 ; trigger-on withheld-as-miss 0.8475 ; trigger-on shown-only 0.9512
```

Constant-cell intervals never cover, so showing them and counting them as misses give the same number.
The control "must fail" with the trigger working and with it broken alike. The witness (0 of 218,
99% upper bound about 0.02) already carries the trigger's evidence.

Remediation. Replace the control with the paired shown-only reading (trigger off 0.848 against
trigger on 0.951, gated as a difference), or drop it before the declaration and rely on the witness.
Also fix `rev2_sizing.py`, which sizes the control at rev 1's 0.782 and 1,800 shown fits rather than
the plan's 0.848.

### B6. MINOR: `composite_high` and `mar_multi_arm_ate` are gated where the correction does nothing, and their red reading blames the correction

Evidence. Median df 187 and 778, with arm means far from the bounds. Corrected and normal agree to about
0.002 (`scale_compare.out`: 0.9483 against 0.9467; 0.9450 against 0.9450). The committed composite
reading was red (0.9225). The declared reading calls any red positive cell "a defect suspect in the
correction".

Remediation. For cells where the correction moves coverage by less than the MC SE, declare that a red is
read against the existing owner's law and owner, not against the correction. Or report them.

### No finding

- **Seeds.** Streams are distinct by study label, and the paired readings on the same draws follow
  `method-benchmarking.md:410`.
- **Ladder and cell sizes.** n_s is about 200 to 400 carrying rows; the constant-cell probabilities are
  exact.
- **Law L clauses.** Committed 0.964 and 0.968 (positive) and 0.789 (control); power 1.0.
- **Paired gains.** Both are powered.
- **Mixed-leg rule.** Conservative on both legs.
- **CPU budget.** Per-fit times from the timing logs are composite 0.86 CPU-s, multi-arm MAR 3.3 CPU-s,
  stratified DR-TMLE 11 CPU-s, law L 1.40 and 0.18 s (committed `seconds`). They give about 23 CPU-hours
  against the plan's 22, inside the declared 45.

# Fix-3 plan review 3 (rev 3) and design re-review of `small-sample-wald`

**Part A, plan re-review: amend then implement.**
**Part B, study design re-review: run.** Fix the three minors in the declaration commit; none needs another
design review.

Counts (both parts): **0 blocker, 3 major, 4 minor, 2 nit.**
Part A: 3 major, 1 minor, 1 nit. Part B: 0 blocker, 0 major, 3 minor, 1 nit.

Reviewed: `rows/Fix-3/plan.md` rev 3 (plans `d0a54b2`) against cleverly-tmle `1136744`;
`rows/Fix-3/plan-review-2.md`; the rev 3 exploratory files (`noise_vs_df.*`, `heldout_design.*`,
`rev3_sizing.*`, `lev_smoke.py`, `inherit_contrasts.*`); `guide/studies.md`, `guide/science.md`.

**The held-out laws were not run through any estimator.** Every check of them below is an exact sum
over the law. I checked that no exploratory script other than `heldout_design.py` and `rev3_sizing.py`
names a held-out law: `grep -ln "3\.4 + 0\.25\|ho_\|hurdle\|H3_PV\|h1_cells" *.py */*.py` printed only
those two files. Neither of them fits a model.

My check script is `rows/Fix-3/exploratory/review3/design_checks.py`, run from cleverly-tmle as
`PYTHONPATH=. .venv/bin/python .../review3/design_checks.py`. Its output is quoted where it is used.
`D` = `/tmp/claude-0/-home-user/2bf8a9fd-18b9-5a4b-b74a-ac8292602c8e/scratchpad/fix3` (the planner's
parquets, read only).

## Plan-review-2 findings: resolved?

| # | finding | resolved | note |
| --- | --- | --- | --- |
| A1 | one status, two triggers | yes | Two statuses with their own texts. The guard runs before the map. T18b and T24 include `1 - 1e-17`, `high + 0.02` and the full-range case. Out-of-range band rule: logit band refused, identity band on `plugin_std_error`. Constant cell wins when both fire |
| A2 | inheritance missing from the evidence | yes | `inherit_contrasts.out` reproduces the review's figures (0.857, 0.937, 0.9407; 173/218, 14/32, 38/47) |
| A3 | differences | yes | Stated as an evidence choice. A held-out difference (H1 `ate`, `psi = 0.452`, `nu_pop = 24.2`) is gated and read by the composition falsifier |
| A4 | t over-covers a binary coefficient | yes for the rule; **no for its justification** (A-1) | The rule change is sound on the coverage evidence. The SE-error mechanism offered for it does not separate the families (A-1) |
| A5 | `rejected` under withheld statuses | yes | `_plugin_pvalue()` returns `nan`; T6 asserts `rejected = 0` against a null the plug-in SE would reject |
| A6 | audit neutral rule | yes | `U = 1 - 0.005^(1/R_a)` (0.233 at 20) is the right bound for "below the smallest df observed", and `B = g(max(nu_(1),5)) + U g(5)` bounds the shift. Minor A-4 on the normal-density `g` |
| A7 | neutral studies keep old-interval artifacts | **partly** (A-3) | Exact for bounded and withheld rows. Impossible per row for continuous targets without a refit of every row |
| A8 | omitted-variable sites | yes | |
| A9 | claim wording | yes | |
| A10 | nits | yes | |
| B1 | `rare_ate` gated at 1.57% withheld | yes | `rare_ate` is reported. Withheld shares are counted per trigger over every arm read |
| B2 | fresh laws were the selection laws | yes | Relabelled as diagnosis laws. Three held-out laws are declared with exact design quantities, and every falsifier reads a held-out cell (Part B) |
| B3 | `logit_msm_v2_a` at 0.621; `F3-conservative` | yes | Normal reference: pass 0.9998 at 0.9533. `F3-conservative` is withdrawn. At R = 2,000 an upper-leg red needs shown coverage of about 0.969, whose 99% interval excludes 0.95, so the guide's owner condition cannot hold |
| B4 | leverage pair power | yes | Moved to reported; judged in B-2 |
| B5 | `trigger_off_control` | yes | Dropped; the paired shown-only reading is reported |
| B6 | no-harm cells | yes | Reported and compared with the owner |

## Part A: findings

### A-1. MAJOR: the SE-error correlation offered for the outcome-family split does not separate the families, and the table leaves out the binary row that contradicts it

Evidence. Section 2.4 justifies "binary targets normal, continuous targets t" by dependence of the SE
on the error. It reads the signed `corr(se, error)`. Rerunning the plan's
`noise_vs_df.py D` (columns: law, R, noise ratio, `corr(se^2, err^2)`, `corr(se, err)`, normal, capped
t) printed:

```text
logitmsm 1500 1.5962 0.6709 0.7905 0.9533 0.9700
logitmsm 1500 0.7512 0.1722 0.2731 0.9513 0.9573
logitmsm 1500 1.0519 0.3277 0.6895 0.9493 0.9527
sdr 1000 21.6864 0.0656 0.0061 0.9050 0.9170
sdr 1000 18.7938 0.0731 0.0997 0.9300 0.9360
fresh_student 2000 47.7624 0.8797 0.2388 0.9430 0.9535
fresh_student 2000 38.8269 0.7631 0.2059 0.9370 0.9480
fresh_lognormal06 2000 2.7912 0.2090 0.5435 0.9340 0.9435
fresh_lognormal06 2000 2.5866 0.1682 0.3943 0.9435 0.9480
fresh_lognormal 3000 15.9156 0.7765 0.8156 0.8627 0.8880
```

Three problems follow from this output.
- **The signed correlation overlaps.** Lognormal 0.6 reads 0.54 and 0.39, and lognormal 1.2 reads 0.82.
  The binary coefficients read 0.79, 0.27 and 0.69. The plan's sentence "the correlation is weaker for
  the targets where the t helps" is contradicted by its own table.
- **The coverage-relevant measure points the other way.** The independence that Kauermann-Carroll and
  Fay-Graubard assume is a statement about `sigma_hat^2` and `(theta_hat - theta)^2`. The signed
  correlation does not measure it. On `corr(se^2, err^2)` the t3 law shows the strongest dependence
  measured (0.88, 0.76), and that is the law where the t helps most. The binary coefficients read
  0.67, 0.17 and 0.33.
- **The binary DR-TMLE row is missing.** The stratified DR-TMLE row (`sdr`) is in `noise_vs_df.out` but
  not in the plan's table. It is binary, with a noise ratio of 21.7 and 18.8 and correlation about 0.
  That is mechanism 2 exactly (independent, under-measured noise), and the t moves it from 0.905 to
  0.917. Rev 3 gives it no t.

The column that does separate the plan's laws is the noise ratio, not the correlation: about 1 on
binary point-TMLE laws, 2.6 to 48 on continuous laws, and about 20 on the binary DR-TMLE.

Remediation. Restate 2.4 so that the split rests on the coverage readings and the noise ratio, and drop
the claim that the correlation separates the families. Add the `sdr` rows to the table. Say what the rule
does with a binary target whose noise ratio is large (DR-TMLE): either it is a stated exception covered
by the X8-drtmle owner, or the rule keys on something other than the family. The held-out falsifiers
stay as they are, since they test the rule rather than the mechanism.

### A-2. MAJOR: `outcome_family` defaults to the t, and the builders that set it are an incomplete list

Evidence. Section 1.1 item 3: `effective_df` is `max(small_sample_df, 5)` "otherwise, including `None`
family". The field is set only by the builders at `tmle.py:6033`, `longitudinal/estimator.py:4136,
4161`, and the MSM, DR-TMLE, composite and multi-arm builders. Running
`grep -rln "make_estimate(\|ParameterEstimate(" src/cleverly` lists further estimate builders:

```text
src/cleverly/effect_curves.py src/cleverly/targets/base.py src/cleverly/sensitivity/_tilt_targeting.py
src/cleverly/inference/results.py src/cleverly/longitudinal/structural.py
src/cleverly/longitudinal/estimator.py src/cleverly/estimators/atmle_result.py
src/cleverly/estimators/tmle.py src/cleverly/estimators/iptw.py
src/cleverly/estimators/dose_response.py src/cleverly/estimators/_strata.py
```

Some of these estimates are binary-outcome targets but do not pass through the two bounds sites.
Examples are the longitudinal survival and competing-risk probabilities built elsewhere in
`longitudinal/estimator.py`, `iptw.py`, `atmle_result.py` and `_tilt_targeting.py`. Under the default
they would silently take the capped t, the composition rev 3 rejects for binary outcomes. They would also
widen intervals in studies the audit does not expect to move.

Remediation. Make `None` mean today's normal reference: the t is opt-in, set by builders that know the
outcome is continuous. Alternatively, require every builder to set the field, and add a registry test that
fits each estimator family on a binary and a continuous fixture and asserts `outcome_family is not None`.
List the survival, IPTW, A-TMLE and sensitivity builders in 3.1 with their decision.

### A-3. MAJOR: `interval-audit.csv` cannot hold `covered_shipped` per row for continuous targets in a neutral study

Evidence. Section 5.6 says every audited study, neutral or moved, commits one line per committed row with
`covered_shipped`, `rejected_shipped` and "the df". For bounded rows and withheld rows this is exact:
the range-logit interval is a function of `estimate`, `std_error`, `bounds` and the null, and the
constant-cell scan uses the data only. For a continuous target, the shipped interval needs each row's
moment df, which needs that row's curve. Committed rows hold no curve (`REPLAYED = ("estimate",
"std_error")`). The audit refits only 20 to 100 replicates. So for a neutral continuous study the per-row
`covered_shipped` and `df` do not exist, and a fast-tier "shipped verdict" would be computed from
numbers the audit does not have.

Remediation. For continuous targets in a neutral study, record the bound `B` and the refit df sample in
`interval-audit.csv` instead of per-row values. The fast tier then asserts "committed verdict holds within
`B`". Any study that needs per-row shipped values is moved and regenerated.

### A-4. MINOR: the audit's shift function assumes a normal studentized statistic

Evidence. `g(nu)` is "the coverage gain of `t_nu` over `z` for a normal statistic" (`g(5) = 0.0398`). The
gain is about `2 f(1.96) (t_nu - z)`, where `f` is the density of the studentized statistic. On the heavy
or skewed continuous laws this audit is for, `f` near 1.96 can exceed the normal 0.058.

Remediation. Compute `g` from the refits' empirical studentized statistics (their density near the
critical value), or inflate it by a stated factor.

### A-5. NIT

`lev_smoke.py`'s docstring says 200 fits per arm; the plan and `rev3_sizing.out` say 400. The upper-leg
branch of the composition falsifier is vacuous: range-logit with t is nested outside range-logit normal,
so if the normal interval over-covers, the t interval over-covers more.

## Part B: design re-review

### Are the held-out laws genuinely new?

**H1 (`ho_sparse_treat`).** Sparsity comes from treatment rarity and heavy weights, with no strata, and
it runs through `_estimates_for`. That is a different mechanism from the stratum laws.
`design_checks.py` re-derived its design quantities by brute-force enumeration of the curve, independent
of `heldout_design.py`:

```text
H1 ey1: truth 0.891320 kappa 202.6 nu_pop 19.8
H1 ate: truth 0.452176 kappa 166.5 nu_pop 24.2
H1 expected rows per treated cell: [25.8 24.7 20.9 13.2]  P(empty) max 1.8e-06
```

These match `heldout_design.out`.

**H2 (`ho_hurdle`).** A point mass plus gamma skew in a 6% stratum, a different error shape from t3 and
the lognormals. The truths and `nu_pop` are as `heldout_design.out` gives them; the zero shares and skew
come from the same exact moments. See minor B-1 on empty cells.

**H3 (`ho_logit_msm`).** New probabilities and a smaller df (`msm[W]`, `nu_pop` 8.6), but the same
support, working model, link and fit function as the L1 diagnosis law (B-3).

No law reads as tuned to the rule's outcome. The parameters set design properties (df, distance to the
bound, withheld share), which is legitimate.

### Can the four falsifiers fire?

Each needs a held-out cell to fail while a named alternative passes both legs on the same fits. Each
alternative differs materially from the rule at the declared df:
- `t_{8.6}/z = 1.17` on `ho_logit_msm_w`, and about 1.06 at `nu` 20 to 24 on H1 and H2.
- Kish against the moment df on H2, a skewed small stratum. On the analogous `lognormal06` the readings
  were 0.944 against 0.955 (`fresh_an.out`).

Each falsifier is therefore able to fire in its stated direction. The exception is the composition
falsifier's upper-leg branch (nit A-5).

### Exactness

The truths and df come from finite sums or quadrature (`heldout_design.py` part 2; the H1 values
reproduced above). The withheld shares are exact constant-cell probabilities. No finding.

### Family pass probability

`design_checks.py` printed:

```text
14 cells at calibration 0.9745; family 0.9580
14 cells at predicted 0.9239; family 0.9115 (law L at committed .964/.968: 1.0000, 1.0000)
lognormal06_ey1 pass at .9435: 0.9427; at .9435 +/- 2.58 MC SE (.0052): 0.1838 / 0.9996
family without lognormal06_ey1 gated, predicted: 0.9670
```

The plan's 0.958 and 0.912 reproduce.

**Is a designed red chance of about 9%, driven by `lognormal06_ey1`, acceptable? Yes. Keep the cell
gated.** `guide/studies.md` sizes at perfect calibration: every cell is at 0.998 or above and the family
is at 0.958, so the rule is met. The plan states the designed chance of a red row, as the guide asks.
Moving `lognormal06_ey1` to reported only because its exploratory reading sits near the margin would be
selecting cells on their expected outcome, which raises the family's pass chance from 0.912 to 0.967.
That is the "dropping or relabelling cells" the guide forbids, even before the run. The prediction is
itself uncertain (pass 0.18 to 0.9996 across its 99% Monte Carlo range).

The only principled alternative is to report every diagnosis-law cell, on the plan's own ground that their
readings are fixed before the run and fire no falsifier. That choice must be made for all of them or for
none. No finding as declared.

### Seeds, budget, leverage

- **Seeds.** Each held-out cell has its own `stream_seed(record, "property_sample", cell, r)`. No
  finding.
- **Budget.** 18.5 CPU-hours by the table. Review 2 found composite and MAR about 0.8 hours under-costed,
  which still leaves the total inside the declared 45. No finding.
- **Leverage.** See B-2.

### B-1. MINOR: H2's saturated cell-mean learner meets an empty treated cell in about 0.16% of fits

Evidence. `design_checks.py` printed:

```text
H2 cell A=1 W=0 V=2: P(cell) 0.00323, expected rows 6.5, P(empty) 1.56e-03
H2 P(at least one empty V=2 cell) 0.0016 ; expected fits with one at R=2000: 3.1
```

With no rows in `(A=1, W=0, V=2)`, a saturated least-squares learner has no estimate for that cell. Its
prediction is then the min-norm or intercept fallback, the learner is no longer "correct", and the fit
likely misses. This is a design failure mode that the plan neither predicts nor routes. The arm is not
constant, so neither withheld status catches it.

Remediation. Declare the expected count (about 3 fits) and what the learner does with an empty cell
(refuse, so the replicate counts as failed, or a declared fallback), and report those fits. Do not change
the law.

### B-2. MINOR: the leverage pair is rightly reported, but its reading and the plan's leverage claim need restating

Judgement. Moving the pair to reported is right and is not gaming. The smoke shows that neither arm can
discriminate: control power 0.03 and positive SE leg 0.045 (`rev3_sizing.out`). Its subject, an SE ratio,
is outside what the correction changes. The decision rests on power and scope, not on the expected
verdict.

Evidence. The smoke itself shows a cross-fitted forest TMLE under-covering (range-logit 0.935, SE ratio
0.940 with 90% interval 0.889 to 1.001, bias/SD 0.09; `rev3_sizing.out`). Section 0 (line 101) still says
HC corrections have "nothing to repair under cross-fitting", and the Decision summary rejects
HC2/HC3/CR2. The smoke neither supports nor refutes that.

Remediation. Give the rejection's reason as scope ("SE-ratio legs are out of Fix-3's scope; no source
gives a leverage factor for a TMLE curve"), not "nothing to repair". Declare how the reported leverage
cells are read: an SE-ratio interval excluding 1 at R = 1,000 is a red row under `guide/studies.md`
("Red cells") with an owner or a diagnosis.

### B-3. MINOR: H3 shares the diagnosis law's support, model and fit

Evidence. H3 uses L1's 36-point support, the logit MSM `(1, a, W)` and `fit_msm`. The probabilities are
new, and the working model is correct in every stratum. The binary-coefficient falsifier therefore tests
generalisation across parameter values of the same model family. It does not test another mechanism,
such as a misspecified working model, a continuous `W` or another estimator.

Remediation. State this in 5.2.2 and on the evidence page, so the claim for binary coefficients is
scoped to what H3 tests. No new cell is required: rule (b) leaves those targets on today's interval.

### B-4. NIT

The upper leg of the composition falsifier cannot fire (A-5).

## Rev 4 confirmation

**Verdict: implement.** Every plan-review-3 finding is resolved. Rev 4 introduces two new minors and
no blocker or major. Fix them in PR 1 or PR 2 when cheap. Neither needs a fifth plan revision.

Reviewed: plan rev 4 (plans `024051d`), `tdensity.out`, `rev4_sizing.out`. I ran no estimator on any
held-out law. Check script: `rows/Fix-3/exploratory/review3/rev4_checks.py`, run as
`.venv/bin/python rev4_checks.py`.

| finding | resolved | evidence |
| --- | --- | --- |
| A-1 | yes | The 2.4 table now carries `corr(se^2, err^2)`, the DR-TMLE rows and lognormal 1.2. The correlation claim is withdrawn. Binary DR-TMLE is a stated exception: on its range-logit scale the t adds nothing (0.929 against 0.927 and 0.930, `scale_compare.out`) |
| A-2 | yes | `effective_df` applies the t only when `outcome_family == "gaussian"`. 3.1 gives a decision for every call site my review-3 grep listed. T25 tests both lists and scans for undecided sites. T2d covers the family-less contrast |
| A-3 | yes | Neutral continuous studies store `B`, `c` and the refit df sample. The fast tier asserts distance from the margin. Per-row values are kept only where they exist |
| A-4 | yes | `c = 1.5` against measured density ratios at most 1.18, and at most 1.28 for the mass just beyond 1.96 (`tdensity.out`), or the refits' own ratio if larger |
| A-5, B-4 | yes | Docstring corrected; composition falsifier reads the lower leg only |
| B-1 | yes | Empty cell counted as a failed fit: a miss in the lower leg, absent from the upper leg, both H2 cells sized at 0.0016. The harness already counts a lost positive arm at `covered = 0` (`method-benchmarking.md:173`) |
| B-2 | yes | Rejection now for scope. A reported leverage red is diagnosed and routed through the coordinator |
| B-3 | yes | Binary-coefficient claim scoped to a correct logit working model with discrete covariates under `fit_msm` |

**Family pass probability.** `rev4_checks.py` printed:

```text
paired gain boundary_mean exact power (multinomial at rev 1 discordance rates): 0.9896
H2 cell at w=.0016: 0.99524 ; 14 cells 0.9686 ; family with gain .987: 0.9523 ; with exact gain: 0.9548
```

The plan's 0.952 reproduces. It sits close to the guide's 0.95, so I replaced the bootstrap gain power
(0.987, Monte Carlo SE about 0.002) with the exact multinomial power, 0.9896, at the same discordance
rates. The family is then 0.955, so the 0.95 rule holds with margin. The product treats the two H2 cells
as independent although they share the empty-cell fits. That makes the product conservative. No finding.

### R4-1. MINOR: what `outcome_family` custom targets get at `tmle.py:6033` is not stated

Evidence. 3.1 sets `outcome_family` "at the bounds site (`:6033`)". That site loops over every target
`targets_for` returns, custom targets included, and stamps each built estimate. 3.1 also says custom
targets (`targets/base.py:680, 716`) stay `None`. If the stamp at `:6033` applies to every target, a
custom target on a continuous outcome becomes `"gaussian"` and takes the t, against the stated decision.
T25's source scan checks call sites, not this loop.

Remediation. Set the family at `:6033` only for built-in targets (those declaring `bounded`, or a stated
list). Add a T25 case: a custom target fitted through `TMLE` on a gaussian fixture has `effective_df is
None`.

### R4-2. NIT: the noise-ratio sentence omits the continuous identity MSM

Evidence. 2.4 says the noise ratio is "2.6 to 48 on the continuous ones". The same table shows the
continuous identity MSM coefficients at 1.06 and 1.16, where the t is harmless (0.944, 0.954).

Remediation. Say "2.6 to 48 on the continuous point-TMLE laws; about 1 on the identity MSM, where the t
moves coverage by at most 0.005".

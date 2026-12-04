# X6 (a2) plan review 1

**Verdict: amend then implement.**

Plan read: `rows/X6/plan-a2.md` rev 1 at plans `a0a8d32`. The working tree is at `12cc52b`, and
`git diff a0a8d32 HEAD` is empty for the whole tree, so the file is the same. Code read at
cleverly-tmle `3950cfd5`.

Counts: 1 blocker, 7 major, 5 minor, 0 nit.

Scratch checks are in `/tmp/claude-0/a2-review/` (`check1.py` to `check5.py`, a re-run of
`explore5.py`). Each one reads `tests/canonical/continuous_survival_variance/variance-rows.csv.gz`
with system `python3`, uses the screen's own coverage rule (logit for a level, identity for a
difference), and sets $S = \max(\mathrm{IC}, \mathrm{PV})$ when $r > 0.125$, as `explore5.py` does.
The key lines and outputs are quoted with each finding.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `satterthwaite_df` = $2m/(\hat\kappa-1)$, no floor (`influence.py:902-950`) | verified (`influence.py:902-950`) |
| `_small_sample_df` reads the curve's non-zero rows (`influence.py:1388-1395`) | verified. The rule centres unless `second_moment`. `covariance_rule="switched"` (`result.py:1037`) centres |
| `effective_df` = `max(small_sample_df, 5)` only for `outcome_family == "gaussian"` (`1406-1420`) | verified (`influence.py:1406-1420`) |
| `_range_scale` returns `None` when `reference_df` is set (`1461`) | verified (`influence.py:1461`) |
| `_interval_limits` passes `df=None` on the range-logit path (`1767-1773`) | verified (`influence.py:1767-1773`) |
| `variance_rel_sd` $=\sqrt{(\hat\kappa-1)/n}$ (`sparse.py:16-18`) | verified (`sparse.py:18`, computed at `:335,350`). With $m = n$ (a survival risk's curve carries $Q(t\mid W)-\psi$, which is non-zero for every unit), $2/r^2$ is exactly `satterthwaite_df`, so the screen's ν is the shipped ν |
| p-value path at `influence.py:1597-1625` | **wrong locator.** That range is `_grid_limits`. The test is `_plugin_wald_test` (`influence.py:1851-1906`), and its range-scale branch passes `df=None` (`1878-1885`). See m1 |
| `build` 1027-1049 and the rebuilt switched estimates 1261-1272, 1884 | verified. But `_derive` (1238-1279) belongs to `_TargetedRisks`, which `ContinuousLongitudinalResult` shares. See M6 |
| A risk difference takes the identity scale, not MOVER | verified. `build` passes no `components` (`result.py:1066-1076`), so `_mover_arms` returns `None` |
| `inference.md` 1196-1212 states the skew-t band non-nesting | verified (`inference.md:1192-1212`) |
| references.md: Fay and Graubard (2001) App. A; Kauermann and Carroll (2000) DP 189 Thm 2; Brown, Cai and DasGupta (2001); DiCiccio and Efron (1996) (6.6); "no source derives it for an influence-curve estimator" | verified (`docs/references.md:2541-2546, 2560-2567, 2595-2604`). See M1 on what Thm 2 and the moment df can carry here |
| 2.1: the oracle-SE identity interval covers 0.949-0.952 outside V2; identity with $s$ 0.870-0.903; logit with $s$ 0.920-0.931; logit at the oracle 0.914-0.932; correlation 0.68-0.77; median $r$ 0.37-0.47 | verified (`explore2.out` id_or, id_S, lg_S, lg_or; `check2.py`: cor 0.68-0.77, median r 0.37-0.46) |
| 2.2 table counts (19/21/21/54; 10/10/37; 9/10/24/47 and 57; 8/10/47) | verified by re-running `explore5.py`: `first_quartile {'IC_ok': 10, 'S_ok': 21, 'ICt_ok': 10, 'St_ok': 10} of 30`, `excl v2 {... 'S_ok': 19, 'ICt_ok': 8, 'St_ok': 9} of 24`, `later {'IC_ok': 37, 'S_ok': 54, 'ICt_ok': 47, 'St_ok': 47} of 60`. Coverage clause alone, excluding V2: S 21, St **24**. Later, all 60: S 54, St **57** |
| treated cause 2 under the t covers 0.943-0.955, the other first-quartile rows 0.934-0.972, highest V3 control cause 2 | verified (0.9435-0.9551; 0.934-0.9716, V3 control cause 2) |
| widening "14% to 29% at treated cause 2" | **imprecise.** These are mean risk-scale width ratios *without* the floor of 5 (`explore4.py`). See m2 |
| at most 3.8% at supported rows ($r \le 0.2458$, ν ≥ 33) | verified ($2/0.2458^2 = 33.1$; $t_{0.975,33}/z = 1.038$) |
| SE-ratio clause fails at treated cause 2 in three cells (0.933-0.947) | verified (`check5.py`): V1 0.947 (0.927, 0.970), V3 0.933 (0.908, 0.961), V4 0.944 (0.919, 0.968). V3 treated cause 1 also fails, on the high side: 1.046 (1.023, **1.071**) |
| t SE ratio at effective width 1.06-1.13 at the sparsest rows | verified (St_rat at treated cause 2: 1.055-1.126) |
| W3 is held out from V1-V7 | holds in law and size. The base law ran in V3 (500) and V4 (in-sample), never at 4,000 (plan.md:1468-1469) |

## Findings

### B1 (blocker). The ship rule rewards widening alone

**Evidence.**

- The benefit clause (4.2) asks for one first-quartile row where the paired 99% interval of
  $|\mathrm{cov}_s - 0.95| - |\mathrm{cov}_t - 0.95|$ lies above 0.
- $q_\nu \ge z$ on every draw, so the t interval contains the shipped one on every draw. At any row
  where both intervals under-cover, the discordant draws all fall on one side. The paired
  difference is then positive by construction, for *any* interval that is wider.
- The harm clause fires only when a coverage interval lies wholly above 0.98. The identity control
  (normal against normal) is zero by construction and tests nothing.
- The committed fits show that blind widening also clears the plan's headline numbers (`check3.py`).
  Take one global multiplier equal to the t's mean critical value over every non-V2 fit
  (`c = dd.qt.mean()` gives q = 2.0344, a 3.8% widening). It passes the coverage clause at
  **24 of 24** non-V2 first-quartile rows and 48 of 48 later rows, the same counts as the t. It
  also passes the benefit clause at V1 treated cause 2, moving it from 0.921 to 0.931.
- Within a row, the per-fit allocation by ν gains nothing (`check1.py`). A per-row constant at the
  t's mean critical value (`Sconst`) covers at or above the t on every first-quartile row, for
  example 0.957 against 0.955 (V1 treated cause 2), 0.957 against 0.955 (V3) and 0.955 against
  0.949 (V7).
- What the t does add is allocation *across* rows. Mean $|\mathrm{cov}-0.95|$ over the first
  quartile is 0.0148 for the shipped interval, **0.0090** for the t and 0.0113 for the global
  multiplier. At treated cause 2 the t reads 0.954 and 0.955, against 0.931 and 0.929 for the
  global multiplier (`check3.py`).
- The project already judged the switched variance with width-matched readings: roadmap X6 (a2)
  cites `candidate-readings.csv` (width-matched readings) (`docs/roadmap.md:779`). The (a2) rule
  drops that standard.

The rule as written cannot tell the t from any wider interval, so it can pass for the wrong reason.

**Remediation.**

1. Declare a width-matched comparator as a reported variant on the same fits: the shipped
   interval at one global multiplier equal to the t's mean critical value over the gated cells.
   Fix that number from the pilot before the declaration.
2. Make the benefit clause compare the t with that comparator, not with the shipped interval. A
   suitable form: the paired 99% interval of the mean $|\mathrm{cov}-0.95|$ over the gated
   first-quartile rows, comparator minus t, lies above 0.
3. Keep the comparison with the shipped interval as a necessary second clause, read over the
   whole family of first-quartile rows rather than a single row.
4. Report the mean width ratio of the t against the shipped interval in every row, so the cost at
   rows already above 0.95 (control cause 2, 0.958-0.963 shipped) is on the record.
5. Size the comparison's power in the pilot.

### M1 (major). The diagnosis credits the t with a mechanism the committed fits do not support

**Evidence.**

- Sections 2.1 and 7 say the t "repairs the studentization" and that this is the case the moment
  df addresses. Four readings disagree.
- (a) The Satterthwaite/Fay-Graubard t matches a scaled $\chi^2$ to the variance estimate and
  treats it as independent of the numerator. Here the estimate and its SE correlate at 0.68-0.77
  (`check2.py`). That correlation is a skewness term of the studentized statistic, the one-sided
  misses, and the moment df does not model it. Kauermann and Carroll's Thm 2 is the normal
  interval's loss from variance noise, so it says nothing about correlation either.
- (b) The logit interval at the *oracle* SD, with no studentization noise at all, already
  under-covers treated cause 2 at 0.914-0.932 (`explore2.out` lg_or). Part of what the t buys is
  a repair of the logit map's misfit to the sampling law, not of the variance noise.
- (c) The derivation applies most directly under `variance="influence_curve"`. There the IC SE
  with the t passes the coverage clause at only **13 of 24** non-V2 first-quartile rows (range
  0.914-0.961), against 24 for S with the t. The check reads `explore5.csv` with
  `cv-2.5758*sqrt(cv(1-cv)/6000) >= 0.92 and <= 0.98` and prints `True ICt cov clause 13 of 24
  range 0.914-0.961`.
- (d) The predictable variation is the reported SE in 64-72% of treated-cause-2 first-quartile
  fits (`check1.py` pv_share 0.643-0.723). ν is the df of the IC variance, not of the reported
  $\max(\mathrm{IC},\mathrm{PV})$, which varies less.
- (e) Within a row, the per-fit ν adds nothing over a constant (B1).

The measured evidence supports this much: the t at the IC's ν, on the logit scale with S, works
as a row-level widening indexed by sparsity, and on these laws it lands at nominal.

**Remediation.**

1. Rewrite 2.1, 2.3 and the docs text in 7 to make that the claim. Say that ν indexes how few
   observations carry the row. Keep the mechanism as **[derivation, unproven]**, with (a)-(d) as
   the reasons it is not established.
2. Drop "repairs the studentization" from the docs.
3. For `variance="influence_curve"` (1.1), state that the t is applied for consistency and has no
   calibration evidence (13 of 24). Either gate IC with the t in the new study, or say in the docs
   that the IC path's first quartile stays uncalibrated.

### M2 (major). The study's controls cannot all show their failure

**Evidence.**

- The ν-halved control may "be shown unable to" fire (4.2). A control that is allowed to be
  unable to fail controls nothing.
- The control "SE × 0.85 under the t fails the calibration rule at every gated median row" fails
  through the SE-ratio clause, whatever the reference distribution. It says nothing about the
  coverage clause, which is the only clause the t moves (4.3 reads the SE ratio on $s$).
- The normal-against-normal identity control is zero by construction (B1).

**Remediation.**

1. Aim the 0.85 control at the coverage clause on the first-quartile rows where the t is claimed:
   S × 0.85 with the t must fail the coverage clause there, with power computed from the pilot.
2. Give the harm clause a control with declared power: for example a fixed $t_3$ reference, or
   ν/4, that must fire it at a named row. If no such control reaches the declared power at the
   study's R, write that limit into the rule instead of "or be shown unable to".
3. Replace the identity control with the B1 comparator check: the global-multiplier interval must
   *fail* the new benefit clause against itself plus noise, as a pilot power statement.

### M3 (major). The share floor's target value is not declared

**Evidence.**

- Section 1.1 says the floor "falls from 0.40 to the value it reads", and 4.3 gives only the pass
  condition.
- The variance study declared "then it falls to 0.25, and no lower" (plan.md:1539, 2035). Before
  the run, (a2) must declare where the floor goes.

**Remediation.** Declare in 4.3: if every first-quartile row of W1-W4 passes, the floor falls to
0.25 and no lower (the first quartile's share). Otherwise it stays at 0.40. Declare also the
red-cell and conservative readings (`guide/studies.md`, "Red cells"). The note on V3 treated
cause 1 (SE ratio up to 1.071) shows the conservative reading can arise.

### M4 (major). Recomputing the variance study's floors on the fits that chose the t is a selection-biased re-read

**Evidence.**

- Section 5 row 1 recomputes "readings, ship rule and floors with the t; the floors may move
  (`MEASURED_REL_SD`, `SHARE_FLOOR_DEFAULT`)" from `variance-rows.csv.gz`.
- Section 2.2 says "those fits chose the candidate, so a new study on held-out laws decides".
- A floor that rises because the t lifts coverage on the very fits used to pick it is a post-data
  change of a gate. `MEASURED_REL_SD` is "the largest rung with every primary row passing", so it
  can only rise. The context also lists 0.2458, 0.40 and 500 as accepted.

**Remediation.** Recompute the variance study's readings under the t for the record. Hold
`MEASURED_REL_SD`, `SHARE_FLOOR_DEFAULT` and `MEASURED_N` at their values unless the held-out
study (4.3), under a rule declared before it runs, moves them. Say so in 3.2 and 5.

### M5 (major). The records list misses the interval-audit screens and leaves two records unresolved

**Evidence.**

- `tests/canonical/interval-audit-screen.csv` and `asymmetric-audit-screen.csv` each hold a row
  for all seven continuous-survival records. The command
  `pd.read_csv(...)[study.str.contains('continuous-surv|continuous-time-surv|refuter-calibration-continuous')]`
  prints 7 rows in each. `continuous-survival-variance` is `declared` in the asymmetric screen,
  with a MOVER flip.
- The fast tier recomputes every screen row (`tests/studies/evidence/interval_audit.py:27-35`,
  `tests/unit/test_interval_audit.py:1-10`), treating the shipped interval as a function of the
  committed estimate and SE. The t needs $r$ as well, so the screen's notion of "shipped" goes
  stale for these studies.
- The precedent for a change to the default interval (#637, the logit interval) is this screen,
  not regeneration.
- `continuous-survival-concrete` is left as "check". It does read the interval:
  `tests/studies/continuous_survival_concrete.py:458-474` (`low, high = estimate.ci`,
  `covered`).
- `refuter-calibration-continuous-survival` is left as "check", with the reason "the refuters read
  tests built on the interval". That reason is wrong. The placebo reads the refits' `psi`
  (`refute.py:4770-4799`) and the subset reads `std_error` (`refute.py:4880`), and neither moves.
  Only the primary rows read `estimate.ci` (`refuter_calibration_continuous_survival.py:635-651`).

**Remediation.**

1. Add both screens to section 5. Say how their rows for the seven records are refreshed: recompute
   from the regenerated rows, or add the t to the screen's rule, reading $r$ where a record stores
   it.
2. Resolve concrete as "regenerate the Python side".
3. Resolve refuter-calibration as "primary rows move, refuter cells do not". Regenerate the
   primary phase only, or state why the whole record runs again.

### M6 (major). The shared-core change is not isolated as described

**Evidence.**

- `_derive` (`result.py:1238-1279`), which 3.1 says will "carry" the flag, is a method of
  `_TargetedRisks` (`result.py:1165`). `ContinuousLongitudinalResult` inherits it
  (`longitudinal_result.py:29, 361`). Hard-setting the flag there would give
  `ContinuousLongitudinalTMLE`'s `contrast()`/`ratio()` a t that its stored risks lack, and 1.2
  puts that estimator out of scope.
- Under `variance="influence_curve"`, `_derive` returns `run(self.estimates)`
  (`result.py:1257`). `run` goes through the generic combinators, which build fresh estimates and
  propagate `outcome_family` (`inference/results.py:763, 915, 1497`; `influence.py:3094, 3395`)
  but would drop a new field. `contrast()`, `ratio()`, `rmtl()` and `rmst()` would then silently
  lose the t on that path.
- The golden in section 6 covers `TMLE` means and a `skew_t` estimate, but not
  `ContinuousLongitudinalTMLE` or the discrete-grid survival fits that share range-logit.

**Remediation.**

1. State the propagation rule. The flag is set only in `build_estimates` (and in the stored-RMST
   negation at `result.py:1884`). Every combinator sets it on a derived estimate exactly when all
   of its inputs carry it, so it is never hard-set in `_derive`.
2. List `results.py` and the two `influence.py` builders in 3.1.
3. Add tests: a derived estimate under `variance="influence_curve"` carries the t, with a
   mutation that drops the propagation; and a bit-identical golden for a
   `ContinuousLongitudinalTMLE` `contrast()` and for a discrete-grid survival risk.

### M7 (major). Ratios and restricted means get the t with no screen and no gated reading

**Evidence.**

- `variance-rows.csv.gz` holds levels and risk differences only (6 targets × 3 times; the
  `estimand` values are `cif_regimen` and `ate_regimen`). The log-ratio and range-logit
  restricted-mean intervals under the t were never screened.
- Section 4.1 does not say which targets the new study reads.
- Science rule: an interval ships only where theory or measured evidence holds.

**Remediation.** Name the risk ratio, RMST and RMTL rows among the targets of W1-W4. Put them
under the harm clause, and report their coverage against the shipped interval. Otherwise ship the
t on risks and differences only, and keep the ratio and restricted-mean intervals as they are
until evidence exists. The `continuous-survival-functionals` regeneration then carries the record.

### m1 (minor). The code sites for the test and the reporting are wrong or missing

**Evidence and remediation.**

- The p-value locator is wrong (see the table). In `_plugin_wald_test` the range-scale branch
  (`1878-1885`) and the policy branch (`1868-1876`) both pass `df=None`, and both need the df.
- The reporting sites all key on `interval_scale == "skew_t"`:
  - `_summary/_estimates.py:164, 201-211` (the df cell and column);
  - `inference/_summaries.py:104` (the interval wording, which would print "normal");
  - `influence.py:2174` (the `to_frame` `effective_df`);
  - `interval_reference`'s `df`, hard-coded `None` on `range_logit` (`influence.py:2752-2755`, and
    its docstring at `2544`).
- List these sites in 3.1. Either add a test per site, or give the rule a reference marker that
  these sites read, rather than keeping the name `"range_logit"` with a hidden t.

### m2 (minor). The width figure does not match the declared rule

**Evidence.** "14% to 29% at treated cause 2" comes from `explore4.py`, which does not apply the
floor of 5. Under the declared ν = max(2/r², 5), `check4.py` gives a mean risk-scale width ratio
of 1.13 to 1.23 and a mean $q/z-1$ of 0.11 to 0.17:

```
v1_rar mean width ratio floored 1.222 unfloored 1.274 ; mean q/z-1 floored 0.165
v2_hea mean width ratio floored 1.200 unfloored 1.240 ; mean q/z-1 floored 0.153
v3_hal mean width ratio floored 1.227 unfloored 1.286 ; mean q/z-1 floored 0.170
v4_in_ mean width ratio floored 1.131 unfloored 1.141 ; mean q/z-1 floored 0.111
v7_qua mean width ratio floored 1.139 unfloored 1.152 ; mean q/z-1 floored 0.114
```

`explore5.py` also omits the floor. 2.9% of first-quartile fits have 2/r² < 5 (`check1.py`:
`fits with 2/r^2<5: all 0.01288 fq 0.02917`). The coverages agree to 3 decimals with and without
the floor (St against St5, `check1.py`).

**Remediation.** Quote the floored figures, and apply the floor in the screen scripts.

### m3 (minor). The docs list is incomplete, and one page is wrong

**Evidence and remediation.**

- The data-scientist page for continuous time is `docs/user-guide/survival-exact-times.md`. It
  quotes the coverages of the regenerated study and the 0.246 floor (lines 70-101). Section 7
  names `survival.md` instead.
- Add the method-evidence pages of every record that is regenerated or annotated:
  `continuous-time-survival`, `-causes`, `-functionals`, `-variance`, both bootstrap pages and
  `refuter-calibration-continuous-survival`.
- Also add `validation-grid.md`, `red-cells.md`, `docs/user-guide/inference.md` and
  `docs/examples/plots.ipynb` (it fits `ContinuousSurvivalTMLE`).
- `docs_impact` will catch these at PR time, but the plan should list them now.

### m4 (minor). The plan has no answer table for plots and assessment

**Evidence.** Process requires an answer for each plot and each refutation, validation and
sensitivity operation. The plan answers `interval_reference`, the E-value, the band and
summary/frame, and not the rest. What the code shows:

- Plots read `ci`, so they move.
- The placebo and subset refuters read `psi` and SE, so they do not move.
- The negative-control refit's Wald test (`refute.py:6882`) moves.
- `CoverageStudy` reads `_plugin_wald_test`, so it moves.
- The E-value of a ratio reads its `ci`. `evalue-limit-coverage` has no continuous-survival row
  (`grep -n continuous tests/studies/evalue_limit_coverage.py` finds nothing), so the limit still
  prints the descriptive sentence.

**Remediation.** Add the table.

### m5 (minor). The nuisance and linear-remainder statements are missing

**Evidence and remediation.**

- Section 4.1 fits "the default cross-fitted fit" only. `guide/studies.md` ("Nuisances in
  estimator studies") asks for a correctly specified arm that gates. Under the default library
  that can be that arm only if each W law, including W2's Weibull shape change and the W5
  propensity, is held by a declared Cox or logistic member. State this, and report the nuisance
  error.
- No support key or label reads a learner, so nuisance points 2-4 pass.
- `guide/science.md` ("The linear-remainder check") wants one sentence: the estimator is
  unchanged, so the remainder statement is the shipped estimator's.

## Check-by-check summary

1. Code claims: see the table and M6, m1.
2. Theory: M1. The asymptotic statement in 2.3 is correct (ν grows like n, so the t approaches the
   Wald interval).
3. Sources: no finding. The locators match `references.md`.
4. Scope: on 8.3, the t everywhere is right. Later rows pass 48 of 48 either way, and mean
   $|\mathrm{cov}-0.95|$ there falls from 0.0063 to 0.0044 (`check3.py`). A switch at
   $r = 0.125$ would add a jump. Shared-core isolation: M6.
5. Tests: M6 and m1 add the missing mutation controls. Otherwise no finding: the df=None mutation,
   the nonzero witness and the floor test can fail.
6. Studies: B1, M2, M3, M4, M5, M7. The held-out laws are held out. W1 mirrors V1 in the other
   cause, which is acceptable as a new law.
7. Plots and assessment: m4, m1.
8. Docs: m3.
9. Open questions:
   - 8.1, agree: no, the SE clause stays.
   - 8.2, agree: not in this part, state the non-nesting. $q_\nu$ reaches $t_{0.975,9} = 2.26$ at
     the sparsest rows.
   - 8.3, agree: everywhere. Add the M1 caveat for `variance="influence_curve"`.
   - 8.4, agree to regenerate `continuous-time-survival`. Also refresh the two audit-screen rows
     (M5).
10. Nuisances: m5.
11. Re-run: `explore5.py` reproduces every count in 2.2 exactly (`explore5.rerun.out`). The ranges
    in 2.1 and 2.2 are confirmed (table above).
12. Width: the price at the sparsest rows (13-23% with the floor) is acceptable on merit only if
    B1's comparator shows the allocation earns it. On these fits the t beats a global multiplier
    at treated cause 2 (0.954 against 0.931). The rejected alternatives:
    - A df from the switched variance would track the reported SE better (M1 d), and is worth a
      reported variant.
    - The skew-widened t is correctly kept as a pilot variant.
    - A bootstrap-t is the second-order candidate the plan does not consider, but it cannot be a
      default without refits. Report it where a bootstrap record exists.

    The over-coverage at control cause 2 (up to 0.972) is inside the ceiling and already 0.958-0.963
    under the shipped interval. It is no defect, but it is width without benefit, which B1's width
    report should show.
13. Prediction: consistent. The SE clause fails at treated cause 2 in three cells, so the share
    floor stays at 0.40. Shipping the gain as a better experimental interval follows from 4.2,
    which is independent of 4.3, but 4.2 as written cannot tell the t from any widening (B1).

## Remediation (rev 2)

| finding | adopted? | section changed | note |
| --- | --- | --- | --- |
| B1 | adopted | Summary, 2.2, 4.1, 4.2 | width-matched comparator declared as a variant (global factor = the t's mean critical value, fixed from the pilot); benefit clause compares the family mean of \|cov-0.95\| against it, plus a second clause against the shipped interval; widths reported per row. `explore7.out` adds the global-factor table (t 0.0090 / 0.0044 against the best global 0.0098 / 0.0083) |
| M1 | adopted | Summary, 2.1, 2.3, 7 | the t is described as an empirical widening indexed by sparsity; no mechanism claimed; IC path's 13/24 stated, the IC + t variant reported |
| M2 | adopted | 4.2 | coverage control at 0.85 s aimed at the coverage clause; harm control t_3 with the size raised until powered; identity control replaced by a comparator control |
| M3 | adopted | 1.1, 4.3 | 0.25 and no lower; conservative rows count as failing |
| M4 | adopted | 3.2, 5 | floors frozen; the variance study's readings recomputed for the record only |
| M5 | adopted | 5 | both audit screens added; concrete and refuter-calibration resolved; regenerated records gain `effective_df` |
| M6 | adopted | 3.1, 6 | propagation rule (flag set only in `build_estimates` and the RMST negation, combinators propagate when all inputs carry it); longitudinal and discrete-grid goldens |
| M7 | adopted | 1.1, 3.1, 4.1, 4.2 | ratios and restricted means read in every cell and ship the t only under their own clause |
| m1 | adopted | 0, 3.1 | p-value branches, reporting sites and `interval_reference` listed |
| m2 | adopted | 2.2 | floored widths (13% to 23%); screen scripts apply the floor (counts unchanged) |
| m3 | adopted | 7 | `survival-exact-times.md`, record pages, grid, red cells, inference guide, plots notebook |
| m4 | adopted | 3.4 | operations table |
| m5 | adopted | 4.1, 4.5 | correctly specified default fit by construction of the laws; remainder sentence |

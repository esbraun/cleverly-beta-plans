# Fix-3 plan review (rev 1)

**Verdict: amend then implement.** Counts: 3 blocker, 10 major, 7 minor, 2 nit.

Reviewed: `rows/Fix-3/plan.md` rev 1 (plans `0066716`) against cleverly-tmle `1136744`;
`rows/Fix-3/sources.md`; Fix-2 plan rev 1 (`3b20ad9:rows/Fix-2/plan.md`); `rows/Fix-2/sources.md`
on plans `origin/main` (PR #568); `band-finite-sample-plan.md` rev 2.2; `rows/Fix-8/plan.md`;
`docs/roadmap.md` owner rows 513-521; `TRACKER.md` row Fix-3. The coordinator's relays from the
Fix-2 thread (band membership, Q1 scope, the second source reading) are handled in findings 4, 6
and 7.

Scratch checks: `/tmp/claude-0/-home-user/2bf8a9fd-18b9-5a4b-b74a-ac8292602c8e/scratchpad/fix3-review/pp.py`
(exact Clopper-Pearson pass probabilities; output quoted where used). It is deleted after this
review, and every number from it is copied below.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `_wald_interval` and `_plugin_wald_test` read `reference_df` (`influence.py:814-834`, `:869-889`) | true |
| `ParameterEstimate` fields and docstring (`influence.py:672-892`); no `__post_init__` today | true |
| `has_t_reference` reads only `reference_df` (`influence.py:615-629`); band gates at `estimators/tmle.py:2326-2335`, `longitudinal/estimator.py:5872`, `:6315`, `longitudinal/structural.py:1864` | true (plan omits the `estimators/` directory) |
| withheld estimates leave the band (`estimators/tmle.py:2323-2329`) | true |
| `stamp_inference` keeps a built status under `"influence_curve"` (`influence.py:559-565`) | true |
| `minimum_reference_df` is the derived-estimate policy (`influence.py:648-669`); contrasts call it at `results.py:267`, `:893` | true |
| `delta.py` `reference_quantile` refuses `df < 1`, typed `int` (`:214-244`) | true |
| shipped `_satterthwaite_df`, `count == 1`, equals `2 (sum c^2)^2 / sum (c^2 - mean c^2)^2` (`structural.py:1151-1189`) | true by algebra: the `scale` factor cancels |
| `nu = 2m/(kappa-1) = 2K/(1-K/m)`; `nu >= 2m/(m-1)`; `nu = inf` iff `kappa = 1` | true (algebra checked) |
| all-rows against carrying-rows df `2 n_s/(kappa_s - n_s/n)`; 6.7 against 10 at `n_s = 10`, `kappa_s = 3` | true |
| population df of `ey[1][V=2]` is 17.4 | true: `PYTHONPATH=. .venv/bin/python rows/Fix-3/exploratory/nu_strat.py` prints `ey[1][V=2] truth=0.9358 kurt= 231.06 skew=-14.09 nu_pop= 17.4` |
| fold-evaluated curve scaled `n/(V n_v)` (`estimators/tmle.py:6497-6503`); Zheng-van der Laan variance (`inference/cluster.py:162-210`) | true |
| stratum curve zero off-stratum (`tests/studies/stratified_law.py:188`; `estimators/_strata.py:737-748`) | true; note `_strata.py:741` sets `variance = sum(curve^2)/n^2`, uncentred (finding 17) |
| `kish_count` at `tests/studies/evidence/simultaneous.py:333-339`, centred, `inf` for a zero curve | true |
| `Margins().calibration_coverage = (0.92, 0.98)` (`registry.py:59`); two-leg calibration rule (`property_verdicts.py:1174-1227`) | true |
| `REPLAYED = ("estimate", "std_error")` (`replay_committed.py:80-81`) | true |
| `replicate_row` (`properties.py:493-531`) | true; it reads `plugin_interval` through `reported_inference` (finding 9) |
| statuses that show their interval: `estimated_weight_plugin`, `few_cluster_plugin`, `low_dose_support_plugin`, `working_model_projection` | read at `_inference_status.py:395, 540, 571, 680`; relevant to finding 1 |
| section 3.3 sites (`_score.py:510`, `targeting_curves.py:1138`, `sparse.py:238`, `marginal.py:1181`, `multiplier.py:310, 481`, `_readings.py:337`, `bootstrap.py:448, 516`) | true, but the table is incomplete (finding 11) |
| exact pass probabilities: band at p = 0.95 is 0.9982 at R = 2,000; family of 8 is 0.9859; 0.9132 at R = 1,600; normal control power 0.9654; floor witness 0.998; masking control about 1.0 | true (pp.py: `band p=.95 R 2000 0.9982 family8 0.9859`, `R 1600 0.9887 family8 0.9132`, `normal control P(lower<0.92) p=.9247: 0.9654`, `floor witness ... 0.99832`, `masking ctrl ... p=.80 R=1000: 1.0  p=.85: 0.9865`) |
| constant-cell witness upper bound 0.024 on 0/215 | true (pp.py: `0.02434`) |
| "four one-sided shown-only cells fail at perfect calibration with probability below 1e-4" | **false** (finding 5) |
| `leverage_crossfit` SE leg passes with probability about 0.96 at R = 2,000 | **unsupported** (finding 5) |
| Kish control "power against the 0.98 ceiling about 0.85" | overstated: 0.78 (finding 18) |
| "107 / 51 / 48 / 44 of 202 canonical directories" | the family counts are true; the denominator is 134 `properties.csv` in 148 directories (finding 19) |
| Q1 of the band thread excludes logit-scale pointwise intervals | **misread** (finding 6) |
| sources: Bell-McCaffrey §4 "extremely conservative"; "may overcompensate ... below 5"; Imbens-Kolesar Welch "substantially conservative", 0.77; Pustejovsky-Tipton "4 or 5"; Fay-Graubard §2.3, §3.2; Rothe §4.1.3 | each locator says what the plan says, apart from the direction of the BM "below 5" remark (finding 15) |

## Findings

### 1. BLOCKER: the "not sticky" rule in `__post_init__` erases the constant-cell trigger and launders labelled statuses

Evidence. Section 3.1 (`influence.py` row): "when the incoming status is already that status and
the df is at or above 5, set `"influence_curve"`". Section 1.2 builds a constant-cell estimate
"with `inference="sparse_influence_plugin"`" while its df "reads moderate (median 68)", and it
gives a contrast the status "when any estimate it reads has it" even if the contrast's own df is
above 5. Both are frozen-dataclass constructions, so `__post_init__` runs on them and resets each to
`"influence_curve"`. T7 (a floored estimate becomes `"influence_curve"` after `replace`) and T18
(the constant-cell estimate keeps the status while its df is above 5) cannot both pass. The first
clause has a second fault. A status that shows its interval (`estimated_weight_plugin`,
`low_dose_support_plugin`, `working_model_projection`, `_inference_status.py:395, 571, 680`) passes
`supplies_inference` and is overwritten by `"sparse_influence_plugin"`. A later `replace` with a
healthy curve then sets `"influence_curve"` and drops the experimental label. A labelled
experimental estimate could end up looking like an ordinary supported one.

Remediation. Store the cause, not only the status. For example: a private
`_sparse_cause: frozenset[{"df","constant_cell","inherited"}]` set by builders, or a separate
`withheld_by_floor: bool` derived in `__post_init__`, with `inference` left as built. The floor
then acts through the accessors, or it sets the status only from `"influence_curve"`. Restore only
a status the floor itself set, and never touch a status set by a builder or by inheritance. Add T7b:
a constant-cell estimate and an inheriting contrast keep the status after `replace`. Add T7c: an
`estimated_weight_plugin` estimate with df below 5 returns to `estimated_weight_plugin`, not to
`"influence_curve"`, when its df recovers.

### 2. BLOCKER: `composite-high-arm` would close on fresh draws, not on the correction

Evidence. Section 2.7: `composite_high` df is 187 (148-226). The normal interval covers 0.9467 and
the corrected one 0.9483. At `nu = 187`, `t/z - 1 = 0.0028`. Section 5.5 still says the owner "closes on
a passing `composite_high` cell". That cell has the owner's law and n on new seeds, so a pass would
come from new draws: the gate passes for a reason other than the correction. The owner row
(`roadmap.md:516`) reads the red as finite-sample, with an SE ratio of 0.9342 and an empirical SD 1.066
times the bound, which is a spread reading that a t reference cannot change. The same argument is
why the plan correctly declines to close `F4-calibration-draws` (df about 780). The plan does not
apply it to `composite-high-arm`.

Remediation. Close no owner "by the correction" unless a paired clause shows that the correction
moved the reading. For example: the 99% lower bound of corrected-minus-normal coverage on the same
fits must exceed 0 and the normal interval fails on those fits, as `normal_reference_control` does
for `boundary_mean`. `composite-high-arm` then stays a standing record (section 5.5 and 6.2). The
plan may report the fresh-draw reading beside it. The `strata-boundary-mean` closure is sound,
because its paired normal control must fail with power 0.965.

### 3. BLOCKER: counting withheld fits as misses can carry an over-covering cell under the 0.98 ceiling

Evidence. Section 2.7, `logit_msm_v2_a`: corrected coverage 0.9697, withheld-as-miss 0.9607, with
0.9% withheld. The gated cell reads withheld-as-miss (section 5.1). Exact pass probability (pp.py):
`band p 0.97 R2000 0.6214` against `band p 0.961 R2000 0.9931`. So withholding raises the pass
probability of an interval that over-covers when shown from 0.62 to 0.99. In this cell the band's
upper leg passes because of withholding, not calibration. That is the over-coverage risk the
sources name (Bell-McCaffrey "may overcompensate") and the reason the plan's own declared reading
has a branch for cells above 0.98.

Remediation. Read the two legs on what each one tests. The lower leg (0.92) uses withheld-as-miss,
because that is what a user receives. The upper leg (0.98) uses shown-only coverage, because that
is the interval's own width. Recompute the pass probabilities in the design test under this rule
and declare it before the run. Apply the same rule to the n = 8,000 ladder cell.

### 4. MAJOR: band membership of withheld estimates conflicts with Fix-2 (open question 8.8)

Evidence. Section 1.2 and 8.8 keep the existing rule (`estimators/tmle.py:2323-2329`): a withheld
estimate leaves the band, so the band covers a family that changes from fit to fit. The Fix-2
thread (coordinator relay) rejects this, because a family that shrinks per fit is a different
estimand, and Fix-2's band keeps `max(Kish, 5)` for low-Kish coordinates. T6 and T10 pin the
rule that Fix-2 rejects. The two triggers also differ. A df-floored estimate has an
informative curve that the band's Kish floor can studentize. A constant-cell estimate has an SE near
1e-4 at the bound (section 2.6), so a band column studentized by it misses whatever the band does.

Remediation. Agree with Fix-2 before the declaration commit. For a df-floored estimate: keep it in
the band, withhold only its pointwise interval, and let the band read its curve under Fix-2's floor.
For a constant cell: refuse the band for that fit with a named status, which Fix-2's cell counts as
not covered. Rewrite T6 and T10 to match. Update `docs/architecture-invariants.md` (row "a band")
and the `tmle.py:2323` comment, or add a special case for the new status. Cases where membership
of an existing withheld status, such as `constant_node_plugin`, changes too need their own line
and Fix-2's agreement.

### 5. MAJOR: the sizing claims for the one-sided cells and the SE leg are wrong or uncomputed, and the family-wise probability is incomplete

Evidence. Section 5.4 says that the four shown-only cells "fail at perfect calibration with
probability below 1e-4 each". That figure is computed at the predicted 0.986 and 0.993, not at
perfect calibration. With about 834 shown fits at n = 500 (2,000 × (1 - 0.474 - 0.109)) and
true shown coverage 0.95, pp.py prints `shown-only pass 834 0.95 0.780182`. At n = 1,000 with
about 1,640 shown fits it prints `0.990891`. The SE-leg figure "about 0.96 at R = 2,000" is
labelled "the guide's 0.95 at 2,400 scaled". The guide's own curve (0.80 at 1,600, 0.95 at 2,400)
gives about 0.88 to 0.90 at 2,000. A normal-theory approximation without excess kurtosis gives
0.936, `P(|Z| < (0.07 - 2.576·0.0158)/0.0158)` with `sd(ratio) ≈ 1/sqrt(2R)`. The family-wise 0.986 covers only the 8
two-sided bands. It leaves out the SE leg, the four one-sided cells, the two `non_h1`
clauses and the witnesses, so the guide's family rule (at least 0.95) is not shown to hold. With
0.986 × 0.90 × 0.78 alone it is below 0.70.

Remediation. In the design test, compute every gated clause's pass probability at perfect
calibration, and their product. Size R, or restructure the gated set (finding 8 suggests reporting
the n = 500 shown-only cell), so the product is at least 0.95. State in the declaration the per-cell
probability at each predicted reading.

### 6. MAJOR: the exclusion of logit-scale pointwise intervals rests on a misread decision

Evidence. `band-finite-sample-plan.md` section 1 lists "pointwise intervals | unchanged, identity
Wald (owner decision; reasons in 3.2)". Section 3.2 ("Owner decision Q1") gives reasons specific to
that row's cell: "the pointwise interval is calibrated in this cell (0.9385 to 0.9500)". It is a
scope statement of the band row: that row does not change pointwise intervals. It is not a
library-wide ruling on the pointwise scale. Fix-2's decisions D1-D4 (plan rev 1 line 20) do not
exclude logit pointwise intervals either, and Fix-2 recommends "logit-scale pointwise intervals
for bounded estimates first and the t reference second" (line 19, `:325`). Fix-3 rev 1 cites Q1 as a
reason to reject the logit scale (Decision summary row 2, sections 1.3, 2.8, 8.9). On its own
exploratory numbers, logit alone is at least as good on the bounded owner cells: 0.9547 against
0.9480 on `ey[1][V=2]`, and 0.929 against 0.917 on stratified DR-TMLE `ey[1][V=2]`. The argument
that the scale "covers only bounded arm means, not contrasts" is incomplete. The band thread's
range-logit (`atanh`) covers risk differences of a binary outcome (band plan section 3.3), which
includes `ate[V=2]` and `ate[low vs high]`.

Remediation. Rev 2 must re-weigh on merit, with Q1 removed as a reason. Candidates: identity + t
(this plan), logit/atanh alone for bounded means and differences, and logit/atanh + t only where
the df is small. Declare before the run how the registered cells choose among them, for example
by a paired reading on the fresh law of finding 7. If rev 2 still picks identity + t, the reason
must be evidence or generality, stated as such. Open question 8.9 is then a design question of
this row, not an owner reopening.

### 7. MAJOR: the df rule is chosen on the diagnosis draws, and no registered cell can falsify it against Kish

Evidence. The candidates (realized-normal Kish, moment df, logit, logit + df, Kish floored) were
compared on the same 3,000 boundary fits (sections 2.7, 2.8, 8.10), and the plan chose the one
closest to 0.95. The registered small-df cells are the same laws on new seeds (`boundary_mean`,
`logit_msm_v2_a`). The other cells have large df (`mar_multi_arm_ate` about 780,
`composite_high` 187, law L "large"), so t ≈ z there. Kish at 0.974 and the moment df at 0.948
both lie inside (0.92, 0.98). Kish's control is "reported, not gated" (section 5.2), and 8.10
concedes that "marginal coverage cannot separate the two rules". So the registered study cannot
falsify the choice of moment df over Kish, and the claim that Kish over-covers stays exploratory.
The new first-hand reading (`origin/main:rows/Fix-2/sources.md`) supports the moment df on theory:
- Fay and Graubard App. B: the realized-term df `R/(1 + (R-1)/(K-1)^2)` is a Kish count of the
  squared centred terms, and it was conservative in their simulations.
- Kauermann and Carroll, Theorem 2, display (8), earlier SFB version: the coverage deficit is
  driven by `var(sigma_hat^2)/sigma^4`, which equals `2/nu` for the moment df, so the moment df
  targets that quantity directly.
Both require the variance estimate to be independent of `theta_hat - theta`, and the boundary curve
violates that (skewness -14.09, nu_strat.py output above; section 2.6's df-band table shows the
coupling).

Remediation.
- Cite FG App. B and KC (at the read locators and versions) in section 0 and 2.5 as the theory
  for preferring the moment df to Kish, with their independence condition stated.
- Add at least one fresh law not seen in the exploration, with per-fit df mostly between 8 and 40
  and a different mechanism (for example a sparse arm of a multi-arm binary point-treatment TMLE,
  or a heavy-tailed continuous outcome in a small stratum). Gate the moment-df coverage there, and
  declare a paired Kish reading as the rule's falsifier, for example "Kish shown-only coverage
  above moment-df coverage by at least x".
- Say in the plan that the boundary-law cells re-measure the rule on its diagnosis law.

### 8. MAJOR: the n = 500 and 1,000 ladder cells gate a conditional claim that cannot fail for the defect they would show

Evidence. Section 5.2 gates only the shown-only lower bound (at least 0.92). Withholding selects on
the estimated df, which tracks coverage (section 2.6: corrected coverage 0.114 below df 5 against
0.995 at 12-20). Shown-only coverage is therefore biased upward by construction (predicted 0.986
and 0.993), and the cells cannot detect the over-coverage the plan predicts. The coverage withheld
as a miss is 0.412 and 0.816, and intervals are shown in 42% and 82% of samples. The plan states
the conditioning in section 2.6 but not as a claim limit on the pages it lists.

Remediation. At n = 500 and 1,000, report rather than gate, or gate both legs on shown-only coverage
with the over-coverage branch declared. State on the inference page and the evidence page: "on
this law at n of 500 to 1,000, an interval is shown in 42% to 82% of samples, and its coverage
claim is conditional on being shown". Keep the constant-cell and floor witnesses gated: they are
sound, with powers 0.998 and an upper bound of 0.024.

### 9. MAJOR: the study harness counts floored fits with a normal interval, so the monotone argument and the PR 2 audit do not hold

Evidence. Every study row reads `plugin_interval` (`tests/studies/evidence/schema.py:46-76`,
`reported_inference`). Under the new status, `plugin_interval` uses the normal reference (section
1.2). So after PR 2 a floored fit enters `covered` with the narrower normal interval, not as a
miss. That contradicts the convention of `small-sample-wald` (withheld as a miss) and breaks
section 5.6's argument that coverage "can only rise". The audit's "neutral" test, that no fit of
20 takes the status, is underpowered: at a 1.2% floor rate, `P(0 of 20) = 0.988^20 = 0.785`. A study
classified neutral can ship 1% or more of withheld fits that its committed coverage counted as
covered.

Remediation. Define how the harness records a withheld-by-floor fit: either a `withheld` column with
coverage counted as a miss in the verdict, or the floored fit's own-df t interval as the diagnostic.
State it once in `schema.py`. Size the audit to bound the floor rate. For example, run the
data-only `constant_outcome_cells` scan on every committed seed, which needs no refit, and use at
least 300 refit replicates per cell for the df floor (99% upper bound on 0 events about 1.5%). Add
the bound on the floor rate to the worst-case shift.

### 10. MAJOR: the non-H1 masking control cannot show masking by the t reference

Evidence. Section 5.3: the control targets "a t reference that hides a first-order linear
remainder", but "the df on law L is large, so the corrected coverage stays near" the normal one.
With t ≈ z the corrected interval cannot hide anything, so the control re-measures the DR-TMLE
remainder (already registered at 0.789) and not the correction. The positive clause "corrected
minus normal at most 0.01" passes trivially at large df.

Remediation. Put the non-H1 pair where the df is small: for example law L's slow-g configuration
restricted to a small stratum, or a sparse-arm non-H1 DR-TMLE, with a predicted df of 10 to 30 and a
predicted bias. Alternatively, keep law L and state that it satisfies the guide's
non-H1-cell rule for the DR-TMLE family only, not a masking test of the correction.

### 11. MAJOR: interval and test sites missing from section 3.3

Evidence (read at `1136744`):
- `sensitivity/omitted_variable.py:2709`, `:3410`, `:2797`: robustness values read
  `estimate.reference_df`. Only `:2689` is planned, so the bounds and the robustness values would
  use different references.
- `effect_curves.py:178-202`: the heterogeneity joint test (chi-squared unless clustered) over MSM
  coefficients. It reads `.psi` and the covariance whatever the coefficients' status, so a floored
  coefficient enters a joint test. `estimators/base.py:1588` (`ProjectionCurve`) also reads
  `minimum_reference_df`.
- `estimators/_point_summary.py:951`, `:1064` read `reference_df` for the summary's t note.
- `longitudinal/estimator.py:4173`: the repeated-draw reference. The floor's rule over repeated draws
  is unstated, whereas `constant_node_plugin` uses "in at least one draw".
- Fold-level `ParameterEstimate`s (`estimators/tmle.py:6493-6503` builds `parts`) would compute a df
  and might floor at fold size.

Remediation. Give each site a decision in section 3.3, with a test. Joint tests over a set that holds
a withheld coefficient must refuse with the status reason, not return a statistic (CLAUDE.md:
refuse unsupported compositions). State whether multi-coordinate tests stay chi-squared or take an
F reference, and say why. State the floor's rule for repeated draws and fold-level estimates.

### 12. MAJOR: owner dispositions and the row's "closes when" (check d)

Evidence. TRACKER row Fix-3 closes on "one small-sample interval correction ... with its own
registered study over these cells". The plan meets that at PR 2. However, the owners' own texts
(`roadmap.md` 513-521) differ:
- `strata-boundary-mean`, `F4-calibration-draws`, `X8-logit-small-stratum`: close on "a re-declared
  cell ... or a small-sample interval correction with its own registered study passes".
- `composite-high-arm`: the same two routes in a different order.
- `X8-identity-small-stratum`, `X8-drtmle-small-stratum`: re-declared cell only.
For F4 and X8-logit, a passing corrected-coverage cell would literally satisfy "a small-sample
interval correction ... passes", although their red leg is the SE ratio, which the study does not
gate. Section 8.4 says the acceptance texts need no change. Without a clarification, the ledger
could close an SE-ratio red on a coverage cell, which is the outcome 8.4 itself calls forbidden.

Remediation (no margin or cell changes).
- `strata-boundary-mean`, pointwise cells: close on `boundary_mean` with its paired normal control
  failing. The committed rows move to a standing-record owner, as planned.
- `composite-high-arm`, `F4-calibration-draws`, `X8-logit-small-stratum`: not closed by Fix-3. Add
  one sentence to each owner row: "the correction route requires the owner's red leg to pass;
  a t reference does not move an SE ratio or a spread at df of this size". Record the fresh-draw
  readings.
- `X8-identity-small-stratum`: not closed (re-declared cell only, and the study does not gate its
  SE leg).
- `X8-drtmle-small-stratum`: stays open in fix order beside Fix-6, as planned.
- TRACKER: add to the Fix-3 row "closes at PR 2; owners close only by their own text". So the row
  closes on its registered study while four owners stay open, which matches its "closes when".

### 13. MAJOR: the docs, ledger and support list is incomplete

Evidence. `grep -rln` for the six owner ids finds files that section 6.1 does not list:
- `tests/studies/evidence/red_cells.py:429-575`: the ledger mapping that the new owners
  `F3-normal-reference` and `F3-df-conservative` need.
- `tests/studies/evidence/support_dispositions.py:56-82, 202-572` and
  `src/cleverly/_support_rows.py:1863, 2441-2552`: the owner readings quoted in support limits.
- `tests/unit/test_composite_high_arm_reading.py` and `tests/unit/test_band_shortfall_reading.py`.
A grep for interval references adds:
- `docs/architecture-invariants.md:237-244`: the derived-estimate reference policy, which contrasts
  now leave, and the band row.
- `docs/workflow.md:176-177`: the data-scientist text on the normal against the t reference.
- `docs/references.md`: the new citations.
Section 1.1 item 6 prints a `df` column whenever any df is below 1,000, which is almost every
summary at n below about 1,500. Every doctest and notebook output that shows a summary therefore
changes, and PR 2 does not list the slow notebook tests.

Remediation. Add these files to section 6.1 and the PR 2 checklist. Run
`pytest -q tests/unit/test_documentation_runtime.py -m slow` for the affected notebooks. Either
justify the 1,000 threshold against the churn or raise it, for example to print the column only
when a `t/z` widening exceeds 0.5%, or about df below 200. This is a display rule only.

### 14. MINOR: the Kish function signature conflicts with Fix-2, and the merge order with Fix-8 is unstated

Evidence. Fix-2 rev 1 proposes `kish_df(curve, cluster=None, floor=5.0)` in a new module beside
`cluster.py` (Fix-2 plan lines 68, 197). Fix-3 proposes `kish_count(curve, *, rows=None,
centered=True)` in `influence.py` (section 3.1). Fix-8 adds `|r_n|` inside `_wald_interval`
(`rows/Fix-8/plan.md:328`). Fix-3 says only "whichever lands second rebases", and neither study
measures the composed half-width `t_nu SE + |r_n|`.

Remediation. Agree one name, location and signature with Fix-2: an unfloored `kish_count` with the
cluster and rows arguments, with each row applying its own floor. State a merge order, for example
Fix-3 PR 1 and Fix-8 PR 0 in either order, then the second of Fix-3 PR 2 and Fix-8 PR 0 adds the
composed unit test. State that the composition is covered by neither study, or confirm that Fix-8's
cells have df large enough that the composition is a no-op there.

### 15. MINOR: the floor's reason text misstates what the sources say below 5 df

Evidence. sources.md: Bell-McCaffrey's remark is that the approximation "may overcompensate"
(conservative) and that the problem matters below 5 df. Pustejovsky-Tipton say Type I error is at
or below nominal above 4 or 5 df. The plan's floored fits fail the other way (corrected coverage
0.114 at n = 2,000, section 2.6), through skewness and the coupling of the estimate with its SE.
The `reason` text (section 1.2) says these sources "report the Satterthwaite reference as reliable
only above 4 or 5". That is roughly right, but it implies a cause the sources do not give.

Remediation. Base the withholding on the plan's own evidence (the erratic coverage below 5 df across
n), and cite the sources only for "no source calibrates below about 5 df".

### 16. MINOR: one-sided uses under heavy skew

Evidence. `omitted_variable.py:2689` would take `one_sided_quantile(level, effective_df)`. On the
boundary curve (skewness -14.09) a symmetric t calibrates two-sided coverage only. The plan reports
lower and upper miss rates but makes no one-sided claim.

Remediation. State on the sensitivity page that a one-sided limit takes the t widening as a
conservative adjustment without a calibration claim. Optionally report one-sided miss rates per
cell, which the study already records.

### 17. MINOR: the centring rule differs from the stratum variance

Evidence. `_strata.py:741` reports `variance = sum(curve^2)/n^2` (uncentred) with
`covariance_rule="centered"`. The plan centres `u` when the rule is `"centered"`.

Remediation. State that the df centres within the carrying rows while the stratum variance is
uncentred, with an error of order `1/m`, or read the df's centring from the variance's construction.

### 18. MINOR: the Kish control's power is overstated

Evidence. pp.py prints `band p 0.974 R2000 0.2171`, so the power against the band at 0.974 is 0.78,
not "about 0.85".

Remediation. Correct the figure. It does not change the "reported" decision.

### 19. MINOR: count of canonical directories

Evidence. `find tests/canonical -name properties.csv | wc -l` gives 134. `find tests/canonical
-mindepth 1 -maxdepth 1 -type d | wc -l` gives 148. The plan says 202.

Remediation. Correct the figure.

### 20. MINOR: the floor's withholding probability relies on the estimated df

Evidence. The df floor reads `nu_hat`, whose sampling spread is large at small m: the 10% to 90%
range is 9.9 to 28.3 at a population value of 17.4. Withholding is therefore a random selection
correlated with the estimate (finding 8). The plan treats this only through the ladder table.

Remediation. Report the floor rate against the population df on each cell, which `nu_strat.py`
already computes for the stratified law. Say on the inference page that the withholding decision
is itself data-dependent.

### 21. NIT: "bit-for-bit" structural refactor

Evidence. The refactored `count == 1` branch computes the same value through different float
operations.

Remediation. Pin it at a relative tolerance of 1e-12 (`guide/studies.md`: "use a tolerance").

### 22. NIT: file paths

Evidence. The plan cites `tmle.py`, `_strata.py` and `ctmle.py` without `estimators/`.

Remediation. Use full paths.

## Answers to the plan's open questions

- **8.1** Reserving F41 is fine. Coordinate with Fix-8 as planned.
- **8.2** Keeping the owner studies' rows as records is consistent with the red-cell rule. Their
  non-red verdicts are lower bounds only after finding 9 is fixed: floored fits must count as
  misses, or the argument fails.
- **8.3** `F3-df-conservative` as a standing-record owner is fine, provided the upper leg is read
  on shown-only coverage (finding 3).
- **8.4** No acceptance text changes, but add the clarifying sentence of finding 12. Close
  `composite-high-arm` only with a paired gain (finding 2).
- **8.5** Two PRs: agree.
- **8.6** Print the column at a threshold that keeps doc churn sensible (finding 13).
- **8.7** Keep the threshold and reword the warning: agree.
- **8.8** Resolve as in finding 4: a df-floored estimate stays in the band; a constant cell refuses
  the band with a named status.
- **8.9** Not an owner reopening. Re-weigh in this row on merit (finding 6).
- **8.10** Share an unfloored `kish_count`. Keep the moment df and withholding for pointwise
  intervals, supported by FG App. B and KC on theory, and test the choice against Kish on a fresh
  law (finding 7).

## Check-by-check summary

1. Code claims: findings 1, 9, 11, 17, 22; the rest verified (table).
2. Theory: the derivation is correct. The linear-remainder table matches the audit, and no family
   changes status. Asymptotic validity holds by Slutsky, and the finite-sample claim is limited to
   the study. Findings 7 and 16 limit the theory support.
3. Sources: finding 15. The other locators check out.
4. Scope: findings 6 and 11. No choice is made for study cost.
5. Tests: the mask, floor and trigger witnesses exist. Findings 1 (T7 against T18) and 4 (T6, T10)
   need changes.
6. Studies: findings 2, 3, 5, 7, 8, 10.
7. Docs: finding 13.
8. Open questions: answered above.
a. Findings 7 and 11. Per-estimate rows: verified. Cross-fitting: no finding.
b. Findings 9 and 13. The candidate moved studies include every stratified study
   (`drtmle_stratified`, `fold_evaluated_strata`, `learned_rule_strata`, `tmle3_stratified`,
   `tmle3_stratified_msm`, `npcausal_stratified_incremental`,
   `drtmle_oat_per_arm_strata_missing`), sparse-regimen longitudinal studies and heavy-weight laws
   (Fix-5's cells). The audit can identify them only after finding 9 is fixed.
c. Findings 8 and 20. The trigger needs per-family builders, as planned. A continuous outcome
   triggers only in a cell with one distinct value, weights through positive mass, and folds through
   the whole-sample rows, which is acceptable.
d. Finding 12.
e. Finding 6.
f. Findings 4 and 14.

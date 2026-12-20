# Review 4 of the X151-F5 0.2.12 plan (confirming check of rev 4)

Reviewer: Opus confirming check, 2026-12-20. Subject: `plan.md` rev 4 at plans `da2f4510bab`
(branch `claude/x151-f5-v0212-plan`), against `plan-review-3.md` and its remediation table.
Library: `claude/x151-f18-calibrated-g` at `8e45c131`.

The scope was narrow, and design questions that were already settled stay closed. This check
covers four things: whether review 3's findings are resolved, whether the cost arithmetic and the
cap rule hold, whether the `known_check` finding holds, and whether rev 4 adds a blocker or a major.
The probes took under a core-minute. I re-ran `known_check.py`, ran an extended variant check of my
own, recomputed `cost4.py` by hand against `out/timing4.txt` and the point-estimands
`pilot-timing.csv`, and recomputed the witness power table with `scipy.stats`. The scripts are
summarized at the end.

**Verdict: one major to fix first; otherwise ready to execute.** Rev 4 resolves both majors and
all seven should-fix items. The cost figures agree with the measured timings, and the cap rule is a
real stop. The `known_check` finding holds and extends to every block C variant.

Rev 4 adds one major, M4-1. The new df-cap scope candidate is ranked by (ii), which reads the SE
ratio with the t quantile divided out. That reading is blind to the scope's main effect. Inside
the scope the clustered term is zero, so (ii) favours "every fit" whenever both scopes are
eligible, and the tie-break also goes to "every fit". This contradicts 4.3's "it can win only
where the uncapped form fails a bar". The fix is one rule in 5.6, a post-processing that adds no
draws. Four minors follow, and each can be fixed in 5a or 5b.

Counts: **0 blockers, 1 major, 4 minors.**

## 1. Review-3 findings

| finding | status | note |
| --- | --- | --- |
| M3-1 block C cost and DRTMLE replays | **resolved** | Main fits are measured (`out/timing4.txt`). Known-g families take no replay, which holds (section 3). Strata `drtmle_known` runs on the dev block only, at four J. C-c is re-costed with the strata and three-arm times. A step past the descoping order and an in-run stop are both added. O-1 is restated |
| M3-2 sparse-arm witness power | **resolved** | Now a fail-only-if test: one-sided 95% CP upper bound < 0.94, pooled per estimand over J, with each J reported. The power table is exact (section 2.3) |
| S3-1 count floor and block C shift | **resolved** | Below c < 2 (1 − 2A + B < 1/2) the fit is labelled, with m = 3 + b and df = 1, and a c = 1.5 witness checks it (an unfloored factor gives 5 and fails). The shift table matches `out/cshift.txt` cell by cell. The claim that K1 removes about 17% checks: √(1.597/2.319) = 0.83 at c_fac = 3.35 and κ = 2.42 |
| S3-2 (a)-(d) df-cap edges | **resolved** | (a) The witness uses c_S ≈ 10, and `W_heavy` is designed for c_S of 8-15. (b) The count floor holds the clustered df at 1 or more. (c) The cap is called a bound, and s_R and c_S/s_R² are reported. (d) A contrast's df is capped at the minimum c_S over its arms |
| S3-3 constant weights; weighted clustered fits | **resolved** | Constant weights read as unweighted, with an invariance witness at 1 and 3. The scope of the unweighted cap is now a selection candidate. Inside the scope the clustered term is K1, with a mutation witness. Under the "every fit" scope this makes the shapes coincide (K1 is identically 0 when df ≤ c_S − 1). 4.3 states this. How the new scope candidate is ranked is M4-1 |
| S3-4 fluctuation witness | **resolved**, with one wording slip (m4-2) | Uses 2,000 draws, the ratio of means against 1.0560, and a tolerance of 0.001, which is 5 SE. Two-sided P = 5.7e-7, as stated |
| S3-5 jackknife keys | **resolved** | The cost of 4-5 core-hours checks: 4 families × 2 laws × 1,200 draws at J ∈ {10, 15, 20, 30} comes to about 4.8. The unpaired forecast is named. The disposition of a key still red after step 7 is declared in section 2 |
| S3-6 k1 | **resolved** | S′ and W replay six variants, which matches `d1_select.VARIANTS`. C and H replay raw, k1, k5 and k10 on the estimated families, the fit itself is k20 (`PROPENSITY_CALIBRATION_MIN_TREATED = 20`), and known-g families replay none. `cost4.py` counts REP = 4 |
| S3-7 every owned clause | **resolved** | 5.4, the clause table and 5.6 (i) read every clause of the owning verdict, including I6's coverage band (0.92, 0.98). Block H records c_S |
| m3-1 to m3-6 | resolved | as in the remediation table |

## 2. Cost arithmetic and the cap

### 2.1 Per-draw inputs against `timing4.txt`

`cost4.py` takes its main-fit times from `out/timing4.txt`. Those are in_sample 0.021, stacked and
d5 0.035, fold 0.043, `drtmle_known` 0.75, and per strata option 0.050/0.066 and 0.075/0.105,
plus 3.56 for `drtmle_known`. It assumes a replay factor of 0.6 and four replays on estimated
families only. Recomputed by hand:

| line | recomputed | plan |
| --- | --- | --- |
| C-a per draw, J ≥ 8 / J = 6 / J = 4 | 1.886 / 0.946 / 0.854 s | 1.9 / 0.9 |
| C-a: 2 laws × 1,200 × (6 × 1.886 + 0.946 + 0.854) | 8.74 h | 8.7 |
| C-b per draw, J ≥ 8 / 6 / 4; total | 1.340 / 0.400 / 0.308 s; 5.83 h | 1.3 / 0.4; 5.8 |
| C-c strata TMLE: 2 options × 0.706 s × 2 laws × 7 J × 1,200 | 6.59 h | 6.6 |
| C-c strata `drtmle_known`: 2 × 4 × 600 × 2 × 3.56 s | 9.49 h | 9.5 |
| saving of dev-only at four J, against both blocks at six J | 28.5 − 9.5 = 19.0 h | 19 |
| C-c share3: 2 × 7 × 1,200 × (2.0 × 1.36 + 0.3) | 14.09 h | 14.1 |
| C-c share/crd: 3 × 7 × 1,200 × (1.1 × 1.36 + 0.3) | 12.57 h | 12.6 |
| C-e | 3.01 h | 3 |
| C total | 61.5 h | about 62 (cap 70) |
| step 5: 0.2 + 22 + 8.8 + 61.5 + 5 + 2 + 13 | 112.5-113.2 h | about 113 |
| caps: 0.2 + 26 + 11 + 70 + 8 + 2 + 13 | 130.2 h | 130 |
| 5c (step 5 less S's re-read and the pilots) | 100 / cap 117 | 100 / 117 |
| descoping steps 1-4 | 12.6, 1.3, 7.5, 12.1 → C at 28.1 | same |
| descoped step 5; cap (C's cap scaled to 70 × 28.1/61.5 = 32) | 79.8; 92.2 | about 79; about 92 |
| O-1's "34 core-h" | 113 − 79 | 34 |
| wall time: 100 core-h on 2 × 4 cores | 12.5 h plus overhead | 13-15 h |

The pilot inputs check against `tests/canonical/few_cluster_point_estimands/pilot-timing.csv`.

- **Strata laws.** The pilot reads 2.83-2.97 s a draw per option (median over J). This machine
  reads 3.87 s at J = 10, so the 1.36 machine factor holds. Review 3's "2.26-2.38" was a different
  summary, and the plan's 2.85 is the right one.
- **share3.** The pilot reads 1.94-2.02 s.
- **share/crd `plain`.** The pilot reads 1.30, 1.32 and 0.47 s.
- **J = 6 on all three.** It reads 0.1-0.2 s there, because `drtmle_known` starts at J = 8. Pricing
  J = 6 at the J ≥ 8 median therefore overstates C-c by about 1/7 on those laws. The error is
  conservative.

The +0.3 s replay allowance on share3 and share/crd is not derived from a measurement, and the 0.6
replay factor is not measured. Section 10 names both. Their exposure is small:

- At a replay factor of 1.0 in place of 0.6, C-a and the strata TMLE lines grow by about 4
  core-hours. C would then be about 66, still under its cap of 70.
- The 2,400-draw top-up at J = 6 is short by 0.4 core-hours (m4-3).

### 2.2 The cap rule

The cap rule is a real stop at both points:

- **Before the run.** If the smoke still projects block C over 70 after step 4, C does not start.
  The runner files the smoke's figures, and O-1 returns to Eric. Every other block that projects
  over its cap stops for a decision before it starts.
- **During the run.** A block that reaches its cap stops, and no block runs past it.

One consequence is under-specified (m4-1). The text says only that "the selection reads what
finished".

### 2.3 The witness power table (4.2)

These are exact binomial figures for fail-only-if, one-sided 95% CP upper bound < 0.94:

| n | fails at point ≤ | P(fail) at 0.95 | 0.94 | 0.92 | 0.90 |
| --- | --- | --- | --- | --- | --- |
| 600 | 0.9217 | 0.0019 | 0.040 | 0.58 | 0.97 |
| 1,200 | 0.9275 | 0.00045 | 0.042 | 0.84 | 1.00 |
| 1,800 | 0.9300 | 0.00013 | 0.044 | 0.95 | 1.00 |

These match the plan's table.

## 3. The `known_check` finding

**It holds.** Re-running `probes/known_check.py` reproduces `out/known_check.txt` to every printed
digit:

- 0 for `drtmle_known`, `tmle_in_sample_known` and `tmle_stacked_known`;
- 2.16e-2 and 6.02e-2 for the two estimated controls.

The mechanism is structural, not numerical. `TMLE._variance_mechanism` returns `None` before any
calibration when `type(nuisance.propensity) is not Propensity` (`tmle.py:9616-9634`). A declared
`KnownPropensity` therefore never reaches the calibration, whatever `_calibrates_variance` or
`PROPENSITY_CALIBRATION_MIN_TREATED` says. `DRTMLE` subclasses `TMLE` (`drtmle.py:511`), and its
targeted mechanism is calibrated only "on a fit whose fitted one qualifies", which a declared
mechanism does not.

`known_check` toggles only `_calibrates_variance`. `d1_select.py:403-417` also sets
`PROPENSITY_CALIBRATION_MIN_TREATED` per variant, so I checked the full variant set: raw, k1, k5,
k10 and k20, set exactly as `d1_select` sets them (`r4/known4.py`). The check compares ψ, SE,
`reference_df`, `ci()`, support, `floor_reason` and `effective_clusters` against k20. The results:

| family | law, J | draws | all fields identical across the five variants |
| --- | --- | --- | --- |
| `drtmle_known` | unequal_arms, 8 | 1 | yes |
| `tmle_in_sample_known` | equal10, 10 | 2 | yes |
| `tmle_stacked_known` | unequal_arms, 4 | 2 | yes |
| `tmle_stacked_d5_known` | unequal_informative, 4 | 2 | yes |
| `tmle_fold_evaluated_known` | equal10_arms, 8 | 1 | yes |
| point-estimands `tmle_in_sample_known`, `tmle_stacked_known` | equal10_strata `stratum_cluster`, 10 | 1 each | yes |
| controls: `tmle_stacked_estimated` (unequal_arms, 4), `tmle_in_sample_estimated` (equal10, 10), point-estimands `tmle_stacked_estimated` (strata, 10) | | 1 each | no: max SE change 21%, 12%, 20% |

Known-g fits therefore need no replays on block C, and the M3-1 resolution that rests on this
stands. The 5b parity check on 20 draws a law is the right guard against a future change in the
gating. It should toggle `PROPENSITY_CALIBRATION_MIN_TREATED` as well as `_calibrates_variance`,
as `d1_select` does (m4-4).

## 4. New in rev 4: blockers and majors

No blocker. One major, M4-1, follows the list below. These rev 4 changes were checked for new
defects:

- **The df-cap scope candidate** (S3-3). It is a post-processing of the records and adds no draws.
  How (ii) ranks it is M4-1.
- **The count floor.** Its values (3 + b, df = 1) are continuous with the exact form at c = 2.
- **Strata `drtmle_known` on the dev block only.** Its keys at J = 15 and 30 are band forecasts,
  and its held read is the regeneration's. Both are disclosed in 5.3 and section 10. Each block C
  J-band still reads at least one fitted J for this family: {7-10} reads 8 and 10, {11-20} reads
  20, and {21-39} reads 39.
- **The Regen disposition rule** in section 2. Every still-red key gets one of two dispositions.

### Major

#### M4-1. Selection step (ii) cannot see the df-cap scope, and it ranks the inside of the scope as narrower

5.6 step 1 adds the scope {weighted fits only, every fit} as a candidate dimension. 4.3 says the
"every fit" scope "can win only where the uncapped form fails a bar". The rule does not do that,
for three reasons:

1. **(ii) is blind to the t quantile.** (ii) ranks by "pooled mean SE/SD". On S′, W and H that is
   `sparse_arm_support.se_ratio`, built on `half_width(z)` = (hi − lo)/(2·t.975(df))
   (`sparse_arm_support.py:1363-1370`, used by `d1_select.py:653`). The t quantile is divided out.
   The block C band ratio is "mean(hw)/sd(psi)" in the same terms. The scope's main effect is the
   df cap at vs(h) − 1 on unweighted fits, which is a quantile, so (ii) does not see it.
2. **Inside the scope the clustered term is zero.** 4.3 says the clustered term is K1 inside the
   scope, whatever the shape. K1 = κ(1/c_S − 1/(df + 1))₊ is 0 once df ≤ c_S − 1. Under "every
   fit", every clustered unweighted fit therefore loses its κ term from the SE and pays for it in
   the quantile instead. Under "weighted fits only" those fits keep a nonnegative term in the SE.
   So (ii) reads "every fit" as narrower, or equal, on every reading. On unclustered unweighted
   readings the SEs are identical.
3. **The tie-break also favours it.** The remaining ties go to "every fit".

The consequence: whenever both scopes are eligible, the rule picks "every fit". That adopts
t(vs(h) − 1) on every unweighted fit in the library, about 4.6% wider at vs = 20 and c_lab = 60.
The evidence step that 4.3 describes, the theory read against D5's and D-F18-2's support for
t(c_lab − 1), is never made. This is the S3-7 mechanism again: width moved from the SE into the
quantile, where the reading does not see it. Here it acts in the selection rule itself.

**Fix**, local to 5.6, and a post-processing with no new draws:

- Choose the scope after the shape, κ and b. Take "weighted fits only" unless it is ineligible or
  clears fewer owned reds under (i). Take "every fit" only then.
- Or rank scopes in (ii) on the width the user receives, mean(hi − lo)/(2·1.96·sd(ψ)), and send
  remaining ties to "weighted fits only".

Either way, state that the remaining ties go to the scope 4.3 describes, and check that 4.3's
sentence holds under the rule as written.

### Minors

- **m4-1. The selection on a partly finished block C.** If block C stops at its cap mid-run, its
  unfinished (law, J) cells are "unread … never passed". Eligibility (a) is "no validity bar
  fails", so an unread validity cell does not block a candidate. Selection could then proceed with,
  for example, the J ≤ 6 coverage unread.

  Say in the runner brief (5b) which of two rules applies:
  - Block C runs its cells in an order that reads every band's validity bars first. For example,
    run one dev pass over every (law, J) at reduced R, then top up.
  - Any validity cell left unread by a cap stop sends 5d to a decision, as step 5 does.
- **m4-2. The fluctuation witness's mutation sentence does not apply.** The witness compares
  mean(JK)/mean(HC0) with the trace value 1.0560. The library's factor does not enter that
  comparison, so "a mutation to today's factor shifts the target by 0.04 and fails" cannot happen
  in this witness. The factor's mutations are caught by the exact C2 witness above it. Drop the
  sentence, or name the mutation this witness does catch: a fluctuation that ignores the weights,
  or one that is not refitted on deletion.
- **m4-3. C-e's J = 6 top-up is under-counted.** Running 2,400 draws a block at J = 6 is 4,800
  draws against 1,200, which adds 3,600 draws. `cost4.py` adds 1,800 (`1800 / R * arm(6)`), so C-e
  is about 3.4 core-hours, not 3.0. If only the dev block tops up, as the witness reads dev, say so
  and the 1,800 stands. Either way C stays under its cap.
- **m4-4. The 5b known-g parity check should toggle k as well.** The check should set
  `PROPENSITY_CALIBRATION_MIN_TREATED` per variant, as `d1_select.py:409-412` does, and not only
  `_calibrates_variance` as `known_check.py` does. It should also compare the interval and the
  labels, not only the SE. `r4/known4.py` does both and passes today.

## Scripts

- `probes/known_check.py`: re-run unchanged from the library worktree. Its output is identical to
  `out/known_check.txt`.
- `r4/known4.py` (reviewer's scratchpad, about 45 lines). For each family, law and J above, it fits
  each draw under the five variants. It sets `TMLE._calibrates_variance` and
  `tmle.PROPENSITY_CALIBRATION_MIN_TREATED` per variant, as `d1_select` does, and compares the
  fields listed in section 3 against k20. The arm-means families are fitted through
  `few_cluster_arm_means.fit_estimates`, and the point-estimands ones through
  `few_cluster_point_estimands.fit_result` on `equal10_strata`. Wall time is 7 s.
- Pilot timing: `pilot-timing.csv` of `few_cluster_point_estimands`, cpu_seconds/replicates by
  (law, option, J).
- Witness power: `scipy.stats.beta.ppf(0.95, k + 1, n − k) < 0.94` solved for k, and `binom.cdf`.
- Cost: `cost4.py`'s formulas re-evaluated by hand (section 2.1).

## Remediation (rev 4.1, row thread)

| finding | disposition | where |
| --- | --- | --- |
| M4-1 scope blind in (ii) | adopted: scope chosen after shape, κ, b; default "weighted fits only" unless it fails (a)-(d) where "every fit" passes, or loses on (i); ties to "weighted fits only" | 5.6 step 1 |
| m4-1 cap stop leaves validity cell unread | adopted: validity cells run first per J-band; an unread one makes the band ineligible and returns to review | 5.6, after step 6 |
| m4-2 fluctuation witness mutation sentence | adopted: names the mutations it catches (weighted fluctuation, A/B) | 5.2 |
| m4-3 C-e top-up count | adopted: +3,600 over both blocks, C-e about 3.4 core-h (C about 62, cap 70 unchanged) | 5.8 |
| m4-4 known-g parity breadth | adopted: all five variants, psi/SE/df/interval/label/floor reason | 5.2, 5b |

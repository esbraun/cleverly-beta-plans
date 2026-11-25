# X123 part (d) plan review (plan-d.md rev 1)

**Verdict: amend then implement.**

Counts: 1 blocker, 3 major, 7 minor, 2 nit.

Code read at cleverly-tmle `d30703e` (`git log --oneline -1` prints
`d30703e Merge pull request #750 ...`). Probes ran with `.venv/bin/python` and
`PYTHONPATH=/home/user/cleverly-tmle`. The scripts are in `/tmp/claude-0/x123/scratch-d/`
(`probe1.py`, `probe2.py`, `probe3.py`).

## Verified plan claims

| claim | where | result |
| --- | --- | --- |
| `RegimeMean` 2507, `RegimeContrast` 2531, `LearnedRuleValue` 2581, `OptimalRuleValue` 2653, `LEARNED_RULE_ESTIMANDS` 2826, `PointEstimand` 3054, `_STRING_ESTIMANDS` 3081, `_declared_interventions` 4134, `_point_functional` 4308 | study.py | correct |
| the rule rides in `interventions` | study.py:4323-4326 | correct |
| identification text of the learned-rule axis | study.py:3394-3420 | correct |
| `refuse_learned_rule_composition` call; intermediate checks; generic sequence check and `refuse_mixed_interventions` call | study.py:4921-4926, 5028-5051, 4936-4956 | correct |
| `(kwargs["learned_rule"],) = functional.interventions`, `estimands=(functional.target,)` | study.py:6898-6901 | correct |
| key/estimate guard | study.py:7036-7043 | correct (raises at 7039) |
| method and longitudinal refusals keyed on the axis | study.py:5975-5985, 6296-6297, 5084-5097 | correct |
| `Static` 212, `Rule` 267, `Stochastic` 351; `LearnedRule` branch of `refuse_mixed_interventions` | base.py:212/267/351, 545-560 | correct |
| `CONTRAST_TARGETS` | learned.py:1997-2001 | correct |
| `_LearnedRuleRegimes` | learned.py:1619 | correct, but its `values` is an `(n, K, R)` *density* array (docstring 1625-1628); see M2 |
| refusal table | learned.py:2812-2849 | correct |
| `_ey_known_regime` 758, `_ate_learned_rule` 778, `_learned_column_contrasts` 800; targets 1166-1206 | targets/builtin.py | correct. `_learned_column_contrasts` differences every non-learned code in `ctx.means` |
| a known `Stochastic` is `P6` on the regime axis | _support.py:717-721 | correct |
| qualifier `known_regimes` | _support.py:890-894 | correct |
| T19/T20 are separate regime-axis rows | _support_rows.py:656-662 | correct |
| T44 limits name only Rule regimes and more than two regimes | _support_rows.py:1207-1209 (plan says 1210-1213) | correct text, line off by 3 |
| `T57.known_regimes` | _support_rows.py:1490-1500 | correct; qualifiers `("known_mechanism", "known_regimes")` |
| T44 cost | `tests/canonical/learned_rule_contrast/README.md:83` "about 0.38 core-s per property draw"; `run.log` "wall seconds: 1205.8" on 4 cores | correct |
| notebook random offer is `0.5·1{need > 0}`, `density_kind="known"` | treatment-rules.ipynb, cell at source lines 907-923 | correct. It runs through `RegimeMean`, not beside a learned rule, so the label fix leaves the notebook unchanged |
| `RefusalReason` values | _refusal.py:49-53 | correct |
| contrast variance rule | point-treatment-tmle.md:2123 (plan says 2122) | correct text, line off by 1 |
| projection argument for the contrast | point-treatment-tmle.md:2126-2141 | correct record. It needs *both columns to share g* (2135-2138), which is false for a natural-course column (B1) |
| composition table | point-treatment-tmle.md:2151-2157 (plan says 2177-2183, which is the study paragraph) | wrong lines |
| placebo of a contrast runs against 0 | point-treatment-tmle.md:2467 is the frozen-rule row; placebo rows are 1435 and 2568 | wrong citation; the claim itself holds (a placebo makes every regime value `E[Y]`) |
| **Labelling defect: a known `Stochastic` beside a learned rule reads supported** | probe1.py | **confirmed**. Every row of `TMLE(learned_rule=LearnedRule(), interventions=[Stochastic(coin), Stochastic(offer), Static(0)], n_folds=10, cv_evaluation=True, ...)` on both RM30 laws prints `supported` with the T44 measured text. Qualifiers must match exactly (_support.py:411-436), and the key holds only `known_regimes` |
| T58 is free | grep | **confirmed**. No `T58` in cleverly-tmle `src/ tests/ docs/` at `d30703e`. The `_support_rows.py` heads of the four open PRs (#748 `fix9/landing`, #749 `claude/x54-part-e`, #751 `claude/x6-in-sample-support`, #753) top out at `T57` (`gh api .../contents/src/cleverly/_support_rows.py?ref=<branch>` piped to `grep -o 'f"T5[6-9]\|"T5[6-9]'`). No other plan in the plans repo names a T58 or a later T id. The study name `learned-rule-contrast-comparators` is unused |

### Judgment of the claimed defect

The defect is real and the fix is the right kind. The regime axis gives a known stochastic regime
its own family (P6, row T20) because a non-one-hot `g*/g` changes the column's clever covariate
and variance. T44 measured only one-hot columns (`Static(1)`, `Static(0)`). It extends to a known
`Rule` by the bit-for-bit witness W-c2, and a one-hot rule is the same arithmetic as a static arm.
No witness or limit sentence covers a stochastic column, so the label claims more than the row's
evidence and limits say. Keying a qualifier and gating on a study is consistent with the regime
axis. See m3 on how the qualifier is detected.

## Findings

### B1 (blocker). The natural-course contrast's projection step is wrong, so its misspecified-outcome variance is not conservative

Plan section 2, "Inherited limits", says: "The natural-course column has no g, so it adds no
projection term, and the contrast's projection is `Π(D_L − D_N | T_g) = Π(D_L | T_g)`." The
second equality is false. `Π(Y − μ | T_g)` is `Q̄_0(A, W) − Σ_a g_0(a | W) Q̄_0(a, W)` in the
nonparametric model, and in the logistic-score span it is `E[(Y−μ)s'] I⁻¹ s` with
`E[(Y−μ)(A−g)W] = E[g(1−g)(Q̄_0(1,W) − Q̄_0(0,W))W] ≠ 0`. The first half of the sentence is the
correct fact, and it is what breaks the inherited argument. `Ȳ` does not depend on `g_n`, so the
true curve of the contrast is `(D_L − Π(D_L | T_g)) − D_N`, not `X − Π(X | T_g)` with
`X = D_L − D_N`. The shipped argument (point-treatment-tmle.md:2135-2138) needs both columns to
share the fitted g. Here the variance gap is
`Var(X) − Var(X − P) = Var(P) − 2 Cov(D_N, P)` with `P = Π(D_L | T_g)`, and this can take either
sign.

Evidence (`probe2.py`): N = 400,000 draws, the RM30 interaction-logistic limit `Q̄_∞`, one
logistic fluctuation, the true g, and projection on the logistic score `(A − g)(1, W1, W2)`:

```text
misspecified_limit eps=-0.0032 Var(P)/Var(DL-DN)=0.00079 2Cov(DN,P)/Var=0.00596 reported/true SE ratio=0.9974 Pi(DN|Tg) sd / sd(DN)=0.098
   value alone reported/true=1.0002
non_exceptional eps=0.0001 Var(P)/Var(DL-DN)=0.00000 2Cov(DN,P)/Var=0.00002 reported/true SE ratio=1.0000 Pi(DN|Tg) sd / sd(DN)=0.126
   value alone reported/true=1.0000
```

On `misspecified_limit` the value alone is conservative (1.0002), as the T44 record says. The
natural-course contrast is *anti*-conservative (0.9974). The effect is small on this law, but the
claim is wrong in direction. The `conservative_coverage` cell (coverage lower end ≥ 0.92 at
3,200 draws) passes whatever the sign, so the gate would pass while the docs repeated a false
conservativeness claim.

Remedy:

- Rewrite the paragraph to say that the interval is exact when `Q̄` is consistent (`P = 0`) or g
  is known (no projection). With a misspecified `Q̄` and a maximum-likelihood g, the
  natural-course contrast has no conservativeness result: the reported variance misses
  `Var(P) − 2 Cov(D_N, P)`, of either sign. Carry that sentence into point-treatment-tmle.md, the
  T58 limits and the docstrings.
- The design test computes this predicted ratio on `misspecified_limit` (about 0.997), and the
  T58 limits state that the cell measures coverage only and cannot see the term, as T44 does for
  its 1.0005.
- Open question 1 stays "ship", with this limit.

### M1 (major). The T58 row keys do not match the study's fit

`SupportKey.differing_axes` (_support.py:411-436) requires equal qualifier sets. The declared fit
holds `Stochastic(coin)`, `Stochastic(offer)` and `NaturalCourse()` together, so its key carries
`{known_regimes, known_stochastic_regimes, natural_course}`. The rows `T58.stochastic.<report>` and
`T58.natural_course.<report>` (plan 5, "policy") must each declare one qualifier set. With the
obvious sets (`{known_regimes, known_stochastic_regimes}` and `{known_regimes, natural_course}`),
neither row covers the fit the study ran. Each covers a composition no cell fitted: stochastic
without the natural course, the natural course alone, and either beside `Static`. The typed
witness of W-d1 (`(Static(0), offer)`) is one of those.

Remedy: declare the qualifier set of every row explicitly. Either add the combined row
`{known_regimes, known_stochastic_regimes, natural_course}` beside the two single ones, with
limits that rest the single and mixed-with-Static compositions on the joint-stack argument and
witnesses (as T44 does for more than two regimes), or fit the separate configurations in the
study. State "each conditional on its own labels' verdicts" in terms of those labels.

### M2 (major). How the natural-course column is stored is unspecified, and about 20 consumers read the regime density array

The plan puts the column "at its code, with no density and no fluctuation" in `_LearnedRuleRegimes`
(plan 3). That set's `values` is the `(n, K, R)` array of densities (learned.py:1625-1628), and
these read it:

- the clever covariates (targeting.py:527, tmle.py:7634, tmle.py:8383);
- the omitted-variable regime bound (omitted_variable.py:1916, 1995, 2093, 3466);
- the learned-rule helpers (learned.py:1615, 1672, 1820, 1872);
- IPTW (iptw.py:1932) and the regime support report (interventions/support.py).

Command: `grep -rn "regimes\.values" src/cleverly --include=*.py`. Any slot value is wrong for
some reader. `g* = g_n` turns the plug-in into `Σ_a g_n Q̄*`, not `Ȳ`. Zeros or NaN break the
positivity report and the regime bound. The plan's omitted-variable change cites only
omitted_variable.py:115 and :786, the arm-axis rule. The learned-rule regime-bound path that would
read the column is not in the code table.

Remedy: keep `NaturalCourse` out of the density array. Compute `ey_natural_course` from `Y`,
folds, weights and strata as its own entry of `ctx.means` (or its own target build), and give
`_learned_column_contrasts` the same `LEARNED_RULE_CODE`-minus-code arithmetic on it. If the plan
keeps a column, it must name the sentinel and list each consumer above with the behaviour and the
test that pins it. Either way, add the omitted-variable learned-rule path and the
regime-support/positivity report to the code and test tables.

### M3 (major). The new target misses three registry gates

A new registered target `ey_natural_course` trips three fast-tier gates the plan does not list:

- `tests/unit/test_registry.py:165-180`: `cleverly._typing.EstimandName` must equal the target
  set.
- `test_registry.py:83-104` (`TestOracleCoverage`): every reported name needs a longhand branch
  in `tests/discrete_law.py`'s `functional`. Today `ey_known_regime` has one at
  discrete_law.py:368-389.
- `test_registry.py:569-620`: `docs/technical-reference/evidence.md` needs a manifest row (oracle
  law, Gateaux, remainder, exact identity, not covered). Its peers are the `ey_known_regime` and
  `ate_learned_rule` rows at evidence.md:62-63.

The Gateaux check is the independent witness that the natural-course curve is the derivative of
the functional. The plan's W-d5 compares only against the plan's own formula.

Remedy: add `_typing.py`, the oracle branch, a Gateaux test (`test_influence_gateaux_learned_rule_contrast.py`
pattern) and the evidence.md row to sections 3, 4 and 7. Also decide whether to reuse the
existing natural-course name `ey_obs` (targets/builtin.py:1063) rather than coin a second name
for `E[Y]`.

### m1 (minor). `OptimalRuleContrast` with the plan's `estimands=` drops the comparator values

Plan 1.4 passes `("ey_optimal_rule", "ate_optimal_rule")`. `learned_rule_estimands`
(learned.py:2050-2054) then returns only the contrasts named: `asked = ("ate_optimal_rule",)`, so
no `ey_known_regime`. That contradicts W-d8 and open question 5. Pass `("ey_optimal_rule",)`,
which reports both, or name all three.

### m2 (minor). Filtering the default report on `ey_natural_course`

With `in_default_set=True` and `ey_natural_course` added to `CONTRAST_TARGETS`, the filter
`known or name not in CONTRAST_TARGETS` (learned.py:2055-2060) lists it on every learned-rule fit
with any known regime, including fits with no `NaturalCourse`. Key the filter on the presence of
a `NaturalCourse`, and refuse an explicit request for `ey_natural_course` without one. W-d10 should
pin both.

### m3 (minor). The qualifier test by class name misses user-written stochastic densities

`type(item).__name__ == "Stochastic"` lets two things read supported under T44 again: a
user-written `Intervention` with `density_kind = "known"` and a non-one-hot density, which is
accepted (base.py:44-45, 711-723), and any subclass of `Stochastic`. Whitelist instead: add
`known_stochastic_regimes` unless every known item is a `Static` or a known `Rule`. W-d9 should
add a user-written two-point density as its witness.

### m4 (minor). The plot-matrix and docs lists are incomplete

The plot matrix has no learned-rule-with-known-regimes family to copy pins from: `FAMILIES`
(test_plotting_result_matrix.py:418-470) has only `learned_rule_ep_sieve` and
`learned_rule_ep_learner`. Write the pins fresh, each with a reason. The docs list also misses
these pages (`grep -rn "LearnedRuleValue" docs`):

- `docs/api/estimands.md:24-26` and `docs/api/object-index.rst:57-59`, for the new estimands;
- `docs/api/interventions.md:44-46` and `object-index.rst:176-178`, for `NaturalCourse`;
- `docs/technical-reference/evidence.md` test-file rows (199, 204), for the new test file;
- `docs/architecture-invariants.md:438-446`, the learned-rule axis rules, if the natural-course
  column changes "the regime set" description.

`docs/user-guide/estimands.md:416-421` says "The three rows are marked supported". After the
label fix that holds only for a fixed policy, so state the random-offer label there by link.

### m5 (minor). Study sizing: pass probabilities are not computed across all gated cells

- The plan computes family-wise pass probability for six fold-evaluated calibration cells only.
  The policy gates both reports, so there are 12 calibration cells. There are also 7 primary
  parameters × 3 rules, the contrast coverage cells on both reports and the necessity pair. The
  design test must report each cell's pass probability and the probability of at least one false
  red over all gated cells (step-prompts 7, check 4).
- The planning value R = 5,600 is T44's. studies.md "Sizing" gives about 0.95 per cell at
  R = 2,400, so the planning value is not derived. Keep the pilot-driven rule and drop the
  copied number.
- "Primary ... all 7 parameters" conflicts with "the learned value is T44's and not re-claimed".
  The T58 rows will label the learned value, because a row labels every estimate of a fit, so
  keep it in the primary and say so.

### m6 (minor). R-d8's reason code says "not a regime" for a request the plan calls well-posed

Open question 2 says that random offer against current practice has the same theory. For
`RegimeContrast((offer, NaturalCourse()))`, the `api_redirection` alternatives
(`NaturalCourseMean`, `PopulationAttributableRisk(reference=a)`) do not answer the question asked.
Per CLAUDE.md ("refuse unsupported but well-posed compositions explicitly and explain what is
missing"), give the regime-set case `implementation_gap` with a roadmap pointer, and keep
`api_redirection` for `TMLE(interventions=[NaturalCourse()])` alone, where `NaturalCourseMean`
answers.

### m7 (minor). The natural-course contrast has no independent sign witness, and some lines are mis-cited

W-d7 checks each contrast against "the regime fit of `Rule(1{W1>0})` and the comparator". A regime
fit cannot hold `NaturalCourse` (R-d8), so the natural-course contrast's sign and arithmetic have
no independent reference. Add to W-d7: the stub-rule regime value minus `Σ_v (1/V) Ȳ_v` computed
longhand. Fix the citations listed in the table above: 2122→2123, 2177-2183→2151-2157, 2467→1435
or 2568, 1210-1213→1207-1209.

### n1 (nit). The `ey_natural_course` calibration cell measures only the variance rule of a mean

The column has no nuisance and no targeting, so its calibration cell checks the fold-evaluated
variance arithmetic that W-d5 pins deterministically. Keep it, but do not count it as evidence
for the contrast. The contrast cells carry the covariance, and the correlation-one control has
power there (below).

### n2 (nit). Say why a study and not a witness for `Stochastic`

The plan treats a known `Rule` as covered by W-c2 but requires a study for `Stochastic`. Add one
sentence: a non-one-hot `g*/g` changes the column's clever covariate, variance and covariance with
the learned column, which no bit-for-bit reduction to a measured one-hot column can show. The
regime axis's P5/P6 split rests on the same reasoning.

## Study design (T58) checks

| check | result |
| --- | --- |
| law, truths | Recomputed by quadrature and Monte Carlo (`probe3.py`, 2,000,000 draws). `non_exceptional`: Ψ1 0.53162, Ψ0 0.51218, coin 0.52190 (= 0.5(Ψ1+Ψ0)), offer 0.54434 (MC 0.54429), μ0 0.52657 (Ȳ 0.52648). `misspecified_limit`: coin 0.51151 (= 0.5(Ψ1+Ψ0)), offer 0.53341 (MC 0.53332), μ0 0.51558 (Ȳ 0.51566). Positivity holds (`g0 ∈ expit(±0.5)`). No finding |
| controls can fail | Correlation-one SE / joint SE on one `non_exceptional` draw at n = 2,000 (`probe1.py`): coin 0.00371/0.01064 = 0.35, offer 0.00164/0.00935 = 0.18, natural course 0.00363/0.01019 = 0.36, so coverage of about 0.5 or less, well below 0.80. corr(D_L, D_N) = 0.725, so W-d6's covariance floor is met. SE × 0.60 gives coverage 2Φ(1.176)−1 = 0.76, wholly below 0.92 at 3,200. The shrunken SE × 0.80 falls below 0.93 at 5,600. No finding |
| targeting_necessity | `drop_w1` limit blips by W2: 0.036, 0.048 (> 0), so the limit rule is Static(1). The untargeted offer contrast limit is 0.0317 against a truth of −0.0128, a bias of 0.044, about 3 contrast SEs at n = 2,000. The control has power and the contrast is not degenerate. No finding |
| something to measure | `misspecified_limit` reaches the offer and coin columns through Q̄(1, W). The natural-course `conservative_coverage` cell cannot see its projection term (B1). See n1 |
| ladder and cells | One n (2,000), 10 folds of 200 rows; W2 binary but W1 continuous, so no saturation. No finding |
| pass probability | see m5 |
| row keys | see M1 |
| linear remainder | outside the family: product remainders, and none for `Ȳ`. Agree with the plan's verdict |
| budget | 15,200 draws × about 0.46 core-s is about 7,000 core-s (1.9 CPU-h) against 4 CPU-h budgeted. T44 measured 1205.8 wall-s × 4 cores / 11,200 draws = 0.43 core-s. No finding |

## Open questions

1. Ship the natural-course contrast, experimental until T58 registers, with B1's limit: exact under
   a consistent `Q̄` or a known g, no conservativeness result otherwise.
2. Refuse in this part, as an `implementation_gap` with a roadmap pointer for the regime-set case
   (m6).
3. No `reference=`. Agree.
4. One study, but with explicit qualifier sets per row (M1).
5. Keep the values beside the contrasts. Agree, and fix m1 so that `OptimalRuleContrast` does too.
6. Include `OptimalRuleContrast`. Agree. `T57.known_regimes` keys `known_mechanism`, so the typed
   route is supported only with a declared mechanism. The support table says so.

## Rev 2 review

**Verdict: amend then implement.** Two new majors (R2-M1, R2-M2) and three minors. B1, M2, M3 and
all rev-1 minors and nits are fixed. M1 is fixed except for the witness its fix rests on.

### Rev-1 findings

| finding | status | evidence |
| --- | --- | --- |
| B1 | fixed | Section 2, "Variance conditions": the four cases are right. Q̄ consistent gives `P = 0`. Known g gives no projection. Shared g gives the conservative case. The natural course gets `Var(P) − 2Cov(D_N, P)`, of either sign. The design test computes reported/true SE for every positive with N ≥ 400,000 and pins the natural-course contrast at about 0.997 on `misspecified_limit`. The limits, docs and docstrings carry the sentence, and the coverage cell is labelled as blind to the term |
| M1 | partly fixed | Three row families with explicit qualifier sets (section 5) are right. The witness that lets one fit measure all three, W-d12, is false for regime columns: see R2-M1 |
| M2 | fixed | `NaturalCourse` has no `density`. `_LearnedRuleRegimes` is unchanged, and the mean lives in its own record on the learned-rule state. W-d13 pins the density array bit for bit with and without it, which covers every `regimes.values` consumer at once. The omitted-variable branch and the support report are in the plan. See R2-m2 for one entry-point ordering gap |
| M3 | fixed | `_typing.EstimandName`, the `tests/discrete_law.py` branch, Gateaux W-d14 and the evidence.md row are in. The reason for not reusing `ey_obs` holds: arm-axis names refuse on a learned-rule fit (learned.py:2292-2304), and `ey_known_regime` is the precedent |
| m1 to m7, n1, n2 | fixed | m1: with `("ey_optimal_rule",)` the call returns `(OPTIMAL_RULE_TARGET, *contrasts)` (learned.py:2044-2050). m3: whitelist, with W-d9 adding a user-written two-point density and a subclass. m6: R-d8a/b split. m7: the cited lines check out (2123, 2151-2157, 2568, 1207-1209) |

### R2-M1 (major). Regime columns are coupled by the joint fluctuation, so W-d12 fails as written

W-d12 says each shared column's point, curve and SE are bit for bit the same whether or not the
other columns are present. That holds for the natural course, which never enters the fluctuation,
but not for regime columns. The regime submodel is one fluctuation with a multi-column covariate
built from the whole density array (targeting.py:510-527, `regimes=nuisance.regimes.values`).
Each column's ε is therefore fitted jointly with the others.

Probe: `/tmp/claude-0/x123/scratch-d/probe4.py`, one draw, n = 2,000, fold seed 3, both reports.
It compares `[Static(0), coin, offer]` with `[Static(0)]`, `[coin, offer]` and `[offer]`:

```text
non_exceptional    ey_learned_rule  dpsi = -6.05e-06, 4.81e-06, -1.28e-06   (psi_eq/se_eq/ic_eq all False)
misspecified_limit ey_learned_rule  dpsi =  5.75e-04, 5.68e-04,  5.79e-04
misspecified_limit ey_known_regime[offer] ([offer] vs all) dpsi = 5.32e-04
```

`probe5.py` reruns this with `g_bounds=(0.025, 0.975)` and gets the same differences, so the bound
is not the cause. On the misspecified law the shift is about 0.05 SE of a value. The estimators
are asymptotically different when Q̄ is misspecified, because the joint ε's limit depends on the
columns present.

Consequence:

- `T58.combined` and `T58.stochastic` are measured literally: the combined fit's regime columns
  equal those of `[Static(0), coin, offer]`, because the natural course is outside the
  fluctuation. Restate W-d12 as exactly that, which is true by construction and pinned with W-d13.
- `T58.natural_course` (`{known_regimes, natural_course}`, for example `[Static(0), NC]`) is a
  different estimator for the learned and `Static(0)` columns, so the combined fit does not
  measure it bit for bit.

Remedy, either:

- (a) Fit `[Static(0), NaturalCourse()]` as a second fit per draw and read the natural-course
  family from it. That costs about 0.43 core-s × 13,200 ≈ 1.6 CPU-h more, about 3.6 CPU-h in all,
  so raise the budget to 5 CPU-h for margin.
- (b) Keep one fit and state in the `T58.natural_course` limits that its key covers a regime-column
  set the study did not fit. Rest it on the stacking argument and the measured coupling size, as
  T44 already does for subsets and supersets of its two regimes.

I recommend (a). It is cheap, and the natural-course row is the one TR-1's reader uses. Either
way, drop the `--property-harness-check` bit-for-bit assertion, which would fail on every draw.

### R2-M2 (major). The headline call `LearnedRuleContrast(against=(NaturalCourse(),))` has no witness, and the shipped filters would drop its contrast

The plan routes the natural course through a new `natural_course=` keyword, so `interventions=`
is empty for the TR-1 call. Two shipped checks read `interventions=` only:

- `learned_rule_estimands` sets `known = bool(estimator.interventions)` and filters out every
  `CONTRAST_TARGETS` name, `ate_learned_rule` included, when it is false (learned.py:2043,
  2051-2057). The configuration refusal of a contrast "without interventions=" fires on the same
  test (docstring 2014-2016).
- `point_key` adds `known_regimes` only for non-empty `interventions` (_support.py:890-894). So
  this fit keys `{natural_course}`, which matches none of the three T58 rows, and would stay
  experimental after T58 registers.

Each W-d1 configuration holds `Static(0)` or `offer` beside the natural course, so none of them
exercises this path. R-d8a's own alternative text recommends this exact call.

Remedy: define "has a comparator" as `interventions` or `natural_course` in
`learned_rule_estimands`, the configuration refusal and `point_key`. Either key `known_regimes` for
a natural-course-only fit or give `T58.natural_course` the key the study fits (with R2-M1 (a), fit
`[NaturalCourse()]` alone rather than `[Static(0), NC]`, or both). Add a W-d1 case and a W-d10 case
for `(NaturalCourse(),)` alone: it reports the value, `ey_natural_course` and the contrast, and
its label names the right row.

### Minors

- **R2-m1. Sizing headline.** The plan's numbers reproduce at perfect calibration, with the
  sampling SD scaled by k = 1.069, which matches studies.md's 0.95 at R = 2,400. My computation:

  | case | false red per cell | family (Bonferroni) |
  | --- | --- | --- |
  | calibration, R = 3,600, ratio 1 | 0.0029 | 0.035 |
  | calibration, R = 3,200, ratio 1 | 0.0078 | 0.093 |
  | calibration, R = 3,600, ratio 0.98 | 0.070 | — |
  | conservative coverage, R = 3,200, coverage 0.949 | 2.1e-5 (CP threshold k ≥ 2,984) | — |
  | conservative coverage, R = 3,200, coverage 0.942 | 0.011 | — |
  | primary coverage, R = 1,200, coverage 0.95 | 1.8e-5 | — |
  | primary coverage, R = 1,200, coverage 0.94 | 0.0058 | — |

  Coverage 0.942 is T44's lowest realized contrast coverage on `misspecified_limit`. The plan's
  primary and conservative per-cell figures (4e-8, 5e-7) are too small, though still negligible
  at nominal. So "about 0.035" holds only at perfect calibration. With T44-like realized values,
  the six conservative cells alone can add about 0.05. Label 0.035 as the perfect-calibration
  bound. Have the design test report the family-wise figure at the pilot's plug-in SE ratios and
  coverages, which the plan already says it will compute.
  (Computed with `scipy.stats.beta`/`binom`; the inline script is in this session's log.)
- **R2-m2. Entry-point order for an object with no density.** `as_interventions` wraps any value
  without a callable `density` as a `Static` level (base.py:1036-1043, "any other value"). In
  `refuse_mixed_interventions` the "bare value" branch (base.py:569-574) fires before any new
  branch placed after it. Put the `NaturalCourse` check first in both. Add W-d10 cases for
  `RegimeMean`, `RegimeContrast`, `TMLE(interventions=[NaturalCourse()])` and a longitudinal
  regimen or node, so that no path builds `Static(NaturalCourse())`.
- **R2-m3. Budget.** 13,200 × 0.54 ≈ 7,100 core-s ≈ 2.0 CPU-h. That checks out for the
  single-fit design. With R2-M1 (a) it is about 3.6 CPU-h, so budget 5 CPU-h.

### Shipping the natural-course contrast

The decision is sound. The interval is a stack of two asymptotically linear estimators. It is
exact under a consistent Q̄ or a known g, and the remaining case (misspecified Q̄ with an ML g)
has a named gap of either sign, measured at 0.3% of the SE on the study's law. That is a stated
condition, not missing theory, so science.md allows it. Experimental until T58, then supported
with the condition in `support_limits`, is the right footing. One difference from T44: T44's
misspecified-Q̄ case is backed by a conservative result for an ML g, and the natural course has
none. The label limits and the evidence.md "not covered" cell must say "no conservativeness
result", which the plan does. Do not describe it as "the same as T44's flexible-g limit" in reader
docs.

## Rev 3 review

**Verdict: implement.** No blocker or major remains. Three minors (R3-m1 to R3-m3) can be fixed
during implementation, and R3-m2 and R3-m3 must land in the design test before the declaration
commit. This section also serves as the pre-run study design review (studies.md "The path of a
study" step 2; step-prompts section 7): queue the study after those fixes.

### Rev-2 findings

| finding | status | evidence |
| --- | --- | --- |
| R2-M1 | fixed | W-d12 now claims only what holds: with and without the natural course, the regime and learned columns match bit for bit, because the natural course stays outside the joint ε. It makes no claim across regime sets. The bit-for-bit harness check is dropped. Fit N (`(NaturalCourse(),)` alone, the TR-1 call) measures `T58.natural_course`. Its limits rest the unfitted `(Static(0), NC)` composition on stacking and the measured coupling (about 0.05 SE), as T44 does |
| R2-M2 | fixed in intent; see R3-m1 | `known` now reads `interventions or natural_course` in `learned_rule_estimands` and `point_key`. A natural-course-only fit keys `{known_regimes, natural_course}`, which is the row's key. W-d1 and W-d10 add the call alone |
| R2-m1 | fixed | per-cell figures are exact, and both family figures are reported |
| R2-m2 | fixed | the `NaturalCourse` check comes first in `as_interventions`, `refuse_mixed_interventions` and `_resolve_plan`. W-d10 adds a spy on `Static.__init__` |
| R2-m3 | fixed | budget is 5 CPU-h |
| reader wording | fixed | no comparison with T44's flexible-g limit; "no conservativeness result" throughout |

### Sizing recomputed

Command: an inline `scipy.stats` script using `beta.ppf(0.005, k, n−k+1)` for the Clopper-Pearson
threshold, `binom.cdf` for exact false reds, and SE-ratio SD `1.069/√(2R)` matched to studies.md's
0.95 at R = 2,400. Output:

```text
1600 0.9 kmin 1471 [(0.95, 7.69e-08), (0.94, 0.000372)]
4000 0.92 kmin 3724 [(0.949, 3.43e-07), (0.942, 0.00166)]
3200 f1 0.00776 f98 0.1071 14xf1 0.1086 13f1+f98 0.2079
3600 f1 0.00288 f98 0.0703 14xf1 0.0403 13f1+f98 0.1077
4000 f1 0.00103 f98 0.0452 14xf1 0.0145 13f1+f98 0.0587
4400 f1 0.00036 f98 0.0286 14xf1 0.0051 13f1+f98 0.0333
T44-like family 0.0573
bias z 7.42 (two-sided 1.1e-13)
budget 13056 core-s
```

Every plan figure reproduces:

| plan figure | computed | match |
| --- | --- | --- |
| primary coverage, R = 1,600 | 7.7e-8 at 0.95, 3.7e-4 at 0.94 | yes |
| conservative coverage, R = 4,000 | 3.4e-7 at 0.949, 0.0017 at 0.942 | yes |
| calibration, R = 3,600, 14 cells | 0.0029 per cell; Bonferroni 0.040, family pass ≥ 0.96 | yes |
| calibration, R = 3,200 | family pass 0.89 | yes, so R = 3,600 is the smallest multiple of 400 that reaches 0.95 |
| family-wise false red | 0.041 at perfect calibration; 0.057 at T44-like values | yes (plan says 0.058) |
| one cell at an SE ratio of 0.98 | R = 3,600: family about 0.89. R = 4,400: that cell passes with 0.971, family 0.967 | yes (plan says 0.966). R = 4,000 would give 0.941, short of 0.95, so 4,400 is the right step |
| primary bias, R = 1,600 | z = 7.4 | yes |
| budget | 13,056 core-s ≈ 3.6 CPU-h against 5 CPU-h | yes |

### Design-review checks (step-prompts section 7)

| check | result |
| --- | --- |
| 1. Law | Truths were recomputed independently earlier (probe3), positivity holds, and folds are 200 rows with about 100 per arm. The efficiency bounds the noise controls need for the seven new positives are not declared: see R3-m3 |
| 2. Controls | Correlation-one SE is 0.18-0.36 of the joint SE (probe1). Fit N's contrast reads the same learned and natural-course columns, so the ratio is about 0.36. SE × 0.60 gives coverage about 0.76, wholly below 0.92. The necessity control bias is 0.044, about 3 SE. Each control can fail by a margin its R detects |
| 3. Ladder | one n = 2,000, adequate for the learners and per-fold cells |
| 4. Pass probability | above: 0.041 / 0.057 family-wise; every calibration cell at 0.997 at ratio 1 |
| 5. Something to measure | The natural-course conservative cells cannot see B1's term, and the plan says so. The μ calibration cell checks only the variance arithmetic, and the plan says so. The stochastic contrasts on `misspecified_limit` likewise read coverage only, because the shared-g projection term is negligible there (T44: at most 1.0005). See nit R3-n1. No vacuous gate otherwise |
| 6. Comparator | none; a zero-row equivalence artifact. Acceptable under the Theory and comparators rule |
| 7. Declaration | Policy gated, two new seed streams. Red-cell reading declared, but see R3-m2 |

### Minors

- **R3-m1. The comparator test misses three more `interventions`-emptiness checks on the learned
  path.** Besides learned.py:2043 and _support.py:890, these read `estimator.interventions` alone:
  - `learned_rule_configuration_refusal` returns early only when `interventions` is non-empty
    (learned.py:2112);
  - `_contrast_refusal` refuses any `CONTRAST_TARGETS` name "without interventions="
    (learned.py:2169-2180);
  - `_reference_learned` returns code 0, the learned rule, as the reference when `interventions`
    is empty (tmle.py:5980-5984). Then `_learned_column_contrasts` flips the sign
    (`flip = ctx.reference == LEARNED_RULE_CODE`, builtin.py:803), and the TR-1 call would report
    `natural course − rule` under a swapped name.

  The plan's "configuration refusal (2014-2016)" cites the `learned_rule_estimands` docstring,
  not these functions. W-d1's exact-name assertion and W-d10 should catch both, but list the three
  sites in section 3. Add the `(NaturalCourse(),)`-alone fit to W-d7, so the sign is checked
  against the longhand stub-rule value minus `Σ_v (1/V) Ȳ_v`. Also grep tmle.py's other
  `self.interventions` tests on the learned path (5914, 5924) and confirm each.
- **R3-m2. Align the red-cell reading with studies.md "Red cells".** The plan's "after a declared
  run" rule (a red cell near 0.98 is a real finding; the row does not register) leaves out
  studies.md's finite-sample-red route. When the cell's 99% SE-ratio interval contains 1, its
  coverage is consistent with 0.95 and diagnosis finds no defect, the row goes to `reporting`
  with an owner in the roadmap's Red-cell owners table. Declare both branches before the run.
  Also state the "near 0.98" trigger as the arm-pooled rule computed at the pilot plug-ins (the
  smallest multiple of 400 with family ≥ 0.95), not a fixed number.
- **R3-m3. Declare the per-parameter efficiency bounds.** The one-SD noise control needs, for
  coin, offer, μ, the three fit-C contrasts and fit N's contrast, the per-parameter efficiency
  bounds. T44's equivalents are `TAG_BOUNDS` and `curve_variances` in
  `tests/studies/_learned_rule_contrast_law.py:214-285`. The truth row lists values only. Compute
  them by quadrature in the law module, and cross-check two (μ: `μ0(1 − μ0)` = 0.2493 on
  `non_exceptional`, plus one stochastic value) by Monte Carlo in the design test, per
  step-prompts check 1.
- **R3-n1 (nit).** The `T58.stochastic` limits should say that the misspecified-law cells measure
  coverage only, with the shared-g projection term predicted negligible, as T44's limits do. The
  design test's predicted-ratio table supplies the number.

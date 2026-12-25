**Verdict: amend then implement.** The repair works: refits of my own, with the shipped two-fold form, raise coverage to .92 to .95 on ten laws and designs. One blocker is in the component rule (section 3 item 6). It undoes much of the repair in `contrast()`, and no planned test or study cell reads it.

- Plans commit read: `b6be63a1b307bdf5bf4cbfafca0b3aa63439ecb1`, plan rev 1. Code: cleverly-tmle `102bf605`.
- Counts: 1 blocker, 8 major, 6 minor, 1 nit.
- Scripts are in `/tmp/x332-review` (`my.py`, `id.py`, `ovb.py`, `pp.py`, `pkg.py`, `fz.py`, `mover.py`). That directory is not kept with the repository. The simulations use numpy, a known mechanism and a correct logistic model, unless a line says "package".

## Verified claims

| claim | verdict |
| --- | --- |
| The defect is variance, not bias | true. Rerun of `two_fold_pilot.py` (seeds from 900,000), no effect, 1,784 draws: needed .53, added .53, value .892 to .936, bias -.01 SE |
| The identity E[F_u F_v] = E[T_uv T_vu] | true only if the pair fit also replaces the outcome model. False for the T that the plan defines (finding 2) |
| m_vu and m_uv: the product has a mean that is not negative | true: given the other rows they are independent, and at equal fold sizes they have one law |
| Where C3 holds, n C goes to 0 | false for the uncentred term (finding 3) |
| Containment | true for symmetric, range-logit and skew intervals, whose width grows with the SE. For MOVER under item 6 I saw no shorter interval, but almost none of C may arrive (finding 1) |
| Contrasts, transforms, strata shares: T is linear | true, as the curve |
| SE 0 means C = 0 | right for the learned contrast. `summary.csv`, `exact`: .933 to 1.000 (the plan says 94% to 100%) |
| Mean over splits | a measured approximation, as the plan says. No identity covers it |
| Clusters and weights | the identity holds with clusters as the unit. Weights normalized in a fold are a ratio, so approximate, as the plan says. Both hold in my runs |
| The folds do not read the data | true: `stratify_folds` other than "none" refuses (`learners/crossfit.py:191`, and a package run) |
| Linear remainder: the form does not arise | right. No regression is fitted on an estimated index |
| `DRTMLE`, `CTMLE`, missing outcomes, bootstrap, `strata=` with `id=`, repeats with `id=` refuse beside a learned rule | true (`interventions/learned.py:2540-3057`). `cluster_variance="jackknife"` refused in my package run |
| Sources: limits text of `T39`, F27 at `docs/roadmap.md:2552`, C1 to C6 and Theorem 6 | the text says what the plan says |
| Section 0, 2 and 2a numbers against the csv files | they match, except those in findings 5, 13 and 14 |
| Sidak's critical value is not below any normal family's | true. Fits with known regimes or clusters have no band at all (`multiplier.py:1464-1466`), so the rule is reached only over strata or levels |
| Section 2b: label facts and options | right, with finding 13. The recommended label reads nothing from the sample. I do not judge the choice |
| Nuisance standard | points 1, 2 and 4 are met. Point 3 is not (finding 8) |

**The identity, derived.** Fix all rows outside folds u and v. Let A_v = (P_v - P) D[Q_v, d_v] and B_v = (P_v - P) D[Q_uv, d_uv], where every fitted part of B_v is learned without u and v. B_v is a function of fold v only, and A_u has mean zero given all rows outside u. So E[A_u B_v] = 0, E[A_v B_u] = 0 and E[B_u B_v] = 0, and E[(A_u - B_u)(A_v - B_v)] = E[A_u A_v]. It needs independent units, whole units in folds, folds that do not read the data, known g, the one-step form, and learner randomness that does not depend on the data.

**Inputs of my own** (`my.py`, two-fold fits; "after" is value / none / all):

| input | draws | needed, added (value) | today | after |
| --- | ---: | --- | --- | --- |
| rare arm (g near .1), no effect, 10 folds | 1,515 | .57, .51 | .863 / .824 / .858 | .925 / .923 / .938 |
| rare outcome (base rate near .08), 5 folds | 1,679 | .45, .43 | .884 / .866 / .882 | .935 / .932 / .942 |
| 3 folds | 4,840 | .34, .33 | .904 / .904 / .904 | .944 / .952 / .949 |
| unequal folds (one holds 40%), 5 folds | 2,671 | .40, .37 | .900 / .878 / .886 | .943 / .937 / .944 |
| weights 1.6 and .4 | 3,463 | .45, .44 | .896 / .872 / .882 | .935 / .935 / .944 |
| 200 clusters of 10 with a cluster effect, `t` on J - V | 2,736 | .28, .23 | .917 / .879 / .875 | .942 / .940 / .935 |
| `misspecified_limit`, 5 folds | 3,470 | .04, .08 | .944 / .940 / .944 | .954 / .953 / .956 |
| constant .2, 10 folds | 1,359 | .17, .28 | .925 / .935 / .890 | .953 / .953 / .957 |

`flexible_pilot.py`, boosting, no effect, 184 draws: needed .17 (error .12), added .34, coverage .946 to .973. This has its own randomness only through the data. None of these inputs breaks the rule.

## Findings

### 1. Blocker. Item 6 keeps the curves' correlation, so `contrast()` gets only part of the added variance

A user's `result.contrast(value - known)` on a binary outcome reads the MOVER interval. In a package fit it does (`pkg.py`, `mover.py`: `interval_scale` "mover"), through `_difference_of_means` (`inference/results.py:1109`). The built-in `ate_learned_rule` reads the identity interval. The study reads only the second, so it cannot see the first.

With value variance s1^2 + C and the curves' correlation r, symmetric MOVER gives s1'^2 + s0^2 - 2 r s1' s0 with s1' = sqrt(s1^2 + C). That is today's variance + C - 2 r s0 (s1' - s1). The last term grows with r, so the loss is worst where the rule nearly copies the comparator. The plan's reason is reversed. The covariance of the two estimates is (v1 + v0 - vd)/2, and C cancels in it when all three variances are the full ones. `implied_correlation` with full variances therefore gives today's + C exactly.

| MOVER coverage (`my.py`) | today | item 6 | three full variances |
| --- | ---: | ---: | ---: |
| constant .2, all | .890 | .929 | .957 |
| constant .05, all | .838 | .894 | .942 |
| constant .05, none | .872 | .909 | .929 |
| rare arm, all | .862 | .890 | .940 |
| weights, none | .873 | .913 | .935 |

The median share of C that reaches the interval is .16 at constant .2 (all) and .42 at constant .05 (all).

**Fix.** Read the full variance of all three estimates in `implied_correlation`, in `_mover_interval` and in `_grid_limits` (`inference/influence.py:2557` and `:2661`). The code does that already when `variance` holds the sum, so item 6 can be deleted. Add a unit test that the symmetric case has variance today's + C, with the curve correlation as its mutation control. "Contains today's" passes on the defect. Let B1 to B3 also read `contrast()` for both comparators.

### 2. Major. The identity is not exact for the term that ships

Section 2 defines F_v^u with d_uv in place of d_v and keeps Q_v. It then says that F_v^u "does not read fold u". Q_v is trained on fold u, so it does. Exact enumeration (`id.py`: 3 folds of 2 rows, no covariates, the rule picks the arm with the larger training mean):

| quantity | value |
| --- | ---: |
| E[F_u F_v] | .051077 |
| E[T_uv T_vu], outcome model refitted without the pair | .051077 |
| E[T_uv T_vu], Q_v kept (the plan) | .045475 |
| E[F_v^u F_u], said to be 0 | .004933 |

So the first test of section 4 fails at 1e-12 on the term that ships, or it passes on another term. The effect at study sizes is nil: the two forms cover within .001 in all my runs. The plan's figure "at most .01" has no row in `summary.csv`.

**Fix.** State the identity for the refitted pair model, and state the kept Q_v as an approximation whose error vanishes when the outcome model settles. For the plug-in rule the pair's outcome predictions exist already, so the exact form is free there, and it is the better default. If Q_v stays, test the exact form and the shipped form separately, and commit the comparison.

### 3. Major. C3 does not make n C vanish, because the shipped term is not centred

Section 2 says that if the curves converge then n E[T_vu^2] goes to 0. That holds for the centred part. The other part, m_vu = P[b (1{d_v} - 1{d_uv})], must be o(n^-1/2), and convergence of the curves gives only o(1). A rule with root-n noise at a boundary where the effect is not 0 keeps it. `ovb.py`: effect 1, W uniform on -1 to 1, d_v treats above a training mean with SD 3, 5 folds. n C from this part alone has mean .19, .19, .19 and SD .13 at n = 2,000, 20,000 and 2,000,000. Learners slower than root n can be worse. Such laws satisfy C3 (`misspecified_limit` is one kind). There the interval stays longer than today's in the limit.

**Fix.** Claim containment, which stands and is enough for the label. Claim "asymptotically today's" only with the further condition that P[b (1{d_v} - 1{d_uv})] is o(n^-1/2), for example when the limiting rule is optimal with a margin. Section 7 must carry the same text.

### 4. Major. A frozen replay keeps today's interval and reads `supported`

Section 1 says no term is due for a frozen rule because "its rules do not depend on the rows of the refit". `freeze_learned_rule` binds the rule to the fit's own data, and any other data refuse (`interventions/learned.py:831-857`). So the rules were learned on these rows. In a package run (`fz.py`) the replay returned the same estimate .52373 and the same SE .016431 as its fit, label `supported`, row `T24`. After the change the fit has the longer interval, and the replay still has the .89 one under the same label.

**Fix.** Carry the pair rules, or the record's T, in `FrozenLearnedRule` for a replay on the fit's data. Otherwise key `no_fold_covariance`, so that the replay reads `experimental`. Replays on changed outcomes (`frozen_rules_in_place`) can stay without a term where only the point is read. Test both.

### 5. Major. The headline evidence and the pass probabilities come from the estimator that the plan rejects

Findings 2, 3 and 9, and all of finding 4 but the 5-fold numbers, read files whose `method` is "linear" (`k1` to `k3`, `f1` to `f8`, `g1` to `g8`, `r1`, `r2`; `optimal_value.py` reads `raw` of `linear_pilot.py`). Finding 6 rejects that method, and the plan does not say that these numbers are its. On shared draws the two methods agree for logistic regression, within about .002, so the conclusion should hold.

The weakest gated reading is B3, contrast with none. The linear pilot reads .9325 over 22,400 draws. The two-fold form reads .9273 (error .0024) over 11,530 fresh draws of mine, and .9250 over the 1,280 of `e2`. `pp.py`, 20,000 draws, floor .92 (exact Clopper-Pearson):

| pilot value and its error | pass chance at the value | averaged over the error |
| --- | ---: | ---: |
| .9271, .0023 (two-fold draws only) | .88 | .77 |
| .9307, .0014 (all draws) | .999 | .99 |
| .9325, .0017 (plan) | above .999 | .999 |

A red B3 ends the repair, so this cell decides whether the whole study passes with .90. The plan's own sums are right at its values: .997 at .930, .995 at .935 with 8,000. "The weakest gated reading in the pilots is .9320" is not in the table, which holds .9250 (`e2`), .9261 (`e1`) and .9282 (`a`).

**Fix.** Name the method beside every number. Run package fits of the shipped form for B1 to B5 too in the design test, not only for the cells without a pilot. Size with the pilot's error averaged in. At 40,000 draws the first line of the table averages .94.

### 6. Major. Adding `added` inside `_bound_std_error` breaks the limits of a bounded mean

For a binary value, `_clamped_limit` calls `_bound_std_error` three times: for the end, for the estimate, and for the bias curve alone (`sensitivity/omitted_variable.py:4008-4015`). Item 8 adds the term in all three. The bias term then gets an SE of sqrt(C) that it does not have. `ovb.py`, one-sided half-width, SE .0157, C = .53 of the variance:

| bias term | added in the end and the estimate only | added in every call |
| ---: | ---: | ---: |
| 0 | .0318 | .0318 |
| .00001 | .0318 | .0517 |
| .01 | .0322 | .0434 |

The limit jumps by 60% at any strength above 0. The planned tests pass on this: the strength-zero equality holds, and the limit still contains today's.

**Fix.** Add C to the end's and the estimate's variance only, per draw. Test continuity as the strength goes to 0, with "added in every call" as the mutation.

### 7. Major. The red-cell reading leaves gated legs without an outcome

P1 and B1 to B4 gate the SE ratio, and the primary gates the bias and the SE ratio. The table covers only coverage below the floor (P1 and P2 also above .98). So a B1 with coverage .935 and an SE ratio out of the band, or a primary whose bias leg fails, has no declared result. P2 at 20 covariates has no SE-ratio gate and is fine.

**Fix.** Give each leg one outcome. An SE ratio wholly above 1.07 with coverage at the floor can use the conservative reading of `guide/studies.md`, if it is declared. A ratio below 1 is a defect suspect.

### 8. Major. L3 gates on a learner, and E1 does not gate a row that keeps `supported`

- **L3.** Boosting has no registry row: `T24` covers every outcome learner. "That composition loses its row" therefore names nothing, or it takes `T24` from everyone because one booster failed. That is point 3 of the nuisance standard ("never into a gate"). An adaptive arm may gate only as evidence for the estimator: with a learner that reaches the rate on the law, and its nuisance error reported. The plan does neither.
- **E1.** The EP rule keeps its row and its label under section 2b. Its interval covered .901 with no effect (F27), and no pilot has the term. E1 is reported on 2,000 draws and has no line in the red-cell table. So nothing supports the kept label.

**Fix.** Report L3 beside S1 and S2, or declare it as an adaptive arm with its nuisance error and an outcome that touches no label. Gate E1 as L1 and L2, sized from a package pilot, or let the EP row lose its label until it is measured.

### 9. Major. Readers of the larger variance that the plan does not list

| reader | what it does with the larger variance |
| --- | --- |
| `score_check` and `residual_se` (`validation/score.py:629-645` and `:789`, `fluctuation/_score.py:591`) | the convergence tolerance is a share of `plugin_std_error`, so the check gets laxer by the SE's factor (1.2 for the value, over 2 near a copied comparator). It should read the curve's SE |
| influence plot, `_variance_gap` (`plotting/_diagnostics.py:1807`) | the note says "This estimate reports a variance computed otherwise". It needs its own sentence |
| `CVTargeting.variance`, `cv_std_err`, the pooled report beside it (`estimators/tmle.py:6419` and `:9846`, `base.py:536` and `:599`) | right only if the record is attached to both reports before these dictionaries are built. Needs a test |
| the fit plan and memory guard, `_plan_rule` and `plan_nuisances` (`tmle.py:3527-3600`) | counts V rule fits, so the announced number of fits is 5.5 times too low at 10 folds |
| `repeat_spread` (`validation/nuisance.py:1452`), `refute` (`refute.py:2806` and the baseline SEs near `:6954`) | the spread and the shifts read smaller in SE units. Acceptable, but say so |
| stratum embedding (`tmle.py:11312`) | rebuilds the estimate with `make_estimate` and would drop the record. It is one site for the planned site test |

`small_sample_df` and `acceleration` read the curve only, which is right. `fold_rules` readers (`_rule_bound.py:160`, `omitted_variable.py:2484`) do not read the variance.

**Fix.** Add these rows to section 6, with the rule: anything that scales a numerical tolerance reads the curve's SE, and anything that reports uncertainty reads the full one.

### 10. Minor. The joint covariance need not be refused

T is linear, so C_kl = V^-2 sum_{u != v} T^k_vu T^l_uv, made symmetric, is the covariance between two estimates. Refusing it takes away `result.covariance()` and joint tests over strata or known regimes, which work today, on every learned-rule fit. A standard step is available. Either build it, with one rule for the clip (clip the smallest eigenvalue, or the diagonal with the refusal kept when they disagree), or say in section 1 that a working call is removed, and why.

### 11. Minor. The composition cells read only the value

Without the term the contrasts miss most (.84), and the composition rows label them too. M1 to M7 and R1 read the value alone. Known regimes can join the same fits at almost no cost. My runs give .935 and .944 with weights and .940 and .935 with clusters, so little risk is seen. Read none and all in these cells, at least as reported.

### 12. Minor. Some pair fits can stop a fit that runs today

`fit_fold_rule` raises `DataError` when an inner complement lacks an arm or an outcome class (`_rule_learners.py`, `inner_support_refusal`). The plan checks the pair's complement only. A pair's inner folds hold fewer rows, so a sparse fit that runs today would stop. Check the inner complements of every pair too, and give them the same warning and qualifier.

### 13. Minor. Numbers without a source, and one taken from another row

- Not in any committed file: the outcome-model comparison ("at most .01"), "0 in most samples", "at most .0001", the smoothed .15, the centred .38, and C negative in 11% and 41%. I confirm the 11% (.11 and .12).
- Finding 4 lists n = 8,000 as if with no effect. `g7` is the law `tiny_blip`. The table in 2a says so.
- `T43`: "+.97 SE" and ".869" were measured for `T57.in_sample`, against the optimal value. With no effect all rules have one value, so they carry over at that law only. Say so.
- Section 2b says "covers .93 or more there". Two-fold draws give .927 for constant .05 against none, and .923 to .925 for a rare arm. Say "about .93".

### 14. Minor. Pages and rows missing from section 7

- `scope-and-refusals.md` (new refusal, new `experimental` cases, the band row at line 161) and `run-time-and-memory.md` (the pair fits).
- `sensitivity.md`: the limits. `architecture-invariants.md`: the learned-rule seeds at line 120 and the new record.
- `T24` is the main row, and the plan names only `T39`. Its limit "The exceptional and weak-blip laws are red" (`_support_rows.py`, row `T24`) must change. `T38.split_mean` says that the exceptional and weak-blip laws are not measured, and R1 changes that.
- `point-treatment-tmle.md`: the table rows that say the interval under-covers when C3 fails.

### 15. Minor. Tests that cannot fail

"Zero where it should be", "SE 0", "splits" and "nothing else moves" have no mutation control. Add: C not set to 0 at SE 0, while a pair rule differs; the clip applied per split; and a random learner whose u, v and v, u fits get different seeds.

### 16. Nit. Line numbers

`nuisance:4408` is the refusal, and the cost sentence is a few lines above. `nuisance:4470` is inside the call. `influence:2064` is the docstring. `fit_fold_rule` is at `_rule_learners.py:322`.

## Checks without a finding

- **Scope and study time.** No choice trades statistical quality for time. `False` is opt-in and `experimental`.
- **Controls.** N1 is far from its limit (.887 against .92). N2 (T * T) gave an SE ratio of 1.39 at constant .05 and 1.37 at a rare arm with 10 folds, against 1.07, so it shows its failure.
- **Section 2a** answers the four questions. The routes it leaves out are the frozen replay (finding 4), `contrast()` under MOVER (finding 1) and the inner folds of pair fits (finding 12).

## Open questions

| question | answer |
| --- | --- |
| 1. Refit pairs by default | yes |
| 2. The cheap version for parametric learners | no. Agree with the plan's reason. A choice would read the learner's class |
| 3. Shrink or smooth C | no |
| 4. Keep the clip at 0 | yes. It is what makes containment true. For repeats, clip once, after the mean, as planned |

## Not checked

X331's allowance, the EP rule with the term, an estimated mechanism, package fits with the term (no code exists), and the default setting of `DRTMLE`'s foldwise construction.

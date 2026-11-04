# X11 PR J implementation review: the learned rule at A with an intermediate held at each level (part (j))

Reviewed: `git -C /home/user/x11-pr-j diff 099c064 390c741` (commit 390c741 on branch
`x11-pr-j`), against `X11-wave2-plan.md` rev 2.1 section 7 and row 7 of the section 11 review
table, `CLAUDE.md`, and `X11-J-impl-notes.md` (deviations 1 to 8, the composition table, open
questions). Format follows `X11-H-impl-review.md` and `X11-I-impl-review.md`. Reviewer: Opus,
2026-11-01.

## Verdict

APPROVE WITH CHANGES. No blocker in the estimator. The per-level target
$V^{-1}\sum_v E_0\bar Q_0(d^z_{nv}(W), z, W)$ is what the code estimates. The fold rules at level
$z$ come from the outcome regression at $(a, z)$ on both the pooled path and the per-arm path. The
clever covariate, fluctuation, curve and variance are the shipped CDE regime ones at $d^z$, and
W-j1 pins that reduction bit for bit under four schemes at a nonzero $\varepsilon$. I confirmed
two library mutations myself: with $1\{Z=z\}$ or $1/q$ dropped in `direct_effect.py`, W-j3 and the
Gateaux test fail (9 and 6 failures). The support key leaves every fit experimental, and no
existing row matches.

One finding must be fixed before merge. `refute`'s placebo on a learned-rule CDE level reads
against $E[Y]$ and calls that "the exact null". Under the placebo law that holds only when $Z$
does not move $Y$ (finding 1). The rest are minor.

## Statistical correctness

- **Target.** At each level the realized rule is `_plug_in_rule(nuisance.at_level(z))`, the
  argmax of the out-of-fold predictions `outcome.arms` at $(a, z)$. The fold-rule matrix is
  `fold_plug_in_rules_by_level[z]`. `check_fold_rules` ties the two together through the diagonal
  at fit time, so a level mismatch between them raises. The fold-evaluated estimate is the mean
  of the fold plug-ins $\bar Q^*_v(d^z_v(W_i), z, W_i)$ over each validation fold, which is the
  stated target. The stacked report gives the fold-mass-weighted version, as in part (e). The
  in-sample fit gives $E_0\bar Q_0(d^z_n(W), z, W)$ under C5a, and its warning fires.
- **Clever covariate.** It is the shipped `clever_covariate_inputs` (selection $1\{Z=z\}$, density
  $q_z(a, W)$ truncated at `nuisance_bound`) at the regime $d^z$. No new submodel. I checked the
  $K = 3$ fixture by hand. The score of $1\{A=d\}1\{Z=z\}/(g(A\mid W)q(z\mid A,W))$ is below
  $10^{-16}$ at both levels, so `intermediate_density` indexes the arm correctly at $K$ arms.
  Dropping $1/q$ leaves 0.003 and 0.001, and dropping $1\{Z=z\}/q$ leaves 0.013 and 0.011.
- **Curve and variance.** W-j3's longhand fold-evaluated curve reproduces the variance at rel
  $10^{-12}$. The stacked and in-sample variances are covered by the W-j1 reduction to the
  known-rule CDE fit. The Gateaux check at the exact law shows that the in-sample curve is the
  EIF of the fixed-rule value $\sum_w p(w)\bar Q(d(w), z, w)$, including the $1/q$ factor
  (mutation MB). The level-0 tie in cell $w=0$ is harmless, because the target is the value of
  the fixed learned rule, which is differentiable.
- **Observed-Z leak.** The old per-arm path used `train_design` (observed $Z$) for the rule
  companion. It now uses `design_at(level)` for each level in `rule_levels`. `train_design` is
  still used for `companion_rows`, which are not rules, and it is unchanged. Without an
  intermediate, `rule_levels == [None]` maps to `"x"`/`train_design` and `_RULE_ARM`, so non-CDE
  fits are byte-for-byte the old path. The H tie test was adapted to the per-key dict. Rule
  learners, which would read a $Z$-free pseudo-outcome, are refused (j2). The OVB, which reads
  fold rules, is refused (n2). `at_level` swaps regimes only when `regimes_by_level` is non-empty,
  so every known-regime CDE fit is unchanged.
- **Repeats.** Each draw of `_prepare_shared` builds its own `regimes_by_level`, and the mean
  over splits is checked against single-split fits at each level (rel $10^{-12}$). The variance
  per level is not checked separately. It is the shipped `mean_over_splits` rule.
- **Licence.** JCI Sec 2 (rule class with a constant component) plus Theorems 5 and 6 for a rule
  estimator with a fixed limit, at each level separately. The contract states the per-level
  estimand because no source names it. Positivity of $q_0(z\mid a, W)$ is stated in C2. This is
  the plan's reading, and the docs present it correctly as the package's step.

## Findings

### 1. MAJOR: the placebo reference is wrong for a learned-rule fit with an intermediate

`validation/refute.py:1441` `_learned_rule_reference` returns the weighted outcome mean.
`_placebo_null` (`:1599`) uses it for every level-scale name of a learned-rule fit. The printed
detail says "against the exact null … the value of every rule under the placebo law". The
placebo permutes $A$ only (`_placebo_data`), so $Z$ and $Y$ keep their joint law with $W$. Under
that law $\bar Q(a, z, w) = E(Y\mid Z=z, W=w)$, and the value of every rule at level $z$ is
$E_W E(Y \mid Z = z, W)$, not $E[Y]$. The two agree only when $Z$ carries no information on $Y$
given $W$.

Probe: the fixture learner fit, a law with $\mathrm{logit}\,\bar Q_0 = -1 + 0.5W_1 + 2.5Z + A(0.1
+ W_1 - 0.9Z)$, $n = 600$, 20 draws, `refute(..., tests=("placebo",))`. A correct estimator
reads $t = -23.9$ at $z = 0$ (mean 0.312 against the "exact null" 0.473) and $t = +29.2$ at
$z = 1$ (0.696 against 0.473). On the fixture law itself the gap is 0.02 and 0.01, so the
existing `test_refute_runs_on_a_level`, which asserts only `outcome.tests` is non-empty, cannot
see it. The reading is descriptive (`passed=None`), but it prints a false statistic, a
p-value and a false sentence. The composition table admits `refute`. Under CLAUDE.md
("Refuse unsupported but well-posed compositions explicitly"), that admission does not stand for
the placebo.

Two things are not affected: contrasts beside the rule (`ate_learned_rule[... vs always 1]` reads
0, which is correct under the placebo law), and the known-regime CDE fit (its levels have no null
in `_no_effect_null`). The same error reaches the stratum aliases of the stacked-strata
composition, where $E[Y\mid S=s]$ should be $E_W[E(Y\mid Z=z,W)\mid S=s]$.

Required change: in `_placebo_null`, or in a refusal step of the refute table, refuse the placebo
for a level-scale name (including stratum aliases) of a learned-rule fit with
`declares_intermediate(result)`. Use `IMPLEMENTATION_GAP`, a condition sentence giving the correct
placebo value $E_W E(Y\mid Z=z, W)$ and saying it would need its own regression, so no exact null
exists. The remedies are `tests=("random_common_cause", "subset")` or the placebo of a contrast
beside a known regime. Keep the contrast placebo running. Add tests on a strong-$Z$ law: the level
placebo refuses, the contrast placebo runs with null 0, and the default `refute(result,
estimand=NAME)` either refuses or skips the placebo by name. Correct three docs: the
`scope-and-refusals.md` sentence "the placebo law gives every rule the value `E[Y]`", the `refute`
row of the new composition table in `point-treatment-tmle.md`, and the refute docstring of
`_learned_rule_reference`.

### 2. MINOR: a frozen replay's summary says it reads the outcome regression

`LearnedRuleRecord._describe_level` (`interventions/learned.py:1027`) always says "it reads the
outcome regression at that level". A `FrozenLearnedRule` replay at its level, which is what
`refute` runs, reads no regression. It holds the frozen rules. This parallels finding 4 of the
I review. Required change: when the record's rule is frozen (`loss` alone cannot tell, so pass a
flag, or check `rule_disagreement` being `nan` as `_rule_disagreement` defines), say "Every rule
holds the intermediate at Z = z, where the original fit learned it". Add a test on
`again.extra["learned_rule"].describe()` for the replay.

### 3. MINOR: no witness beyond rule L4 at more than two arms

The three-arm composition has rule L4 per level and a label test, and nothing checks its
covariate. My hand check above passed, but nothing pins it. Required change: run
`_scores`'s solved-score assertion on `_three_arms()` at both levels, generalised to read
$g(A\mid W)$ and $q(z\mid A,W)$ at the row's arm index. That costs no new fit.

### 4. MINOR: the hard-stop-review F27 row is stale in its "refusal today" column

`hard-stop-review.md:151` still names "the learned-rule data refusal" as the refusal today for
`intermediate=`, while the last column says (j) has shipped for the plug-in rule. Required
change: write "the plug-in rule runs (X11 (j)); a rule learner meets the (j2) data refusal" in the
refusal column, and keep the rest of the row.

### 5. NOTE: each level's result carries both levels' regime sets

`_fit_single` stores `nuisance.at_level(z)`, which keeps `regimes_by_level` for both levels. So
`results[0.0].nuisance.regimes_by_level[1.0]` holds the other level's rules on a level-0 result,
and it is saved with it. Nothing reads it after the fit, and the round trip is correct, so this
is not a defect. Clearing it in `at_level` (`changes["regimes_by_level"] = {}` once swapped)
would make each result hold only its own rules. Optional. If the change is made, update
`test_the_nuisances_carry_one_regime_set_per_level` to read `_prepare_shared` output in place of
a stored result.

### 6. NOTE: W-j1 reduces to a path with no registered evidence

The bit-for-bit reduction is to the shipped known-rule fold-evaluated, stacked and fold-targeted
CDE fits. T30, the only CDE row, is a different configuration. The implementer's open questions
already say so, and the plan's study requires the known-rule fold-evaluated CDE cell. Carry that
cell into the `learned-rule-intermediate` design as a must-have, not an option.

### 7. NOTE: (j2) bundles an API spelling gap with a statistical one

(j2) holds both the rule-learner pseudo-outcome, a real natural extension with a stated loss, and
the missing method-layer estimand, a pure API gap with no theory. The refusal text for each is
accurate and its remedy runs. Splitting it is optional. If kept, the roadmap row's readiness
("natural extension") should say that the method-layer half needs no theory.

## Witnesses

- **W-j1** has power for the regime set and every downstream step at each level, including fold
  targeting, the in-sample and stacked reports, the contrast and stacked strata. Its stub rule is
  the same at both levels, so W-j1 alone cannot see a wrong-level rule. W-j2 covers that.
- **W-j2** has power. The stored rules are asserted equal to $1\{W_1 > 0\}$ and $1\{W_1>0.5\}$
  exactly. The ignore-$Z$ control misses by 0.019 against a declared 0.01. The implementer's M2
  and M3 mutations (primary-level rule everywhere; observed-$Z$ per-arm rule) are caught.
- **W-j3 on the stub fit is acceptable.** The control asks that the fit's targeting not solve the
  score of a covariate missing $1\{Z=z\}/q$. On a well-specified learner fit the initial
  residuals are already near mean zero, so any covariate's score is small (0.005), and the
  control would have little power for a reason unrelated to the covariate. The stub's deliberate
  misspecification gives the residuals a structure, and the observed 0.026 and 0.048 clear the
  declared 0.015 by 1.7× and 3×. The stub is deterministic. The solved-score half also runs on the
  learner fit. The pair has power, as the library mutations below confirm.
- **Gateaux.** It is a genuine exact-law check with a failing control (Z following A). It
  catches both covariate mutations.
- **Library mutations run for this review** (scratch copy, deleted afterwards):

  | mutation | result |
  | --- | --- |
  | MA `selection = 1` (drop $1\{Z=z\}$) in `clever_covariate_inputs` | 9 failed (W-j3 ×6, W-j2 control, Gateaux ×2) |
  | MB `density = 1` (drop $1/q$) | 6 failed (W-j3 solved ×2, longhand variance ×2, Gateaux ×2) |
  | placebo reference (finding 1) | no test fails today |

## Compositions

| composition | judgement |
| --- | --- |
| contrasts beside the rule at each level | honest: $E\bar Q_0(d^z,z,W) - E\bar Q_0(1,z,W)$, bit for bit with the known-rule CDE contrast, `known_regimes` qualifier, all three names experimental (probed) |
| more than two arms | honest. The argmax at $(a,z)$ is checked by L4, and the covariate is right by my check. Add a witness (finding 3) |
| strata under the stacked report | honest, bit for bit with the known-rule stacked strata fit, all three names. Its placebo stratum alias has finding 1 |
| strata under `cv_evaluation=True` | refused by X28; the remedy runs (tested) |
| fold targeting | honest, bit for bit |
| weights, clusters | admitted by label only, as the plan says ("read experimental"). Acceptable |
| known treatment probabilities | honest. $q$ is still estimated, and the `known_mechanism` qualifier is asserted |
| repeats | honest, mean per level checked |
| `refute` with the rules held fixed | the replay at the level is right. The placebo reference is wrong (finding 1). `random_common_cause` and `subset` compare with the original and are right |
| rule learners | refused (j2); the remedy runs |
| `ey_optimal_rule` (deviation 1) | refusing under (f3) is the right call. The remedy text ("estimands=None") runs |
| OVB, every name | refused (n2); the remedy (known-rule CDE bound) runs, `max_bias > 0` |
| `simulated_confounding` | refused with a generic "no identification metadata" message, which holds for every engine fit. No remedy loop, acceptable |
| E-value, bootstrap, `delta=` | keep their rows, tested |
| method layer | refused at identify; OptimalRuleValue meets (f3) first, rule learners (j2) |

## Support key

`missing=("intermediate",)` with `family={"P11"}` on every probed configuration (fold-evaluated,
stacked, in-sample, contrasts under both reports). Every name reads `experimental` with
`support.row is None`. The only row declaring an intermediate is T30 (`families=("P1","P2")`,
`missing=("outcome","intermediate")`), which cannot match a P11 key. No P11 row declares any
missing axis. `test_support_*.py` and every `test_learned_rule_*.py` pass (1,769 passed, 1
skipped).

## Refusal and persistence

- Every remedy named in a refusal runs: plug-in for (j2), `estimands=None` for (f3), the stacked
  report for X28, the known-rule CDE bound for (n2).
- The frozen-rule guard is correct. A replay at its level reproduces the fit to $10^{-12}$.
  Another level, or no intermediate, refuses with `INVALID_DECLARATION`. `TMLE.fit(intermediate=)`
  with a frozen rule refuses before any learner. The `_data_refusal` exemption for
  `FrozenLearnedRule` hands such a rule to the level guard and not to (j2), which is the right
  order. `intermediate_level` survives `dumps`/`loads` on the replay's estimator (probed).
- `save` and `dumps` round trips keep the level, the record and the fold rules. `LearnedRuleRecord`
  defaults keep non-CDE records unchanged.

## Docs

The new "An intermediate held at each level" subsection, row 6, the roadmap (j2) row, the (f3)
and (n2) widening, the evidence row and the index row are accurate against the code. The
exceptions are the placebo sentence (finding 1) and the hard-stop row (finding 4). Paragraphs
stay within six sentences, terms of art are fine for the technical-reference reader, and the
table compares compositions on one column. "The fit changes one step of the table above" is mild
page narration. Consider "The fit changes one step of the estimator:", which is optional.

## Tests

Not tautological, apart from `test_refute_runs_on_a_level`, which asserts only that tests exist
(finding 1 replaces it). The reductions compare against independently built known-rule fits, L4
refits by hand with `fit_on_rows`, and the Gateaux check is computed from the law. The 75 new
tests run in 7 s with `-n 4`.

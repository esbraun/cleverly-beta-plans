# X11 (j3), (k2), (f3): plan review (of plan rev 1)

**Verdict: amend then implement.** Blockers 1, major 6, minor 9, nit 2.

Reviewed against cleverly-tmle `709e220`, the archived source reads
(`git show 329f5d8:reviews/x11/X11-source-reads.md`) and the wave-2 plan
(`git show 329f5d8:X11-wave2-plan.md`, sections 6 and 7). Scratch scripts cited below are in
`/tmp/claude-0/x11-review/` (`gap.py`, `zgap.py`, `sizing.py`), run with `.venv/bin/python` in cleverly-tmle.

## Verified plan claims

| claim | verdict |
| --- | --- |
| (k2) refusal at `learned.py:2253-2262` | correct |
| optimal-value refusals: intermediate `learned.py:2243-2252`, weights and strata `:2275-2296` (actual 2274-2296), in sample `:2536-2547` (actual 2535-2546) | correct |
| `_optimal_configuration_refusal` at `learned.py:2100-2141` | correct |
| `OPTIMAL_RULE_SENSITIVITY_REFUSAL` at `learned.py:286-300` (actual 291-303) | correct |
| `_describe_optimal` at `learned.py:1262` | correct |
| refusal-table row 7 at `learned.py:2691`; contract row 7 at `point-treatment-tmle.md:2254` | correct |
| `_support.py:485-488` `_weighting` reads `"estimated"`; no support row covers `weighting="estimated"` | correct (`grep -n '"estimated"' _support_rows.py` finds nothing; every `weighting=` row is `"fixed"` or `"none"`) |
| `point_key` at `_support.py:719-790`; P12 by `_point_families` when `ey_optimal_rule` is among the estimands | correct |
| `weighting.py:206-246` is the library's one reading of estimated weights (target on the tilt, interval conditional on it, no number changes); `:212-230` the two-phase EIF | correct |
| `weighting.py:120-135` is that reading | partly: those lines are the DRTMLE estimated-weight status (n2) |
| the plain TMLE keeps `influence_curve` on estimated weights and its summary carries a shared note | correct (`_summary/vocabulary.py:1365` `weights_estimated`) |
| `study.py:2461-2514` `LearnedRuleValue`, `:2517-2566` `OptimalRuleValue`, `:4812-4827` the (j3) refusal | correct |
| `omitted_variable.py:461-469` and `:3150` optimal-value refusals | correct |
| `_simulated_confounding_request.py:311-318` and `_simulated_confounding_learned.py:1-8` | correct |
| T43 lean +0.16 to +0.21 SD; T46 regret 0.00138, 0.09 SD; T44 joint-normality step | correct (`roadmap.md`, `_support_rows.py`) |
| roadmap `:106`; paragraphs at `:1022-1025`, `:1048-1052`, `:1060-1063` | row 106 correct; the paragraph cites are off (finding 17) |
| decomposition $\hat\psi - \Psi_{\rm opt}$ = learned-rule error minus regret; regret $\ge 0$ and second order (JCI Sec 7.2, Lemma 1) | correct (source reads (f)) |
| strata: $R_s \le R/P(S=s)$; share mixture of stratum truths is the marginal truth | correct |
| contrast with a known regime: known value carries no regret | correct |
| in sample: JCI Thm 5 target $\Psi_{d_n}$ plus Lemma 1 regret of $d_n$ | correct (source reads (a)); rate statement see finding 12 |
| intermediate: per-level target $E_0\bar Q_0(d_0^z(W), z, W)$, CDE identification, positivity at $z$ | correct (source reads (j)); identification record not handled (finding 2) |
| linear-remainder verdict: no reduced regression on an estimated index | correct; passes the test of `guide/linear-remainder-audit.md` (the rule reads the blip index, but no regression conditions on it, as the audit's learned-rule row says) |
| OVB lower side $\theta \ge \Psi_{\bar d} \ge \tilde\Psi_{\bar d} - B(\bar d)$, no regret condition | correct under the shipped $\bar d$-specific parameters; see finding 4 on the uniform reading |
| $\sup_d \nu_d^2 = E[\max_a 1/g(a\mid W)]$ | correct: $\nu_d^2 = E[1/g(d(W)\mid W)]$, maximized pointwise; a stochastic regime gives $E\sum_a \bar d^2/g \le E\max_a 1/g$, so the sup is attained by a deterministic rule |
| OVB upper side $\theta \le \theta_s + \sup_d B(d)$, needs the regret negligible | correct |
| weighted target control is powered | correct: gap 0.0537 = 3.40 SE at n = 2,000 (below) |
| intermediate target control is powered "from W-f3z gap" | **wrong** (finding 1) |
| study laws: non-exceptional blip $0.1 + W_1$; intermediate blips $0.1 + W_1$, $-0.5 + W_1$, no tie set, bounded density at 0 | correct (`_learned_rule_optimal_law.py:1-30`, `_learned_rule_intermediate_law.py:13-30`) |
| T49 as the new row id | **taken** (finding 9) |

## Findings

### 1. Blocker: the `intermediate_target_control` cannot fail

The control reads the level draws against the value at $z$ of the level-blind rule, "power from
W-f3z gap". W-f3z declares a share of disagreeing rows, not a value gap, and the value gap is
second order in the disagreement. On the intermediate law at n = 2,000:

```
$ .venv/bin/python /tmp/claude-0/x11-review/zgap.py
z=0 Psi_opt=0.57711 Psi_blind=0.57035 gap=0.00676 disagree=0.166 SE=0.0251 gap/SE=0.27 per-draw miss=0.058
z=1 Psi_opt=0.59707 Psi_blind=0.59281 gap=0.00426 disagree=0.134 SE=0.0197 gap/SE=0.22 per-draw miss=0.055
other-level rule:
z=0 gap=0.02136 gap/SE=0.85
z=1 gap=0.02197 gap/SE=1.11
```

(level-blind rule = $\arg\max_a \sum_z q_0(z\mid a,W)\bar Q_0(a,z,W)$; SE from the per-level
EIF variance $E[\bar Q(1-\bar Q)/(g q)] + \mathrm{Var}\,\bar Q$ along $d_0^z$.) A control whose
coverage is 0.942 to 0.945 passes at any R, and the plan's own red-cell reading then declares the
study a design defect after the run. Even the other level's optimal rule gives only 0.85 and 1.11
SE.

Remedy: compute the value gap in the design test before declaration. Either declare a dedicated
intermediate law (declared before any draw) whose $Z$-by-$A$ interaction gives a gap of at least
3 SE at n = 2,000 with a computed power of at least 0.90, or drop the cell and let W-f3z carry a
declared nonzero *value* gap as an exact witness. Fix W-f3z's definition of the level-blind rule
(the plan's $\arg\max_a E[\bar Q_0(a, Z, W)\mid W]$ is ambiguous because $Z$ depends on $A$).

### 2. Major: identification records are not part of the plan

`_point_identification` (`study.py:3709-3806`) adds the intermediate assumptions only when
`functional.intermediate` is set, and `_point_functional` (`study.py:4147-4149`) sets it only
for `ControlledDirectEffect`. The intermediate positivity sentence is added only inside the
two-arm positivity branch (`study.py:3796-3804`), and `_LEARNED_RULE_ID` has no such item by
design (`targets/builtin.py:148-151`). So a (j3) fit would print no $Z$ confounding and no
positivity at $z$, while C6 says "no missing outcomes or intermediate variable"
(`builtin.py:205-208`). The same C6 says "known, fixed and bounded observation weights" against
(k2), and `_OPTIMAL_RULE_ID` C6 says "no observation weights, baseline strata, missing outcomes
or intermediate variable" (`builtin.py:270-272`) and names the target $E\bar Q_0(d_0(W), W)$,
false under weights and at a level $z$. `_LEARNED_RULE_CONTRAST_ID` has no optimal-value twin.

Remedy: add to section 3: (j3) sets `functional.intermediate` from the estimand field and binds
consistency, $Z$ confounding and positivity at $z$ for the learned-rule targets; C6 of both
records is rewritten per composition (estimated weights conditional; weights name $P_w$ and
$d_0^w$; strata; level $z$); an `_OPTIMAL_RULE_CONTRAST_ID` is registered. Add a test that the
identified record of `LearnedRuleValue(intermediate=0.0)` holds the three intermediate sentences
and no "no intermediate variable" clause.

### 3. Major: every gated cell uses known $g$, which the plan's own composition rule makes experimental

Section 1 says a composition the learned-rule fit admits only as experimental stays
experimental. No learned-rule composition study used known $g$
(`grep -ln 'treatment_probabilities\|known_probabilities' tests/studies/_learned_rule_*law.py tests/studies/learned_rule_*.py`
gives only the EP and optimal-value files), and the roadmap marks known $g$ experimental for the
in-sample fit, beside known regimes and with an intermediate (`roadmap.md` X11 paragraphs on
(a), (c), (j)). T46, the only supported optimal-value row, needs known $g$
(`_support_rows.py:1275-1279`). So under section 1 the `in_sample`, `known_regimes` and
`intermediate` cells (and the strata and weighted ones, whose rows carry no `known_mechanism`)
can never give supported rows, and section 2's "first term is the shipped learned-rule claim with
that setting" is false for those settings.

Remedy: state that each new gated cell is direct evidence for its exact key (composition,
`known_mechanism`, P12), so the row does not rest on a sibling row, and restrict the
"stays experimental" rule to unmeasured compositions. Section 2 then cites the learned-rule
theory (Thm 6, Cor 3, Thm 5), not the sibling rows, for the first term. Each T row declares
`known_mechanism`.

### 4. Major: the uniform reading of the sensitivity parameters must cover stochastic regimes

The shipped $c_D$ is representer-specific: "the share of the second moment of this combined
representer that only the confounder adds" (`validation-methods.md:1012-1014`, table at
`:1144`). The plan reads $(\rho, c_Y, c_D)$ "as holding for every rule". The upper side needs
the bound for the long-optimal deterministic rule; the lower side needs it for $\bar d$, the
fold average, which is stochastic. A bound on the gain $E[1/g_L(d)]/E[1/g(d)] - 1$ for every
deterministic rule does not bound the gain of a stochastic regime, because
$E\sum_a \bar d^2/g_L$ is quadratic in $\bar d$. Example (two equiprobable cells of $W$,
$g = 1/2$; $E[1/g_L \mid W] = 4$ in cell 1 from $g_L \in \{0.146, 0.854\}$, and $2$ in cell 2):

```
$ python3 -c "d=(4+2)/2/2-1; s=(0.5*4+0.5*0.5*2)/(0.5*2+0.5*0.5*2)-1; print(d, round(s,3))"
0.5 0.667
```

Every deterministic rule has gain 0.5. The regime that is deterministic in cell 1 and splits
1/2-1/2 in cell 2 has gain 0.667. Fold rules disagree exactly at boundary rows, so $\bar d$ is
such a regime.

Remedy: define the parameters in the docstring, summary and `validation-methods.md` as upper
bounds over every regime measurable in $W$, deterministic or stochastic. Under that reading both
sides hold, and the robustness value of each side is the smallest such uniform strength. Add a
witness that each side's robustness value returns its side to the null value and that the two
differ, since $\nu_{\sup} > \nu_{\rm lr}$ on a nonconstant $g$.

### 5. Major: W-ovb1 states the lower side wrongly

W-ovb1 checks $\theta \in [\theta_s - B(\bar d), \theta_s + B_{\sup}]$. The theory gives
$\theta \ge \tilde\Psi_{\bar d} - B(\bar d)$ with $\tilde\Psi_{\bar d} = \theta_s -$ regret.
$\theta \ge \theta_s - B(\bar d)$ is stronger and not implied when the fold rules differ from
$d_s$. The witness also leaves open which $(\rho, C_D)$ it plugs in ("the true values of every
rule").

Remedy: give fold rules that differ from $d_s$ at one level of $W$, as `test_learned_rule_bound.py`
does. Assert $\theta \ge \tilde\Psi_{\bar d} - B_u(\bar d)$ and
$\theta \le \theta_s + B_{u,\sup}$, with the uniform parameters of finding 4 computed as maxima
over the regime class by enumeration. Keep the upper-side mutation, and add a lower-side mutation
that reads $\theta_s$ in place of $\tilde\Psi_{\bar d}$ and fails on that law.

### 6. Major: the simulated-confounding replay of the optimal value has no scope and no nonzero-cell witness

Section 1.7 does not say which PR 2 compositions the replay admits. Today
`validate_learned_rule_replay` requires `functional.interventions == (rule,)` and one regime
name (`_simulated_confounding_learned.py:67-82`). So a fit beside known regimes raises
"inconsistent learned-rule parameter metadata" (`INVALID_DECLARATION`), not a refusal with the
real reason. The intermediate and strata paths are not addressed. A tail flip of $A$ changes a
known mechanism to $(1-s)g + s(1-g)$ (`validation-methods.md:1516`), and T46-style fits carry
known $g$, but the plan does not say the relearning refit takes the rebuilt mechanism. W-sc1
checks only the anchor cell and that rules move. A refit with the wrong mechanism, the wrong folds
or the wrong seed passes both. The shipped frozen replay has "each nonzero cell equals a manual
refit of its perturbed table" (`validation-methods.md:1857-1863`). The `repeats > 1` refusal kept
"unchanged" states that the replay freezes one rule per row (`_simulated_confounding_request.py:299-308`),
which is false for a relearning replay.

Remedy: list the admitted compositions (rows, known weights, clusters, fold targeting, in
sample, and so on) and refuse the rest with their own reason (known regimes, strata,
intermediate), each pinned by a test. Add W-sc2: a nonzero treatment-strength cell equals a
manual relearning refit on the perturbed table with the rebuilt known mechanism, the stored folds
and the seed, with a mutation that keeps the original mechanism and fails. Either admit
`repeats > 1` (one relearning refit per stored split) or refuse it with a reason that is true.
Keep `ey_optimal_rule` out of `LEARNED_RULE_TARGETS` (the plan adds it, but that set routes to
the frozen replay) or branch before `validate_learned_rule_replay`.

### 7. Major: the new contrast name is not wired where the learned-rule contrast is

`CONTRAST_TARGETS = ("ey_known_regime", "ate_learned_rule")` (`learned.py:1841`) drives the
band skip and the `simultaneous_bands()` refusal (`inference/multiplier.py:234-246`, `:998-1015`).
`_strata.py:436-447` lists the targets that fold-evaluated strata report, and it lacks
`ey_optimal_rule`, so a stratified optimal fit would meet the X28 gap. `_typing.py:105-116` lists
target names. Without these entries, a band over `ey_optimal_rule` and `ate_optimal_rule[...]`
runs silently, an unsupported composition that X11 (c2) refuses for the learned rule, and the
strata composition does not run.

Remedy: add `ate_optimal_rule` to `CONTRAST_TARGETS` (or a sibling tuple read by
`known_regime_estimates`), `ey_optimal_rule` and `ate_optimal_rule` to the `_strata.py` set and
`_typing.py`. Add a test that `simultaneous_bands()` refuses the optimal contrast with the (c2)
text.

### 8. Minor: the budget and sizing understate the draws

Section 5 budgets 2,400 to 4,000 draws per cell and 10 to 15 CPU-hours. The siblings needed
13,200 (T46, against the same regret-biased target, pilot SE ratio 0.971:
`learned_rule_optimal_value_properties.py:86-98`), 5,600 (contrast), 7,200 (in sample), 8,400
(compositions), 14,800 (strata) and 20,000 (intermediate). The family has about nine labels
(weighted 1, strata 3, contrasts 2, in sample 1, levels 2). A rough per-label model fitted to
`guide/studies.md` (0.95 at R = 2,400):

```
$ .venv/bin/python /tmp/claude-0/x11-review/sizing.py   # normal SE-ratio model, s = c/sqrt(R), 99% CI inside [0.93, 1.07], nine independent labels
2400 label 0.950 family9 0.630 label@0.971 0.532 family9@0.971 0.003
4000 label 0.999 family9 0.991 label@0.971 0.803 family9@0.971 0.139
8000 label 1.000 family9 1.000 label@0.971 0.989 family9@0.971 0.901
13200 label 1.000 family9 1.000 label@0.971 1.000 family9@0.971 0.999
```

The pilot rule is right; the budget is not. Remedy: budget for about 10,000 to 13,000 draws per
fit cell (roughly 3 times the stated CPU-hours) and declare primaries (at least 1,000
replications, one n for the record), which section 5 omits.

### 9. Minor: T49 is taken

`_support_rows.py:3345` assigns `T49` to the P13 CATE projection (`conditional-effects.md:536-539`).
The highest used id is T54. Remedy: use T55.

### 10. Minor: the strata cell is not declared

"n and folds as `learned-rule-strata` needs at n = 2,000" is not a declaration. That study ran
n = 1,000 with five folds because three strata of smallest share 0.2 left about 17 treated rows
per stratum-fold, and ten folds at smaller n gave empty stratum-fold arms that refuse with a
`DataError` (`fold-evaluated-strata.md:554`). The record holds one n, so the cell runs at
n = 2,000. Remedy: declare ten folds and `S = W2` (binary, share 0.5: about 100 rows and at least
about 38 rows per arm per stratum-fold, since $g_0 \in [0.38, 0.57]$), and compute the
probability of an empty stratum-fold arm in the design test.

### 11. Minor: when the weighted optimum moves

Section 2.1 says that when the weight depends on $Y$ or on $A$, $d_0^w$ can differ from $d_0$.
For a weight in $A$ alone, $E_w[Y\mid a, W] = \bar Q_0(a, W)$. For a weight in $(W, Y)$ and a
binary $Y$, $\bar Q_w$ is the same increasing map of $\bar Q_0$ in both arms, so the sign of the
blip is kept. The optimum moves only with a weight that depends jointly on $A$ and $Y$ (or a
non-binary $Y$). Remedy: correct the sentence, and build W-f3w's second law with such a weight,
for example $1 + c\,AY$.

### 12. Minor: Lemma 1's rate is stated without its norm

"A blip rate faster than $n^{-1/4}$ at margin exponent 1" holds for a sup-norm rate (regret of
order $\lVert b_n - b_0\rVert_\infty^{1+\alpha}$). Section 0 says Lemma 1 uses the $L^2$ rate,
whose exponent under margin $\alpha$ is smaller ($2(1+\alpha)/(2+\alpha)$ in the usual form,
needing faster than $n^{-3/8}$ at $\alpha = 1$). The archived reads give no exponent. Remedy:
state the norm and exponent from JCI Lemma 1 and Table 1 as read, or route the check to the local
research thread.

### 13. Minor: OVB in sample and under weights

The learned-rule in-sample bound publishes limits (`validation-methods.md:1060-1068`), but
section 2.6 says the limits keep (n2) "as for the learned-rule bound". Under weights,
$\nu^2_{\sup}$ is $E_w[\max_a 1/g_w(a\mid W)]$, with the weighted mean and the weighted-population
mechanism. Remedy: state that the optimal in-sample bound refuses limits (the upper side needs the
regret and a curve for $\hat\nu^2_{\sup}$), and write the weighted formula.

### 14. Minor: the known-regime request spelling

`_optimal_configuration_refusal` refuses any name beside `ey_optimal_rule` (`learned.py:2129-2141`).
The plan says "admit ... contrast names" and keep the "beside another estimand" refusal, without
saying whether `estimands=["ey_optimal_rule"]` with `interventions=` reports `ey_known_regime`
and `ate_optimal_rule` itself or the caller lists them. Remedy: give the spelling. Refuse
`ate_learned_rule` beside `ey_optimal_rule` as a declaration error. Say that this composition
runs on the engine only, since the method layer has no comparison spelling
(`user-guide/estimands.md:390-392`). Update `_OPTIMAL_REMEDY` (`learned.py:2094-2097`).

### 15. Minor: the docs and tests lists are incomplete

Pages that cite the parts and are not listed: `scope-and-refusals.md:102-103`,
`hard-stop-review.md:179`, `method-evidence/validation-grid.md` (new row),
`user-guide/estimands.md:386-388` (the refusal sentence) and `:412-414` (the engine-only
intermediate path that (j3) replaces). Tests that pin removed refusals:
`test_learned_rule_refusals.py:179,928`, `test_learned_rule_compositions.py:292`,
`test_simulated_confounding_attributable.py:315`, `test_learned_rule_optimal.py:563-660`.
Remedy: add them to section 6 and section 4.

### 16. Minor: control cells and seeds

"They get their own seed streams if the harness requires distinct cells" hedges a rule:
`guide/studies.md` (Design rules) requires distinct cells and seeds for check and control cases.
Section 5 has one noise control for the family. Remedy: give each target control its own cell
and seed stream, and give each calibration label its shrunken-SE and noise controls, as the
siblings do.

### 17. Nit: roadmap line cites

The (j3) and (f3) sentences sit at `roadmap.md:1031-1033`, the (f3) optimal paragraph ends at
`:1055`, and (k2) is at `:1063`, not `:1022-1025`, `:1048-1052` and `:1060-1063`.

### 18. Nit: `weighting.py:120-135`

Those lines give DRTMLE's `estimated_weight_plugin` status. Cite `:206-246` alone for the reading
that (k2) takes.

## Open questions

1. (k2) reading: agree with the conditional reading, experimental. A population-target cell
   would certify a selection model the package never sees. Finding 2's C6 rewrite goes with it.
2. (j3) spelling: agree, `LearnedRuleValue(intermediate=z)`. `ControlledDirectEffect` would call
   a mean a direct effect. Finding 2 is required with it.
3. Contrast name: agree, `ate_optimal_rule[...]`, wired as in finding 7.
4. OVB upper side over all rules: agree. The learner's class can miss the long-optimal rule, so
   the tighter version can undercover the bias. Finding 4's reading over stochastic regimes is
   required on both sides.
5. Simulated confounding with relearned rules: agree. The target is a fixed functional of the law,
   so relearning is the analogue of the frozen replay for the learned-rule target. Finding 6's scope,
   mechanism rebuild and nonzero-cell witness are required.

## Checks with no finding

- Check 3 (sources): each locator in section 0 matches the archived source reads. The
  Chernozhukov et al. bound is used only per fixed rule, as the shipped bound uses it.
- Linear-remainder check: no finding.
- `weighted_target_control` power:

```
$ .venv/bin/python /tmp/claude-0/x11-review/gap.py
Psi_d0=0.57711 Psi_w=0.63077 gap=0.05365 sqrt(n)SD_w=0.7049
n=2000 SE=0.0158 gap/SE=3.40 per-draw miss prob vs unweighted truth=0.926
```

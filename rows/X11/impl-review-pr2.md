# X11 PR 2, part (f3): implementation review

Branch `x11-pr2` (worktree `/home/user/x11-pr2`), commits 70a5e90 (code, tests) and 2b5a004
(docs) on PR 1 (`f234812`). Reviewed against plan rev 2 (section (f3), witnesses W-f3*), the plan
review and `impl-notes-pr2.md`.

## Verdict

Approve after the two major items are fixed or decided. No blockers. Each composition's
estimator is the learned-rule fit with the same setting, and the code shows it: W-f3-id is
bit for bit at nonzero epsilon over 13 pairs. The identification records and docs name the
right target for each composition: the weighted optimum on $P_w$, the stratum optimum
$E_0[\bar Q_0(d_0(W), W) \mid S = s]$, $\Psi_{d_0} - \Psi_{d_k}$ with its sign under
`reference=`, Theorem 5 / C5a in sample, and $\Psi^z_{d^z_0}$ with intermediate positivity.
The contrast's curve is the difference of the two columns' curves (shared
`_learned_column_contrasts`). Its record adds the regret item correctly: the error is the
learned contrast's error minus the regret, and the known side carries no regret. Refusals are
explicit and every deviation in the notes has merit. Capability rows agree with the calls on
every composition I probed. Targeted tests pass: `test_learned_rule_optimal_compositions.py`
and `test_learned_rule_optimal.py` give 164 passed at `-n 4`.

## Findings

### Major

**M1. Known treatment probabilities with a weight that depends on A silently target another
estimand (lost double robustness).**
`src/cleverly/targets/builtin.py:226-233` (C6 and the target sentence) and
`docs/technical-reference/point-treatment-tmle.md:2145-2160` present $1 + AY$ as the case that
moves the optimum. Under $P_w$ the treatment mechanism is
$g_w(a \mid W) = g_0(a \mid W)\,E[w \mid a, W]/E[w \mid W]$, not $g_0$. With
`treatment_probabilities=` (the supported reading of the base fit) the fit builds $H$ from
$g_0$. The weighted score then solves $E_W[E[w \mid d, W](\bar Q_w - \bar Q^*)(d, W)] = 0$. The
limit misses $\Psi^w$ by $E[(E[w \mid W] - E[w \mid d, W])(\bar Q^* - \bar Q_w)(d, W)]/E[w]$,
which is nonzero whenever $\bar Q$ is misspecified and $w$ depends on $A$.

Probe: the non_exceptional law with $w = 1 + AY$, the misspecified outcome learner, n = 20,000,
ten seeds. The estimated-$g$ fit averages 0.6879 against the truth 0.6901 (it is below the
truth by the regret). The known-$g_0$ fit averages 0.6943, which is +0.006 above the
estimated-$g$ fit on every seed, at a single-fit SE of 0.0053. The bias does not shrink with n.

The defect predates (f3): any weighted fit with known $g$ has it, and the learned-rule weight
study measures a W-only weight, where $g_w = g_0$. (f3) is the first place that invites
A-dependent weights. Failure scenario: a user follows the docs, supplies the known randomization
probabilities and an A-and-Y weight, and gets an interval centred off the stated target, with
no refusal.

Fix: choose one of these. (a) Refuse `treatment_probabilities=` beside `weights=` for the
optimal value unless the weights are declared free of A. (b) State in C2 and C6, and in the
docs bullet, that supplied probabilities must be $P_w$'s mechanism $g_w$, not $g_0$. (c) Open
a roadmap item and keep the docs from presenting $1 + AY$ with known $g$. At minimum the
weights bullet must not imply that the known-$g$ reading carries over.

**M2. No capability-sweep kind for any optimal-value fit.** `tests/unit/_capability_sweep_support.py:996-1060`
has `learned_rule` and no `ey_optimal_rule` kind, base or composed. The owner asked that the
plot and refutation work cover in-flight items. Without a kind, a regression that makes a row
say "available" while the call refuses goes uncaught for these fits.

Probe (`problems`, `ran`, `sweep_arguments` on each pair in `PAIRS`): every optimal composition
returns zero problems. Each one ran `nuisance_models`, `score_equations`, `support`, `refute`
and `truncation_curve`, and refused the bound rows (`contour`, `elements`,
`omitted_confounding`, `robustness_value`) with `OPTIMAL_RULE_SENSITIVITY_REFUSAL`. The paired
learned fits ran the bound rows on rows, weights, known regimes, reference and in sample.

Add these kinds:

| kind | fit | must_run |
| --- | --- | --- |
| `optimal_rule` | the base fit, known $g$ | `_LIVE` |
| `optimal_rule+weights` | weighted fit | `_LIVE` |
| `optimal_rule+strata` | stratified fit | `_LIVE` |
| `optimal_rule+known_regimes` | `interventions=[Static(1), Static(0)]` | `_LIVE` |
| `optimal_rule+in_sample` | in-sample fit | `_LIVE` |
| `optimal_rule+intermediate` | intermediate held at a level | `_LIVE` |

`_LIVE` is `_READ` plus `refute` and `truncation_curve`. Do not list the bound rows: they
refuse until PR 3, and PR 3 then adds `*_PLUGIN_BOUND` where it ships the bound. Plots: `forest`,
`overlap`, `influence`, `curve` and `calibration` run on each optimal composition exactly as on
its learned twin. No plot behaves differently, so no plot test needs a new case.

### Minor

**m1. No fit-level witness that the weighted value lands on $\Psi^w_{d^w_0}$.**
`tests/unit/test_learned_rule_optimal_compositions.py:408` checks only that the rules move
under $1 + AY$. Nothing checks the weighted value at an A-dependent weight, because every
weighted value test uses a W-only weight. A normalisation bug specific to A-dependent weights
would pass. For example, weights renormalised within arm give $\bar Q_w$ correctly but the
wrong $W$-marginal. My probe with estimated $g$ is consistent with the truth: 0.6879 against
0.6901, and the values at $d_0$ and unweighted are 0.6624 and 0.5771. Suggest an assertion at
n = 20,000 that the estimate is nearer 0.690 than 0.662. The gap is about 6 SE.

**m2. The "only when" claim in the summary and the record is incomplete.**
`learned.py:1353-1357` and `builtin.py:231-233` say the rule differs "when the weights depend on
the treatment and the outcome together". For a continuous outcome (`q_bounds`) with $w(W, Y)$,
$\bar Q_w(a, W) = E[wY \mid a, W]/E[w \mid a, W]$ can reorder the arms, so the rule can move.
The docs bullet states the binary-outcome condition correctly. Add "with a binary outcome" for
the $(W, Y)$ case, or reword the sentence as a sufficient condition.

**m3. Retarget asymmetry.** `learned.py:2070`: a learned-rule fit retargeted to
`("ey_optimal_rule",)` succeeds and returns `ey_optimal_rule[learned rule]` with a P11-keyed fit.
Only `ate_optimal_rule` is checked. Retargeting to `("ey_optimal_rule", "ate_optimal_rule")`
refuses with "it needs ey_optimal_rule among the estimands", which reads wrong because the name
is in the request. Only internal callers retarget, and they pass the fit's own stems, so no user
reaches this today. For symmetry with deviation 3, refuse `ey_optimal_rule` on a non-optimal
estimator and fix the message.

**m4. Two witnesses are blind or tautological.**
- W-f3c `test_control_the_learned_rule_contrast_and_the_flipped_sign_fail` (`:540`) asserts
  `abs(nonzero - (-nonzero)) > 1e-2`, which any nonzero number passes. Its "learned-rule
  contrast" mutation compares two entries of the oracle dict, not code output. The Gateaux
  dropped-term control (`:563`) is the real mutation witness. Either point the sign control at
  the fit, for example by asserting that the `reference=` fit's psi differs from the oracle of
  the unflipped contrast, or drop it.
- W-f3s `test_the_share_mixture_is_the_marginal_value` (`:437`) is the tower property, true for
  any rule. It cannot fail when the stratum rule is wrong. The 0.067 margin is quadrature only
  and is never compared with a fit. Both match the plan's wording and are useful for the study,
  but the notes should not count them as nonzero witnesses of the code.

**m5. A frozen replay of a composed optimal fit drops the composition sentences.**
`learned.py:1294-1300`: the `_frozen()` branch omits `_optimal_composition()` and
`_optimal_target()`. A replay of a weighted or stratified optimal fit says nothing about
$P_w$ or the strata. This is cosmetic.

## Deviations in the notes

All six have merit. Deviation 2 (refuse `ate_optimal_rule` without `ey_optimal_rule`) and
deviation 3 (refuse a retarget across families) prevent mislabelling; see m3 for the remaining
gap. Deviation 4 (`INVALID_DECLARATION` in place of the old gap) is correct now that the
composition is admitted. Deviation 5 (record fields) is needed for the summary to name the
target. The probe confirmed that every composition with known $g$ (weights, strata, in sample,
known regimes) reads experimental with `row=None`. Only the base fit keeps T46.

## Docs

The docs match the code: the compositions table, refusal rows 1 to 10, the estimands.md
passage, the roadmap (f3) row and the evidence row. Two problems remain: the known-$g$ point
of M1 and the wording of m2.

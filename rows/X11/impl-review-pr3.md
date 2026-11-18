# X11 PR 3 (f3) implementation review

Branch `x11-pr3`, commit 8591bcd on 68f8ff4. Reviewed the diff, plan rev 2 sections 1, 2.6, 2.7
and 5, and impl-notes-pr3. Probes (scratchpad, no code edited): capability sweep
`-k optimal` (66 passed), `tests/unit/test_optimal_rule_sensitivity.py` (40 passed), a
replay-refusal probe over the composition fits, a plot probe, and a seed probe.

**Verdict: changes requested.** The bound's statistics are right and match plan 2.6. Two major
defects need fixing before merge: an upper-side robustness value cannot be drawn on its own
contour, and an unseeded fit's replay does not run on the fit's seed. A third major item is a
missing nonzero witness for the weights and missingness parts of `nu2_upper`. No blockers.

## Statistical correctness (focus 1): sound

- Upper side. The chain theta = Psi_{d_L} <= tilde Psi_{d_L} + B(d_L) <= theta_s + sup_pi B(pi)
  holds when (rho, c_Y, c_D) bound every W-measurable regime uniformly. B(pi) is monotone in
  each parameter, and nu^2_pi = E sum_a pi^2/g is convex in pi, so its supremum sits at a vertex,
  E[max_a 1/g]. `_sup_rule_nu2` (omitted_variable.py:1874-1907) reads the regime submodel's
  counterfactual block, which is `1/(g*pR*pz)` (fluctuation/submodel.py, `regime_submodel`). With
  a response mechanism, the supremum of nu^2_pi = E sum_a pi^2/(g pR) is E[max_a 1/(g pR)], so
  the code is the right supremum there too, and it matches the lower side's E[Delta alpha^2].
  The estimator is consistent when g_n is consistent and bounded. Using the bounded g follows
  the shipped learned-rule convention: it understates E[max 1/g] only where truncation binds.
- Lower side. theta >= Psi_{d_bar} >= tilde Psi_{d_bar} - B(d_bar) needs no regret condition,
  and the fit estimates tilde Psi_{d_bar}. W-ovb3 shows it equals the learned-rule bound bit for bit.
- Point bound without limits. This is stated in `OPTIMAL_RULE_LIMITS`, in the summary note
  and in validation-methods, and limits refuse for every fit, the in-sample one included
  (`_OPTIMAL_RULE_LIMIT_REFUSAL`, `_limit_reading` at :1594-1601).
- Robustness value. `side = +1` when the null is above psi, and `_side_scale` gives the upper
  scale only then (:2932-2940, :3026-3035). That is correct, and W-ovb4 checks both sides.

## Findings

### Major

**M1. The upper-side robustness value cannot be drawn on its own contour.** The refusal it
gives names the wrong reason. Code: `plotting/_confounding.py:313-325` with
`omitted_variable.py:3636-3643` and `:3747-3749`. `robustness_value()` always reports
`max_bias` = the lower scale and `nu2_estimator` = the resolved lower estimator. The upper
contour reports `max_bias_upper` and `nu2_estimator="plugin"`. Failure (probe2, known-g
optimal fit, null = psi + 0.05):
- `confounding(contour_data(..., bound="upper"), robustness=robustness_value(...))` raises
  "the robustness value uses nu2_estimator='doubly_robust' but the contour uses 'plugin'; build
  both with the same estimator". The user did build both with the same estimator.
- With `nu2_estimator="plugin"` on both, it raises "bias scale (0.6234) differs from the
  contour's (0.7143), so they come from different settings, such as
  assume_consistent_mechanism".

So the headline plot of the new upper side never draws its robustness marker. Fix: let the
robustness value record the scale and the estimator of the side it solved (for example `max_bias`
of that side plus a `side` field), or make `_check_robustness` compare against the side scale.
Add a test that draws `confounding(upper_contour, robustness=rv_up)`. The test at
test_optimal_rule_sensitivity.py:565-583 passes only `null=`, so it misses this.

**M2. The replay does not use the fit's seed on an unseeded fit or under an explicit
`random_state`, so a cell's movement includes learner noise and relearned-rule noise.** Code:
`simulated_confounding.py:1899-1908` and `:2043-2051`. The cell refits with
`random_state=root_seed` and passes `frozen_folds` but not `frozen_seeds`, and
`resolve_assessment_seed` draws a fresh seed when the estimator carries none. Failure (probe4):
- Setup: an optimal fit with `random_state=None` and a RandomForest outcome learner (recorded
  seed 717208411, psi 0.5483).
- Refit on the unperturbed data with the frozen folds: psi is 0.5621 at seed 1 and 0.5518 at
  seed 2. With `frozen_seeds=[repeat.seed]` it reproduces 0.5483 exactly.
- So every nonzero cell of such a replay is displaced by up to about 0.014 with no confounding,
  and the anchor cell hides this because it reads the stored estimate.

validation-methods ("on the fit's outer folds and with the fit's seed"), point-treatment-tmle
and the module docstring all claim the fit's seed. W-sc1 and W-sc2 use `random_state=0`
deterministic learners, so they cannot see it (probe3: the refit is seed-invariant there). Fix:
pass `frozen_seeds=tuple(r.seed for r in result.repeats)` on the optimal branch when the root
seed is not an explicit override, as the longitudinal replay does (validation-methods.md:1641).
Otherwise state and record the redraw. Add a witness with a stochastic learner and an unseeded
fit.

**M3. No nonzero witness for the weights, the missingness factor or the bounded g in
`nu2_upper`.** W-ovb2 (test_optimal_rule_sensitivity.py:313-332) checks
nu2_upper = E[max 1/g] only on the two unweighted exact laws with complete data. No test asserts
the value of `nu2_upper` on the weights pair, which W-ovb3 checks on the lower side only. None
covers a missing-outcome fit, or a fit where `g_bounds` binds. Mutations no test catches:
- `np.average(..., weights=weights)` replaced by `np.mean` at :1907;
- dropping `pR` from the block, for example by reading the propensity directly;
- reading the unbounded g.
The bound is admitted with weights and with a response mechanism, so a wrong upper side would
ship unseen. CLAUDE.md asks for a nonzero witness for a mask or weight that can vanish. Fix:
assert `nu2_upper` against a direct weighted mean of `max_a 1/(bounded g * bounded pR)` on the
weights pair, a missing-outcome fit and a fit with binding `g_bounds`. Each should carry a margin
showing that the unweighted, pR-free or unbounded value differs.

### Minor

- m1. validation-methods: "the upper side is conservative by construction" is unqualified. The
  upper side is psi_hat + B_sup with theta_s = target + regret, so it is short by the regret. Say
  "conservative up to the regret, which the fit's own conditions make negligible".
- m2. docs/user-guide/estimands.md: "Neither runs with `strata=` or an intermediate" omits
  known regimes, which both analyses refuse. The bound also refuses more than two arms,
  `repeats` above 1 and the stacked report. Link the owning row in scope-and-refusals instead
  of a partial list (writing-for-readers "facts a reader page borrows").
- m3. `_combined_elements` (omitted_variable.py:1410-1440) keeps the first draw's
  `nu2_upper`/`max_bias_upper` instead of taking the median over draws. This cannot be reached
  today because repeats > 1 refuses for the bound, but it becomes wrong the moment (n2) lifts
  repeats. Take the median of both, or assert that there is one draw when `max_bias_upper` is set.
- m4. The robustness-value summary and dict label `max_bias` with the lower scale even when
  `rv` was solved on the upper side. The added `max_bias_upper` line helps, but
  `nu2_estimator` still names the lower estimator. This is part of the M1 fix.
- m5. The replay refusals beside known regimes and with an intermediate are pinned through the
  private `_refuse_optimal_rule` (test_learned_rule_optimal_compositions.py:1057-1070), and
  only strata goes end to end. probe1 confirms that `simulated_confounding_refusal` returns the
  new texts first for all three, so the code is fine. One end-to-end pin per refusal would
  match plan section 5.

## Witness deviations (focus 3)

- W-ovb1 with two laws: accepted. The note's argument (theta > theta_s versus theta < theta_s)
  is right. Each law's mutation has a declared margin, 0.04 and 0.025. The uniform strengths are
  maxima over the eight vertices plus d_bar, which covers every regime the proof uses (d_L and
  d_bar). The test reads the scales from the fit, and test :353-363 ties the fit's bound to them.
- W-ovb2 as a gap check: accepted for the max-versus-fitted-rule mutation. nu2_upper equals the
  enumeration to 1e-12 and the fitted-rule value is more than 0.5 lower, so code computing the
  value at the fitted rules (or sum_a 1/g) fails the equality. It is not enough for the weight,
  pR and bound components (M3).
- W-sc1/W-sc2: correct for deterministic seeded fits, including the rebuilt mechanism (mutation
  margin 8.7e-4 > 5e-4) and repeats=2. They do not test the seed claim (M2).

## Refusals, capability rows, plots (focus 4)

- The capability sweep `-k optimal` passes (66). The sweep kinds now run the four point-bound
  rows. No row reads available where the call refuses.
- The doubly robust nu2, the limits, benchmark, the (n2) settings and known regimes each refuse
  with a reason and a roadmap part, and the reason kinds match the docs table.
- `confounding()` draws the lower and upper contours with `null=` and draws the replay surface.
  `sensitivity()` raises TypeError on SensitivityBounds and on the surface, as on every other fit
  (shipped behaviour). The broken case is M1.

## Docs (focus 5)

- The validation-methods subsection, the point-treatment rows, the scope-and-refusals row and
  hard-stop-review match the code, apart from the seed claim (M2) and m1.
- Roadmap: X11 drops (f3) and adds (f4) (known regimes and strata replay) with its reason and
  its witness need, and (j4) extends to `OptimalRuleValue(intermediate=z)`. The (n2) paragraph
  names the limits, the doubly robust nu2_sup and the benchmark. All consistent with the code.
- roadmap-delivered: the (f3) row links 68f8ff4, which is the last roadmap version listing
  (f3), consistent with the delivered-row convention. It also states that the compositions stay
  experimental until PR 2's study is registered.

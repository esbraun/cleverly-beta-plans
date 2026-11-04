# X11 PR I implementation review: the value of the optimal rule (part (f))

Reviewed: `git -C /home/user/x11-pr-i diff ff5b09d 1d62fc2` (commit 1d62fc2 on branch
`x11-pr-i`), against `X11-wave2-plan.md` rev 2.1 section 6, decision E2 (section 10) and section
11 (finding 6, R3, R4), the plan review, `CLAUDE.md`, and `X11-I-impl-notes.md` (deviations 1 to
9, open questions). Format follows `X11-H-impl-review.md`. Reviewer: Opus, 2026-11-01.

## Verdict

APPROVE WITH CHANGES. No blocker. The estimator is right: `_ey_optimal_rule`
(`targets/builtin.py:618`) reads the same learned column, curve and finish call as
`_ey_learned_rule`, and only the name, record, key family and contract change. W-f1 pins this bit
for bit under seven compositions at a nonzero epsilon. Existing learned-rule keys, rows, summaries
and studies are unchanged. The licence is read correctly: JCI Sec 7.2 with $d_1 = d_0$, a
non-exceptional law, and fold-average regret $o_P(n^{-1/2})$ by Lemma 1. Nonregularity at an
exceptional law is stated, not claimed away. The E2 decomposition is sound for the plug-in rule.

The findings that need action:
- The claim "none of these conditions involves g" is false for the pseudo-outcome rule learners,
  which are admitted (finding 1).
- More than two arms is admitted with a binary-only margin condition and no witness (finding 2).
- On a `repeats > 1` optimal fit, `simulated_confounding` gives a remedy that leads to a second
  refusal (finding 3).
- A frozen-rule replay of an optimal fit describes itself as the optimal value (finding 4).

## Statistical correctness

- **Target and estimator.** $\Psi_{d_0}(P_0) = E\,\bar Q_0(d_0(W), W)$, with ties to the lowest
  code, matches the oracle branch (`tests/discrete_law.py:331`), the study functional text
  (`study.py:2635`) and the docs. The CV-TMLE point and curve are unchanged.
- **Licence conditions.** C3f ($d_1 = d_0$), C7 (condition (5)) and C8 (Lemma 1, margin (6),
  Table 1 rates) are in the contract (`targets/builtin.py:220-236`), the docs table
  (`point-treatment-tmle.md`, "The value of the optimal rule"), the record line and the
  docstring. "Efficient if $\bar Q_{d_0} = \bar Q_{0,d_0}$" is the source's statement. The
  regret sign is right: $\Psi_{d_0} - \Psi_{d_{nv}} \ge 0$, and the term
  $\tilde\psi_{0n} - \Psi_{d_0}$ is at most 0. With $\alpha = 1$ and a parametric
  $\bar Q$, the sup-norm form of Lemma 1 gives $O_P(n^{-1})$, as the plan says.
- **Nonregularity.** It is stated in four places, and the exceptional-law tie test shows the
  one-sided slopes jump. That test exercises the oracle functional only, not library code, which
  is acceptable as a check of the stated nonregularity.
- **Estimated g (E2).** For the plug-in rule, the regret reads only $\bar Q_n$, so the
  decomposition argument holds as written, and "experimental, package's step" is the right
  label. See finding 1 for the rule learners.
- **Repeats and Sec 5.1.** "The mean of $R$ estimators of one fixed parameter" is correct under
  C7. Confining the Sec 5.1 warning to exceptional laws matches plan R4.
- **Clusters.** Admitted, experimental. Lemma 1 and Sec 7.2 are iid statements. The cluster
  extension is the same package step as for the learned-rule value, but C8 does not say so
  (finding 6).

## Findings

### 1. should-fix: "none of these conditions involves g" is false for the pseudo-outcome rule learners

`targets/builtin.py:233-236` ("None of these conditions involves g"), `:240-244` ("the regret,
which does not involve g"), `dr_condition` `:256-261` ("read the outcome regression or the rule
learner and not g"). The same claim appears in the docs C8 row and the E2 paragraph in
`point-treatment-tmle.md`, and in the roadmap "now ships" paragraph ("the regret, which reads no
$g$"). A rule learner (`loss="blip"` or `"weighted_classification"`) is admitted and pinned by
W-f1 (`rule_learner`). It is fitted on a doubly robust pseudo-outcome that is built from
`nuisance.bounded_propensity(g_bounds)` (`interventions/_rule_learners.py:125`). Its blip rate,
which is the Table 1 rate that C8 needs, therefore depends on the rate of $g_n$, through the
$\|g_n - g_0\|\,\|\bar Q_n - \bar Q_0\|$ term of a DR learner. The decomposition still works,
but the second term involves $g$ for these learners.

Fix: in all four places, write "For the plug-in rule these conditions read only the outcome
regression. For a pseudo-outcome rule learner the blip estimate is built with $g_n$ (or the known
$g$), so its rate, and with it C8, also depends on $g_n$." Keep the admission. It stays
experimental and the argument stands. The claim was only overstated.

### 2. should-fix: more than two arms is admitted with a binary margin condition and no witness

The docs composition table lists "more than two arms" as admitted. A 3-arm plug-in optimal fit runs
and reads experimental (probe below). C7 extends to K arms ("top two arms tie with probability
zero, the package's own step"), but C8 states the margin as $P_0(0 < |b_0(W)| \le t)$ with the
binary blip (`targets/builtin.py:231-233`, docs C8 row). Lemma 1 is a two-arm result. The K-arm
form, with a margin on the gap between the top two arms, $P_0(0 < \bar Q_0(d_0) - \max_{a \ne
d_0}\bar Q_0(a) \le t) \le C t^\alpha$, is also the package's step. No W-f1 pair covers K arms:
`PAIRS` in `tests/unit/test_learned_rule_optimal.py:128` is binary only. The plan's admitted list
(section 6, Refusals) does not name K arms either.

Fix: (a) add the K-arm margin to C8 and mark it the package's step, next to the C7 step; (b) add a
`three_arms` pair to `PAIRS` (the PR H arms law at about n = 300 with the plug-in rule), so
identity, record and P12 are pinned at K = 3; (c) make the record line say "the best arm ties
with another for almost no unit" when `len(arms) > 2`. Refusing K arms under (f3) would also be
consistent, but admission is cheap here.

Probe: 3 arms, n = 600, `estimands=["ey_optimal_rule"]` gives
`ey_optimal_rule[learned rule]` 0.645, experimental, disagreement 0.163.

### 3. should-fix: the simulated-confounding remedy on a `repeats > 1` optimal fit leads to another refusal

`sensitivity/_simulated_confounding_request.py:446-449`. `optimal_rule` runs after
`learned_rule_splits`. On an optimal fit with `repeats=3`, `simulated_confounding_refusal`
returns the splits refusal with "Refit with repeats=1 ... and run simulated_confounding on that
fit". That refit is then refused by `optimal_rule`, so the remedy does not run as written. The
omitted-variable path is right: `_refuse_learned_rule_bound` checks the optimal fit first
(`omitted_variable.py:462`).

Fix: put `("optimal_rule", _refuse_optimal_rule)` before `("learned_rule_splits", ...)`, and
update the order in `tests/unit/test_simulated_confounding.py:2230`. Add a `repeats` case to
`TestTheAssessments.test_simulated_confounding_refuses` that asserts the optimal refusal is
returned.

### 4. should-fix: a frozen-rule replay of an optimal fit describes itself as the value of the optimal rule

`interventions/learned.py:645-647` copies the estimator, `estimands=["ey_optimal_rule"]`
included, and `optimal_rule_requested` (`:1641`) is true for any `learned_rule`, a
`FrozenLearnedRule` too. The replay (which `refute` subset and bootstrap use) reports
`ey_optimal_rule[...]`, and its record's `target` and `describe()` say "Target: the value of the
optimal rule ... the average of the values of the 5 rules learned on the training folds". A frozen
rule learns nothing, and its value is that of a fixed rule. The name must stay so that `refute`
can match estimates. The description is what is wrong.

Fix: in `_describe_optimal` (and `target`), when any split's `rule_disagreement` is nan (the
frozen marker already used there), say "a replay of the frozen fold rules of a fit of the value of
the optimal rule" and drop the C3f/C7/C8 sentence. Add a one-line assertion to
`test_in_sample_and_frozen_fits`, which already builds a frozen replay.

### 5. note: the disagreement "mutation" line is a tautology

`tests/unit/test_learned_rule_optimal.py:809`: `np.mean(realized != realized)` is 0 by
construction, so the line checks only that `rule_disagreement != 0`. M7 (read from one fold) was
caught by other tests, so coverage holds. Replace the line with the share computed from two fold
columns only, and assert that it differs from `split.rule_disagreement`. That is a real
deliberate-mutation control.

### 6. note: the C8 wording should name the cluster step

C8 and C6 admit `id=`. Lemma 1 and Sec 7.2 are iid. Add "under `id=`, the regret condition is
read with clusters as units, the package's step", as for the learned-rule value.

### 7. note: the weights refusal reason overstates "another parameter"

`interventions/learned.py:1975-1980` and the docs say the weighted optimum is "another parameter
than the optimal value of the sampled population". When the weights depend on $W$ only,
$\bar Q_0$ and $d_0$ are unchanged, and the weighted target is the same functional over the
weighted $W$ marginal. That is what a weighted fit targets for every other estimand, including
`ey_learned_rule`. The refusal itself is right, because no witness covers the weighted regret.
Lead with that reason, and say "the optimum over the weighted population" instead of "another
parameter".

### 8. note: the continuous-treatment refusal names the wrong class

`study.py:3439` says "LearnedRuleValue over a continuous treatment" also for an
`OptimalRuleValue`, through the axis branch. Use the estimand's type name, as the longitudinal
refusal now does (`study.py:3881`). This is unreachable through the default `treatment_kind`
(the 20-level DataError fires first), but it is reachable with `treatment_kind='continuous'`.

### 9. note: API and docstring

`OptimalRuleValue` mirrors `LearnedRuleValue`: fields under Parameters, init=False fields
handled the same way, Examples and See Also with descriptions, numpydoc-clean. The doc API tests
pass. It is not in `EXAMPLE_TARGETS`, and `LearnedRuleValue` is. Add it for parity, since it is
a top-level request type. `LearnedRuleValue`'s docstring says "it is not the value of the optimal
rule" and should now See Also `OptimalRuleValue`.

### 10. note: impl-notes arithmetic label

Deviation 5 calls 0.4741 "the SD of d1's curve". It is the variance: the SD is 0.689, and
0.0452 / (0.689 / sqrt(2000)) = 2.94. The test uses the variance correctly
(`test_learned_rule_optimal.py:451`). Fix the note only.

## Deviations

1. In-sample refused (row 13). Agree. Sec 7.2 states the CV-TMLE, and the full-sample regret
   would enter C5a with no witness. Keep the refusal. Admitting it later needs its own argument.
2. OVB and simulated confounding under (f3). Agree: both hold the fold rules fixed. The E-value
   and the tilt keeping F27 is right. See finding 3 for the order.
3. `rule_disagreement` required on every `LearnedRuleSplit`. Acceptable. The value is computed
   from `fold_rules(nuisance)`, which is already in memory, so no result moves. No study harness
   or committed artifact stores the record. The study modules read `inner_seeds` and
   `fold_weights` only, and no committed CSV or manifest contains the field. Only R container and
   runner hashes are gated, so nothing in `provenance-revisions.md` is needed. Non-optimal
   `describe()` is unchanged, so summaries are unchanged. Pickles of old records lose
   compatibility, which `CLAUDE.md` allows. The only hand-built split
   (`test_learned_rule_stacked.py:447`) is updated. There is no `__post_init__` range check on
   the new field. Optional: require `0 <= x <= 1` or nan.
4. User-guide paragraphs: fine for the reader. The text leads with what to ask for, keeps the
   three conditions in plain words, and states under-coverage. "The outcome model can learn the
   true pattern" should read "the outcome model (or the rule learner)".
5. n = 2,500 for W-f2. Agree. I recomputed the quadrature: gap 0.0452, variance 0.4741, and
   3 SE needs n = 2,085 (c = 1: 16,407; c = 2: 4,329; c = 4: 1,297). I also computed the
   variance at the main-terms limit $\bar Q_1$ under known $g$, which is the curve of the
   known-g control cell. It is 0.47413, equal to the $\bar Q_0$ value to 4 digits. The reason is
   that the limit rule treats nobody, and the logistic score equations make $\bar Q_1(0, \cdot)$
   integrate correctly. So 3.29 SE at n = 2,500 holds for the cell's own SE too.
6. Argmax on the real part: correct for a complex-step derivative away from ties.
7. Nearest-row name T03/T02: fine, and the test asserts only the family.
8. Refused disposition: fine.
9. The `test_registry` failures are G's (`ey_known_regime`, `ate_learned_rule`). `ey_optimal_rule`
   has both its oracle branch and its evidence row.

## Witnesses

- W-f1: bit-for-bit point, variance, CI, curve and record under 7 compositions, with
  |epsilon| > 1e-2 asserted, plus the study path. A mutation of the name or the estimands
  narrowing was caught (M1, M9). Gap: K arms (finding 2).
- Exact law: fold curves equal the Gateaux derivative of $\Psi_{d_0}$, and the min-arm control
  fails by > 1e-2. This is the nonzero witness rule applied to the max/argmax component. The law
  variant has mixed blip signs, so $d_0$ is not trivial.
- W-f2: a pure quadrature design check, correctly sized. `test_the_fit_learns_the_limit_rule`
  confirms the finite-sample fold rules (n = 2,000, < 2% treated).
- W-f3: the score is solved at the supplied g, the point moves under estimated g by > 0.01, and
  the key reads `known_mechanism`.
- P12: only the family differs from the T24 and T42 keys, every admitted composition reads
  experimental, and learned-rule labels stay supported.
- Refusals: each row refuses before any learner (NeverFit count 0), with the right reason codes
  and roadmap item, and each remedy fits as written, except the simulated-confounding chain in
  finding 3.

## Tests run

All with `-n 4 --dist loadgroup`:
- `tests/unit/test_learned_rule_optimal.py`, every `tests/unit/test_learned_rule_*.py`,
  `test_refusals.py`, `test_refusal_*.py`, `test_support_key.py`, `test_support_rows.py`,
  `test_simulated_confounding_attributable.py`, `test_simulated_confounding.py`,
  `test_simulated_confounding_learned_rule.py`, `test_bounds.py`, `test_documentation_api.py`,
  `test_omitted_variable_refusals.py`, `test_refute_learned_rule.py`, `test_registry.py`,
  `test_influence_gateaux_learned_rule.py`, `test_study_provenance.py`. Result: 2624 passed,
  1 skipped, 2 failed. The 2 failures are the known `test_registry.py` failures for
  `ey_known_regime` and `ate_learned_rule`, from G.
- `test_capability_row_sweep.py -k learned` together with `test_documentation_prose.py`:
  11 passed.
- `python -m tests.prose` ran. I did not run `nox -s docs`.

Probes, scratch only:
- the 3-arm optimal fit (finding 2);
- a frozen replay of an optimal fit (finding 4);
- simulated confounding and OVB on optimal fits with `repeats=3` and with `id=` (finding 3);
- `identify(OptimalRuleValue()).summary(detail="full")`, which shows the functional text,
  conditions and method blockers correctly;
- the W-f2 quadrature at c = 1 to 4, and the variance at the learner limit (deviation 5).

## The study design (`learned-rule-optimal-value`): answers to the open questions

1. **Gated cell.** Use `non_exceptional` with known g at n = 2,000 and the declared outcome
   learner, as planned. Here $d_1 = d_0$, $\alpha = 1$, and the regret is $O_P(n^{-1})$.
   Measure coverage of $\Psi_{d_0}$ by quadrature. Add estimated g at the same n as a reporting
   (not gated) cell, so that the E2 admission has a measured number.
2. **Wrong-limit control.** Declare c = 3 at n = 2,500. Expected coverage of $\Psi_{d_0}$ is
   about $\Phi(-3.29 + 1.96) \approx 9\%$, a strong must-fail. Use known g, because the variance
   at the limit $\bar Q_1$ equals the quadrature value (deviation 5). Do not use c = 1 or 2,
   which need more than 4,000 rows.
3. **SE × 0.8 noise control.** Nominal coverage falls to about $P(|Z| < 1.568) = 0.883$. A
   small pilot (200 draws) is enough to confirm that the gated cell's empirical SE ratio is near 1
   before declaring the failure band.
4. **Partially exceptional reporting cell.** Use the blip $c\,(W_1 - 0.2)_+$, with c chosen so
   that the non-zero part has a blip comparable to `non_exceptional` (c of about 1). Report
   coverage and the regret, ungated. Here 40% of the mass has a zero blip, so expect
   under-coverage, which is the reason the contract says "can under-cover".
5. **Regret column.** Use $\Psi_{d_0} - \tilde\psi_{0n}$ from the refit truth. The RM30 laws'
   `rule_value` path works for the study laws. `learned_rule_truth` is tied to
   `make_treatment_rules`, so do not generalise it.
6. **Registered row.** It must declare `families=("P12",)` and the known-g qualifier, or every
   fit stays experimental. A second row for estimated g should wait for its measured cell.
7. **In sample.** Keep it refused (deviation 1).
8. **`rule_disagreement`.** Report it as a descriptive column (mean and range per cell). Set no
   threshold: the 0 to 0.85 spread across seeds at the exceptional law rules one out.
9. **Quadrature helpers.** Move `_limit_blip`, `_value` and `_gap` into the study law module
   (`tests/studies/_learned_rule_optimal_law.py`), and import them in the unit test, so the
   declared control and W-f2 share one computation.

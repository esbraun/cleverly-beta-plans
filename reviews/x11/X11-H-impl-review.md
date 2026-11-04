# X11 PR H implementation review: learned rules over more than two arms (part (d))

Reviewed: `git -C /home/user/x11-pr-h diff 854dac1 502c3ae` (commits ea25003 and 502c3ae on
branch `x11-pr-h`), against `X11-wave2-plan.md` rev 2.1 section 5, sections 9 and 11 (finding 9),
the plan review (finding 9), `CLAUDE.md`, and `X11-H-impl-notes.md` (seven deviations, seven open
questions). Format follows `X11-G-impl-review.md`. Reviewer: Opus, 2026-11-01.

## Verdict

APPROVE WITH CHANGES. No blocker. The estimator is right. The plug-in rule is
$\arg\max_a \bar Q_{nv}(a, w)$ with ties to the lowest code. It is computed the same way in the
fold workers (pooled: `plug_in_arm` on the K predictions; per arm: a strict `>` running max in
code order) and at the realized rows (`_plug_in_rule`), and the stored diagonal check ties the two
together. The regime density is one-hot over K arms, so the shipped regime fluctuation, the
variance and both reports carry over unchanged, with $H = 1\{A = d\}/g(A \mid W)$ under the
multinomial $g$. Binary fits are bit for bit unchanged. I recomputed all six W-d1 pins (psi and
variance hex, fold-rule SHA-256, bound robustness value) at 854dac1 from a clean `git archive`
export, and every one matches the committed value.

The findings that need action are about attribution and guards, not the estimator:
- Deviation 5 attributes the `test_bounds.py` change to PR G, but that test passes at 854dac1
  (finding 1).
- The int8 guard of deviation 6 cannot be reached, because the data layer caps a treatment at 20
  levels. A one-line invariant test replaces the missing test (finding 2).
- The arm-range message is off by one (finding 3).
- The docs say the binary fit is "bit for bit" without saying that the record's
  `gap_quantiles` changed from the signed blip to $|\text{blip}|$ (finding 4).

## Statistical correctness

- **Argmax rule and ties.** `np.argmax` returns the first maximum, so a tie goes to the lowest
  sorted code, and `_by_arm_rule_step` keeps the earlier arm unless the new arm is strictly
  larger. Both reduce to `treated - control > 0` at K = 2 (W-d1, and
  `test_the_argmax_of_two_arms_is_the_blip_sign`). TieStub builds its tied logits so that they
  are the same float (`(x + 0.5) + 0` against `(x + 0) + 0.5`), so the tie witness is exact and
  does not depend on rounding. I also ran a four-arm per-arm fit by hand (n = 800, K = 4), which
  exercises the step that chains a non-`None` index into a non-last arm. That step is unreachable
  at K = 3. Its stored rules equal a longhand per-fold argmax, all four arms appear, and the key
  reads `arms4`. A four-arm constant stub stores code 0 everywhere.
- **C3 for K arms.** The right condition is that the limit $\bar Q_1$ has a unique argmax almost
  surely, that is $P_0\{\max_a \bar Q_1(a, W) - \max_{a \ne d_1(W)} \bar Q_1(a, W) = 0\} = 0$.
  Then $\bar Q_{nv} \to \bar Q_1$ in probability gives $P_0(d_{nv} \ne d_1) \to 0$, so the fold
  curves converge to $D_{d_1}$. That is all Theorem 6 needs for the variance. The data-adaptive
  target needs no margin rate. Ties among arms below the top do not matter, so "top two" is the
  right restriction. A three-way tie at the top is covered too, since its top two also tie. The
  text in `targets/builtin.py:171-174` and in the docs states this condition. "A limit can also
  lose an arm entirely, which C3 allows" is correct. The text is honest that this form of C3 is
  the package's own step. C2 "for every arm" is needed, because the learned rule can assign any
  arm. A wording nit is in finding 8.
- **Gap.** `ordered[-1] - ordered[-2]` of the sorted per-row predictions is
  $\max_a \bar Q - \max_{a \ne d} \bar Q$, and it is 0 at a tie. At K = 2 it is $|\text{blip}|$.
  It is on the scale of the fitted predictions, as `blip_quantiles` was.
- **Shares.** `np.bincount(treat[test], minlength=K) / test.size` gives unweighted per-fold
  shares that sum to 1, consistent with the old treated share.
- **Combined representer** (`omitted_variable.py:1762-1763`): column 0 becomes
  $V^{-1}\sum_v 1\{a = d_v\}$ for each arm, the right $g^\star$. The bound refuses at K > 2 first
  (`:457`), so the generalised code runs only at K = 2, where the W-d1 bound pin covers it.
- **Contrasts (G) on K arms.** W-d4 with `Static(2)` reproduces `ate_regime[w1 vs always 2]` to
  rel 1e-12, with curves within 1e-13, under both reports and at a nonzero $\varepsilon$. The
  contrast curve is the difference on a learned regression (`Static(0)` and `Static(2)`).
- **Consumers of `fold_rules`.** I checked every one: G's contrasts (W-d4), the record
  (`learned_rule_split`), `check_fold_rules` at fit time and at `fold_rules()`, the frozen replay
  (codes plus `levels`; `rows()` carries `levels` through `replace`), the `refute` subset (test,
  and a by-hand placebo, random common cause and subset run), simulated confounding (the
  `(n, K, 1)` shape check and the one-hot sum; `arm_pair=` is required, with a clear message,
  probed), the omitted-variable bound refusal, and save/load (dtype kept). The study harnesses
  `_learned_rule_strata_law.py:456,627` read `fold_rules` with `.any()` and `.all()` and compare
  bool with int8, so they behave the same on int8. No study module reads the renamed record
  fields, so the change neither moves a study result nor requires a regeneration.

## Findings

### 1. should-fix: deviation 5 misattributes `test_bounds.py` to PR G

**Location:** `tests/unit/test_bounds.py:177-178`; `X11-H-impl-notes.md`, deviation 5.

**Problem:** At 854dac1, `pytest tests/unit/test_simulated_confounding_attributable.py
tests/unit/test_bounds.py` gives **1 failed, 117 passed**. The one failure is
`test_registered_point_targets_have_an_explicit_surface_disposition`. `test_bounds.py` passes at
854dac1: there the learned-rule targets still have `requires_binary_treatment=True`, so
`binary_only == {"mean", "regime", "mtp"}` holds. The edit to `{"mean", "mtp"}` follows from H
dropping that flag (`targets/builtin.py:883-911`), so it is correct and it belongs in H.
**Do not port it into G**, where it would fail.

**Fix:** In the notes, move the `test_bounds.py` change to "H's own consequence". Port only the
attributable-disposition fix into G.

**The attributable fix (to port into G).** It is G's defect: G registered `ey_known_regime` and
`ate_learned_rule` without dispositions. The membership fix is right. One reason string is not:
`ate_learned_rule`'s "its learned side relearns the rules on a replay" is false for the direct
surface, which replays a frozen rule. In practice the surface never meets either target. The
study has no request that declares known regimes, and a direct `TMLE` contrast fit raises
"needs identification metadata for a backdoor parameter" (probed). Suggested reason for both:
"known regime beside a learned rule: no study request declares one, and a direct TMLE fit
carries no identification metadata, so the surface never meets it". The existing `ey_learned_rule`
reason ("a replay relearns the rules") also predates the frozen replay of X11 (o). Fix it in the
same change, or leave it to G's author.

### 2. should-fix: the int8 guard is unreachable, and the "too costly" reason for having no test is wrong (deviation 6)

**Location:** `src/cleverly/estimators/_nuisance.py:2148-2152`;
`src/cleverly/data/validate.py:74` (`MAX_TREATMENT_LEVELS = 20`).

**Problem:** A 129-level treatment raises `DataError: A has 129 distinct levels, above the limit
of 20` in 0.01 s, both in `TMLE.fit` and in `CausalStudy.identify` (probed). It never reaches
`fit_nuisances`. The int8 capacity is safe only because of an invariant in another module, and
nothing tests that invariant. If the level cap is ever raised past 128, the user gets a bare
`ValueError` mid-fit and no refusal.

**Fix:** Add this cheap test to `test_learned_rule_arms.py`:
`assert MAX_TREATMENT_LEVELS <= np.iinfo(np.int8).max + 1`, with a docstring naming the int8
fold-rule store. Reword the guard as a defect check ("... This is a defect in cleverly: the data
layer caps a treatment at MAX_TREATMENT_LEVELS levels"), or drop it. Update deviation 6 in the
notes.

### 3. should-fix: the arm-range message is off by one

**Location:** `src/cleverly/interventions/learned.py:1227-1230`;
`tests/unit/test_learned_rule_arms.py` (`match="outside 0 to 3"`).

**Problem:** At `n_arms=3` the message says "outside 0 to 3", but the valid codes are 0 to 2.
With `n_arms=None`, a negative code prints "outside 0 to None".

**Fix:** Write `f"... outside 0 to {n_arms - 1}"` when `n_arms` is given, and "a negative arm
code" otherwise. Change the test to `match="outside 0 to 2"`.

### 4. should-fix: "bit for bit" needs one qualifier, because the binary record changed

**Location:** `docs/technical-reference/point-treatment-tmle.md` ("More than two arms": "the fit
is the binary fit bit for bit"); `docs/roadmap.md` X11 intro ("At two arms it is the binary rule
bit for bit"); `docs/technical-reference/evidence.md` new row.

**Problem:** The estimates, curves, stored rules and bound are bit for bit, and W-d1 pins them.
The record is not. A two-arm fit's `gap_quantiles` is now $|\text{blip}|$ where
`blip_quantiles` was the signed blip. The persistence test checks that the two differ.

**Fix:** "the estimates, curves, stored fold rules and bound are the binary fit's bit for bit;
the record's `gap_quantiles` holds the absolute blip". The roadmap sentence is about the rule,
so it can stay.

### 5. note: the realized-arm helper uses `assert` for input validation

**Location:** `src/cleverly/interventions/learned.py:1125`.

`realized_arms` is public (`__all__`), and `assert regimes is not None` disappears under `-O`.
Raise `ValueError("realized_arms needs the regime set of a learned-rule fit")` instead.

### 6. note: witness gap at K ≥ 4 on the per-arm path

**Location:** `tests/unit/test_learned_rule_arms.py`, `TestTheArgmaxRule`.

At K = 3 the per-arm step runs once with `index=None` and not last, then once with an index and
last. The branch with an index and not last first runs at K = 4. My probe shows it is correct.
Parametrize `test_each_column_of_a_per_arm_regression_is_its_fold_s_argmax` over a four-arm
frame. It costs about 2 s.

### 7. note: the user-guide reading of the density at more than two options

**Location:** `docs/user-guide/estimands.md:238`.

"`values[:, a, 0]` is `1.0` for the option the rule gives" does not say that `a` is the
option's position in sorted order. For this reader: "With more options, column `a` is `1.0` for
the option at position `a` of `record.arms`; `cleverly.interventions.learned.realized_arms`
returns those positions". Line 216's comment is right.

### 8. note: wording of C3

**Location:** `src/cleverly/targets/builtin.py:171-174`, and the same sentence in
`point-treatment-tmle.md` (C3 row and "More than two arms") and `roadmap.md`.

"asks that the limit's top two arms tie on a set of probability zero" reads as if it required
ties. Say "asks that the limit's top two arms tie only on a set of probability zero (its best arm
is unique almost surely)". The roadmap form ("no tie ... on a set of positive mass") is already
unambiguous.

### 9. note: arm labels of integer-coded treatments

`record.arms` is `('0.0', '1.0', '2.0')` for integer codes, so the summary reads
"A = 0.0: 0.567 to 0.75" (probed). This matches the shipped "Arm shares: 0.0=0.350" header, so it
is consistent. Formatting integral floats as integers in both places would read better; that is
outside this PR.

### 10. note: a stale notebook output at the base

The restamp of `docs/examples/treatment-rules.ipynb` also picks up the question text "weighted
average over the outer folds", which 854dac1's notebook did not show. No fast or slow test failed
on it at the base: the slow refit passes at 854dac1 and at HEAD. G can take the restamp, but it
is not needed.

### 11. note: the record docstring splits a role across lines

**Location:** `src/cleverly/interventions/learned.py:1426-1427`.

``:attr:`~cleverly.data.CausalData.`` / ``treatment_levels` `` contains a line break inside the
target. Put it on one line. Run `nox -s docs` before handoff: the notes do not say that it ran.

## Deviations

1. Int8 codes plus `levels` in `FrozenLearnedRule`: agree. The levels check (`learned.py:668-682`)
   and the code-range check are tested. A subset replay whose rows lose an arm refuses safely.
2. Renames and `arms`: agree. A grep finds no `treated_shares` or `blip_quantiles` left in
   `src`, `tests`, `docs` or the notebook. The renames are in the technical reference, the user
   guide and the summary, and the record's `describe()` covers K = 2, K > 2, in sample and repeats
   (probed).
3. `_combined_rule_regimes` generalised: agree. It runs only at K = 2 until (n2).
4. C2 and C3 text: agree, with finding 8.
5. See finding 1: the attributable test is G's defect, and `test_bounds.py` is H's.
6. See finding 2.
7. W-d2 by stub quadrature only: agree. The unit test cannot know the study cells. The learner
   limit belongs in the study harness (below).

## Witnesses

- **W-d1:** pins verified at 854dac1 (above). String levels give the numeric fit. Ten two-arm
  configurations keep `("binary",)` and their rows.
- **W-d2:** the shares match `STUB_SHARES = (0.3, 0.25, 0.45)` for $W_1 \sim U(-1, 1)$, which is
  correct, within 4 SE at n = 3,000, and the roll mutation fails. The gap witness differs from the
  top-minus-lowest difference by more than 1e-2.
- **W-d3:** two- and three-way exact ties are pinned on both paths. The pooled last-code mutation
  patches `plug_in_arm`, which both the fold workers and `_plug_in_rule` look up at call time, so
  the rule moves consistently. The per-arm `>=` mutation breaks the diagonal.
- **W-d4:** equal to the shipped `Rule(..., rule_kind="known")` fit on three arms, folds and
  densities identical, $\max|\varepsilon| > 10^{-2}$, under both reports, alone and beside
  `Static(2)`. This also confirms that the fold-evaluated regime path runs at three arms, as plan
  finding 9 asked.
- **Refusals:** both d2 remedies run (the plug-in fit and the fixed `Rule`). The (n2) bound
  refusal's fixed-rule remedy gives `max_bias > 0`. `CausalStudy.identify` refuses the d2 rows
  through `rule=actual.rule` (`study.py:3672`).

## Tests run

- At 854dac1 (clean `git archive` export): `test_simulated_confounding_attributable.py` and
  `test_bounds.py` gave 1 failed (the disposition test), 117 passed. The W-d1 pin script matched
  every pin. The treatment-rules notebook slow refit passed.
- At HEAD:
  - `test_learned_rule_arms.py`, `test_simulated_confounding_attributable.py` and
    `test_bounds.py`: 177 passed.
  - `test_learned_rule_*.py`, `test_refute_learned_rule.py` and
    `test_simulated_confounding_learned_rule.py`: 887 passed.
  - Support key, rows and label; the refusal codes, paths, round trips, test names and
    refusals; the omitted-variable refusals; serialization; the summary contract and coverage;
    and both learned-rule Gateaux files: 3729 passed.
  - `test_capability_row_sweep.py -k learned`: 11 passed.
  - The documentation runtime, links, prose, examples and API tests, `test_execute_notebook.py`
    and `test_study_provenance.py`: 4173 passed.
  - The treatment-rules notebook slow refit (`-m slow`): passed.
- Probes:
  - K = 4 per-arm longhand and a four-arm tie.
  - The 129-level guard path.
  - The record's `describe()` at K = 3: fold-evaluated, in sample and repeats.
  - The full summary's experimental reason ("differs in the treatment").
  - `refute` defaults on a three-arm fit.
  - `simulated_confounding` without `arm_pair`, on a direct fit and on a contrast fit.

## The study design (`learned-rule-arms`): answers to the open questions

1. **The learner limit for each cell.** For the correct-outcome cell the limit is $\bar Q_0$.
   Compute its per-arm shares and top-two gap distribution by quadrature over $W$: a fine grid in
   $W_1$ times the two $W_2$ values. For the missing-quadratic cell, find the population limit of
   the declared logistic learner by solving its population score equations by the same
   quadrature, with $A$ weighted by $g_0$, which is exact for a GLM. Cross-check against a fit at
   $n = 10^6$, as wave-1 W-k1 did. Declare per cell: each arm's share, the gap quantiles, and
   $P(\text{gap} < c)$ for $c \in \{0.005, 0.01, 0.02\}$. Gate when every arm's share is at least
   0.10 and $P(\text{gap} < 0.01)$ is at most about 0.02. Otherwise the cell reports. The harness
   checks the fit's stored `fold_rules` against a longhand refit (rule L4) on every replicate.
2. **A correct multinomial $g$.** In current sklearn, `LogisticRegression` with lbfgs is
   multinomial for three classes, but its default `C=1.0` is a ridge penalty, not the MLE that
   the Corollary 3 route needs. Declare `LogisticRegression(penalty=None, max_iter=5000)` (or a
   very large `C`) on exactly the covariates of $g_0$'s linear scores. Mark it as a parametric
   class, so that `learner_family` does not read a `Pipeline` as adaptive (plan Q4).
3. **SE × 0.8 control.** Nominal coverage then falls to about $P(|Z| < 1.568) = 0.883$. At
   R = 1,000 the coverage SE is about 0.010, so a lower gate near 0.925 rejects with power near
   1. Run the pilot to confirm the cell's real coverage is near nominal first, because a cell
   that already under-covers makes the control trivial.
4. **A K-arm truth.** Do not generalise `learned_rule_truth` or `make_treatment_rules`, which are
   binary and named for the tutorial. Write `tests/studies/_learned_rule_arms_law.py`. For each
   fold, refit the learner on the training rows and integrate $\bar Q_0(d_v(w), w)$ over $W$ by
   the quadrature above, with weights $1/V$ (fold-evaluated). Reuse the strata or contrast law's
   L4 check pattern.
5. **The registered row.** The rows must declare `treatment=("arms3",)`. State that four or more
   arms stay experimental (`arms4` is a different key, probed), and that weights, clusters,
   strata, fold targeting, repeats, the stacked report and contrasts stay experimental as in the
   plan.
6. **The missing-quadratic cell.** Put the omitted quadratic in one arm's blip. For example arm 2
   gets $-0.8(W_1^2 - 1/3)$, centred so that the linear limit stays near the truth on average.
   Size it so that the limit keeps every arm at a share of at least 0.10, and so that the limit
   rule differs from the $\bar Q_0$ rule on a declared share of at least 0.05. That makes the
   cell a real test of the limiting-rule route, not a copy of the correct cell. Check both with
   the quadrature from point 1 before the run.
7. **The omitted-variable bound at K > 2.** Leave it in (n2). The combined representer is
   already written (deviation 3), so a later PR needs only the exact-law witness of the bias of
   an argmax rule against $g^\star$. That does not block (d).
8. **Bias control.** With $W_1$ dropped, the learner's limit rule is constant in $W_1$. It may be
   a single arm, and then the refit truth is that arm's value. Pilot whether the untargeted
   plug-in's bias relative to that truth is several SEs at n = 2,000. If it is not, strengthen
   the $W_1$ coefficient in $g_0$ (confounding through $W_1$) rather than in $\bar Q_0$.

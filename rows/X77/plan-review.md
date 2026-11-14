# X77 plan review (plan rev 1, code at cleverly-tmle 709e2207)

**Verdict: amend then implement.** Blockers 0, major 3, minor 7, nit 3.

The theory and the code path hold. The joint ratio factorizes as the plan says, and the shipped
code evaluates the censoring factor at the observed dose. A scratch run confirms this
(`max|by_plan - observed| = 0.0` at every node, both plans, both engines). The three majors are
in the study sizing and in one mutation control. None of them needs new estimator code.

Scratch kept: `/tmp/claude-0/x77/review/check1.py`. It draws law P-C as declared
(alpha 2.8, n = 2,000), fits the primary configuration (OracleRatio, QuasiBinomialGLM and least
squares, learned logistic censoring, `n_folds=1`) and compares the retention at each plan with
the retention at the observed history.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Estimand `E[Y(A^d)]` with `A^d_t = (d_t(A_{1,t}, H_t), 1)`. Law P-C changes no structural equation, so the truth is law P's | correct. T5's bit-identity check settles it |
| Identification: Theorem 1 with the censoring component set to one; Assumption 1 then requires positive retention (arXiv v4 p. 11, lines "if a_t is multivariate and includes ... censoring indicators"; p. 12 "Let A_t = (A_{1,t}, A_{2,t}) ... monotone loss-to-follow-up ... A^d_t = (d{...}, 1)") | correct, locators verified in `diaz.txt` |
| `r_t = [g^d_1/g_1](a_1 \| h) * 1{c=1} / P(C_t=1 \| a_1, h)` at the observed `a_1` (chain rule) | correct. `g^d(a_1, c \| h) = g^d_1(a_1 \| h) 1{c=1}` because the intervened censoring component is degenerate at 1 |
| `Mechanism.censoring` is `P(C_t=1 \| H_t, A_bar_t)` at the observed arm of a policy node (`sequential.py:300-305`) | correct |
| Retention designs use `plan.values` (`sequential.py:1649-1652`), which holds the observed dose at an MTP node (`regimen.py:701-704`, `710-714`) | correct. `DynamicRegimen.assignment` returns `observed_labels` at a drawn node (`regimen.py:466-476`, `observed_labels` at `:471`, `_is_drawn` `:187-189`). check1: by-plan retention equals the observed retention exactly at all 3 nodes, for `natural_prices` and `price_up`, LTMLE and SDR |
| The continuous node's treatment factor is 1 in the denominator and the ratio is in the numerator | correct, but at `sequential.py:1484-1493`, not `:1525-1534` (m1) |
| `node_factors` multiplies the censoring factor into each node's denominator (`sdr.py:152-179`, factor at `:176-177`) | correct |
| The classifier trains on rows uncensored through `t - 1` | correct, at `sequential.py:1417-1420` (not `:1430-1433`). `fit_masks.uncensored` is the `(n, T+1)` prefix with column 0 = everybody (`data.py:3101`), so column `t-1` means "through t-1". `_classifier_numerator` passes `fit_mask=fit_at` (`sequential.py:2369`, `:2430`) |
| Weights are zeroed after `C_t = 0` | correct. SDR `partial_weights` masks with `masks.following(node)`, which reads `uncensored[:, node]` (`sdr.py:251`, `data.py:3949-3951`). LTMLE cumulative product multiplies censoring at every node (`sequential.py:479-499`, censoring at `:496`) |
| Pooled censoring also evaluates at `plan.values` | correct (`hazard.py:937`), so leaving it experimental does not hide a wrong estimand |
| `lmtp` training rows `observed(t-1) & at_risk(t)`, stacked shifted half sets `C_t` to the shifted value 1, ratio `pred*obs*at_risk*followed/(1-pred)` | correct (`density_ratios.R:32`, `:52-63`, `:66-81`); the denominator is `1 - pmin(pred, 0.999)` (n1) |
| Sections 5.2 (Steps 1 to 4 on pp. 20-21), 5.3, 5.4 (pp. 27-28, 2n stacked, partition of the unit index), 6 (censoring at discharge p. 29, SDR p. 30) | correct; Section 6 starts p. 28 (n3) |
| Linear-remainder verdict: not of the linear form | correct. Every nuisance (outcome, pseudo-outcome, stacked classifier, censoring) regresses an observed or generated outcome on `(H_t, A_t)`; none conditions on `g_n` or `Qbar_n`. Passes `guide/linear-remainder-audit.md`; matches its "LTMLE ... longitudinal MTP" row. The product form adds `||pi_n - pi||` to the ratio error because `pi` is bounded below (min 0.587) |
| Per-node retention at least `expit(2.8 - 1.25 - 1.2) = 0.59` on the support | correct: 0.5866; cumulative minimum 0.2019, far above `g_bounds` 0.001 (command below) |
| Pilot readings (13.6% censored; bias 0.57 / 0.72 SD prior, 0.09 / 0.04 learned; 22%: 0.79 / 1.01 vs 0.16 / 0.12) | correct, `necessity_pilot.log` |
| `price_down` at three nodes is below the tail size at n = 5,000 | correct: `n_kappa` 2,641 to 2,662 (`law_p_moments.csv` rows 19, 21, 24, 26) |
| `n_kappa` 312 (`ey[price_up]`), 454 (`ate[price_up]`) | correct for the primary LTMLE curve; the property-learner curve reads 312 and 457 (n3) |
| Support key: a censored fit keys `missing=("censoring",)`; the new rows differ from the complete-data `G39.*.tau3_cross_fitted` on `missing` alone | correct (`_support.py:969-977`, `long_row` `_support_rows.py:3637-3797`). check1's in-sample fits print "Nearest row: G39.<engine>.tau3 (mtp-pricing), differing on missing" |
| SDR exact fits read only `"end"` at 709e2207 | correct at the commit (`git show 709e2207:` lines 1125-1180). The working tree already holds the T1 edit (m6) |
| OracleRatio with censoring | runs: check1 LTMLE `ey[price_up]` 0.6276 (SE 0.0194) and SDR 0.6285 (SE 0.0195) against truth 0.6297 |
| No reader page says censored price policies are experimental | correct. `grep -w X77` in docs/tests/src finds only `roadmap.md:72`, `:93`, `:1554` and the uncommitted `test_longitudinal_mixed_node.py:1134` |

Commands behind the numbers:

```text
$ python check1.py                       # /tmp/claude-0/x77/review/check1.py
censored by tau 0.1255
ltmle ... ey_regimen[price_up] 0.627647 ... std_err 0.019423
 node 1..3 natural_prices / price_up max|by_plan - observed| = 0.0   (all six)
sdr   ... ey_regimen[price_up] 0.628512 ... std_err 0.019457
 node 1..3 ... = 0.0   (all six)
truths 0.7300633578965745 0.6297434945405513

$ python -c "...expit(2.8-0.5*2.5-0.6*2)..."
min per-node retention 0.5866 min cumulative 3 nodes 0.2019
pilot 60 draws MC SE of standardized bias 0.129
```

## Findings

### 1. major: the declared calibration sizing rule cannot size this family

Evidence. Section 5 sizes R "by the arm-pooled rule over the two positives ... from a 400-draw
pilot per arm". guide/studies.md ("Sizing", Eric 2026-11-13) says this rule does not apply when
pilots of a few hundred draws leave the predictive SD near half the band. At 400 draws
`pilot_sigma` is 0.0378 against a half-band of 0.07, and with two arms the rule returns no R at
any pilot mean. The per-arm predictive rule also returns none:

```text
$ python -c "from tests.studies import mtp_study_tools as t; ..."
C_FIT 1.0692 pilot sigma 400 0.0378 half band 0.07
pooled 2 arms mean 1.0   {... 'tau': 0.0933, 'suspect': True, 'R': None, 'per_cell': 0.465, 'family_wise': 0.218}
pooled 2 arms mean 1.01  {... 'R': None ...}
per-arm (1.0, 1.0)       {'R': None, 'per_cell': (0.887, 0.887), 'family_wise': 0.787}
perfect cell pass at R 2400 0.95   family of 2 0.9025
perfect cell pass at R 2800 0.9798 family of 2 0.9601
perfect cell pass at R 3200 0.9922 family of 2 0.9845
```

Remediation. Declare the guide's fallback. Size each arm at target, which gives R = 2,800
(family 0.960 at SE ratio 1 and nominal coverage). Extend the pilot of any arm whose plug-in
pass probability at its pilot ratio is below 0.90. Diagnose a confirmed departure before the
declaration. The design test T5 computes these numbers with `tools.cell_pass` and
`tools.per_arm_pass`.

### 2. major: the necessity positives gate on bias, but their pass probability is not required

Evidence. `_displacement_verdicts` passes a positive only on `bias_equivalent`
(`property_verdicts.py:1375`), and `gating_findings` never passes a red necessity positive
(`mtp_study_tools.py:308-310`). The plan says "their bias clause gates", but it requires only the
control's power. The 60-draw pilot reads the LTMLE positive at 0.09 SD with an MC SE of 0.13
(0.16 SD at alpha = 2.2). The equivalence power at R = 1,000 with margin 0.25 and z = 2.576:

```text
equiv R=1000 bias 0.04 1.0 | 0.09 0.994 | 0.12 0.938 | 0.16 0.607 | 0.22 0.052
necessity R=1000 bias 0.32 0.359 | 0.372 0.9 | 0.57 1.0
```

The positive's power ranges from about 1 to about 0 inside one pilot SE. `mtp-pricing` hit the
same issue: `wrong_tau5` had to move to n = 4,000 because its positive read 0.208 SD
(`mtp_pricing_properties.py:244-251`).

Remediation. Adopt `mtp-pricing`'s `pair_pilot` rule. Run at least 200 paired draws per engine
at the declared n and read both arms with `tools.pair_reading`. Require `equivalence_power` of
at least 0.90 for each positive and `necessity_power` of at least 0.90 for each control at
R = 1,000. Declare the exit before the pilot: a larger n, or reporting with an owner, never a
weaker law. Fix alpha only after this reading. More censoring strengthens the control and
weakens the positive.

### 3. major: mutation T3(d) is ill-posed, and the defect it should guard is a different one

Evidence. A row censored before node `t` has no `A_t`: it is NaN (`mixed_frame`,
`discrete_law_longitudinal_mtp.py:553-554`; law P-C sets every later column to NaN). A
classifier "trained on every row" therefore either fails on NaN or trains on zero-filled junk. A
test that asserts a gap above 1e-4 then fails for a reason unrelated to the training rows.
The realistic defect is training the classifier on the rows that stayed after the node,
`C_t = 1`. Because retention depends on the current dose, the dose density among the retained
differs from the at-risk density. The resulting ratio is `g^d/g` conditional on `C_t = 1`,
which is wrong. This is also the one way the shipped separate-factor route could disagree with
lmtp's joint classifier.

Remediation. Replace (d) with "classifier `fit_mask` = rows uncensored through `t`"
(`uncensored[:, t]` in place of `[:, t - 1]` at `sequential.py:1417`). Its witness is nonzero at
node 1 already, because `C_1` reads `A_1`. The existing pattern shows these controls can fail:
the scratch SDR mutation (c) on the mixed censored design moved the witness by 4.0 on both
routes (`tests/unit/test_zz_x77_scratch.py` run: `DEV classifier 1.24e-14 4.000`,
`DEV density 1.53e-11 3.9999`).

### 4. minor: wrong code locators

`sequential.py:1430-1433` is `:1417-1420`. `:1525-1534` is `:1484-1493`. `_support_rows.py`
`_continuous_dose_rows (:712-860)` is `:4712-4871`. Fix them in rev 2.

### 5. minor: the T2 law should censor at both nodes

The existing mixed censored design censors only after node 1 ("nobody is censored at `C2`",
`discrete_law_longitudinal_mtp.py:543`). The node-2 factor is then exactly one with no learner
(`_retains_every_eligible_unit`, `sequential.py:1646`). Mutations (a) and (b) are then
blind at the last node. Give the new continuous censored reading of the UNIT law a
dose-dependent `C_2` as well as `C_1`. `functional_mtp_survival` (`:351-406`) is the template:
it already conditions on `c1` and `c2`. Two binary censoring nodes on the 2,048-row law need
about 32,768 rows, which is cheap with `CellMeans`.

### 6. minor: the tail-size computation needs this law's nuisance limits and both curves

Multiplying the complete-data curve by `C_t / pi_t` keeps law P's outcome-regression limits. The
least-squares primary learners and `SplinePseudo` are misspecified, so among the retained units
their projection limits differ. Computing n_kappa this way does not follow the rule as
`canonical_mtp_pricing.py:66-77` states it ("the larger of that and its own fit's", with limits
from a 10^7-row fit).

Remediation. Refit the limits on a 10^7-row law P-C sample, for both the primary and the
property learners, as the complete-data rows did. Classify the learned-classifier calibration
positives under `TAIL_SIZE_NOT_COMPUTED` with the learned-limit reason
(`mtp_pricing_properties.py:292-302`). If n rises above 2,000, two consequences follow. The
cells no longer differ from their n = 2,000 siblings only in censoring, so say so. The alpha and
pair pilots also have to run at the new n.

### 7. minor: support-row timing, limits and cited cells

Step 3 adds the support rows as "pending until the run". A row in `LONGITUDINAL_ROWS` takes
effect at once (`registered_rows`, `_support.py:1190-1200`), so add the rows only in the
registration commit (step 6). Give them `limits`:

- the censoring learner validated: a correctly specified main-terms logistic;
- minimum retention 0.59 per node and 0.20 cumulative;
- about 14% censored by node 3;
- `price_up` only.

Cite the necessity positives too, as `G39.ltmle.tau3` cites its DR and necessity positives
(`_support_rows.py:4743-4755`). State `n_folds = 5` for the necessity cells; the pilot used 5.

### 8. minor: the docs list misses test-enforced pages

Add:

- `docs/technical-reference/method-evidence/validation-grid.md`, one row per registered study
  (`tests/unit/test_method_evidence.py:2848`);
- `docs/technical-reference/method-evidence/index.md`, which lists `mtp-pricing` at `:126`;
- the `docs/technical-reference/index.md` matrix row "Continuous policies at declared
  boundaries";
- `longitudinal-tmle.md` "Limits of the continuous-policy evidence" (`:824`).

No reader page needs the "experimental" sentence removed.

### 9. minor: dirty cleverly-tmle working tree

`git status` shows `M tests/unit/test_longitudinal_mixed_node.py` (the T1 edit; 8 tests pass,
`pytest -k "sdr_at_both_mixed or cross_fitted_sdr_at_mixed"`: `8 passed`) and
`?? tests/unit/test_zz_x77_scratch.py`. The fast suite collects that scratch file, and the run
guard needs a clean tree. Delete the scratch file. Commit T1 deliberately in step 2, with the
docstring locator corrected.

### 10. minor: declare the red-cell reading for every gated cell kind

"As mtp-pricing" leaves the reading of the primary truth rows and of the necessity arms
implicit. State it in the declaration:

- a primary truth row may take the finite-sample route;
- a necessity positive or a control that does not fail is a defect suspect and never gets an
  owner (`mtp_study_tools.py:304-310`).

### 11. nit: lmtp ratio formula

The `lmtp` ratio denominator is `1 - pmin(pred, 0.999)`.

### 12. nit: the smoke ran a different censoring law

`smoke2.py` used `3.3 + 0.4 W1 - 0.6 L - 0.5 gap`, not law P-C. check1 covers the declared law
with the primary configuration.

### 13. nit: small locator and number corrections

Section 6 begins on p. 28. The property-learner `n_kappa` of `ate[price_up]` is 457. The budget
is about 2.4 CPU-hours for 16,000 fits at 0.53 s each, below the stated 5 to 8.

## Check-by-check

1. Code claims: all opened. The substance is correct; three locators are wrong (4).
2. Theory: no finding. The factorization holds, the code evaluates the censoring factor at the
   observed dose (check1), the masks, training rows, `node_factors` and LTMLE weights carry it,
   and the linear-remainder verdict passes.
3. Sources: no finding beyond (11) and (13). The published JASA locators are still pending in
   `sources.md`; the docs must cite them, per guide/science.md.
4. Scope: no finding. The experimental keys run the same evaluation (pooled included), so no
   composition returns a different estimand. Dropping `price_down` follows the tail-size rule;
   it does not save study time.
5. Tests: T1 is feasible (already drafted and passing). T2 is feasible with the UNIT law plus
   two censoring nodes (5). T3(a)(b)(c) can fail because the `deviation` witness includes the
   influence curve, which the weights move even where the point estimate is blind. Mutation (c)
   measured 4.0. T3(d) needs replacing (3). The masks are covered generically
   (`tests/unit/test_longitudinal_masks.py`).
6. Studies: the derived controls fail by construction (factor 0.70, noise factor 1.0). The
   necessity control is powered if its bias is at least 0.372 SD (pilot 0.57). Sizing (1) and
   positive power (2) are open. The tail size needs this law's limits (6). The support key
   resolves as stated. The primaries license no row, which matches open question 3.
7. Docs: (8).
8. Open questions:
   - Q1, a new study: agree.
   - Q2, the separate censoring factor: agree. Both estimate the same `r_t`, and T3(d) as
     amended guards the one place where the two routes could differ.
   - Q3, in-sample fits stay experimental: agree. The method-evidence page should say that the
     in-sample oracle primaries pass but license no row.

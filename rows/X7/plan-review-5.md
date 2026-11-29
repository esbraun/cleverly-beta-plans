# X7 plan review 5 (rev 6)

Counts: **0 blockers, 0 majors, 4 minors, 2 nits.**

**Verdict: implement, after the minors and nits below are fixed. No further plan review is needed.**

I read the plan at plans commit 8c098067 (`rows/X7/plan.md` rev 6 on `main`, from PR #992). It is
identical to 6fd9257a on branch `claude/project-thread-w0dhq8`. The diff I read was `git diff
96c3380d 6fd9257a -- rows/X7/plan.md`, checked against the "Remediation (plan rev 6)" table of
`rows/X7/plan-review-4.md`. I read the code at cleverly-tmle 305c37c. This review is narrow. It
checks each review-4 fix and the text each fix touched, and it reopens no accepted design choice.

The scratch script is `/tmp/claude-0/x7review5/rev6.py`. Run it as
`/home/user/cleverly-tmle/.venv/bin/python -I rev6.py`. It uses a 300-case, 900-control design I
sample with $q_0 = 0.1$ and $\sigma = 0.01$. The two "arm" variables have case and control laws
that differ, so $m_1 \ne m_0$, and every curve carries a residual score of $2 \times 10^{-3}$. The
script builds the rev 6 curves $c + \sqrt n\,\sigma a\,u$ and checks them with the library's
`influence_variance`, `influence_covariance`, `make_estimate` and `with_components`. It also runs
a 4,000-draw Monte Carlo over the samples and $\hat q$.

## Review-4 findings

| finding | status | note |
| --- | --- | --- |
| M1 centring zeroes the score | resolved | plan:357-363. Verified below |
| M2 retarget misses case-control | resolved in the text, test partly added | Dispatch keyed on both records (plan:331-339), §6 row updated (plan:583). T-B3 has the fit's-bound check only (minor 3) |
| minor 1 simpler $u$ | resolved | plan:368-376. Verified below |
| minor 2 classifier ratio route | resolved for the scalar dose | plan:160-163 names `policy.py:4428, 4574`. A second `classifier_ratio` call is not named (minor 4) |
| minor 3 exact in-sample test | resolved | T-B2 (plan:444-447) and T-B3 (plan:451-454) |
| minor 4 MOVER components | resolved in the text, test missing | plan:347-350. The `interval_scale == "mover"` assertion was not added (minor 3). The two-phase arms need their own $G$ (minor 1) |
| nit 1 placebo text | resolved | plan:578, T-A12 (plan:431) |
| nit 2 rev on main | resolved | 8c098067 on `main` holds rev 6 |

## Checks that pass (no finding)

- **The mean-restored curve keeps the variance and the score.** The library's variance is
  `np.var(ic, ddof=1) / n` (`inference/cluster.py:159`), and `ParameterEstimate.score` is the
  curve's mean (`inference/influence.py:2058`). In $c_i = s_{y_i}(\mathrm{IC}_i -
  \overline{\mathrm{IC}}_{y_i}) + \overline{\mathrm{IC}}$, the stratum-centred part sums to zero, so
  $\bar c = \overline{\mathrm{IC}}$. The ddof-1 variance removes that mean, which leaves $\hat V$.
  `rev6.py` prints `score kept 1.2e-16`, `var match 2.0e-20` against a variance of $4.5 \times
  10^{-5}$, and `score attr 0.0020000` against the raw `0.0020000`. So `score_check`
  (`validation/score.py:777-794`) and `_residual_margin` (`influence.py:1662-1669`) read the raw
  score.
- **$u$ is orthogonal to every mapped curve in the covariance sense, despite their nonzero means.**
  The covariance pairs $u - \bar u = u$ with $c - \bar c = s_y(\mathrm{IC} -
  \overline{\mathrm{IC}}_y)$. $u$ is constant within each stratum, and each stratum-centred block
  sums to zero there, so the cross product is 0 for any curve and any added mean. `rev6.py` prints
  `cov(u, c - prevalence part) 2.6e-14` (a sum over 1,200 rows, unnormalised). Because
  $\bar u = 0$, adding $\sqrt n\,\sigma a_j u$ leaves the score alone. With $\sum u^2/(n-1) = 1$,
  the variance gains exactly $n \sigma^2 a_j^2 / n = \sigma^2 a_j^2$. `influence_covariance`
  (`cluster.py:387`) gains $\sigma^2 a_j a_l$: `cov match 1.4e-20`.
- **Contrasts, ratios and MOVER read the same construction.** The map of a difference curve equals
  the difference of the mapped arms (`ate map linear 2.2e-16`) when $a_{0,j}$ is read linearly off
  each curve. The map of the log-ratio curve $\mathrm{IC}_1/\psi_1 - \mathrm{IC}_0/\psi_0$ equals
  the delta method of the mapped arms (`8.9e-16`), so the ratio's prevalence term is
  $a_1/\psi_1 - a_0/\psi_0$ with no new argument. `with_components` records the components only
  when the difference's curve equals the arms' to `1e-9` (`influence.py:2389-2404`). On the mapped
  curves it records them, and the `ate` takes `interval_scale "mover"`. MOVER's implied correlation
  (`influence.py:1483-1495`) reads the three variances, which include the shared $u$ term
  consistently.
- **Bands.** `simultaneous_bands` stacks the stored curves and studentises by the stored SE
  (`inference/multiplier.py:826-835`). The draws centre each curve, which removes the restored mean.
  The shared $u$ is one Gaussian shift across estimates. This is unchanged from review 4.
- **The variance is right, not just self-consistent.** Over 4,000 draws with fixed counts and
  $\hat q \sim N(q_0, \sigma^2)$, the MC SD of the two arms is `0.00659, 0.00579`. The mean rev 6
  SE is `0.00665, 0.00582`. The shipped i.i.d.-row SE without the prevalence term is
  `0.00630, 0.00552`, which is too small here, because $\sigma^2 a^2$ outweighs the conservative
  excess.
- **The mutations have floors above rounding.** Dropping $\sqrt{(n-1)/n}$ moves the variance by
  $3.1 \times 10^{-8}$, a relative $1/n$. A $u$ that is a centred random draw moves the covariance
  by $9.4 \times 10^{-7}$. Both are many orders above the $10^{-12}$ tolerance of T-B2 and T-B3.
- **The case-control retarget branch is well-specified.** `truncation_curve` and the derived risk
  ratio call `TMLE.retarget` (`sensitivity/positivity.py:1653-1663`, `sensitivity/_derived.py:50-61`).
  It returns estimates already stamped by `_retarget_detailed` (`tmle.py:6962-6964`). On a binary
  outcome these estimates carry the raw arm components from `_with_arm_components`
  (`tmle.py:8035, 8518-8562`). The plan's branch maps the returned curves with the record's $n_y$,
  $\tilde w_y$ and $\sigma$, which `result.data` holds. It then rebuilds each estimate by
  `make_estimate` plus `with_components` and re-stamps it (plan:343-350). Everything the map reads
  is available on the retarget path. Under the shipped retarget, the fit's-bound check of T-B3 fails
  by the full stratified and prevalence gap.
- **The rebuild's carried list is complete for the point TMLE.** `make_estimate`'s other rules are
  `policy_weighted`, `switched`, `node` and `jackknife` (`influence.py:2805-2830`). They arise only
  on longitudinal, survival and clustered-jackknife fits, which Section 1 refuses. On an admitted
  fit, `covariance_rule` is always `"centered"`.
- **The classifier route's mask parameter exists as cited.** `classifier_ratio` takes `fit_mask`
  and trains on `rows[mask[rows]]` (`learners/density_ratio.py:91, 196`).
  `evaluate_by_classifier` (`policy.py:4428-4438`) has no mask and calls it without one
  (`policy.py:4574-4602`). The plan's general clause, "the dose-atom preflights read the same
  restricted rows" (plan:163), covers the `np.ones(data.n)` preflight at `_nuisance.py:2633`.

## New findings

### Minor

1. **On a two-phase fit, a rebuilt `ate` arm has no $G$ of its own unless the arm mean is also
   reported.**
   - The arms of a binary `ate` are built from `context.means` (`tmle.py:8538-8556`). They are not
     reported estimates.
   - The basis of step 2 is selected from "the reported pass-1 curves" (plan:178-187). With
     `estimands=("ate",)`, the arm curves are not in the span of the basis, so there is no
     $G_{n,\text{arm}}$ to augment them with.
   - Fitting each arm's $G$ separately does not help. With a nonlinear `phase_one_learner`,
     $G(\mathrm{ey1}) - G(\mathrm{ey0}) \ne G(\mathrm{ate})$. The curve identity that
     `with_components` checks then fails at `1e-9` (`influence.py:2398-2404`), and `ate` falls back
     silently to the identity interval. That is the defect review 4's minor 4 named.
   - Case-control is not affected, because its map is applied curve by curve and is linear.
   - Fix: add each component's arm curve to the pass-1 curves the basis is selected from (on the
     default report these are `ey1` and `ey0` already). Reconstruct each arm's $G$ through
     $c_{kj}$ like any reported curve. Test with an `estimands=("ate",)` two-phase fit.
2. **On a two-phase fit, the risk-ratio retarget of `evalue` requests `rr` alone, so $c_{kj}$ cannot
   be recomputed from the retargeted curves.**
   - The derived risk ratio calls `retarget(..., estimands=("rr",))` (`sensitivity/_derived.py:53`).
     `_in_report_order` returns only the requested groups' estimates (`tmle.py:8484-8505`).
   - The two-phase branch "recomputes $c_{kj}$ from the retargeted curves" (plan:333-334). That
     needs the basis curves retargeted at the same bound, and the call does not request them.
   - T-A11's `evalue` check (plan:429-430) would catch this, but the plan does not say what the
     branch does.
   - Fix: on a two-phase record, the dispatch retargets the fit's full basis set and returns the
     requested names.
3. **Two tests that review 4 asked for, and the rev 6 table reports as adopted, are missing.**
   - No test asserts `interval_scale == "mover"` on a rebuilt `ate` (review 4 minor 4). `grep -i
     mover` on the plan finds only plan:348. Add it to T-A7 for two-phase and to T-B2 for design I.
     Pair it with a mutation that omits `with_components`.
     - The assertion applies to design I only. In design II the set is the cluster, so
       `n_clusters < n`. Both the range-logit and the MOVER forms are then off
       (`influence.py:1418, 1439`), and `with_components` changes nothing. State that design II's
       arm and `ate` intervals are Wald.
   - Review 4's M2 asked for three checks: the fit's bound, a second bound, and the `evalue` derived
     `rr`. T-B3 (plan:451-455) has only the first. At the fit's bound, a branch that reuses the
     fit's $a_0$ or stratum means instead of the retargeted ones passes. Add the second-bound check:
     its SE equals $\hat V + \sigma^2 a_0^2$ of the retargeted curves. Add the `evalue` `rr` check:
     it carries $\sigma^2 (a_1/\psi_1 - a_0/\psi_0)^2$. T-A11 has both for two-phase (plan:428-430).
4. **The classifier route has a second `classifier_ratio` call, and a discrete-policy entry, that
   the plan neither masks nor refuses.**
   - A vector treatment with a continuous component enters the classifier branch
     (`_nuisance.py:2628`), reaches `PolicySet._evaluate_vector` (`policy.py:4490`, def `4626`), and calls
     `classifier_ratio` at `policy.py:4668` without a mask.
   - A discrete treatment with `policy_ratio="classifier"` reaches `evaluate_by_classifier` from
     `_nuisance.py:2796-2804`.
   - Neither is in Section 1's admitted list (plan:76-86) or its refusal table (plan:95-109).
   - Fix: either refuse vector treatments and discrete `policies=` with an `implementation_gap` X7
     row, or name `policy.py:4668` and the discrete entry among the masked routes and add them to
     T-A7.
   - The support warnings in `evaluate_by_classifier` read every row's assigned dose
     (`policy.py:4521-4528`). T-A7's "fit warnings" check covers them, so they need no separate text.

### Nit

1. **Nothing tests that $u$ has mean zero.**
   - If $u$ is the case indicator scaled but not centred, the covariance is still exact, because the
     ddof-1 rule removes the mean (`rev6.py`: `cov gap 2.7e-20`). The score, however, moves by
     $\sqrt n\,\sigma a\,\bar u$, which is `0.052` on the scratch sample. That widens every
     `rule_widened` interval and fails `score_check`.
   - T-B2's score check (plan:445-446) does not say it runs with `prevalence_se > 0`, and T-B3's
     "$u$ not orthogonal" mutation is a different mutation.
   - Run the score check with `prevalence_se > 0`, with an uncentred-$u$ mutation.
2. **§3 does not say how $a_{0,j}$ is computed.**
   - §2.2 (plan:271-274) defines $a_0$ as the case mean of $D^F$ minus its control mean. Code needs
     a formula for it.
   - Reading it off each estimate's own uncentred curve, $a_{0,j} = \overline{\mathrm{IC}}_{1,j}/
     \tilde w_1 - \overline{\mathrm{IC}}_{0,j}/\tilde w_0$, is linear. That linearity is what makes
     the contrast, ratio and MOVER identities above exact.
   - That formula differs from $\partial\psi/\partial q$ by the residual score times
     $1/\tilde w_1 - 1/\tilde w_0$ (`rev6.py`: `a from curve` against `finite difference`, a gap of
     $3.3 \times 10^{-3}$ at a score of $2 \times 10^{-3}$). The gap is $o_P(n^{-1/2})$ and so
     harmless.
   - State the formula in §3, and keep T-B3's finite-difference check at the enumerable law, where
     the score is zero.

## Remediation (plan rev 6.1)

| finding | plan rev 6.1 |
| --- | --- |
| minor 1 `ate` arms have no G | §2.1 step 2: the basis input includes the arm curves of every estimate with `components`; new T-A13 checks MOVER and the 1e-9 arm identity, with a leave-arms-out mutation. |
| minor 2 derived `rr` retarget | §3 retarget dispatch retargets the full basis set and returns the requested names; T-A13 checks `evalue`'s derived `rr` against a full retarget. |
| minor 3 missing tests | T-B3 gains the second-bound `truncation_curve`, the `evalue` `rr` and the design I MOVER checks. |
| minor 4 classifier entries | Discrete-treatment `policy_ratio="classifier"` and the vector-treatment classifier route are refused, `implementation_gap` X7, on two-phase fits; T-A12 covers them. |
| nit 1 mean of $u$ | T-B2's score check runs with `prevalence_se > 0` and an uncentred-$u$ mutation. |
| nit 2 formula for $a_{0,j}$ | §3 states $a_{0,j}$ is read linearly off each uncentred curve (cases mean minus controls mean). |

No further plan review (review 5 verdict: implement after the minors).

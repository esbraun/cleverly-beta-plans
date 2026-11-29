# X80 plan review (rev 1)

**Verdict: amend then implement.**

Read: plans `rows/X80/plan.md` at ea385c05 (working tree identical, `git diff ea385c05 -- rows/X80/plan.md` empty);
code at cleverly-tmle 197a7f5. Reviewer: adversarial statistician and code reviewer, 2026-11-29.

Counts: **1 blocker, 3 major, 8 minor, 2 nit.**

Scratch scripts cited below (scratch, not committed):
`/tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/review/x80_entries.py`,
`.../review/x80_im.py`, `.../review/x80_power.py`, `.../review/x80_power2.py`.
Each ran with `.venv/bin/python <script>` from `/home/user/cleverly-tmle`, under 2 s to 2 min, one process.

## Verified plan claims

| claim | verdict |
| --- | --- |
| R-d1 text and raise at `hazard.py:325-340, 4507-4508`; called from `estimator.py:5817-5825` | verified |
| shipped EIF and clever covariate `hazard.py:30-44`, submodel `:46-51`, estimand `:1-20`; censoring before event at a node, `G_k = prod_{s<=k} c_s` | verified |
| `inverse = 1/bound(g G_k)` per level (`hazard.py:1721`), from `cumulative_with_unbounded(data, level, g_bounds)` (`estimator.py:4163`) | verified |
| level cumulative is built from per-node factors the implementation can extract (`sequential.py:518-536`: `mechanism.treatment[t][label]`, `mechanism.censoring[t][label]`) | verified for the held design (level treatment factor is 1.0 at nodes 2, 3: `x80_entries.py` output) |
| check (a): at the observed arm, `e_{r,s}(A)` equals `node_ratio_entries` on the hazard conventions (at-risk set, censoring before event, held nodes, policy numerator) | **verified exactly**: static `a1` and stochastic `q` regimens on the 32,768-row exact law `survival_law()`, three censored nodes: `max abs(e - entry) = 0.0` at every node, and no at-risk row with entry 0 and `e > 0`. On a held design `plan.values` at nodes 2+ copy the observed code, so the held-node numerator is 1 for every arm (`x80_entries.py`) |
| threshold identity (check 1): hazard-panel `trim_ratios` equals the iterated-mean fit's trims | verified on the same law: thresholds 1.3333 (a1) and 2.0 (q), entries `array_equal` (`x80_im.py`) |
| trims attached once per regimen over the pooled out-of-fold mechanism in the hazard block (`estimator.py:7960-7966`) | verified; they are keyed by regimen label, so the level cumulatives (`\x00hazard-level-k`, `hazard.py:1241-1243`) are untrimmed today, which is the gap this row fills |
| MTP walk reads the trim with no new rule (`estimator.py:4197`, `hazard.py:1965-1972`) | verified: loss weight `w * num / cumulative` from the regimen plan's trimmed cumulative; covariate is the bracket alone (`hazard.py:578-584`) |
| backward pass reads the trim with no new rule (`hazard_backward.py:1307, 1627`) | verified: `clever_weights` and `_regimen_fits` read `mechanism.cumulative(_with_unbounded)(data, plan, ...)` of the regimen plan |
| `target_regimens`, `target_hazard_msm`, `target_separable` read the untrimmed level cumulatives (`estimator.py:4236-4300`) | verified; plan section 3 covers the first two, section 1 refuses the third |
| `_trimmed_status` reads `mechanism.ratio_trims` and is reached from the hazard block (`estimator.py:4824-4846, 8065-8099, 8340`) | verified |
| truncation replay re-enters `_run_hazard` with the draw's mechanism (`estimator.py:12143-12205`) | verified; trimmed weights built inside `_run_hazard` reach the replay with no extra code |
| separable weight description (`separable.py:25-36`) | verified: `H_Y`, `H_D` are `1/(g G_k)` times survival and cause-specific hazard ratios under the two components |
| separable regimens are hazard-only (`separable.py:136-149`) | verified |
| IPSI precedent `methods.py:228-233` | verified (`:229-234`) |
| SurvivalCTMLE `collaborative.py:270`, SurvivalDRTMLE `drift.py:1275, 1783` refuse `ratio_trim=` themselves | verified |
| lmtp `utils.R:41-42`, `density_ratios.R:21`, `lmtp_control.R:6-9`, v1.5.4 @ f04a2b4 | verified |
| survtmle `censoring_estimate.R:243-246`, `treatment_estimate.R:176-182`, `survtmle.R:128`, @ f973bca | verified |
| concrete `formatArguments.R:49, 171-177`, @ c778933 | verified |
| identity `psi(lambda) - psi_0 = -P_0 D_{w_0}(lambda)` with true `g, G`; limit remainder of 2.3, sign and form | **verified numerically**: on law LH the targeted W-blind limit minus the truth equals the 2.3 sum at 1e-14 (`x80_power2.py`, below); untrimmed W-blind limit bias 1e-13 to 1e-15 (double robustness) |
| consistency with correct hazards, per-horizon and one-step, single cause and competing risks | correct: `P_0 D_{w}(lambda_0) = 0` for every function `w(k, a, W)` because each cause's martingale increment has conditional mean zero, so the fluctuation's limit is zero whatever the trim; holds for each horizon's equation and for the joint one-step equations |
| linear-remainder check | passes: no regression on an estimated index; remainder is first order in the hazard error and no interval ships |
| check (f): W-blind control reaches the stated SD at n = 2,000, T = 3 | **yes, with room**; see finding 9 for what the numbers also show |
| next free support id `G65` | verified (`G64` is the highest) |

## Findings

### 1. blocker: the path-engine weight drops the future policy mass

Section 2.2 writes the path slot weight as `w~_{r,k}(u) = prod_{s<=k} min(e_{r,s}(u), Q)` with
`e_{r,s}(u) = q_{r,s}(u_s | .) / (g_s c_s)`. The shipped slot weight is not `prod_{s<=k} e_s`. It is
the **whole-path** mass over the cumulative mechanism through `k`:
`HazardInputs.path_weight` (`hazard.py:763-771`) sums `q_r(u) * inverse[:, k, u]` over the slots
carrying the observed prefix, and `PathSlots.q[owner, :, u]` is the product of the policy densities
over **all** nodes (`hazard.py:2333-2341, 2390-2392`). The module docstring says the same
(`hazard.py:23-27`: `q_r(u | W) / prod_{s<=k} g_s c_s`). Untrimmed,
`prod_{s<=k} e_s(u) = q_r(u) / (gG)_k(u) / prod_{s>k} q_{r,s}(u_s)`. For a regimen with a policy at
any node after `k`, the plan's weight sums the bracket over future branches with weight one instead
of their probabilities. Implemented as written, the path engine's estimate is wrong even when the
trim moves nothing, and check 7 ("one fit through the path engine") need not catch it, because a
static regimen has future mass one.

Remediation: define the slot weight as
`w~_{r,k}(u) = prod_{s<=k} min(e_{r,s}(u), Q) * prod_{s>k} q_{r,s}(u_s | u_bar_{s-1}, W)`, so it equals
`q_r(u) / (gG)_k(u)` on an untouched prefix. Say where the per-node densities come from: `PathSlots`
stores only the product, so either record the per-node factors in `_enumerate_paths` (`branch = mass
* at[:, code]`, `hazard.py:2333`) or recompute them with `counterfactual_policy_density`. Add to check
4 a no-op fit on the path engine with a stochastic policy at node 2, and to check 7 a binding trim on
that fit; the mutation "future mass dropped" must fail it.

### 2. major: the hazard RegimenFit carries no trim record and its diagnostics stay untrimmed

Check 1 compares the hazard fit's `trim_threshold`, `trimmed_share` and trimmed cells, and section 6
says the support diagnostics keep the `share_trimmed` column "supported, same column". Neither holds
from the plan's code table:

- Hazard fits are built in `_cell_fits` (`hazard.py:4245-4300`) and never pass through
  `_with_node_ratio` (`estimator.py:4601-4606`), so `RegimenFit.ratio_trim` is `None`, and
  `trim_threshold` and `trimmed_share` read `None` and 0 (`sequential.py:943-955`).
- `_share_trimmed` reads an iterated-mean `step` (`validation/longitudinal.py:760-766`). A hazard fit
  has no steps, so the row passes `share_trimmed=None` (`:858`), and the column is absent.
- `cumulative` and `cumulative_unbounded` on a hazard fit come from the untrimmed level pairs at the
  observed arm (`estimator.py:4232-4237`, `hazard.py:4290-4291`). So `share_truncated`, and
  `max_weight` and `effective_n` (from `hazard_clever` unless `_cell_fits` reads the new weight array),
  would describe the untrimmed weight. This contradicts the `RegimenFit.ratio_trim` contract (on a trim
  fit `cumulative_unbounded` is the implied cumulative, `sequential.py:940-942`).

Remediation: add to section 3 the attachment of `ratio_trim` on every hazard `RegimenFit` (all
engines), the trimmed observed cumulative in `observed_cumulative` (from the new helper at the observed
arm or slot), `hazard_clever` from the trimmed weight, and a hazard branch of `_share_trimmed` that
reads `trim.trimmed` on the scored rows. Pin each one in a test (check 1 plus a support-frame test like
`test_the_support_frame_reports_the_trimmed_share_per_node`).

### 3. major: the support scope claims a cell the study does not run

Open question 4 recommends supported rows for "in sample and cross-fitted, both algorithms". Section 5
gates three cells: per-horizon in sample, one-step in sample and one-step cross-fitted. Per-horizon
cross-fitted has no cell, so its supported row would have no evidence. Section 1 also ships policy
regimens, whose trimmed cells take the lower-only bound, and no gated cell or study regimen is a
policy. The support rows must say which regimen kinds they cover.

Remediation: add a per-horizon cross-fitted cell (correct and W-blind) or mark that composition
experimental in section 3's `_support_rows.py` row and in Q4. State that the `G65` rows cover static
regimens only, unless a policy cell is added.

### 4. major: the red-cell reading names its conclusion before the run

Section 5: "A red correct-learner cell with the witness green is diagnosed as a finite-sample bias of
the trimmed one-step walk before any rerun." That is a verdict, not a declared reading. It also names
only the one-step walk, although a per-horizon cell is gated too. `guide/studies.md` ("Red cells")
requires a diagnosis first, with an unfixed defect never ending as an owner row. Decision 2026-10-23
asks for a cheap diagnosis before any rerun. It does not allow fixing the diagnosis in advance. As
written, any red gated cell can be explained away.

Remediation: declare the diagnostic and the outcomes that separate a defect from a finite-sample
effect. For example: the quadrature limit of check 5 at the fitted settings (a defect shows a nonzero
limit with correct hazards); paired per-horizon against one-step on fresh seeds; and a targeted run at
4n whose bias must shrink by about 2 in SD units for a finite-sample reading. Name what follows from
each outcome.

### 5. minor: a cap at a counterfactual arm only leaves the observed share at zero

`trimmed_share`, the status and the no-op check read observed entries, while the capped-factor
function can bind at an arm no unit observed. Example: the top entries tie at the type-7 quantile, so
no observed entry is above `Q`, but some unit's counterfactual `e_{r,1}(a, W)` is above `Q`. The fit
then differs from the untrimmed fit, against the Q2 argument and check 4 ("nothing moved returns the
untrimmed fit bit for bit"), while it reports share 0 and `influence_curve`. The status is still right:
when no observed weight moved, `w~(A_i, W_i) = w(A_i, W_i)` for every unit, so the fit solves the
efficient score and its interval holds. Only the bit-for-bit claim fails. The case needs ties at the
maximum entry, so in practice it occurs only on discrete laws.

Remediation: define check 4's no-op as "no factor at any arm or slot above `Q`". Keep the status on
observed entries and say why in section 2.3. Add one test where only a counterfactual factor is capped
that asserts `influence_curve`.

### 6. minor: some plan claims about the sweep and the assessment table are wrong or incomplete

- `tests/unit/_capability_sweep_support.py` has no trim kind and no R-d1 row. The only `ratio_trim`
  mention is a comment at `:3561`, and `KINDS` starts at `:3199`. The R-d1 pin is
  `tests/unit/test_hazard_refusals.py:196-221`. Name that file in check 8, and add a new kind, not
  "next to the existing" one.
- `tests/unit/test_plotting_result_matrix.py` has no iterated-mean trim fixture, so "as on the
  iterated-mean trim" has no pinned precedent. The new hazard fixture must itself assert the point-only
  draw and the interval refusal.
- Truncation curve: "or `ratio_trim` under the shipped condition" never applies on the hazard path.
  `hazard_replay` refuses a hazard MTP (H25) before the `_ratio_trim_curve` branch
  (`estimator.py:12769-12779`). Say the hazard curve sweeps `g_bounds` only.
- The table gives no answer for `n_bootstrap` (the full-refit bootstrap, a sweep kind for hazard
  fits), `simultaneous=True`, `covariance()` or `influence()` on a trimmed hazard fit. Give each one a
  verdict and a test.

### 7. minor: the docs list is incomplete

The grep found these pages, and the plan's list misses them:
`docs/user-guide/longitudinal-estimators.md:336-337` ("a fit with `survival_model="hazard"` refuse[s]
the option": it becomes false); `docs/architecture-invariants.md:747-752` (the composition invariant
now has a second reader, the level helper); `docs/technical-reference/method-evidence/validation-grid.md:178`
(new study row and its zero-row "none claimed" equivalence artifact, as the sibling has);
`docs/technical-reference/longitudinal-tmle.md:2191` (the options row). In code: the `refuse_hazard_settings`
docstring (`hazard.py:4446`), which lists R-d1. The `trimmed_ratio_plugin` reason text (`_inference_status.py:727-743`)
says "outcome-regression error", so name the hazard error too, or say why the wording covers it.
`docs_impact` may catch some of these, but the plan should list them.

### 8. minor: the composition with `g_bounds` must take its policy flag from the regimen

Slot plans (`hazard.py:2447-2454`) and level plans (`:1235-1237`) are static `Regimen`s, so
`plan.has_policy` is False on them. The lower-only rule on a touched cell must read the **owner
regimen's** `has_policy`. At a level where `q_r(a) = 0`, the implied cumulative `q/w~` is 0/0, and the
weight must stay 0. Put both in the helper's specification. Check 3's law has binary static arms only,
so the mutation "full bound pair on a touched cell of a policy plan" cannot fail there. Add a policy
regimen with a touched cell, and the bound pair `(0.01, 0.9)`, to check 3.

### 9. minor: the study numbers, and the share the trim moves on a held design

The control is reachable. Exact quadrature (400 Gauss-Legendre nodes) of the per-horizon targeted
limit, F(3) under always-treat, with a W-blind node-wise logistic hazard learner. The SD is
`sqrt(Var P_0 D_{w~}(lambda_bar) / 2000)`, an influence-curve approximation.

```text
$ .venv/bin/python /tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/review/x80_power2.py
a=-2.5 b=-2 g=0.5 q=0.95: Q=2.131 share of treated node-1 entries trimmed=0.500 bias=-0.04280 remainder=-0.04280 |diff|=4.5e-14 IC-SD(n=2000)=0.00773 bias/SD=-5.53
a=-2.5 b=-2 g=0.5 q=0.99: Q=6.579 share of treated node-1 entries trimmed=0.101 bias=-0.01483 remainder=-0.01483 |diff|=1.8e-15 IC-SD(n=2000)=0.01550 bias/SD=-0.96
a=-3 b=2 g=-0.5 q=0.95: Q=2.131 share of treated node-1 entries trimmed=0.500 bias=+0.06075 remainder=+0.06075 |diff|=5.5e-14 IC-SD(n=2000)=0.01097 bias/SD=+5.54
a=-3 b=2 g=-0.5 q=0.99: Q=6.579 share of treated node-1 entries trimmed=0.101 bias=+0.01524 remainder=+0.01524 |diff|=2.2e-14 IC-SD(n=2000)=0.01672 bias/SD=+0.91
a=-3 b=-2 g=-0.5 q=0.95: Q=2.131 share of treated node-1 entries trimmed=0.500 bias=-0.01153 remainder=-0.01153 |diff|=7.7e-14 IC-SD(n=2000)=0.00398 bias/SD=-2.90
a=-3 b=-2 g=-0.5 q=0.99: Q=6.579 share of treated node-1 entries trimmed=0.101 bias=-0.00415 remainder=-0.00415 |diff|=1.5e-15 IC-SD(n=2000)=0.00829 bias/SD=-0.50
```

`x80_power.py` scans `alpha_k in {-3,-2.5,-2,-1.5}`, `beta in {+-2,+-3,+-4}`, `gamma in {+-0.5}`. Every
cell lies between 2.9 and 16.3 SD at q = 0.95, and every untrimmed W-blind limit lies within 4e-13 of
the truth. So 1.5 SD is easy to reach. The same numbers show three things the plan should state:

- On a held design the pooled `n x T` matrix holds `T - 1` censoring-only entries (about `1/c`, 1.06
  here) per unit, so the share the trim moves grows with `T` at fixed `q`. At T = 3, q = 0.95 moves half
  of the treated node-1 entries (`Q = 2.13`). On a hazard grid of 20 nodes, q = 0.95 would cut the
  node-1 weight to near the censoring-only level. That is the shipped `lmtp` rule, not reopened. Say it
  in the docs paragraph of section 7, and report the trimmed share per cell in the study.
- The `beta` sign and size decide the bias by a factor of 5. Write the chosen `(alpha, beta, gamma)` and
  the computed limit into the design test before the pilot, not "set in the design".
- 1,600 replicates are taken from the sibling. With the registry margin 0.25 SD, the bias-equivalence
  pass probability is 1.0 at R = 1,600 and 0.999 at R = 800 even at a true bias of 0.05 SD
  (`repeated_sizing.bias_equivalent_probability`, command below). Size R from the computed probability
  and the efficiency need, as `guide/studies.md` "Sizing" requires, and state the family probability.

```text
$ .venv/bin/python -c "from tests.studies import repeated_sizing as s; from tests.studies.evidence.registry import Margins; m=Margins(); print('margin', m.standardized_bias, 'alpha', m.alpha); [print('bias', b, 'R=1600 pass', round(s.bias_equivalent_probability(m, b, 1600), 4), 'R=800', round(s.bias_equivalent_probability(m, b, 800), 4)) for b in (0.0, 0.02, 0.05)]"
margin 0.25 alpha 0.05
bias 0.0 R=1600 pass 1.0 R=800 1.0
bias 0.02 R=1600 pass 1.0 R=800 1.0
bias 0.05 R=1600 pass 1.0 R=800 0.999
```

### 10. minor: two source statements do not match what was read

- Section 2.2 cites "Moore and van der Laan 2009, Section 4.1", "read first-hand for X91". The X91 read
  (`X91-sources.md:40-75`) is the published Int J Biostat 6(1) Art. 21 (2010). There the EIF is Sec 7,
  eqs. (10)-(11), the TMLE is Sec 8, eq. (16), and the event comes **before** censoring within an
  interval. Cite the locator that was read. Note that the package's within-node order (censoring first,
  `hazard.py:45-46`) differs from the paper's, so the `G_k` of 2.2 is the package's convention, not
  Moore's `prod_{i<t}(1 - g2)`.
- Section 0, last paragraph: "bound them at a fixed level, which is what `g_bounds=` already does
  here". `survtmle` bounds `g` and `G_dC` separately (`treatment_estimate.R:176-182`,
  `censoring_estimate.R:243-246`), and `concrete` bounds the denominator. `g_bounds` bounds the
  cumulative product `g G_k` (`sequential.py:447-466`, `:537`). Say "a fixed lower bound, close to what
  `g_bounds=` does on the cumulative product".

### 11. minor: the separable refusal is right, but its argument and reason code need work

The description of the separable weight is correct (`separable.py:25-36`), and refusing is the right
call. Two problems remain. The plan refuses because a partial trim "would be a rule of this package
that no source states", but section 2.2's whole hazard rule is also a package step. The real gap: a
separable weight reads two arms (`a_D` for `H_D`, `a_Y` for `H_Y`). There is no single regimen entry
matrix whose quantile would be `Q`, and the survival and hazard ratio factor is a function of the
outcome hazards, which no density-ratio trim names. Also, the separable fit's robustness claim
(consistent when the mechanism and either factor are correct, `separable.py:43-46`) would need a new
remainder argument under a trim. `INVALID_DECLARATION` means "cannot run on the declared design"
(`_refusal.py:33-35`), which does not fit a well-posed composition. Reword the text around the missing
threshold and remainder. Keep `INVALID_DECLARATION` only if `IMPLEMENTATION_GAP` without a roadmap
item is disallowed, and say so.

### 12. minor: Q2's reasons are incomplete

The recommendation (clever-covariate form) is right on statistical merits, but the plan omits two
reasons that should be its argument. First, both forms solve the same observed-arm equation
`P_n D_{w~} = 0`, so they share the limit remainder of 2.3. They differ only along the path. Second,
on a baseline design, `w~(a, W)` at a "counterfactual" arm is the same function that observed units
with `A = a` read, so the extension adds no new value beyond capping the factor function. The
loss-weight form needs a regimen-specific loss weight, because `e_{r,1}` holds `q_r` and `Q` is per
regimen. So it cannot share one fluctuation across regimens that move the same level hazards. It would
need one walk per regimen, as the MTP branch has, which changes the shipped joint estimator. State
these. The current "bit for bit" reason is weakened by finding 5.

### 13. nit: line citations

`ratio_trim.py:139-193` should be `:146-193` (`node_ratio_entries`). `hazard.py:1722` should be
`:1721`. `methods.py:228-233` should be `:229-234`.

### 14. nit: name the R-d1 pin test

Check 8 says "the old test that pinned it is rewritten to fit". It is
`test_r_d1_a_ratio_trim_on_a_hazard_fit_is_refused` (`tests/unit/test_hazard_refusals.py:196-221`).
Its docstring records that a pre-refusal trim gave a bit-identical curve with the trimmed status.
Rewrite it as the positive check that a binding trim moves the hazard curve.

## Open questions

1. Agree. Keep one meaning of `ratio_trim=`; a source rule goes in the docs as an alternative.
2. Agree with the clever-covariate form, with the reasoning of finding 12.
3. Agree: refuse, with the argument of finding 11.
4. Agree on point-only and on pinning the learner. The cells must match the rows (finding 3).

## Row checks summary

- (a) verified exactly (table). No finding.
- (b) identity, sign and remainder verified to 1e-14. Consistency is right for both algorithms and for
  competing risks. No finding.
- (c) MTP walk and backward pass verified. `msm=` is not claimed to need no change (section 3 builds
  it). No finding, apart from finding 1 on the path engine and finding 2 on the records.
- (d) recommendation right; see finding 12.
- (e) description right, refusal right; see finding 11.
- (f) reachable at 2.9 to 16 SD; see finding 9.

## Remediation (plan rev 2)

| finding | verdict | section changed | reason for any rejection |
| --- | --- | --- | --- |
| 1 blocker: path weight drops future policy mass | adopted | 2.2 (rule with prefix mass $m_{r,k}$ and future factor, per-node densities recomputed with `counterfactual_policy_density`), 3 (`ratio_trim.py`, `path_weight`), 4 (checks 3b, 4, 6, 7) | none. The review's locators `hazard.py:2333, 2390` are `:2369` (`branch = mass * at[:, code]`) and `:2418` (`q[owner, :, u] = mass`) at 197a7f5; the plan cites those |
| 2 major: hazard RegimenFit carries no trim record | adopted | 3 (`_with_node_ratio` attachment for every engine, `_cell_fits` trimmed `hazard_clever` and per-regimen implied cumulative, `_share_trimmed` hazard branch), 4 (check 1), 6 | none |
| 3 major: support scope claims an unstudied cell | adopted, cells added | 1 (Supported rows), 5 (per-horizon cross-fitted cell; known policy $q(1 \mid W) = 0.7$ as a gated regimen in every cell), 9 Q4 | none. The policy adds no fit (targeted jointly) and the cross-fitted cell one fit pair, so adding beat narrowing; rule regimens stay experimental |
| 4 major: red-cell reading fixed in advance | adopted | 5 (D1 exact limit, D2 scaling at 4n, D3 paired locator, and what follows from each) | none |
| 5 minor: counterfactual-only cap | adopted | 2.3 (status reads observed entries, why the interval holds), 4 (check 4 no-op redefined, counterfactual-only test) | none |
| 6 minor: sweep and assessment claims | adopted | 6 (new kind at `KINDS`, plotting fixture asserts itself, curve sweeps `g_bounds` only, verdicts and tests for `n_bootstrap`, `simultaneous`, `covariance()`, `influence_curves`, `repeats`), 4 (check 8 names the file) | none |
| 7 minor: docs list incomplete | adopted | 7, 3 (`_inference_status.py` reason, `refuse_hazard_settings` docstring) | none |
| 8 minor: policy flag from the owner regimen, 0/0 | adopted | 2.2, 3, 4 (check 3 policy regimen, bound pair `(0.01, 0.9)`; mutation "flag from the level plan") | none |
| 9 minor: study numbers, share, replicates | adopted | 5 (parameters $(-2.5, -2, 0.5)$ and limits pinned, trimmed share per node and cell, R recomputed: 1,000 from the primaries floor, family of 12 at 0.9989 at 0.05 SD), 7 (share grows with T) | none |
| 10 minor: source statements | adopted, one part rejected | 0, 2.2 | Rejected: "cite the X91 read, Int J Biostat 6(1) Art. 21 (2010)". That read (`X91-sources.md:40-75`) is Stitelman and van der Laan (2010), not Moore and van der Laan. Moore and van der Laan (2009) was read first-hand in `rows/X80/sources.md` (J Biopharm Stat 19(6), PMC2895464, Section 4.1, (11)-(12), (15)-(16)), so the shipped locator stands; the within-node order note is adopted against that read ($\bar G(t-)$). Second bullet (fixed lower bound wording) adopted |
| 11 minor: separable argument and code | adopted | 1 (two arms, no single matrix, no remainder; `INVALID_DECLARATION` kept because `IMPLEMENTATION_GAP` must name a roadmap item, `_refusal.py:78`, and no source defines the method), 9 Q3 | none |
| 12 minor: Q2 reasons | adopted | 2.2, 9 Q2 | none |
| 13 nit: line citations | adopted in part | 2.2 (`ratio_trim.py:146-193`), 1 (`methods.py:229-234`) | Rejected `hazard.py:1722` -> `:1721`: at 197a7f5 line 1721 is `at_risk, events = event_indicators(data)` and 1722 is `inverse = np.stack(...)`, so 1722 stands |
| 14 nit: name the R-d1 pin | adopted | 4 (check 8: rewritten as a positive check that a binding trim moves the curve) | none |
| sources fold (`rows/X80/sources.md`) | adopted | 0 (rows with version read and locators), 2.2 (Moore, Cai and van der Laan as evaluated at every arm), 2.3 (Petersen et al. Section 3.3 for point-treatment consistency; hazard remainder stays the package's step; Gruber et al. for point-only), 7 (Gruber et al. in the docs; quantile trim attributed to `lmtp` software, not Díaz et al.), 9 Q1 closed; Cai and van der Laan (2020) cited as *Biometrics* 76(3) | none |

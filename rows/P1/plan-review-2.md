# P1 plan review 2 (plan rev 2, plans `a9ae906`, code at `709e2207`)

**Verdict: amend then implement.**

Counts: blocker 0, major 1, minor 3, nit 0.

Scratch scripts are in `/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/review1/`.
The law scripts run from that directory and the sizing scripts from the cleverly-tmle root, both
with `/home/user/cleverly-tmle/.venv/bin/python`.

## Verified resolutions

| review 1 finding | rev 2 resolution | verdict |
| --- | --- | --- |
| 1 (blocker) marginal log-CRR score unsolved under `strata=` | marginal log-ratio names refused (R7-strata-crr-marginal); ST1 at a wrong `Qbar` with oracle `g`; ST2b mutation control | the term is now guarded, and the code plan (3.3) and tests (ST1, ST2b) see it. The blocker is closed. On whether the refusal is the best option on merit, see new finding 1. Its pre-fit trigger cannot occur as written: new finding 2 |
| 2 (major) `complete_case` cannot reach 0.6 SD | `mtreat` with `V = (W1)`, `c = 2.0`, escalation over {1.6, 2.0, 2.5} with a stop rule | reproduced (command A). At c = 1.6, 2.0 and 2.5 the complete-case intercept displacement is 0.694, 0.825 and 0.944 efficient SD. In the control's own SD at c = 2.0 it is 0.901, because the complete-case SD is smaller (command B). The smallest `g_c,a` is 0.059, 0.043 and 0.028. The largest relative error of `g_c,a` at the GLM limit is 2.4%, 3.7% and 4.3%. All match the plan. Resolved |
| 10 (minor) `mtreat_dr_4k` and `no_treatment_observation` numbers | computed at GLM limits; control row is the intercept only | reproduced (command A). GLM-limit bias at c = 2.0 is −0.035 and −0.001 SD. With `pi_A` replaced by 1 it is −2.542 and −0.511 SD, so dropping `W1` from the control (0.511 is too close to the 0.5 row rule) is right. Resolved |
| 3 (major) calibration budget | 12 arms, 42 rows, Wald and bootstrap in separate arms, 3,200-draw pilots, R budgeted 6,000, rebudget rule | table reproduced exactly (command C). With 2,400 pilots: 5,200, 5,600, 7,200 at `rho` 0.3, 0.5, 0.8. With 3,200: 4,400, 4,800, 6,000. With 4,800: 4,400, 4,400, 4,800. Budget arithmetic checks: 394 CPU-h at 6,000. Treating correlated arms as independent is conservative for the family probability. The "never lowered, rebudget" rule is stated. Resolved; see minor finding 4 for the budget range |
| 4 (major) `strata` learner misspecified | spline GLM plus raw `S` and `S W1`, per arm, with a design-test limit check | the arm-1 logit `... + 0.5 S - 0.4 S W1` is now inside the learner's span, and arm 0 has no `S` term. Resolved |
| 5 (major) stratum-singular replicates | rank rule in `_fit_nuisances` after `EffectModificationSet.evaluate` (`tmle.py:4433-4438`); BT6 with a preflight-only mutation | `_bootstrap_point_estimates` reaches `_fit_nuisances` through `_nuisances` (`tmle.py:6667-6670`), so every replicate and repeat meets the check. A raising replicate is dropped and counted (`bootstrap.py:866`, `:880`). Resolved |
| 6 (major) ST4 and ST1 | ST4 on a law with `V` given `S` varying (`max abs(M_s - M) >= 0.1` at import); normaliser mutation read on the curve; ST1 at a wrong `Qbar` with the marginal-`beta` mutation | each mutation can now fail. Resolved |
| 7 (minor) EP declared arms | arms `__S`, `__L`, label correlation 0, 1,400-draw pilots, budgeted 4,800 | reproduced (command C). 1,400 pilots: 4,000 at `rho` 0 and 4,800 at 0.5. 2,400 pilots: 3,600 and 4,000. Independent streams justify correlation 0. Resolved |
| 8 (minor) pages missed | added to 6 and 3.6 | all six pages and texts I listed are present. Resolved |
| 9 (minor) repeated red-cell reading | `se_without_displacement` ratio read by the same 99% band rule; owner P1, then F42 in PR 4 | correct comparison now. RP3 checks the column. Resolved |
| 11 (minor) `marginal_as_stratum` on `W3` | intercept and `W1` only | resolved |
| 12 (minor) F2 reason in a shared helper | `attach_bootstrap(experimental_reason=)` passed only by the point TMLE; BT7 covers the longitudinal case | resolved |
| 13 (minor) composite costs | 0.54 to 0.69 s from the sibling | resolved |
| 14 (minor) rank wording, `_blocked` | own stratum Gram plus `check_projection_rank`; helper cited as the reduction and mechanism `StratumBlocks` | resolved |
| 15, 16, 17 (nits) | adopted | resolved |
| answers 8.3, 8.5, Fix-3 ordering | X55 (a) linked; T51 limit sentence names the measured learner and C3; only `learned-rule-ep-declared` waits for Fix-3 PR 2 | resolved. The 8.5 sentence matches the T39 and T51 convention |

## New findings

### 1. Major: a second, unstratified log-ratio fluctuation of the same nuisances dominates the refusal on statistical merit, and the plan does not weigh it

**Evidence.** Plan 2.2 compares only (a), a marginal block stacked beside the stratum blocks, with
(b), the refusal. Its argument against (a) is sound: when `beta_s = beta` for every `s`, the
marginal column equals `sum_s P_n(S=s) block_s` exactly, so the design is singular at the null and
ill-conditioned near it. A third option avoids that problem. Inside the stratified fit, report the
marginal log-ratio names from the shipped unstratified log-ratio fluctuation, run as its own target
group on the same initial nuisances. The engine already gives each target group its own
fluctuation from shared nuisances (`tmle.py:5112-5176`, `fluctuations[group] = fluctuation` at
`:5176`). Each group's plug-in is asymptotically linear with its own efficient influence curve, so
the empirical covariance of the two groups' curves estimates their joint covariance.

This option (call it (d)):
- reports exactly the registered `T50` estimator of the marginal coefficients (the plan's first
  bullet for (b));
- has no degenerate design, because the two fluctuations are separate;
- reuses the shipped one-vector alternation, so no `K + 1` joint fixed point is needed;
- recovers what (b) gives up: a contrast or joint test of a stratum coefficient against the marginal
  coefficient in one fit, plus `heterogeneity_test(stratum=None)` and `effect_curve(stratum=None)`
  on the log ratio, with no second fit by the user.

Its only cost is one more fluctuation solve per fit. Plan 2.2's third bullet ("no shipped helper
and no measured convergence") is an implementation-cost argument. Under the best-option rule it
cannot decide the choice.

**Remediation.** Adopt (d). Add a target group that solves the unstratified log-ratio fluctuation
when `strata=` is set on the log ratio, and report the marginal names from it. Its `strata_crr_4k`
rows return to 3 marginal plus 6 stratum (arm `__strata_crr`, 9 rows; rerun the sizing; the
12-arm computation moves by at most one 400 step). Keep ST2b's mutation control as the witness that
reading the marginal plug-in from the stratified fluctuation is wrong. Add a test that the marginal
names come from the unstratified group: at a wrong `Qbar` with oracle `g`, they equal the
unstratified fit's coefficients to `1e-10` and the marginal functional. Delete
R7-strata-crr-marginal. If (b) is kept instead, the plan must show why (d) is unsound, not merely
more work.

### 2. Minor: R7-strata-crr-marginal's pre-fit trigger cannot occur, and a name lookup would give a bare `KeyError`

**Evidence.** `estimands=` takes registered target names (`targets/__init__.py:237-245`, "unknown
estimand(s)" for anything else). A user cannot name `log_crr_projection[W1]` there. The only form
is `estimands=("log_crr_projection",)`, and plan 1.3 does not say whether that form reports stratum
names or raises. Indexing `result["log_crr_projection[W1]"]` on such a fit would raise an
unexplained `KeyError`, not the refusal. ST2b's "`estimands=` with a marginal name ... before any
learner" cannot be written.

**Remediation.** Moot if finding 1 is adopted. Otherwise, define `estimands=("log_crr_projection",)`
under `strata=` as the stratum names, raise R7-strata-crr-marginal from the result's name lookup
for a marginal name, and rewrite ST2b's trigger to match.

### 3. Minor: if the refusal stays, its text is written for a contributor, not a user

**Evidence.** Plan 1.3: "the log-ratio fluctuation solves one score block per stratum, each read at
its own stratum's coefficients, and the marginal log-ratio coefficients need a score at the marginal
coefficients that those blocks do not span". The alternative ("fit the same ConditionalContrast
without strata=") is clear. The reason is not.

**Remediation.** Moot under finding 1. Otherwise, use plain words, for example: "With strata= the
log-ratio fit is tuned to each stratum's own coefficients, which leaves the overall coefficients
without the correction that makes their intervals valid, so they are not reported." Keep the
technical sentence on the theory page.

### 4. Minor: the 6,000 budget assumes every pilot ratio is exactly 1

**Evidence.** Command C: with 3,200 pilots at `rho` 0.5, R is 4,800 when every arm's true ratio is
1.00. It is 10,400 at 0.98 and 12,400 at 1.02. The shipped siblings' calibrated ratios sit 0.98 to
1.02 from 1 (for example 0.985 and 1.008 in T51). The rebudget rule covers this, so no gate is at
risk. But 5.1 and 5.3 present 395 CPU-h as the budget when the plausible range runs to about
700 CPU-h (`rep3_sl_2k` alone is about 385 at R = 12,400).

**Remediation.** State the range (R from 6,000 to about 12,400 for pilot means within ±0.02 of 1,
about 395 to 700 CPU-h) in 5.1 and 5.3, so the queue plan is honest.

## Checks with no new finding

- **Sections touched by rev 2.** 1.3, 2.2, 3.3, 4.2, 4.4, 5.0 to 5.3, 6, 7 and 8 are consistent
  with one another apart from findings 1 and 2. The 8.7 cost (235 to 285 CPU-h) matches the budget
  rows (136 + 99, 185 + 99).
- **Stratified fluctuation on the log ratio.** Each block alternating with its own `beta_s` on
  disjoint rows is the shipped alternation per stratum, and ST1 pins it at a wrong `Qbar`.
- **Accepted items.** Nothing previously accepted was found wrong.

## Commands and outputs

A. `mtreat2.py` (n = 2,000,000, GLM factor fits, V = (W1)):
`c=1.6 sd=[0.0203 0.0346] cc/SD=[0.694 0.012] GLMbias/SD=[-0.009 -0.002] piA->1/SD=[-2.197 -0.51 ] min gc0=0.059 maxrel=0.024`;
`c=2.0 sd=[0.0213 0.0361] cc/SD=[0.825 0.013] GLMbias/SD=[-0.035 -0.001] piA->1/SD=[-2.542 -0.511] min gc0=0.043 maxrel=0.037`;
`c=2.5 sd=[0.0229 0.0389] cc/SD=[0.944 0.013] GLMbias/SD=[-0.049 -0.005] piA->1/SD=[-2.806 -0.501] min gc0=0.028 maxrel=0.043`.

B. `ccsd.py`: `2.0 P(dA=1) 0.64 cc SD [0.0195 0.0331] displacement/ccSD [0.901 0.015]`;
`2.5 P(dA=1) 0.626 cc SD [0.0197 0.0335] displacement/ccSD [1.098 0.017]`.

C. `sizing_rev2.py` (12 arms of sizes 3,3,3,3,2,2,2,9,6,3,3,3; true ratio 1; `tau = 0`; columns
`rho` 0.3, 0.5, 0.8, 1.0): `2400 [5200, 5600, 7200, 9600]`, `3200 [4400, 4800, 6000, 7200]`,
`4800 [4400, 4400, 4800, 5600]`; `3200 pilots, all arms true-ratio 0.98 at rho .5: 10400 1.02: 12400`;
`5.2 two arms of 3, 1400 pilots, rho 0 /0.5: 4000 4800`; `5.2 2400 pilots rho0/.5: 3600 4000`.

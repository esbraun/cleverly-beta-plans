# R1 design review: riesz-regimen (before the declaration)

Reviewed 2026-11-30 at cleverly-tmle `20e63ff9` (branch `claude/project-thread-c70nc9`, on
`957cc2b0` and `8a03c449`), against plan rev 9 sections 5.1, 5.4 and 5.7, and the uncommitted
corrections in the regimen plan notes (node 2 has `p = 9`, node 1 uses a quasi-binomial
piecewise cubic, and the run costs about 3.5 CPU-h). The code was only read, and the probes live in
`/tmp/claude-0/-home-user/44130b25-8157-5682-98f0-be5f8d175359/scratchpad/regreview/`:
- `truths.py`: the law, re-derived with scipy `quad`, without the study code;
- `cells.py`: followers and events per fold;
- `sizing_check.py`: the calibration family, rebuilt from the raw pilot JSONL;
- `vardecomp.py`: the variance shares of `phi_0`;
- `q1wrong.py` and `retune*.py`: misspecification biases and variants of the law;
- `mutprobe.py` and `readprobe.py`: 600 fresh draws at n = 2,000, with four mutated arms.

The design test passes (`pytest -q tests/unit/test_riesz_regimen_design.py`: 35 passed).

## Verdict: queue after fixes

The law, the truths, the sizing and the failure accounting are sound, and R = 3,200 is the right
step. **One blocker:** on law RL, node 1 barely shows. The node-1 terms of the efficient influence
curve carry 1-7% of the efficient variance, so a broken node-1 targeting step, a missing node-1
curve term or a broken hand-off of the targeted pseudo-outcome would pass every gate. These are
the "nested composition" that the study claims. The fix is to retune two coefficients of the law
and re-pilot (about 1.3 CPU-h), or to have the owner narrow the claim.

Counts: **1 blocker, 4 should-fix, 3 nits.**

## Gated cells (R = 3,200)

Pass probabilities are seed-averaged over 16 seeds with `riesz_sizing.family_probability`.
"Smallest cell" counts the uncensored followers through node 2 in one outer training fold.

| cells | gate | pass probability | control power | smallest cell |
| --- | --- | --- | --- | --- |
| A-both `s11`, `d`, `contrast` at n = 2,000 (3) | calibration, control-variate leg | 1.0 each (CV ratios 1.008, 1.006, 1.002; bootstrap SD 0.0027-0.0033, half-width at R 0.004-0.005) | C-invalid: 0.017 at the law, 0.035 in the pilot; power 1 | `s00` contrast arm 324 (`L1 = 1`: 94) |
| D-both `s11`, `d`, `contrast` at n = 2,000 (3) | as above | 0.9992, **0.974**, 0.9945; **family 0.968** (2,800: 0.939; 3,600: 0.986). On the pilot's own coverage the family reads **0.30** (S1) | as above | as above |
| `regimen_bias`: 2 arms x 4 estimands x 3 rungs (24) | standardized-bias interval inside 0.25 | about 1 jointly (pilot \|b\| at most 0.035 SD; half-width 0.046) | none (no control; see B1, S3) | `s00` at n = 1,000: 162 (`L1 = 1`: 47, of which 21 have `Y = 0`) |
| `oracle_condition` (7) | `\|Var(phi)/var_eff - 1\|` at most 0.005, mean within 4 SEs | false fail about 5e-4 in all (N1) | `drop_residual` and `0.96 var_eff` both fail | n/a |
| C-invalid contrast (1) | must lie wholly below 0.93 | n/a | 1 | n/a |

With the estimator correct, the study passes with probability about 0.967. The chance of a
false red across the four studies, about 1 - 0.99 x 0.955 x 1 x 0.968, is therefore 8.5%, as the
notes say.

## Checks

1. **Law.** Every truth and efficient variance was recomputed independently (`truths.py`: adaptive
   `quad` split at `W = 0`, my own enumeration of `phi_0`). They match `_riesz_regimen_law` to 8
   digits:

   | estimand | truth | efficient variance |
   | --- | --- | --- |
   | `s11` | 0.74085704 | 0.60329652 |
   | `s00` | 0.45241959 | 1.47877743 |
   | `d` | 0.57505597 | 0.73661767 |
   | contrast | 0.28843745 | 2.07234228 |

   - **Positivity.** The cumulative follow probability is at least 0.098 (`s00`), so the largest
     weight is 10.2.
   - **Retention.** It lies in [0.858, 0.891].
   - **Rows per fold.** Followers and events are adequate at every rung (table above).
   - **Dictionary.** The design test's span equals the engine's. A live fit shows 5, 5 and 6
     node-1 columns and 9 node-2 columns at n = 1,000, 2,000 and 4,000, which is the test's
     `terms_per_column` plus the cell column. The node-history correction to `p = 9` is right.
2. **Controls.**
   - C-invalid fails with certainty.
   - The only other failure the study can show is through the SE. In the probe, an analytic arm
     with intercept-only mechanisms reads CV ratios of 1.05-1.47.
   - Dropping the censoring factor from the node-2 curve reads 0.88-0.91 (analytic, at the law).
   - So the calibration leg sees node-2 representer errors.
   - No control reaches node 1 (B1), and no cell reads a representer through bias (S3).
3. **Ladder.** At n = 1,000, `s00` keeps 162 uncensored followers per training fold for a
   4-parameter GLM and about 412 at-risk rows for a 9-column dictionary. That is adequate.
4. **Pass probability.**
   - I rebuilt the six rows from the raw JSONL. Estimates and the regenerated `L` match the
     committed CSV to 1e-9.
   - Over 16 seeds the family reads 0.9391 at R = 2,800, **0.9678** at 3,200 and 0.9855 at
     3,600, with seed SE below 1e-4.
   - D-both `d` binds (0.974). The bias family is about 1, so R = 3,200 is the smallest passing
     multiple of 400.
   - The empirical leg reads 0.055, as pinned.
5. **Something to measure.**
   - The contrast is nonzero (0.288).
   - The representers vary: 1 to 10.2, with a jump at `W = 0` for `d`.
   - No regression is saturated.
   - Node 1 is nearly unmeasured (B1).
   - The representers' error terms are products of nuisance errors, so this is not the
     linear-remainder form (plan 2.7), and no non-H1 cell is needed.
6. **Comparator.** RieszCML is pending and gates nothing. Its learners and paired tolerance are
   not yet stated (N3).
7. **Declaration.**
   - Policy is `gated`.
   - The two red-cell bullets match guide/studies.md word for word, and no conservative reading
     is declared.
   - The owner note for direct rows is missing (S2).
8. **Nuisances.**
   - Only the correctly specified arms gate.
   - `CONFIGURATION` names the GLMs as information, and no support key reads a learner.
   - Node 1 is a fixed 8-term sieve, not an exact GLM. Its population error, under 1e-6 as
     pinned, is about 6e-5 of an SD at n = 2,000 and second order in the remainder. Calling the
     arm "correctly specified" is therefore honest if the text says what the node-1 fit is (S4).
     The driver's table still says "correct GLMs".
9. **Lost replicates.**
   - `regimen_bias` reads `bias_role_rule`.
   - `interval_calibration`, the C-invalid control included, reads `cv_calibration_rule`, which
     regenerates `L` from the seed.
   - `oracle_condition` has its own pooled rule.
   - `direct_analytic_se` and `c1_edges` are diagnostic, and `property_accounting` gives
     diagnostic rows no accounting.
   - The synthetic test loses a draw from the n = 1,000 and n = 2,000 ladder groups and from
     the invalid group. Every row stays green, with no leg that cannot be accounted for. Small
     gaps are in N2.
10. **Budget.** The pilot measures 3.88 CPU-s per replicate (A-both 0.086, 0.104 and 0.157 s;
    D-both 0.756, 1.026 and 1.649 s; the C-invalid refit 0.104 s). That gives 3.45 CPU-h at
    3,200, plus 0.035 for the primary, which confirms the notes' 3.5 (budget 4.5).

## Findings

### Blocker

**B1. Node 1 barely shows on law RL, so the nested-composition claim can pass for the wrong
reason.** The fix changes the declaration: the law, the pilot, the sizing and possibly R.

Evidence:
- Share of `var_eff` held by the node terms (`vardecomp.py`). Here `t1` is
  `Q_1^d - psi`, `t2` is `alpha_1 (Q_2^d - Q_1^d)` and `t3` is the outcome residual:

  | estimand | `t1` | `t2` | `t3` | SE ratio with `t2` dropped |
  | --- | --- | --- | --- | --- |
  | `s11` | 0.006 | 0.003 | 0.992 | 0.999 |
  | `s00` | 0.005 | 0.011 | 0.984 | 0.994 |
  | `d` | 0.037 | 0.032 | 0.931 | 0.984 |
  | contrast | 0.000 | 0.009 | 0.991 | 0.996 |

  C-invalid's plug-in-only ratio of 0.017 says the same thing.
- The bias path is closed too. The outcome fits are correct, so by double robustness no bias
  cell reads a representer. Misspecifying the node-1 pseudo-outcome fit moves the plug-in by at
  most 0.16 SD at n = 4,000 (`d`, linear in `W`), and by 0.00 on the static regimens
  (`q1wrong.py`). So node-1 targeting cannot leave a visible bias.
- The node-1 representer does show, but only through the cumulative weight in `t3`. Every other
  node-1 element of Algorithm 1 is invisible to every gate:
  - the node-1 fluctuation;
  - the node-1 curve term;
  - feeding the targeted, rather than the untargeted, node-2 fit into node 1.

  These are what plan 5.4 means by "the nested composition".

Smallest fix:
- Raise the outcome's dependence on `L1` and `W`, and `L1`'s on `A1` and `W`. `g1`, `g2` and
  `c2` stay as they are, so the representers, the positivity and the dictionaries stay the same.
- Example (`retune.py 4 2 2.5 1.5`): `Y` logit `... + 4 L1 + 2 W ...` and `L1` logit
  `-0.3 + 2.5 A1 + 1.5 W`. This gives a `t2` share of 0.18-0.26 and a dropped-`t2` SE ratio of
  0.86-0.90 on every estimand (`s11` 0.860, `s00` 0.903, `d` 0.886, contrast 0.889). `s11` rises
  to 0.92, so check that the GLMs still converge per fold, or pick a nearby variant.
- Add a design-test witness: with `t2` dropped, every calibration estimand's SE ratio is at most
  0.90.
- Re-run the existing exactness tests (the node-2 GLM, the node-1 sieve error under 1e-6, the
  projections), re-pilot (about 1.3 CPU-h) and re-size.
- If the owner prefers to keep the law, plan 5.4 and the record must instead say that this
  study exercises the node-2 representer and the cumulative weight. Node-1 targeting and the
  node-1 curve term would then rest on the exact-law and parity instruments of 4.1-4.2 alone.

### Should-fix

**S1. The coverage leg is sized from the normal-theory centre, and D-both `s11`'s pilot coverage
would fail at R.** The fix restates the designed chance; a confirmation run may be wanted first.
This is the freeze-1 S2 case.

Evidence (`sizing_check.py`):
- D-both `s11` at n = 2,000 covers 1,117 of 1,200 draws, 0.9308. Its centre is 0.9457, so
  z = -2.27. The design test's consistency check admits it only just.
- At R = 3,200 the coverage leg passes on 0.9325-0.9731, so the pilot value itself fails.
- Read from the pilot's coverage, the row passes with probability 0.43, A-both `s11` with 0.89
  and D-both `d` with 0.87. The family reads **0.30**, against 0.968.
- The evidence points to a low block rather than a defect:
  - the independent rungs read 0.9417 at n = 1,000 and at 4,000 (z -0.03 and -0.70);
  - A-both `s11` on the same draws reads 0.9425 (z -1.51);
  - the empirical ratio on those draws, 0.956, sits well below the CV ratio, 0.982, so `SD-hat`
    ran high.

Smallest fix:
- Report both readings in the design test and pin 0.30.
- Either confirm D-both `s11` coverage on at least 2,000 fresh draws at n = 2,000 (about 0.6
  CPU-h for both arms), or declare it as the most likely single red together with its
  diagnosis.
- If B1 re-pilots, read this on the new pilot.

**S2. The owner note for direct rows is missing.** The fix changes the declaration's text.

Evidence: at R = 3,200 the D-both CV intervals are about 0.962 ± 0.005 (`d`), 0.973 ± 0.007
(contrast) and 0.982 ± 0.005 (`s11`). None can contain 1, so any D-both calibration red is a
defect suspect by rule. Plan 5.1 requires each declaration to say so and to name the diagnosis
that closes it. `riesz_regimen.py:48-62` does neither.

Smallest fix:
- Add the note to the driver docstring.
- Name the diagnosis: the paired A-both twin on the same draws, which is built in, and a
  shrinkage reading of the node representers.
- Record the second-order trend the pilot shows:
  - D-both `d` CV ratio 0.943, 0.962 and 0.974 at n = 1,000, 2,000 and 4,000;
  - D/A mean SE on the contrast 0.959, 0.977 and 0.987.

**S3. No cell reads a representer through bias.** The fix changes the declaration by adding
cells.

Evidence (`mutprobe.py`, fresh draws at n = 2,000, node-2 outcome without `L1`):

| arm | `s11` | `s00` | `d` | contrast | draws |
| --- | --- | --- | --- | --- | --- |
| D-Qwrong | +0.05 | -0.02 | -0.05 | +0.04 | 400 |
| A-Qwrong | +0.01 | +0.06 | -0.04 | -0.05 | 600 |
| both wrong (intercept-only mechanisms) | +0.20 | **-0.70** | **-0.46** | **+0.70** | 600 |

Values are bias in efficient SDs; the Monte Carlo SE is about 0.05.
- At the population, the both-wrong bias is -1.08 SD (`s00`) and +1.38 SD (`d`) at n = 4,000.
- The freeze-1 studies have this witness (`riesz-point`'s union arms). Here a node-2
  representer is read only through its SE.

Smallest fix:
- Add D-Qwrong and A-Qwrong (node-2 outcome GLM without `L1`) as `regimen_bias` positives.
- Add a both-wrong control at n = 4,000 on `s00`, `d` and the contrast, which must lie wholly
  outside 0.25.
- This adds about 3 CPU-h. Size both in the design test, as for `riesz-point`.

**S4. The plan and the driver text lag the code.** The fix touches the plan text and docstrings
only.

Smallest fix: apply the notes' corrections to plan 5.4, 5.7 and 6.4:
- `p = 9`, and "two levels" in the 6.4 condition text;
- the node-1 quasi-binomial piecewise cubic in place of "correct GLMs";
- the run at 3.5 CPU-h with a budget of 4.5;
- R = 3,200 as sized, no longer provisional;
- the four-study false-red chance of 8.5%.

In `riesz_regimen.py`'s arm table, change "correct GLMs" to "correct node-2 and mechanism GLMs;
node-1 fixed sieve, population error under 1e-6". The 5.7 per-400-draw cost also falls from 7.3
to about 0.43 CPU-h.

### Nits

- **N1.** The `oracle_condition` tolerance here is 4.5-6.8 SEs at 6.4M rows, not the 7.6-14 that
  the `sizing.oracle_condition` docstring states, because `phi_0` has kurtosis 4.5-8.9. The
  variance leg's false-fail chance is at most 7e-6 per row. The mean leg's 4-SE test gives
  6e-5 per row, about 5e-4 over the 7 rows. State this in the record.
- **N2.** `test_a_lost_draw_is_accounted_on_the_family_rule` never loses an n = 4,000 draw and
  asserts that exclusion. Add `ladder_n4000` to the lost groups.
  `test_removing_a_rule_leaves_its_family_unaccounted` asserts only that the leg sets differ.
  Assert that the fall-through reads the empirical-ratio clause, or that a leg cannot be
  accounted for.
- **N3.** The pending RieszCML comparison does not yet state its learners: the node-2 GLM, and
  the node-1 fit, where one cubic misses `s11` by under 1e-3 by the design test. Nor does it
  state the bounds or the paired tolerance. Write these into 5.6 before the local R run. Nothing
  gates on it.

## Remediation

These changes were folded into plan rev 9, with no new revision label, at cleverly-tmle `5ed1cb3c`
(the retuned law and the re-pilot) and `67a093b2` (D-Qwrong reported, no pending comparator).

| finding | resolution | where |
| --- | --- | --- |
| B1 node 1 barely shows | **Law RL retuned.** `L1` logit is `-0.3 + 2.5 A1 + 1.5 W`, `Y` logit `-1.5 + 0.6 A1 + 0.8 A2 + 4 L1 + 2 W - 0.4 A2 L1`; `g1`, `g2` and `c2` are unchanged. **Node-1 visibility.** Node 1's share of `var_eff` is 0.25-0.29, and its dropped-term SE ratio is 0.840-0.864, which the design-test witness requires to be at most 0.90. **Mutations.** A dropped node-1 term reads control-variate ratios of 0.82-0.85. On A-Qwrong, a skipped node-1 fluctuation or a node-1 target from node 2's untargeted fit moves the bias by -4.2, +2.3 and +4.4 SD. **Re-pilot and size.** The re-pilot used 1,200 draws per rung plus 2,000 fresh draws at n = 2,000. R = 3,200 gives pass probability 0.963 (2,800 gives 0.929). | plan 5.4 |
| S1 coverage leg against the pilot's coverage | **Most likely single red.** D-both `d` is declared it: ratio 0.964, normal-theory coverage 0.941, pass edge 0.9325. **Coverage family.** It reads 0.48 on the sizing draws and 0.82 on 2,000 fresh draws, where D-both `s11` covers 0.947. | plan 5.4, 5.7; driver |
| S2 owner note for direct rows | **Owner note.** The driver carries it, with the D-both intervals 0.969 ± 0.007, 0.964 ± 0.005 and 0.975 ± 0.007. **Diagnosis.** The paired A-both twin, and a shrinkage reading of the node representers. **Trend.** D-both `d` reads 0.960, 0.964 and 0.971. The D/A contrast SE reads 1.002, 0.979 and 0.987. | plan 5.4; driver |
| S3 no cell reads a representer through bias | **Bias positive.** A-Qwrong. **Control.** C-bothwrong at n = 4,000 on `s00`, `d` and the contrast, with pilot bias -4.15, -2.08 and +4.36 SD and power 1. **D-Qwrong** is a reporting cell (bias, coverage and SE ratio, no verdict), which departs from S3. Its standardized bias does not vanish: 0.34-0.44 SD on the contrast up to n = 4,000, the product of an order-1 outcome error and the representer's shrinkage. The study makes no outcome-misspecification robustness claim for the direct arm. 5.1 "What the arms show", 6.4's direct condition text ("both nuisances must be consistent") and the 7.1 docs row say the same. | plan 5.1, 5.4, 6.4, 7.1 |
| S4 plan text lags the code | **Dictionary.** `p = 9`, with the two levels of `L1`. The evidenced dimension in 1, 2.4, 6.4 and 7.1 now reads "two continuous columns with two levels (`p <= 51`), and one with two levels at regimen node 2 (`p = 9`)". The leg "one continuous column and four levels" had rested on this study alone and is dropped. **Node-1 fit.** It is a quasi-binomial sextic per side, with population error under 1e-6. **Size.** R = 3,200 is sized, no longer provisional. **Run.** About 7.5 CPU-h, including D-Qwrong's fits, against a budget of 9.4. Each further 400 draws adds about 0.94 CPU-h. **Totals.** 86 CPU-h estimated and 107 budgeted, 128 at most with the contingency. **False red.** About 9% across the four studies. | plan 1, 2.4, 5.1, 5.4, 5.7, 6.4, 7.1, 8.2 |
| N1 oracle-condition tolerance | **Kurtosis.** 14.9, 9.2 and 5.7, so the tolerance is 3.4, 4.4 and 5.9 SEs. **False fail.** About 1e-3 in all, included in the 0.963. | plan 5.4; driver |
| N2 lost-draw tests | **Fixed in study code.** The lost-draw test now loses an n = 4,000 draw. The rule-removal test asserts the fall-through to the empirical-ratio clause. | `test_riesz_regimen_design.py` |
| N3 RieszCML learners and tolerance | **Comparator.** No longer a pending reference in `riesz-point` or `riesz-regimen`. It joins in its own later change, which adds the reference with its runner, states the learners, bounds and paired tolerance, and regenerates both studies (about 11 + 7.5 CPU-h). | plan 5.1, 5.2, 5.4, 5.6, 5.7 |

## Repeat review

Reviewed 2026-11-30 at cleverly-tmle `67a093b2`. That is `5ed1cb3c` (the retuned law and the
re-pilot) plus `67a093b2` (D-Qwrong reported, no pending comparator), on `1c9b0202`. I read
`git diff 20e63ff9..67a093b2` over the regimen files. The plan text is being updated in
parallel, so I judged it against the regimen plan notes. The probes are new, in the same scratch
directory:
- `truths2.py` and `cells2.py`: the retuned law, re-derived with scipy `quad`;
- `rereview.py`: every sizing input rebuilt from the raw JSONL in `pilots/regimen2/`, with `L`
  regenerated from the seeds and 16 seeds offset from the test's;
- `dqlimit.py`: D-Qwrong's population limit at the fixed node-2 dictionary.

The design test passes: 42 passed.

### Verdict: queue

Every blocker and should-fix is closed. S4 is closed in code; the plan text follows the notes.
The new findings are nits, so by [process](../../guide/process.md#repeating-a-review) the loop
ends once they are folded in, with no further review.

### Remediation rows

| item | status | evidence |
| --- | --- | --- |
| B1 | confirmed | The law changes only the `L1` and `Y` rows (`L1`: `2.5 A1 + 1.5 W`; `Y`: `-1.5 ... + 4 L1 + 2 W`). `g1`, `g2` and `c2` are unchanged, so the representers and positivity are too (largest weight 10.2). My independent recompute matches to 8 digits: truths 0.87508386, 0.50369843, 0.62663510 and 0.37138543; efficient variances 0.29606794, 0.80910192, 0.42661574 and 1.05000193. With node 1's term dropped, the SE ratio at the law is 0.840, 0.864, 0.849 and 0.849, and the test requires at most 0.90. On the pilot, the fitted curve without node 1's term reads CV ratios of 0.816-0.854, and every 99% interval at R lies wholly below 0.93. On A-Qwrong at n = 4,000, a skipped node-1 fluctuation reads -4.15, +2.30 and +4.36 SD, and node 1 targeted toward node 2's untargeted fit reads the same (a first-order reading). Both fail the bias gate with power at least 0.99. The node-1 sieve is now a sextic per side, with population error under 1e-6 by the test. Node 1 now shows on both paths |
| S1 | confirmed | Both coverage readings are in the design test. I reproduce them from the raw JSONL: the pilot-coverage family is 0.474 on the sizing draws and 0.818 on 2,000 fresh draws at n = 2,000. Fresh D-both coverage is `s11` 0.947, `d` 0.9395 and contrast 0.951. The driver names D-both `d` as the most likely single red; its row passes with probability 0.978 |
| S2 | confirmed | The owner note is in `riesz_regimen.py`. It gives the intervals that cannot contain 1, the paired A-both twin and the shrinkage reading as the diagnosis, and the trend (D-both `d` 0.960, 0.964 and 0.971; D/A SE 1.002, 0.979 and 0.987), which the test pins |
| S3 | confirmed as decided | A-Qwrong is a `regimen_bias` positive (largest pilot \|b\| 0.057 SD). C-bothwrong at n = 4,000 reads -4.15 (`s00`), -2.08 (`d`) and +4.36 (contrast), with power 1. D-Qwrong is `reported` (role diagnostic, so no accounting and no verdict), and the record makes no direct-arm robustness claim. See N-b |
| S4 | code confirmed; plan per the notes | The driver's arm table, `CONFIGURATION` and the `p = 9` docstring are correct. The notes carry each plan correction, including 6.4's "two levels" |
| N1 | confirmed | The driver states 3.4, 4.4 and 5.9 SEs and about 1e-3 in all, and the designed chance includes it as 0.999 |
| N2 | confirmed | The synthetic run loses a draw of every group, `ladder_n4000` and `bothwrong_n4000` included, and every gated row is accounted. The removed-rule witness asserts that the fall-through reads the empirical clause |
| N3 | superseded | The record carries no comparator, as `riesz-point` does. RieszCML joins in its own later change, which regenerates the study |

### Pass probability and budget

Recomputed from the raw JSONL. The raw values match the committed CSV to 1e-9, and the
calibration rows read the 1,200 sizing draws.

| R | calibration family (16 seeds) | 36 bias positives | 3 controls | oracle condition | study |
| --- | --- | --- | --- | --- | --- |
| 2,800 | 0.931 | 1.000 | 1.000 | 0.999 | 0.930 |
| **3,200** | **0.964** | 1.000 | 1.000 | 0.999 | **0.963** |
| 3,600 | 0.985 | 1.000 | 1.000 | 0.999 | 0.984 |

- Per row at 3,200, A-both is 1.0 on all three. D-both reads 0.990 (`s11`), **0.978** (`d`)
  and 0.997 (contrast).
- The CV ratios are A-both 1.004, 1.002 and 1.001, and D-both 0.969, 0.964 and 0.975. Every
  positive's pilot bias is at most 0.057 SD.
- The seed SD is 2e-4, so the reported 0.963 is reproduced, and R = 3,200 is the right step.
- The four-study false-red chance is about 9%.
- Smallest cells at n = 1,000, per training fold:
  - `s00`: 163 uncensored node-2 followers (47 with `L1 = 1`, about 4 of them with `Y = 0`);
  - `s11`: 325 (30 with `L1 = 0`; 31 with `Y = 0` in all).
- Budget: 8.27 CPU-s per pilot replicate plus the separate C-invalid refit (0.16 s), so about
  7.5 CPU-h at 3,200, plus the primary. This matches the notes, with a budget of about 9.4.

### New findings

Blockers: none. Should-fix: none.

Nits:

- **N-a. An unsolved direct fit is kept, not withheld.** The test comment on pilot draw 685 says
  "an interval the run would withhold and account". The pilot row, however, holds an estimate
  and an inflated SE: D-both `s11` 0.0317 against A-both's 0.0161, with `solved = False`. The
  property driver neither reads nor records `solved`, so such a draw enters the n = 1,000 bias
  cells as it stands. At about 1 in 1,200 n = 1,000 draws, and none at the calibration rung, the
  effect on any verdict is negligible.
  Fix: correct the comment, and add `solved` to `ROW_COLUMNS` with a reported count per cell, or
  route unsolved draws to the failure accounting.
- **N-b. D-Qwrong's raw bias falls on three estimands, not on `d`.** On `d` the raw bias is
  -0.0016, -0.0023 and -0.0021 across the ladder (standardized -0.08, -0.16 and -0.20 SD).
  - The node-2 dictionary stays at `J = 4` at every rung. That leaves a population limit of
    -0.0014, because the cosine span misses the jump of `d`'s representer at `W = 0`. The limit
    reads -0.07, -0.09 and -0.13 SD, and its size is about the same whether the fluctuation is
    stage- or cumulative-weighted (`dqlimit.py`).
  - On `s11`, `s00` and the contrast the limit is under 0.04 SD. There the bias is
    finite-sample, and it falls as the record says.

  The cells are `reported`, so nothing gates. Fix: in the D-Qwrong text, say that `d`'s bias
  sits at the fixed-dictionary limit across the ladder, and limit "raw bias falling" to the
  contrast and the static means.
- **N-c. Sparse outcome cells at n = 1,000.**
  - About 7% of n = 1,000 draws have at most one `Y = 0` among the `s00` `L1 = 1` followers. In
    those draws some training fold has none, so the `L1` coefficient separates and only the
    1e-8 ridge holds it.
  - `s11`'s `L1 = 0` cell holds 30 followers per fold.
  - Every positive's pilot bias at n = 1,000 is at most 0.046 SD, so this is harmless.

  Fix: state it in the record, beside the follower counts.

### Repeat-review remediation

These were folded into plan rev 9, with no new revision label.

| nit | resolution | where |
| --- | --- | --- |
| N-a | Plan 5.4 now says that an unsolved direct fit is kept, not withheld, with its estimate and an inflated SE (draw 685: 0.0317, against 0.0161). The driver records `solved` and reports a count per cell. The test comment and `ROW_COLUMNS` are in study code. | plan 5.4; study code |
| N-b | The D-Qwrong text limits "raw bias falls" to the contrast and the static means (limit under 0.04 SD). It adds that `d` keeps a -0.0014 limit from the fixed `J = 4` node-2 dictionary, which is -0.13 SD at n = 4,000. | plan 5.4 |
| N-c | One line in 5.4: on about 7% of n = 1,000 draws, only the 1e-8 ridge holds the `s00` `L1 = 1` coefficient in some fold. The pilot bias stays at most 0.046 SD. | plan 5.4 |

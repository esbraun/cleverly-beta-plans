# X54 (k) design review 3: S-k `few-cluster-arm-means`, the review-2 fixes

Narrow repeat review. Fix commit cleverly-tmle `fbe60eab3` (`claude/project-thread-9wjk78`) for
B2, S5 and N8, and plan rev 2.6 (`plan.md` section 10, "Rev 2.6") for S4, against
`design-review-2.md`. Read-only, no fits. The design test passes
(`tests/unit/test_few_cluster_arm_means_design.py`, `-n 2`: 28 passed, 56 s). The working tree is
clean. The figures below come from the committed `few-cluster-floor-tmle` cells and two scratch
scripts (`/tmp/claude-0/-home-user/d6768e48-deb6-5aeb-8415-45262193202c/scratchpad/r3/c2.py`,
`c3.py`). Everything else in S-k was not re-reviewed.

## Verdict

**Queue as is.** Counts: blocker 0, should-fix 0, nit 4 (N9 to N12). The nits change no gate
and no cell, and can land with the registration.

## Fixes

| finding | resolved? | evidence |
| --- | --- | --- |
| B2: the agreement rule compared only coverage or the paired ratio | **yes** | `failing_conditions` reads the verdict's own conditions: G1 as `coverage_ci_lower >= coverage_floor` and G2 as `bias_equivalent`, the same terms `few_cluster_reference_verdicts` passes a positive on. For a control it reads `control_clauses`: fewer than two shown draws yields only `shown`, otherwise clause 1 and clause 2. `transfer_reading` holds a red only when `condition_agrees` holds for every failing condition. Bias is compared with SE √(1/R + 1/R_c). Clause 2 compares the paired positive's `shown_se_ratio` against the committed positive's, each SE taken from its own 99% interval. `shown` never agrees. A red that fails no condition raises. The counterpart (`Committed`) carries the committed bias and the positive's SE ratio. All 50 in-sample and fold-evaluated transfer cells have one at 6,000 draws. `transfer_owners` and the forecast pass the paired positive. The forecast asks for agreement on every condition of the row's role, which can only add defect suspects, and its four chance reds are unchanged. |
| B2 tests and mutation | **yes** | `test_each_failing_condition_is_compared` covers each case. A G2 red whose coverage agrees reads defect suspect (0.30 against 0.13) and is held at 0.27. A red failing both G1 and G2 needs agreement on both. A clause-2 red is compared on the SE ratio and a clause-1 red on the paired ratio. Fewer than two shown draws is never held, and a red failing nothing raises. The mutation sets `failing_conditions` to coverage or ratio only, and the test then shows the G2 red and the clause-2 red held. N11 notes one formula the test does not pin. |
| S4: plan text behind the code | **yes**, with residue | Rev 2.6 amends 1.4 ("unless it agrees ... on every condition that failed") and the 5.4 S-k row ("disagrees ... on a failing condition"). 5.2 now gives 3,000 primary replications, `ey1` J20 and the S5 reading. 5.4 states that S-j registers first and is the stacked counterpart. Section 10 records sizing from the anchor (R 6,000 each, 44.6 CPU-h). The residue is N9 and N10. |
| S5: primary red below the floor had no reading | **yes**, and the holding is right | `primary_owners(performance, arm_floor=F_m)` holds an arm-mean red at J20 below the registered $F_m$ under `X54-estimand-floor` as `below floor (finite-sample)`. That is S-a's reading of its own primary red (`floor.primary_owners`), remapped to S-k's owner. A red at or above $F_m$ has no owner, and neither does a contrast red at or above its shipped floor. `PILOT_PRIMARY_PREDICTIVE = 0.7648` is recorded and recomputed by the test. |
| N8: launcher owner text and untracked launchers | **yes** | The launchers were committed in `a0e5c0479`. Both READMEs and `regenerate.py` files name `X54-estimand-floor`. |

## Findings

### Power of the per-condition rule at R 6,000 (no finding)

- **Coverage drop of 0.02.** Take the true coverage of the `"auto"` fit as the committed truth
  minus 0.02, with the committed truth drawn from its Jeffreys posterior (`c2.py`, 200,000 draws
  per cell). A red is then held as chance with P(held | red) at most **0.078**, at the two J6
  in-sample cells (committed 0.919 and 0.920). Every other cell gives 0.000. At J6 a G1 red
  needs p̂ ≤ about 0.910, and agreement needs p̂ ≥ 0.919 − 0.012, so only the window
  [0.907, 0.910] is held, and there the true coverage of about 0.90 sits at G1's own floor.
  Review 2's figure of 0.038 is the plug-in value (committed coverage taken as truth). At a drop
  of 0.015 the J6 figure is 0.27, at 0.01 it is 0.53. Those drops leave the true coverage above
  0.90, so they are not G1 defects (review 2, N7).
- **Bias shift of 0.25 SD**, in either direction (`c3.py`). A G2 red appears with probability
  0.93 to 0.98 and is held with probability **0.000** at every cell. The rule is stricter than
  that shift requires. At R 6,000 a G2 red needs |b̂| > 0.25 − 0.033 = 0.217, while agreement
  needs |b̂ − b_c| ≤ 2.576·√(2/6000) = 0.047 and the largest committed bias is 0.162. So no
  G2 red at R 6,000 can be held as chance, whatever the shift. Under no defect, G2 passes with
  about 1.0 at every committed bias (review 2), so this adds no false-red risk.
- **Clause 2.** A clause-2 red needs the positive's SE-ratio upper end above 1.20, so a point
  estimate of about 1.17 or more. The committed SE ratios are 0.85 to 1.02, with a two-sample
  half-width of about 0.035. No clause-2 red can be held either.
- **Clause 1.** The code path is unchanged from B1. A ratio rise of 0.02 is held with at most
  0.026 (review 2).
- **Fewer than two shown draws** is never held, by construction and by test.

### Nits

- **N9 (plan 5.5):** 5.5 still lists `X54-estimand-floor`'s readings as "the same four readings"
  plus `control unpowered by law`, and says "Any other red at or above the floor is not held".
  It does not name `finite-sample (plug-in sizing)`, the chance reading that 1.4 and 5.4 now give
  an agreeing transfer red under that owner (`transfer_reading` returns `RED_OWNER`,
  `CHANCE_READING`). Add it to 5.5 in one clause. This is document only, and 1.4 already
  declares the reading.
- **N10 (rev 2.6 text):** In the section-10 row, "held as chance at most 0.038" is the plug-in
  figure. With the committed cell's sampling error integrated it is 0.078, at J6 only. The row
  also lists the compared conditions without "fewer than two shown draws never agrees" or the
  bias SE √(1/R + 1/R_c). Also, 5.2 does not record the primary's predictive G1 of 0.765 beside
  the pick, as S5 asked; only the code records it. Document only.
- **N11 (test):** The G2 witness differences (0.03 held, 0.17 not) both fall on the same side of
  the one-sample half-width √(1/R)·2.576 = 0.033 and the two-sample 0.047. A mutation that drops
  the 1/R_c term would pass. One assertion at a difference of 0.04 (held) pins the form. The
  clause-2 witness has the same gap with respect to the committed SE term.
- **N12 (S5 test):** The "mutation" in `test_a_primary_red_below_the_arm_mean_floor_is_held`
  passes `arm_floor=shipped` as an argument rather than mutating `read_floor`'s branch. A
  monkeypatched `study.CONTRASTS` containing the arm mean would test the branch itself.
  Optional.

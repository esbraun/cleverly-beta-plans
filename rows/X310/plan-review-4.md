# Plan review 4 of rev 4 (plans commit c1cde5f7)

Narrow repeat review. Scope: the remediation of plan review 3 (`rows/X310/plan-review-3.md`, its
table "Remediation (plan rev 4)") and what those fixes touched, read from
`git diff 7f2e9e4e c1cde5f7 -- rows/X310/plan.md`. Code claims checked against cleverly-tmle
`fbfcb136`. Unchanged work is not re-reviewed. Section 5.2 is judged on definitions and soundness
only, since rev 5 sets its R and CPU-hours.

## Status of review 3 findings

| finding | status | note |
| --- | --- | --- |
| M1 | fixed, with m2 below | noise at `r_10_hat + delta`; A/A blow-up pass control (k10 s1 against k10 s0) |
| M2 | partly fixed: see **M2** below | method named, margin 0.005, sized at the pilot's upper rate; the bound as built is not a 99% bound |
| M3 | partly fixed: see **M1** below | the partition is now disjoint and covers non-deciding arms, but "No defect" no longer requires G1 on k2 |
| M4 | fixed | ceiling dropped; share declared part of the effect, reported per K and per draw |
| m1 | fixed | `tests/discrete_law_longitudinal_ipsi.py`: `PLANS["double"]`/`["natural"]` at `:77-88`, `TRUTH` at `:255`, `functional_binary` at `:120`; imports the same law as `binary` (`:48`) |
| m2 | fixed, with m4 below | |
| m3 | wrong, from review 3's own error: see m1 below | |
| m4 | fixed, with m5 below | |
| m5 | fixed; the "R beyond budget" fallback is still missing (m6) | |
| m6 | fixed | |
| m7 | fixed | |
| m8 | fixed | `src/cleverly/estimators/tmle.py:2451` is `treatment_probabilities`; `:4066` is `with_known_mechanism` |

## Blockers

None.

## Majors

**M1. "No defect" extends rows to two-fold fits at n = 500 without G1 passing on k2.**

Evidence.
- Rev 3, section 1: "No defect at two folds (G0, G-r, G-shift and G1 pass on both arms)".
- Rev 4, section 1: "No defect (every K gate and G0 pass on every deciding arm)". The K gates are
  "G-r, its robust twin, the blow-up clause, G-shift and G1-relative". 5.2 now says G1 is
  "Reported in every branch", so it gates nothing.
- G0 is "G1 below on the k10 arm" (5.2). G1-relative bounds the ratio of the k2 SE ratio to the
  k10 SE ratio to [0.93, 1.07]. Both bands can pass while the k2 SE ratio fails G1's own band.
  For example, the k10 SE ratio is 0.955 with interval [0.935, 0.975], and the ratio of ratios is
  0.965 with interval [0.94, 0.99]. The k2 SE ratio is then about 0.92, with an interval reaching
  about 0.90. A low k10 ratio at n = 500 is the expected finite-sample case.
- In that state the outcome is "No defect". The rows then extend to `single_split_folds >= 2`,
  with limits that name n = 500. They extend onto a k2 cell that is red under the `guide/studies.md`
  "Red cells" clauses that G1 declares. G1-relative compares SE ratios only, so a k2 coverage
  shortfall is not gated anywhere in that branch.
- Review 3 M3 proposed dropping G1 on k2 only for the n-defect branch, where G0 has already
  failed. It did not propose dropping it from "No defect".

Fix. In section 1, "No defect" requires every K gate, G0, and G1 on every k2 and k5 cell of every
deciding arm. Assign the remaining state, where the K gates and G0 pass but G1 fails on a k2 or k5
cell. Either treat it like the n-defect branch (rows at their own registered n, no n = 500 claim,
the red-cell rule), or call it a K defect if the diagnosis attributes the miss to split noise. 5.2's
G1 bullet then says it gates in "No defect" and is reported in the other branches.

**M2. The blow-up clause's "99% upper bound" lets a clause defect pass far more often than 1%.**

Evidence.
- 5.2: "an exact test on the discordant pairs (conditional binomial, McNemar-type); pass when the
  99% upper bound of the rate difference, from the exact interval of the discordant split
  converted with the discordant count, is at most 0.005". That is, the bound is `(D/R)(2U - 1)`,
  where U is the exact upper limit of `b/D`. The plug-in `D/R` for the discordance rate
  `pi_D = pi_b + pi_c` carries no uncertainty. A draw with few discordant pairs by chance gives a
  small bound.
- A simulation (20,000 replicates, Clopper-Pearson one-sided 99% U, `.venv` with scipy, seed 1)
  of P(pass) at a true difference of exactly the 0.005 margin, which should be at most 0.01:
  - R = 3,000, `pi_b = 0.0075`, `pi_c = 0.0025`: 0.027.
  - R = 3,000, `pi_b = 0.006`, `pi_c = 0.001`: 0.13.
  - R = 5,000, `pi_b = 0.0055`, `pi_c = 0.0005`: 0.23.
- The worst region (k2 blows up and k10 almost never does) is the K defect the clause exists to
  catch. The can-fail control at 1% of pseudo-splits at 8 SE sits at about twice the margin. It
  has high power whatever the bound's level, so it cannot expose this defect.

Fix.
- Use an interval for the paired difference `pi_b - pi_c` that is valid unconditionally. Examples
  are Tango's score interval, Newcombe's paired hybrid score interval, or an exact unconditional
  bound (one-sided, 99%).
- Add to the design test a level check. Compute P(pass) at a true difference equal to the margin
  over a grid of `pi_c` from 0 to the pilot's upper k10 rate, at the declared R. It must be at
  most 0.01, or the declared level.

## Minors

**m1. Point repeated keys: review 3 m3 was wrong, and rev 4 adopted the error.** Rev 4, section 1:
"repeated point keys ... combine by the mean (`src/cleverly/estimators/tmle.py:1338`), so they take
`OUTER_FOLDS` and a new `mean_repeats` option read at-least with no parity clause". Line 1338 is in
the `learned_rule` parameter's paragraph (`:1325-1338`): only a learned-rule fit reports the mean.
Every other point fit takes the median. `tmle.py:9252-9253`: "``aggregate`` is ``"mean"`` on a
learned-rule fit ... and ``"median"`` on every other fit". `_combine_repeats` returns
`median_estimates(per_repeat)` (`:5828`) except for the learned-rule value (`:5829`). The
estimands in scope (ATE and the like) are medians, so the odd-repeats clause of `REPEATS`
(`_support.py:1108-1109`) applies to them as it does to sequential keys. Fix: point repeated keys
take `OUTER_FOLDS` (exact) and `REPEATS` (at least, odd), and `mean_repeats` is dropped. If a
learned-rule repeated row exists in the rev 5 enumeration, give it its own at-least reading with no
parity clause there.

**m2. Which `r_10_hat` the controls use.** "r_10_hat the arm's measured r_10" can mean the
pilot's estimate or the control draws' own k10 s0/s1 variance. The pilot's estimate at R = 300
carries enough error to move the gated difference off delta. Declare that the controls fit k10 s1
on their own draws and inject at that draw set's measured `r_10` (review 3 M1's preferred form).

**m3. Partition loose ends.**
- "K defect" requires "the split-noise mechanism diagnosed rather than a design bug". The state
  where a K gate fails from a design bug has no branch. Say it is fixed within the row and rerun
  under a new declaration.
- When an adaptive arm does not decide, the limits should name it (review 3 M3's suggestion).
- "Undetermined" cannot occur while every estimator has a correctly specified arm. Keep it, but
  note this.
- "k5 and r11 arms must pass the K gates (r11 against k10)": r11 has one fit per draw (Fits per
  draw), so neither r nor rr is defined for it. Say which K gates r11 takes (blow-up, G-shift,
  G1-relative, plus G1), or add a second r11 split.

**m4. Rate rule B omits the inverse-weight factor.** The doubly robust remainder is
`||(g_hat - g)/g_hat|| x ||Q_hat - Q||`. For a regimen, the factor is the cumulative inverse of the
treatment-and-censoring probability. Bounding with the unweighted g RMSE understates the remainder
by about 1/g. That is up to about 5x at cumulative probabilities near 0.2 on the `always` regimen.
For `IPSI`, the relevant error is that of the tilt ratio `q/g`, not of an inverse propensity.
Define B with the weighted error (the RMSE of `(g_hat - g)/g_hat` for the cumulative factor, and
of the tilted ratio for `IPSI`). The pilot reports the raw ingredients, so this does not limit the
pilot if item 5 keeps the per-node predictions (see m7).

**m5. rr heterogeneity check has no consequence.** The design test checks that `rr_2 - rr_10` is
about 0 under the pilot's per-draw variance spread. Declare the tolerance, and what happens on a
miss: for example, rr is reported only and G-r alone gates.

**m6. The blow-up sizing still has no budget fallback.** Review 3 M2's last bullet was not adopted.
At the pilot's 95% upper rate with zero events in 300 pairs (about 0.01), passing at a zero
difference needs R of about 4,000 per estimator x arm. Declare now that if that R exceeds budget,
the clause becomes a reported reading backed by the robust twin. The pilot can also tighten the
baseline by pooling every k10 split (s0, s1) in its rate estimate.

**m7. The pilot's saved output.** Rev 5's whole-family simulation needs per-draw, per-fit records.
That simulation covers the bootstrap of the maximum over estimands, the rr heterogeneity check,
G1-relative's dispersion and M2's level check. Item 7 saves only the standardized k2 deviations.
State that the pilot saves one row per draw x fit x estimand (seed, K, split, psi, SE, truth,
nuisance RMSEs), so rev 5 can resimulate from it. Also report the k2 and k5 SE ratios beside item
1's k10 ratio.

## 5.1 buildability

Unchanged from review 3, apart from the pilot's added outputs (discordant counts, per-draw IPSI
shares, the rr construction). They can be built at `fbfcb136`. M1 and M2 concern the gated
study's outcome rule and one gate's interval. Neither changes what the pilot fits, so neither
blocks the pilot. m7 is the one pilot-side addition.

## Verdict

revise

## Remediation (plan rev 5)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| M1 | yes | 1 partition | no defect needs G1 on k2 and k5; G1 failing there with K gates passing goes to the n-defect branch |
| M2 | yes | 5.2 blow-up clause | Newcombe paired score interval (method 10); level check at the margin in the design test; fallback to reported if its R exceeds 1.5x the others' (m6) |
| m1 | yes | 1 scope bullets | `mean_repeats` dropped; point repeated keys take `OUTER_FOLDS` and odd `REPEATS`; learned-rule mean value handled in the rev 6 enumeration |
| m2 | yes | 5.2 controls | controls inject at their own draw set's r_10 |
| m3 | yes | 1 partition, 5.2 outcome | design-bug branch; off-rate arm named in limits; undetermined noted; r11 gates listed |
| m4 | yes | 5 rate reading | weighted errors (inverse cumulative factor; tilted ratio for IPSI) |
| m5 | yes | 5.1 rr_K | tolerance 0.005; on a miss rr is reported only |
| m6 | yes | 5.1 item 4, 5.2 blow-up clause | baseline pooled over k10 s0 and s1; reported-only fallback |
| m7 | yes | 5.1 | one record per draw x fit x estimand; k2 and k5 SE ratios reported |

# X6 plan review 3 (rev 3)

Reviewer: adversarial statistical review, 2026-11-13. Plan read: `rows/X6/plan.md` rev 3 (commit
`23126a6`, "Rev 3 changes" table, 2.1.4, 3.1, 4.1, 5.1, 5.2, 5.4, 6, 8) and
`exploratory/rev3_sizing.py` / `.out`. I reran `rev3_sizing.py` unchanged, with one thread per
library. It exited 0 in about 35 minutes. The new checks are in `exploratory/review3/`: `harm_oc.py` / `.out` give the
operating characteristic of both clauses, and `width_matched.py` / `.out` compare S with a
width-matched IC inflation on the first review's 193 draws. Accepted items are not re-raised.

## 1. Review 2's findings

| finding | status | note |
| --- | --- | --- |
| N1.1 (predictions treated as exact) | **resolved** | The sizing is now predictive: the registered IC ratio's Monte Carlo SD, S/IC's SD, coverage pooled over 1,637 draws with its SE, and a law-to-law SD L. It shows that rev 2's rule cannot be sized (0.46 at R = 14,400, 0.83 at 50,000 even with L = 0). Replacing the rule rather than buying replications is the right response. The new rule has its own gap (N5) |
| N1.2 (pilot resizing) | **resolved** | R = 3,600 by the at-target branch (row 0.99923, 36 rows 0.973), pilot extension below 0.90, cap 7,200. The two over-width rows that will trigger an extension are pre-diagnosed (the upward bias of a maximum, 2.1.6), which the guide's "diagnose a confirmed departure before the declaration" allows |
| N1.3 (selective coverage) | **resolved** | Pooled coverage at treated cause 2 is S 0.927 against IC 0.898. "Repairs treated cause 2" and the 0.986 are withdrawn |
| N1.4 (IC's rows at the declared R) | **resolved** | Recomputed at 3,600 and stated as readings, not gates |
| N1.5 (regeneration sizes) | **resolved** | `both_rd` under S passes with 0.999 at 7,586 (checked: predicted 1.008). Every other regenerated row, and every row of 5.4, takes the primary rule |
| N2 (V6 budget, cloud) | **resolved** | 60 s and 3.2 GB per fit at 4,000, and 9 s at 1,000 from the registered average. Shards of 900 fits (15 CPU-h), `--jobs` = min(cores, ⌊RAM/3.5 GB⌋). Arithmetic checked: 27 + 4 + 6 + 60 + 11 + 25 ≈ 133 CPU-h, and about 265 at the 7,200 cap. The largest single job is V1, V2 or V7 at the cap (7,200 × 9 s ≈ 18 CPU-h, about 4.5 h on 4 cores), well under 24 h |
| N3 (fallback floors) | **resolved** | Each floor comes from the default's rows, and both paths are declared. r*_prim is read from the primary rows only, so a first-quartile red cannot cap a passing gated row. r*_cal applies only if the share floor falls. V7 enters r*. Rule 2 reads the six fresh cells without the base. `MEASURED_N` reads V3's primary rows |
| N4 (S on derived estimates) | **resolved** | Σ̂_pv = Cov_n(F̂) + Σ_a P_n Σ_u Ŝ(u⁻) Ŝ_c π̂ ŵ² V_a(u) is the matrix form of 2.1.3. Its cross-arm martingale block is zero, its plug-in block is not (correct), and V_a is a multinomial covariance, so Σ̂_pv is positive semidefinite. RD, log-RR and RMST gradients are correct. `contrast()` and `ratio()` read g⊤Σ̂_pv g with the switch on the derived curve's own `variance_rel_sd`, consistent with the per-estimate rule. A contrast of `"switched"` inputs without a covariance refuses. T-a12 (off-diagonal mutation), T-a13 (IC-only mutation) and T-a14 can each fail. No finding |
| m1 (V7) | **resolved** | The halving reads the cause-1 targets at the median and upper quartile. The non-null witness is the plug-in bias above 0.2 SD, or else V7 is reported |
| m2 (grid coefficient) | **resolved** | Conditions on no death of any cause (S(t)). T-e1's law has large jumps |
| m3 (RMTL window) | **resolved** | `supported` only from the measured share (about 0.75) to 0.85 |
| m4, m5, m6, m7 | **resolved** | 5.4 takes the primary rule and the family rule. The regenerated early rows describe only. 5.5 names the at-target branch. The provenance of 0.125 is stated, section 6 is rewritten, and 8.2 is reconciled |

## 2. The rerun

`rev3_sizing.py` reproduces `rev3_sizing.out` exactly (fixed seed): the pooled coverages, the
predicted ratios, (1) to (7). `diff` against the committed output is empty. Script review:

- (2) covers only the first-quartile rows, but the harm clause also reads the median and upper
  quartile rows. Their predicted S ratios are at most 1.031, so at 3,600 they add a false-fire
  probability that is negligible against (2)'s figures. No finding.
- (4) builds the PV × 1.3 mutation as √1.3 times the mean max/IC, which slightly overstates the
  mutated ratios. At 1.13 to 1.18 against a detection point near 1.12 (below), it fires anyway. No
  finding, but it is a gross mutation (N5).
- (3)'s paired SE √(gain/R) is right, because S ≥ IC per draw makes the discordance one-sided.

## 3. The restated ship rule

**Is the harm clause a weakened gate? Not against the library's standards, but it detects only
gross over-width.** The rows that carry `supported` claims are still judged by the absolute rules
on the default's rows, unchanged. The ship rule only decides which variance is reported. Since
S ≥ IC per draw at the same centre, the only way S can be worse is over-width, so a harm clause on
over-width is the right shape. As a test, though, "the 99% interval lies entirely above 1.07"
fires, at R = 3,600, with probability 0.04 at a true SE ratio of 1.08, 0.15 at 1.09, 0.40 at 1.10
and 0.89 at 1.12 (`harm_oc.out`). In rev3_sizing (2) at L = 0.015, about half the truths put some S
row above 1.07. Of those, the harm clause still ships S with probability about 0.87 (0.932 overall
= 0.496 × 0.998 + 0.504 × x). The plan's sentence "the shortfall comes from truths in which some
held-out S row lies above 1.07, where not shipping is the right outcome" is true, but it hides that
the clause mostly does not achieve that outcome. Its witness, PV × 1.3, gives SE ratios of 1.13 to
1.18, where any test fires.

**Can the benefit clause fail as claimed? Only against the mutation it names.** "A switch that
never fires" makes every paired difference zero, so it fails with certainty, as claimed. But the
clause passes any variance that is larger than IC's at a row where IC under-covers. A blanket IC × 1.02
passes it at treated cause 2 alone with probability 0.99, and IC × 1.03 with 1.000 (`harm_oc.out`).

### Major

#### N5. The ship rule cannot tell S from a blanket inflation of the IC SE

Together, the two clauses ship any interval that is wider than IC where IC under-covers (benefit)
and less than about 9% too wide everywhere (harm). A fixed IC × 1.05 meets both. The plan's case for
S over simpler choices (2.1.2, 2.1.4) is that PV's SE "moves with the estimate" (corr 0.86 against
0.47) and varies half as much per draw. That is per-draw information, which neither clause reads. On
the first review's 193 draws, S and a width-matched IC (IC × k, with k S's mean SE over IC's in each
row) cover the same at every first-quartile target: treated cause 2 0.917 / 0.917, RD cause 2 0.953 /
0.953, treated cause 1 0.969 / 0.959 (`width_matched.out`). The sample is small, so this is
indicative, but nothing in the declared study would show the difference. This is a gate that can
pass for a reason other than the one claimed: S could ship on width alone. Because S ≥ IC, it does
not lead to a wrong `supported` label. So it is a major, not a blocker.

**Fix (declare before the run).**

1. Add the control "IC × k_row" on the same fits, where k_row is S's mean SE over IC's mean SE in
   that row. This is a width-matched inflation with no per-draw information. Restate the benefit
   clause as a paired comparison: at one first-quartile row at least, S's coverage-error gain over
   IC × k_row has its paired 99% interval above 0. Alternatively, keep the current clause and add
   this as a declared reading that 8.1 hands Eric. If the comparison is null, Eric chooses between
   IC and an S that buys coverage only through width, and should see that.
2. State the harm clause's operating characteristic in 5.1 and 8.1: detection near 1.10 to 1.12 at
   3,600, and P(ship | some S row truly above 1.07) about 0.87 at L = 0.015. Either accept it with
   that number in front of Eric, or tighten it. One tighter form: harm fires when S's point SE ratio
   exceeds 1.07 at a row where IC's does not, with its false-fire probability for correct code
   computed as in (2). Add a mutation near the band, for example PV × 1.15 (S ratios about 1.07 to
   1.10), with its firing probability stated.

### Minor

- **m8 (roadmap of (a)).** Rule 2 is predicted not to fall on either path. So when part (a) leaves the
  X6 table, t = 0.46 stays experimental, and the remaining one-sided miss (skewness, which no variance
  estimator removes) has no recorded home. Say in section 6 where it goes: (d)'s BCa reading within
  this row, or a red-cell owner row if it stays unresolved.

### Checks that pass (no finding)

- **The switch and 0.125:** as in review 2, §2. Rev 3 now states the provenance.
- **The first-quartile red-cell reading on the S path:** a designed over-width red goes to Eric and
  never becomes an automatic owner row. That is consistent with `guide/studies.md`, because the first
  quartile is not a gate.
- **Budget and shards** (N2 above), and **the PV covariance and the S-on-contrast rule** (N4 above).
- **Part (c)'s rev 3 changes** (m3, m4).

Part (a)'s code, including the PV covariance and T-a1 to T-a14, may proceed. The
`continuous-survival-variance` declaration waits for N5. Every other part is unaffected.

Verdict: amend then implement

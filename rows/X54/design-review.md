# X54 (j), (k) design review: S-j, S-k, S-k2 before the runs

Declaration commit cleverly-tmle `43bd0051f` (`claude/project-thread-9wjk78`, clean tree), against
plan rev 2.5, `guide/studies.md` and `guide/science.md`. This was a read-only review. The three
design tests pass (43 passed, `-n 4`). The evidence comes from the committed pilot tables, S-a's
and S-b's committed 4,000- to 6,000-draw cells, and the analysis scripts kept under
`/tmp/claude-0/x54-design/` (`a1.py`, `a2.py`, `a4.py`, `a6.py`, `a8.py`).

**Probe denied.** A fresh-draw probe was planned: 3,000 draws at equal10 J7 and unequal_informative J7, comparing in-sample TMLE with
`"auto"`, `1e-9` and `(0.01, 0.99)` against the known fit, plus 2,000 draws at equal10 J20. The
permission check denied it. I did not retry it. Only a 40-draw smoke of that script ran: all three bounds gave identical coverage there. The
transfer and J20 questions are answered instead from paired readings on the committed pilot draws
and from S-a's committed cells of the same law, J and fit. Those readings are strong enough
for the verdicts below. Run the probe if the row wants a fresh-draw confirmation.

## Verdicts

| study | verdict |
| --- | --- |
| S-j `few-cluster-floor-stacked` | **queue as is** (one optional nit) |
| S-k `few-cluster-arm-means` | **queue after fixes**: one blocker (B1), three should-fix (S1 to S3) |
| S-k2 `few-cluster-arm-means-cross-fitted-ltmle` | **queue as is** |

Counts: blocker 1, should-fix 3, nit 3.

## Gated cell families

Pass probabilities are plug-in G1 × G2 × control unless stated. "Pilot" uses the 400-draw pilot
cells. "Committed" uses S-a/S-b cells of the same law, J and fit at 4,000 to 6,000 draws, where
such cells exist.

| study / family | R | pass probability | control power (min) | smallest cell |
| --- | --- | --- | --- | --- |
| S-j positives + controls, J ≥ 10 (45 cells incl. fixed-bounds positives) | 4,000 | pilot 0.965 (predictive 0.265); 0.998 at 6,000. Committed S-a stacked cells at J ≥ 10 read 0.935 to 0.961, G1 ≈ 1 | 0.999 (d5 estimated J10: clause 2 upper end 1.153 projected vs 1.20) | J4, V = 4, 3 training clusters (~30 rows), d5 GLM 6 parameters: availability reds held below the floor |
| S-j fixed-bounds positives (G1, G2) | 4,000 | inside the row above; lowest J ≥ 10 cell 0.935 | n/a (control reported) | as above |
| S-j (C) clause (i)/(ii) | 2,000 | admissibility 1.0, discordance 0.7% (`pilot-candidates.csv`) | n/a | J10 (2 clusters per fold) |
| S-j primary d5 estimated J10 | 1,000 | pilot coverage 0.9625: G1 1.000, predictive 0.997; S-a 6,000-draw cell 0.956 | n/a | 100 rows |
| S-k in-sample arm means | 6,000 | pilot, per count: J10 0.416, J15 0.998, J20 0.088, J30 0.993, J39 1.0 | arm-mean laws 1.0 from J6 (ratios 0.54 to 0.55) | J6, 60 rows |
| S-k stacked arm means | 5,600 | J10 0.028, J15 1.0, J20 0.213, J30 0.952, J39 1.0 | 0.906 at J6, 1.0 from J9 (ratios 0.54 to 0.65) | J4, V = 4 |
| S-k fold-evaluated arm means | 6,000 | J10 1.0, J15 1.0, J20 0.503, J30 1.0, J39 1.0 | 1.0 (ratios ≤ 0.61) | J8 |
| S-k DR-TMLE arm means | 4,800 | J10 0.985, J15 0.987, J20 0.589 (0.747 at 6,000), J30 0.966 | 1.0 (≤ 0.61) | J8 |
| S-k in-sample LTMLE arm means | 4,400 | J10 0.621, J20 0.123 (0.256 at 6,000), J30 0.959, J39 1.0; J11 to J19 between 0.0 and 1.0, non-monotone | 1.0 (≤ 0.55) | J6 |
| S-k transfer: in-sample estimated ATE | 6,000 | pilot 0.004; **committed 0.993** (`a8.py`) | in the product | J6 |
| S-k transfer: fold-evaluated estimated ATE | 6,000 | pilot 0.857; **committed 0.648**: J8 control clause 1 at 0.649 | **0.649 at J8** (B1) | J8 |
| S-k transfer: stacked estimated ATE (J ≥ shipped 10) | 5,600 | committed 1.0 | 1.0 | J10 |
| S-k hard cell (in-sample LTMLE never, unequal_informative J10) | 4,400 | pilot 0.915: G1 0.80; S-a 4,000-draw cell 0.9305: G1 ≈ 1.0 | n/a | J10 |
| S-k primary in-sample known ey1 equal10_arms J39 | 1,000 | plug-in 0.952, **predictive 0.80** (S2) | n/a | 390 rows |
| S-k2 regimen means | 6,000 | from J14: 0.828; from J15: 0.900; from J20 or J30: 0.920 | clause 1 at J ≥ 10: upper ends 0.62 to 0.72 at 400 draws → 1.0; predicted red only at unequal40 J4 | J4 × 40 rows |
| S-k2 primary always equal40 J10 | 1,000 | 0.952 (pilot 0.9375); S-b contrast cell 0.9365 | n/a | 400 rows |

Across all cells, the run's chance of at least one false red is not a useful single number. Each study's
floor rule turns a red into a higher floor, never into a failed study. The figures that matter are the
per-count rows above and B1's 0.35 chance of a red that the plan says to read as a defect.

## Check results

1. **Law.** Arm-mean truths recomputed independently by a 400,001-point trapezoid on [-14, 14]:
   equal10 ey1 0.5181146931 (study 0.5181146931, diff 6e-12), equal10_arms ey1 0.5361022958 and
   ey0 0.4638977042 (diff 6e-12). Gauss–Hermite (160 nodes) agrees on the narrow-scale arms to
   3e-13 (`unequal_arms`, `unequal_informative`). The estimand is the row-weighted arm mean,
   which is what a clustered TMLE targets (`clustered_unequal_laws.py:215-239`). Positivity: the
   propensity is `expit(0.3 W1 + 0.6 W2)`, linear predictor SD 0.67, empirical range [0.062,
   0.951] (plan 1.1). Rows are adequate at every rung. The smallest cells (J4 stacked d5) are
   where the predicted availability reds sit, and those reds are held below the floor.
2. **Controls.** On the arm-mean laws the paired IID/cluster ratio reads 0.53 to 0.65 (S-k) and
   0.62 to 0.72 (S-k2, J ≥ 10). Clause 1 power is 1.0 at every count from J9, and at least 0.906
   everywhere. On the ATE laws clause 1 is reported, as declared (`control unpowered by law`). Exception: B1.
3. **Ladder.** No finding. J4 stacked and J6 in-sample are small, and their reds are declared below the floor.
4. **Pass probability.** See the table. Findings S1 and B1.
5. **Something to measure.** The arm-mean laws give each arm a cluster effect, so the controls can
   show their failure. The in-sample transfer check measures almost nothing specific to `"auto"`.
   On the pilot draws the estimated-at-`"auto"` ATE and the known fit differ by +0.002 SD (SD
   0.087) with SE ratio 1.006 at equal10 J7 (`a1.py`), so the check is in effect a replicate of
   S-a's cell. That is acceptable for "the shipped floor holds at the default bounds", but say so
   on the evidence page.
6. **Comparator.** None is declared. That is acceptable: no pinned R package cross-fits with cluster sums, and
   CLAUDE.md says a missing comparator never blocks.
7. **Declaration.** Publication policy `reporting` is declared in all three `StudyRecord`s, and the red readings
   are declared (`_PILOT_REDS`). The transfer-check `defect suspect` reading has no declared diagnosis
   procedure. That gap is part of B1.

## Findings

### B1 (blocker, S-k): the fold-evaluated transfer control at J8 is a coin flip, and its red withdraws the shipped floor 8

- S-a's committed cell `tmle_fold_evaluated_estimated__equal10__j8__iid_t_control` (6,000 draws)
  reads a paired ratio of 0.7894 with a 99% upper end of 0.7986. Clause 1 passed by 0.0014. At S-k's R of 6,000
  on the same law, J and fit, clause 1 passes with probability **0.649** (`a8.py`). J9 passes with 0.998 and J10 with 1.0.
  The S-k pilot reads 0.7846 at J8 and 0.788 at J9, which is consistent.
- `transfer_owners` (`few_cluster_arm_means_properties.py:315-337`) returns `None` (defect
  suspect) for any red at or above the shipped floor (line 331). Plan 5.4's S-k transfer row then returns
  `CLUSTER_INTERVAL_FLOORS["tmle_fold_evaluated"]` to 10 when no defect is found. So about 35% of
  runs withdraw floor 8 on a re-measurement that cannot be told apart from the cell that registered it.
  `"auto"` is not involved: on the same draws it moves the estimate by 0.002 SD and the SE by
  0.6%. Reading the red as chance after the run would be a change of reading after the result.
- The same gap applies to every transfer red. Nothing is declared that separates "the floor fails
  at `"auto"`" from "the floor was registered at its own margin".
- **Smallest fix:** declare that a transfer-check red at or above the shipped floor is held as
  chance at the registered margin, under `X54-estimand-floor`, when it agrees with S-a's committed cell of the same name by
  the two-sample 99% interval of the difference holding 0. That is the mechanism S-j
  (`agrees_with_committed`) and the hard cell (plan 5.5) already use. Only a red that disagrees is a defect suspect,
  which then triggers that 5.4 row. Wire it in `transfer_owners` with a constructed-summary test and
  a mutation that drops the agreement check. Relabel the four `DEFECT_SUSPECT` pilot reds
  (`few_cluster_arm_means.py`, `_PILOT_REDS`) with the readings the new rule gives.
- **Changes the declaration:** yes (plan 5.4 S-k transfer row, `transfer_owners`, predicted-red readings,
  design test).

### S1 (should-fix, S-k): R is sized only on counts ≥ 30, so a red at 10 to 20 would come from R, not from the estimator

- `family_sizing` (`few_cluster_arm_means_properties.py:401-406`) sizes each family's cells
  from its expected floor $\hat F_m = 30$. Counts 10 to 20, which decide whether $F_m$ lands at
  10/15 or 30, enter no family-wise figure. Stacked (5,600), DR-TMLE (4,800) and in-sample LTMLE
  (4,400) sit below the cap only because of this.
- $\hat F_m = 30$ is itself a shared-draw artifact (answer to row question 2). Every fit of a
  `(law, J, rep)` reads one pilot draw. Misses of the same estimand across the seven fits at
  equal10 J20 correlate at 0.83 (0.82 to 0.92 on the other laws; `a2.py`), so the J20 dip is one
  event, not five. On the same fits, ey1 on equal10 reads 0.905 to 0.938 at J20 against 0.940 to 0.950
  at J15 and 0.948 to 0.960 at J30. The ATE known cell there reads 0.9225 in the pilot against
  0.9403 in S-a's 6,000 draws. Fresh draws at R ≥ 4,400 will not reproduce such a block: a
  0.02 shift is about 6 SE.
- The arm means sit near G1's edge in general, though. The pilot median across cells is about 0.925
  to 0.935 at J10 to J20. G1 passes with 0.80 / 0.92 at a true coverage of 0.915 and 0.98 / 0.998 at 0.92,
  for R 4,400 / 6,000. With 8 to 24 correlated cells per count, the difference
  between 4,400 and 6,000 decides counts. Because `arm_mean_floor` never reads chance, a red here is
  final.
- Sharing draws across fits does not break the floor rule. Floors are per family, and positive
  correlation makes M5's independence product conservative. But the five families' floors are one
  joint outcome, and the evidence pages must not present them as five independent confirmations
  (nit N2).
- **Smallest fix:** size every family's arm-mean cells from the anchor (or from $\min(\hat F_m,
  \text{anchor})$), which puts all five at the 6,000 cap. `pilot-timing.csv` gives 44.6 CPU-h at
  R = 6,000 against 36.8 at the sized R and 80 declared.
- **Changes the declaration:** yes (`PROPERTY_REPLICATES`, the sizing rule's docstring and
  `pilot-sizing.csv`, the design test's pins).

### S2 (should-fix, S-k): the primary rule picks the least informative cell, with predictive pass probability 0.80

- `primary_choice` (`few_cluster_arm_means.py:454`, rule plan 5.2) reads plug-in G1 at 1,000
  replications, where G1 needs an observed coverage of at least 0.925. The candidates read ey1 J10 0.915 (plug-in
  0.14, predictive 0.27), J20 0.925 (0.53, 0.51) and J39 0.9375 (0.952, **0.80**). J39 follows the
  plan's letter and its intent (move the primary to a cell expected to pass). But it says nothing near
  any floor, and its own red, read as a defect suspect, has about a 20% predictive chance.
- **Smallest fix:** raise `PRIMARY_REPLICATES` to 3,000 (guide: "1,000 replications or more").
  In-sample TMLE costs about 0.01 CPU-s per fit, so the cost is negligible. Then re-apply the declared rule, which
  should pick J20 (plug-in about 0.99). Alternatively keep J39 and record the predictive 0.80 beside it.
- **Changes the declaration:** yes (primary n, `SCENARIO`, `PRIMARY_N`).

### S3 (should-fix, S-k): the stacked transfer threshold depends on S-j's registration

- `contrast_floor` and `shipped_floor` (`few_cluster_arm_means_properties.py:249-293`) read
  `CLUSTER_INTERVAL_FLOORS["tmle_stacked"]` when called. It is 10 today, and S-j may lower it. If S-j
  registers $F < 10$ first, S-k's stacked ATE transfer cells at $F \le J < 10$ become gated
  re-measurements of S-j's own cells on other draws. That doubles the chance of a red that would
  return S-j's floor to 10. (The pilot already predicts `stacked_estimated-ate` reds at J7 on both ATE laws.)
- **Smallest fix:** declare the order (S-j registers first). Apply B1's agreement rule against
  S-j's committed cell for stacked transfer reds. Pin the threshold source in the design test.
- **Changes the declaration:** yes (the transfer reading).

### Row questions

1. **Transfer red for in-sample TMLE under `"auto"`: a design artifact of the pilot, not a property.**
   The truth, bound and cell are all correct (truth recomputed, `"auto"` = 0.141 at n = 70). On the
   same pilot draws the ungated known fit reads equal10 J7 0.8975, below the estimated 0.9025.
   unequal_informative J7 reads 0.9125 / 0.925 and J8 0.9075 / 0.910, with 5 to 11 discordant draws
   per cell. S-a's 6,000-draw cells read 0.9265 (estimated) / 0.9273 (known) at equal10 J7, bias
   0.134 SD at unequal J7, and 0.932 at unequal J8. At R 6,000 the in-sample transfer family
   passes with **0.993**. The shipped floor 6 is not shown wrong, and plan 5.4's consequence is not
   the expected outcome. The fold-evaluated control at J8 is the real exposure (B1).
2. **J20 arm-mean dip:** a shared-draw event (correlation 0.83 across fits, neighbours higher,
   S-a's ATE 0.940 vs the pilot's 0.9225). The run's fresh draws will not reproduce it. Arm means at
   J10 to J20 do sit near G1's edge, so reds there remain possible, and their count depends on R (S1).
   Correlation is handled conservatively by the sizing. It must not be narrated as independent agreement.
3. **Primary J39:** consistent with the declared rule and the plan's intent. It is weakly informative and has predictive
   0.80 (S2).
4. **S-k2 J30 0.915:** neither under-sizing nor a real issue. All three estimands at unequal40 J30
   are low together in the pilot (always 0.925, never 0.915, contrast 0.910), while S-b's
   4,000-draw contrast cell there reads 0.951. The expected floor only chooses which cells to size, and R is
   already at the 6,000 cap, where a true 0.93 passes with about 1.0. Expected floor 40 is a sizing
   heuristic, and the predicted floor of 14 is the better forecast. The plug-in 0.920 covers the J30 cells only.
   From J15 the figure is 0.900, from J14 0.828.

### Nits

- **N1 (S-j):** R 4,000 meets the target (plug-in 0.965). But any red at J ≥ 10 in a d5,
  estimated or fixed-bounds cell reads `support withdrawn`, with no chance reading. R 6,000 gives
  0.998 for about 5.5 extra CPU-h (11.0 projected, 25 declared). Optional. It changes the declaration.
- **N2 (S-k):** in the evidence-page plan, say that every fit of a `(law, J, rep)` shares the draw,
  so family floors that agree are one joint measurement. Docs only.
- **N3 (S-k):** `PILOT_EXPECTED_FLOORS` = 30 and the `PILOT_SHORTFALLS` comment
  (`few_cluster_arm_means.py:430-432`) read as forecasts. Note beside them that the pilot shares
  draws across fits and that the shortfalls come from pilot cells whose committed counterparts pass. No
  declaration change.

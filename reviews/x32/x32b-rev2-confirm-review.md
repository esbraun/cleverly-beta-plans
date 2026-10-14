# X32b plan rev 2: confirmation review

Reviewed: `/home/claude/cleverly-beta-plans/X32b-plan.md` (rev 2) against
`reviews/x32/x32b-design-review.md`. The code checkout `/home/claude/cleverly-tmle` is at
`bc22d20c`. No repository file was edited.

## Re-runs

The repo copy `reviews/x32/x32b-rev2-scripts/` was copied to `scripts/` here. It has no `lib/`
directory (see C5), so `lib/` was rebuilt from `reviews/x32/x32b-scripts/` and
`x32b-design-review/probes/`. The only change was the `sys.path` line, which now points here.
The outputs are in `out/`. Interpreter: `/home/claude/cleverly-tmle/.venv/bin/python`, with
`PYTHONPATH=/home/claude/cleverly-tmle`.

| script | supports | result |
| --- | --- | --- |
| `escalation_rule.py` | H1, primary and per-family rows | identical to the committed `.out`: 0.0000 at 2,000 draws, 0.2006 and 0.1666 at 400, all bias rows |
| `escalation_property.py` | H1 and M3, N1 and N2 rows | identical: 0.0004, 0.0003 and 0.0000; every power row matches |
| `c6_rule.py`, `c6_rule_pilot4000.py` | H1 and L6, C6 rows | identical: rule B 0 of 10,000; 0.000, 0.002, 0.052, 0.481 and 1.000 on P5 |
| `bounds.py` | H1, WN, M4 | identical: 1.50e-4, 7.22e-4, 5.92e-4, 1.5e-3, 3.14e-3, 1.44e-2, 1.94e-2 |
| `lib/escalation.py` | rev 1 baseline | identical to `rerun_escalation.out`: 0.883 and 0.986 |
| `allocation.py` | M4, M1 and L2 sizes | identical: s = 0.98338, product 0.95000; primary `R` 2,400/3,600/5,200 (`SDR`) and 2,400/3,200/4,800 (`IPSI`); calibration 7,200 and 8,800; property sizes 1,800 to 4,000; gaps −3.58, −2.35, −1.42, +0.73, +1.56 |
| `lib/familywise.py`, `lib/sizing.py` | M4, L7 | identical: 0.869; floor 0.9857 at 2,000 and 0.9964 at 2,400 |
| `calibration_pilot.py` | calibration pilot size | identical: `IPSI` 0.243, 0.008, 0.001; `SDR` 0.182, 0.012, 0.000; medians 16,000/8,000 and 12,000/8,000 |
| `calibration_h0.py` | calibration pilot size | identical: 0.115 at 0.95 and 0.243 at 0.98338 |
| `budget.py` | section 5.8 | identical: 29.3 and 76.4 CPU-h, contingencies 30.7 and 7.3 |

Every rev 2 number that cites these scripts matches its re-run. The `exact_witnesses.out`,
`sdr_primary_necessity.out`, `sdr_n1_gaps.out`, `law_facts.out` and
`rerun_fallback_continuous.out` values quoted in sections 4 and 5 also match their committed
outputs. Those scripts were read but not re-run. Code anchors were spot-checked at `bc22d20c`
(estimator.py :267, :543, :2639/:2682, :2707/:2750, :3413, :3611, :4229, :4449, :4787; study.py
:1573, :1593, :2892, :3266, :3279 to :3281; methods.py :76). All match.

New probes, in `probes/`:

| probe | what it computes |
| --- | --- |
| `single_cell.py` (`.out`) | the rev 2 `n` rule when the bias sits in one or two cells, and a candidate per-cell clause |
| `calibration_offset.py`, `calibration_offset2.py` (`.out`) | the calibration rule's feasibility when one arm's true SE ratio is inside the band but not 1 |
| `calibration_realistic.py` (`.out`) | the same, with the true ratios spread like X32a's realized pilot ratios |

## Findings of the design review

| id | verdict | evidence |
| --- | --- | --- |
| H1 | closed | §5.2 declares a predictive rule (`R_ref` = 2,400, the share, two doublings, diagnosis after that). It replaces the 80%-bound rule in the primary, N1, `IPSI` N2 and C6. Re-run: 0 of 20,000 at zero bias for both primaries (bound 1.5e-4), against rev 1's 0.986. WN pins the zero-bias rate at ≤ 0.05 and power at a common bias of 0.15. The rule is now insensitive to a bias in one cell (C2). |
| H2 | closed | Every row of the review's table is applied. §0 and §10 give the merge rule and four PRs. §5.2 says only Python rows block. G1r, the parity ratio, N8 and P0 move to PR C (§5.3, §4.2, §5.7, §8 steps 8 and 9). P1 runs in the cloud and keeps `implementations=2`. WP skips the parity test while the study is pending. N8' (×0.9) fails E3 at every cell (≥ 0.13) and E2 at `h = 2` (`exact_witnesses.out`). `PRIMARY_N` and the pairing columns stay. One residual dependency remains (C6). |
| M1 | closed | `SDR` C5 is gated one-sided. The SE ratio's 99% lower bound must be ≥ 0.93, and the coverage interval's lower end ≥ 0.92, which is stricter than the 0.90 floor the review proposed. §2.4 and §5.6 give the projection argument. `IPSI` C5 is reported, and §5.6 has the corrected first-order reason. §5.6 names X32a's two-sided gate, its ratios of 1.0073 to 1.0279, and the cost of 7,200 against 11,200. §11 records the X32a note. |
| M2 | closed | N9 (`1/ω_s` → 1, the indicator kept) must fail E1, E3 and E5 at every cell, E2 at `h = 2`, and E6 at `h = 2`. Its moves are nonzero in `exact_witnesses.out` (E1 ≥ 0.33; E2 +0.0883, −0.0849, +0.0011; E6 +0.0413, −0.0235). E6 has the `ω := 1` precondition. §5.1 states −0.48, −0.23 and +0.08 EIF-SE and the history-free caveat. §5.5 says exact witnesses carry the dropout claim. |
| M3 | closed | N1 uses `n = 8,000` with `CellMeansBackoff` in both studies, and the `IPSI` N1 learner is stated. Both N1 families and `IPSI` N2 carry the H1 rule. `SDR` N1 gaps are 11.9 to 16.2 EIF-SE (`sdr_n1_gaps.out`). The `n` rule's zero-bias rate is 0.0004 (`IPSI`) and 0 of 20,000 (`SDR`). |
| M4 | closed | §5.2 states the study-wide allocation. Discrimination gets 0.999 by Bonferroni over k = 74 and 55 checks. Each sized instrument gets 0.98338, and the product is 0.95000 (re-run). Sizes are recomputed at the new shares. WA pins the allocation. The product assumes independence between some verdicts that share rows (C4). The calibration share is not met for some in-band truths (C1). |
| L1 | closed | Anchors are at `bc22d20c`, and the spot-checks above match. F3 is marked fixed. K2 and K6 rebase on `REPEATED_OUTCOME_REFUSAL` and the `_sequential_methods` branch. |
| L2 | closed | §5.3 and §5.4 state the six missing limits: C2 `rule_vs_never` +0.82; `correction_necessity` +0.80 and +2.07; N3 `rule_vs_never` +0.91 at 8,000; `IPSI` contrasts −4.40 and +4.29. They also state C7 (−3.58, −2.35) and `SDR` N2 (−1.42, +0.73, +1.56). K9 pins every value. |
| L3 | closed | §5.3 uses the declared `Y_{<t}` key in all 13 cells. Eleven exceed 0.25, and the rule means are −0.15 and −0.24. The values match `sdr_primary_necessity.out`, and a pin test is declared. |
| L4 | closed | §4.2: X32a M1 must fail E2 (`SDR`), E6 (`IPSI`) and W1. E4 is marked law-side only. |
| L5 | closed | §2.1 maps Kim `X_t` to `L_t` and gives `H_t`. §2.3 has the ℓ^∞(D) and joint-index wording. §5.1 gives the censoring inputs per node. The code changes are now K1 to K12, and the `T = 2` laws are `T2_BINARY` and `T2_CONTINUOUS`. |
| L6 | closed | §5.4 C6 cites 2.1% and 1.9% at node 3. That is the right figure because the X32a continuous arm fits one fold (`ltmle_repeated_properties.py` `fit`: folds = 5 only for the crossfit arms). P5 reports the mass, and C6 carries the `n` rule. The rule reads a gate that C6 does not have (C3). |
| L7 | closed | P1, P3, P4 and P6 draw 2,000. P2 and P5 draw 4,000. The primary `R` at a pilot coverage of 0.94 is 2,400 at 2,000 draws, against 3,600 or 3,200 at 400 (re-run). |
| L8 | closed | E2b is declared. `SDR` at `P_mix` is ≤ 6e-17 from the truth. The non-sequential control misses by −0.00156, −0.00182, −0.00136 (`T2_BINARY`) and −0.00030, −0.00509, +0.00119 (`T2_CONTINUOUS`), which matches `exact_witnesses.out`. |

All 14 findings are closed. Rev 2 adds new defects. C1 and C2 are MEDIUM, and they affect how
often a correct implementation goes red. Neither one weakens a merge gate.

## New findings

| id | severity | title |
| --- | --- | --- |
| C1 | MEDIUM | The calibration rule stops at its cap for an in-band true SE ratio, and §5.2 calls that a calibration failure |
| C2 | MEDIUM | The pooled `n` rule and clause (d) do not see a bias in one cell. §5.2 says that they do |
| C3 | LOW | The C6 `n` rule reads the 0.25 bias margin, which no C6 gate checks |
| C4 | LOW | The study-wide product assumes independence between verdicts that share rows |
| C5 | LOW | The probe set does not run as committed |
| C6 | LOW | PR B's merge waits on the `--defer-reference` mechanism, with no fallback |
| C7 | LOW | Small inconsistencies in the probes and the text |

### C1. MEDIUM. The calibration rule stops at its cap for an in-band true SE ratio

§5.2 sets the calibration pilots to 4,000 draws per arm. The reason is that "an exactly
calibrated study reaches the cap with probability at most 0.05". The criterion is checked only
when every true SE ratio equals 1. The gate accepts any ratio in [0.93, 1.07], with Wald coverage
inside [0.92, 0.98]. At `R = 50,000`, a cell with ratio 0.97 and zero bias passes with
probability ≈ 1.

`probes/calibration_offset*.py` uses the model of `calibration_pilot.py`, the `IPSI` arms C1,
C3 and C6, and the 0.98338 share. C6's true ratio is varied, and the other arms are at 1:

| C6 true ratio | pilot | P(`R` > 50,000) | median `R` |
| --- | --- | --- | --- |
| 1.00 | 4,000 | 0.008 (plan) | 8,000 |
| 0.99 | 4,000 | 0.020 | 8,000 |
| 0.98 | 4,000 | 0.092 | 12,000 |
| 0.97 | 4,000 | 0.335 | 28,000 |
| 0.96 | 4,000 | 0.710 | above the cap |
| 0.98 | 8,000 | 0.000 | 8,000 |
| 0.97 | 8,000 | 0.070 | 16,000 |

The sample is 400 simulated pilots per row at 4,000 draws and 300 at 8,000.
`probes/calibration_realistic.py` runs the `SDR` arms with true ratios spread at half of X32a's
realized pilot spread. There, P(cap) = 0.060 with an MC SE of 0.011. Finite-sample Wald ratios of
0.97 to 0.98 are common. X32a's own pilot ratios include 0.9740, 0.9795 and 0.9837.

The plan states the opposite. §5.2 says "A common C6 SE ratio of 0.93 to 0.96 … is a calibration
failure: the calibration gate reads it, and the red-cell route applies". A ratio of 0.96 is
inside the band. The gate does not fail it. Instead the sizing rule stops at the cap, and "a
diagnosis follows" on a correct implementation. The calibration instrument therefore holds its
0.98338 share only at ratio 1. That is a size that does not meet its share across the band that
the gate accepts.

Fix. Choose one of these and declare it before P2 and P5:

- Declare the behaviour at the cap. When no `R` ≤ 50,000 meets the share, run at a declared
  maximum and report the predictive probability. The verdict then comes from the gate, not
  from the sizing rule.
- Or state the feasibility criterion over an interior range of the band, for example true ratios
  0.97 to 1.03 with the bias at 0, and size the pilot to it. An 8,000-draw pilot gives 0.070 at
  0.97 (one arm). Fix the §5.2 sentence in either case.

### C2. MEDIUM. The pooled `n` rule and clause (d) do not see a bias in one cell

The rule and clause (d) both read the pilot through X32a's pooled reading. That reading
assumes that cell biases scatter around a group mean with spread `τ`. One outlying cell moves
the mean and `τ` only a little. `probes/single_cell.py` uses the `IPSI` primary, two scenarios,
a 2,000-draw pilot and 4,000 simulations:

| true pattern | P(rule fires) | P(bias gate red at 2,400 \| rule quiet) |
| --- | --- | --- |
| zero bias | 0.000 | 0.000 |
| one cell 0.15 | 0.006 | 0.010 |
| one cell 0.18 | 0.048 | 0.197 |
| one cell 0.20 | 0.163 (plan: 0.151) | 0.550 |
| two correlated cells 0.20 | 0.999 | 0.798 |

`bias_pass(0.20, 2,400)` = 0.450. The plan's own numbers (0.151 `IPSI` and 0.329 `SDR` at 0.20)
show the gap. Yet §5.2 concludes that "the rule therefore moves `n` for a bias that threatens
the gate at 2,400 replicates". When the rule stays quiet, clause (d) holds at 2,400 by
construction. So `R` stays at 2,400, and the run goes red with P ≈ 0.55. Under the pooled model
the primary bias clause holds its 0.99165 share. For this pattern it does not. The result is a
red primary row, a diagnosis, and a full re-run on fresh seeds. That is the cost H1 and M4 set
out to remove. No merge gate is weakened. WN tests only a common bias.

Fix. Add a per-cell clause to the rule and to clause (d). For example, fire when any cell's
pilot |bias| exceeds a declared threshold near the per-cell bound that the share implies at
2,400: 0.127 for 30 cells and 0.128 for 26 (`single_cell.out`). At a threshold of 0.13, the
zero-bias false-fire rate is 0 of 20,000. The clause fires with P = 0.999 at one cell of 0.20
and 0.987 at 0.18. It also fires with P = 0.83 at 0.15, so tune the threshold, for example to
0.13 plus the 80% pilot half-width. Add a single-cell power case to WN.

### C3. LOW. The C6 `n` rule reads a margin that no C6 gate checks

C6 is a calibration arm. Its gates are the SE-ratio band and the coverage band, and it has no
0.25 bias gate. The adopted rule B fires on the bias margin at `R_ref = 2,400`: P = 0.481 at a
common bias of 0.12 and 1.000 at 0.15 (`c6_rule_pilot4000.out`). The calibration gate tolerates
much more bias. The rule C cell passes with probability 1.000 at `b = 0.3` and 0.033 at
`b = 0.5` (`c6_rule.out`). So the rule doubles C6's `n` for biases of 0.12 to about 0.4 that no
gate would fail. This costs compute only, with at most two doublings. Either key rule B to the
bias at which the bias-aware coverage half leaves the band, or state that the 0.25 margin is a
deliberate proxy.

### C4. LOW. The study-wide product assumes independence

§5.2 says that "the instruments draw disjoint seed streams, so the study's pass probability is at
least the product". Some verdicts share rows:

- A control's discrimination check and its limit check (property instrument).
- The primary's coverage clause and bias clause.
- C4 and C1.

Bonferroni across the shares gives 0.98338³ − 0.001 = 0.94995 under any dependence, and splitting
the primary by Bonferroni costs a further ≈ 1e-4. The size of the gap is negligible. Fix the
claim instead: use union-bound shares (each sized instrument 1 − 0.049/3 = 0.98367, and the
primary clauses at 1 − 0.0163/2 each), or state the positive-dependence argument.

### C5. LOW. The probe set does not run as committed

`reviews/x32/x32b-rev2-scripts/` has no `lib/`. `rev2_rules.py` imports `ipsi_law_check` from
`lib/`, and every rule probe imports `rev2_rules`. `sdr_primary_necessity.py` also imports from
`lib/`. Run from the committed directory, `import rev2_rules` raises
`ModuleNotFoundError: No module named 'ipsi_law_check'`. The `lib/` copies in
`scratchpad/x32b-rev2/lib/` hard-code scratchpad paths in their `sys.path` lines. Plan lines 5
and 6 still say that the probes are in `x32b-rev2/`, "the directory that holds this file". §12
names the right directory.

Fix: commit `lib/` with relative paths, and correct lines 5 and 6.

### C6. LOW. PR B waits on an unbuilt mechanism

§11 says PR B needs `--defer-reference` and the registry's "comparator pending" state on `main`,
and that "if it is late, PR B waits". This is not an R block. It still delays `SDR`'s merge on
something other than its Python studies, which is what the owner's rule aims to avoid. Neither
item exists at `bc22d20c`.

Fix: declare a fallback. For example, PR B registers the study with no reference, labels the
grid row "comparator pending" in the docs, and skips the parity test by a local marker. Or PR B
carries the minimal pending state itself.

### C7. LOW. Small inconsistencies

- `allocation.py` uses the `IPSI` N1 gap (22.8) for `SDR` N1, whose gaps are 11.9 to 16.2. It
  also uses rev 1's property sizes, not the rev 2 planning sizes. The verdict does not change,
  because P(pass) is 1 to double precision either way.
- §5.6 gives "11,200" for a two-sided C5 at the rev 2 share. `allocation.py` computes that value
  without the C4 cell. The C4 cell can only raise it.
- At a common bias of 0.10, the rule fires with P = 0.311 (`IPSI` primary), 0.471 (`IPSI` N1)
  and 0.295 (`SDR` N1). Yet every cell then passes at 2,400 with P > 0.999999 (`bias_pass(0.10,
  2,400)`). This is the predictive reading pricing pilot noise. It costs compute and is not a
  gate risk. With C2, the §5.2 sentence about which biases move `n` is wrong in both
  directions. Restate it from the tables.

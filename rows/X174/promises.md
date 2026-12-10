# X174 promises (C1)

Pinned commit: cleverly-tmle `4b50873d`. Sources: the `refute` docstring
(`src/cleverly/validation/refute.py:6333`), the user guide `docs/user-guide/refutation.md`
("Placebo and noise options", "A later treatment as a control", the option tables l. 580-592),
the module docstrings of the seven X174 modules, and the technical reference
`docs/technical-reference/validation-methods.md` ("Refutation operations"). Probes are in
[probes/](probes/), outputs in [probes/results/](probes/results/).

| id | promise | source | probe | result |
| --- | --- | --- | --- | --- |
| P1 | `future_treatment` holds its level: with a control that the later treatment does not depend on given the history, the z of the control is about N(0, 1) | user guide "A later treatment as a control"; `_structural_refute.py` | p01 (c): 1,000 reps, n=1000 | reject 0.049 (bound 0.05 +- 0.014), mean z -0.02, sd 1.01: holds |
| P2 | `future_treatment` detects anticipation, a later treatment that depends on a control outside its history (extra focus: anticipation witness) | user guide; scope "anticipation and leakage witnesses" | p01 (a), (b); p07 | b=0 z -1.31; b=0.5 z 2.85 (one draw; over 40 draws mean 6.77, range 3.96 to 8.03, all reject); b=1 z 8.03; a control driven by A3 reads z 1.79 at node 1 and 8.03 at node 2. Detection holds. The z is a skew-t inverted quantile capped at 8.03, not value / SE: X174-F2 |
| P3 | `future_treatment` refuses a control inside the treatment's history, a collinear control, a constant control, a control that is a treatment, a wrong length, a non-finite value on a row at risk, a node with no later treatment, a non-positive or non-integer node, and a point fit | user guide; `refute.py:1631-1720` | p03, p03b | every case refused with a message naming the fix; a non-finite value on a row not at risk is accepted (correct, the row is not read): holds |
| P4 | the leakage witness: a control that is a function of the history (`L2^2`) is not flagged when the history is adjusted | `_structural_refute.py` | p01 (d) | z -1.11: holds |
| P5 | a panel placebo draws whole treatment histories from a first-order Markov kernel masked by the at-risk pattern; the placebo contrast is exactly 0, so the t of the 20 draws is about t(19) | `_markov_placebo.py`; user guide "Placebo and noise options" | p02 in sample n=300; p02 K=2 n=1000; p06 survival in sample n=500 | 1,000 reps each: reject 0.054 / 0.057 / 0.041 (bound 0.05 +- 0.014): holds |
| P6 | a panel refuses `placebo_mode="permute"` and `"draw"`; a point fit refuses `"markov"`, `noise_nodes=True` and `future_treatment`, each at preflight and in `planned_refits` | `refute.py:1382-1431` | p03 | all refused with the reason and the alternative: holds |
| P7 | `noise_nodes=True` appends a noise column at every node and runs | user guide | p03b, p08 (b), scale cell R0-rcc-noise | runs: holds |
| P8 | a single placebo draw gives no t (undefined spread) and says so | `_readings.py` | p03b | statistic None, detail names the reason: holds |
| P9 | the longitudinal plasmode truth is the g-formula value of each regimen under the frozen law, exact when enumerable, else Monte Carlo with a reported standard error | `_longitudinal_plasmode.py:430` | p05, history_effect 0 and 1.5 | truth matches a brute-force forced-regimen simulation (z -1.12, -0.24); Monte Carlo SE consistent: holds |
| P10 | the plasmode truth of `a vs b` is `E[Y^a] - E[Y^b]`, the estimator's sign | `refute.py:2790` | p05 | fit: `ey[never] - ey[always]` = `ate[never vs always]`; truth -2 and -3.097 read `never - always`: holds |
| P11 | `refute(plasmode)` on a panel reads bias, SE ratio and coverage inside the bands | `refute` docstring | p05 | passed at h=0 and h=1.5: holds |
| P12 | the support and score diagnostics report followers uncensored through each node and the solver's score norms | `validation/longitudinal.py` | p04 | n_followed matches the hand count at every node; scores ~1e-13, converged: holds |
| P13 | the level placebo reads `E_W E(Y | Z=z, W)` against the observed level, descriptively | `_level_placebo.py` | read; tests `tests/unit/test_learned_rule_intermediate.py:990-1183` | correct by reading; no smoke needed |
| P14 | the band placebo's exact null: positions permuted within each band and mapped into the receiver's band leave every policy contrast 0 | `_band_placebo.py` docstring | read; studies `refuter_calibration_band(_properties).py` | derivation checks; calibrated by a registered study |
| P15 | the continuous-survival refute: placebo null exactly 0 for the risk difference, random common cause keeps folds, subset keeps fold labels | `_continuous_survival_refute.py` | read; study `refuter_calibration_continuous_survival` | correct by reading; its rerun is already tracked (`tests/canonical/reruns-pending.md:37`, Fix-21 fix 5) |
| P16 | `planned_refits` equals the refits counted | `refute` docstring; plan T10 | scale cells pilot and R0 | placebo 4000 = 4000; future_treatment 20 of 22 planned, the 2 being the residual check's internal fits the harness does not count (see the scale evidence): holds |
| P17 | a refit costs no more than 1.3x the fit | plan T10 | scale cells | see [audit-evidence-X174.md](../X143/audit-evidence-X174.md) |
| P18 | the tests that `checkpoint` stores can resume; the others are documented as not stored | `refute` docstring `checkpoint` (l. 6519) | p08 (a); read | panel plasmode stopped after 1, 5 and 9 of 10 draws resumes to a report equal to the uninterrupted call: holds. The panel placebo, subset and noise-node tests rerun from the start: X174-F1 |
| P19 | `subset`, `dummy_outcome` and `simulated_outcome` run on a panel fit and read | user guide | p08 (b), p09 | subset scatter 0.0503 against 0.0486 expected; simulated_outcome at 200 draws: bias 0.048, se_ratio 1.003, coverage 0.96, all inside; plasmode at 200 draws: se_ratio 0.99, coverage 0.945: holds |

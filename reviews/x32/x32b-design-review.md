# X32b pre-queue study design review (plan step 1)

Reviewed: `/home/claude/cleverly-beta-plans/X32b-plan.md` against the branch
`claude/project-thread-hk5ncx` at `bc22d20c` (checkout not modified), the law module
`tests/studies/ltmle_repeated_law.py`, the X32a study modules
`tests/studies/canonical_ltmle_repeated.py` and `tests/studies/ltmle_repeated_properties.py`,
and the scripts in `reviews/x32/x32b-scripts/`.

Every script was re-run from a copy in this directory. New probes are in `probes/`:

| probe | what it computes |
| --- | --- |
| `probes/limits_extra.py` (`.out`) | control limits the plan does not state; dropout-weight witness; the primary plug-in gap with the declared key |
| `probes/escalation.py` (`.out`) | firing probability of the IPSI `n`-escalation rule at zero bias |
| `probes/sizing.py` | the primary rule under 400-draw and 2,000-draw pilots |
| `probes/familywise.py` (`.out`) | study-wide pass probability, and the cost of a study-wide 0.95 |
| `probes/fallback_continuous.py` | fallback-read mass of `CellMeansBackoff` on the `CONTINUOUS` law |

Re-runs: `sdr_limits.out`, `sdr_both_wrong.out`, `pairing_gap.out`, `pairing_n.out`,
`pairing_cells.out`, `ipsi_limits.out`, `fallback_mass.out`, `probe_reduction_{unpatched,patched}.out`.
Run with `/home/claude/cleverly-tmle/.venv/bin/python`, `PYTHONPATH=/home/claude/cleverly-tmle`.

## Counts

| severity | count |
| --- | --- |
| BLOCKER | 0 |
| HIGH | 2 |
| MEDIUM | 4 |
| LOW | 8 |

| id | severity | title |
| --- | --- | --- |
| H1 | HIGH | The IPSI `n`-escalation rule fires on pilot noise (P = 0.88 to 0.99 at zero bias) and drives `n` to 32,000 |
| H2 | HIGH | The plan makes the lmtp phase merge-blocking for `SDR`; the new project rule does not |
| M1 | MEDIUM | C5 (booster) role: the IPSI argument is wrong, the SDR argument supports a one-sided gate, and X32a gated the same arm |
| M2 | MEDIUM | Dropout handling has no sampled power and no mutation control |
| M3 | MEDIUM | N1 at `n = 2,000` repeats the configuration X32a had to move to 8,000; no escalation rule is declared |
| M4 | MEDIUM | Each instrument is sized to 0.95 alone, so a correct implementation passes the study with P ≈ 0.87 |
| L1 | LOW | Stale code anchors; F3 is already fixed at `bc22d20c` |
| L2 | LOW | Several gated control limits are not stated (rule contrasts, IPSI contrasts) |
| L3 | LOW | The pairing learner's limit and gaps cite a different key from the one declared |
| L4 | LOW | M1 is listed as failing E4, which reads no cleverly code |
| L5 | LOW | Notation and source-wording corrections (Kim `X_t`, Theorem 5.1 index set, censoring and `W`) |
| L6 | LOW | The IPSI `n` argument covers `BINARY` only; on `CONTINUOUS` the fallback mass is about 3× |
| L7 | LOW | 400-draw primary pilots inflate `R` when a cell reads low; X32a used 2,000 |
| L8 | LOW | No exact witness of sequential double robustness at a mixed pattern |

## Sources

| source | what was checked | result |
| --- | --- | --- |
| Kim, Kennedy and Naimi, arXiv 1907.04004v3 (fetched 2026-10-14) | Theorem 3.1, Theorem 4.1, Theorem 5.1 conditions 1 to 4 and conclusion, Section 5.2 interval, Appendix A Algorithm 1 step 4b, data structure | Theorem 3.1 formula and `μ = E[Y_t \| H_t, A_t, R_{t+1}=1]` match §2.3. No treatment positivity: confirmed. Theorem 4.1 uses `ω_s(H_s, A_s) = P(R_{s+1}=1 \| H_s, A_s, R_s=1)`: matches §2.1. Condition 4 is `(sup_δ‖m_{δ,s} − m̂_{δ,s}‖ + ‖π_s − π̂_s‖)(‖π̂_r − π_r‖ + ‖ω̂_r − ω_r‖) = o_P(n^{-1/2})` for all `r ≤ s ≤ t`: matches §2.3. All four typographical errors of §2.3 are present as the plan states. The paper never calls the estimator doubly robust. Data order `Z = (X_1, A_1, R_2, R_2(Y_1, X_2, A_2), …)`: `R_{t+1}` follows `A_t` and gates `Y_t`, so `R_{t+1}` ↔ `C_t` holds. See L5 for two wording points. |
| Díaz, Williams, Hoffman and Schenck, arXiv 2006.01366v4 | Equation (4), Lemmas 3 and 4, Theorems 2 to 4, ratio definition | Equation (4) is the `φ_t` transform with `φ_{τ+1} = Y`. Lemma 3 is the `Σ_t O_P(‖r̂_t − r_t‖‖m̌_t − m̌_t†‖)` remainder. Lemma 4 is sequential double robustness: at each `t`, `r̂_t` or `m̌_t` consistent. Theorem 4 is the SDR weak-convergence result with the product-rate condition and `σ² = Var φ_1` (the efficiency bound). Censoring enters as an intervened uncensoring indicator inside the ratio. §2.2 and §2.4 state these correctly. |

Not verified:

- The published *J Causal Inference* 9(1):302–344 text. One fetch of the degruyter page returned a client error, and I did not retry. Plan §11 stays open.
- Kim's appendix Lemmas F.2, F.7 and F.8 (the exact remainder). The fetch did not return them. The `(π̂ − π)²` claim of §2.2 rests on condition 4 at `r = s`, which bounds the remainder by `‖π̂_s − π_s‖²`. It does not show the remainder holds that term with a nonzero coefficient. E7 shows it on the law (+0.0028), which is the stronger evidence.
- The published JASA version of Díaz et al. (2023). Only the arXiv v4 numbering was checked.
- lmtp 1.5.4 internals (`cf_sdr` fit rows, NA masking in the SDR transform). No R or lmtp is installed in this container. The §5.3 claims rest on the adapter comment at `tests/canonical/lmtp_sdr_adapter.R:143-148` and on the G1r gate.

## Findings

### H1. HIGH. The IPSI `n`-escalation rule fires on pilot noise and drives `n` to 32,000

Plan §5.4: "If the 80% upper bound of |standardized bias| in any primary cell of pilot P4
exceeds 0.10, `n` doubles and P4 repeats on fresh pilot seeds, up to 32,000." P4 has 400
draws (§5.7).

Evidence (`probes/escalation.py`). A standardized bias over 400 draws has pilot noise of 0.05.
The 80% bound adds 0.042. The cells are correlated through their Kim influence curves on the
X32a law.

| primary cells | true bias | P(rule fires), 80% bound | P(rule fires), point estimate |
| --- | --- | --- | --- |
| 15 (one scenario) | 0 | 0.883 | 0.329 |
| 15 | 0.03 | 0.979 | 0.584 |
| 30 (two scenarios, independent draws) | 0 | 0.986 | 0.551 |
| 30 | 0.03 | 1.000 | 0.826 |

The 95th percentile of the rule's statistic at zero bias is 0.181 (15 cells) and 0.193 (30
cells). So an exactly unbiased estimator escalates at each of the three P4 rounds with
probability about 0.9 or more, and `n` ends at 32,000. That is four times the IPSI primary and
pilot compute of §5.8 (the fits scale about linearly in `n`). It also contradicts the §5.4
argument that 8,000 is enough, because the rule measures noise, not bias.

The threshold is also stricter than the gate needs. At `R = 2,400`, the bias gate (margin 0.25,
99% interval) passes all 30 cells with family-wise probability 0.95 up to a true bias of 0.137
per cell (`bias_equivalent_probability`).

Fix. Replace the rule with a predictive one, declared before P4:

1. Read the pilot biases with X32a's pooled reading (`property_bias_groups`,
   `heterogeneity_bound`, `pooled_pass_probability`), one group per scenario.
2. Escalate `n` only if the predicted family-wise bias-gate pass probability at the declared
   `R` is below 0.95.
3. Or keep a per-cell bound, but run P4 at 2,000 draws (the X32a P1 size) and set the threshold
   to the 0.137 that the gate implies. At 2,000 draws the firing probability at zero bias is
   below 1e-5.
4. Add a fast test that pins the rule's firing probability at zero bias at ≤ 0.05.

### H2. HIGH. The plan makes the lmtp phase merge-blocking for `SDR`; the new project rule does not

New rule: a method merges once its Python studies pass. The R comparator rows (lmtp for `SDR`)
are registered later with the comparator marked pending, and they block nothing.

As written, PR B cannot merge until the owner runs the R phase:

| plan section | text that conflicts | change |
| --- | --- | --- |
| §0 "PRs" | PR B holds `SDR` "and its study (the R phase runs on the owner's machine)" | PR B merges on the Python rows. A later registration PR adds the lmtp rows. |
| §5.2 red-cell route | "a red primary row blocks the merge" | Only Python primary rows block. A red lmtp row gets a diagnosis at registration and blocks nothing. |
| §5.3 gates | G1r runs "before declaration"; the parity-ratio gate runs on committed rows | G1r and the parity-ratio gate move to the registration PR. The Python declaration does not wait for G1r. |
| §5.3 replicates, §5.7 P1 | `primary_replicates(..., implementations=2)` "from pilot P1", and P1 is "primary, paired" on the owner's machine | Run P1 on the cleverly side in the cloud. Keep `implementations=2` in the rule so the later lmtp rows fit the same `R`. The paired cells agree, so the square is only conservative. |
| §4.2 N8 | N8 must fail "the parity-ratio gate on the committed rows" | N8 moves to the registration PR. Add a merge-blocking fast-tier mutation in its place (below). |
| §5.5 comparators | `SDR` is "paired, as section 5.3 states" | Paired at registration. The evidence page and the validation grid show the lmtp comparator as pending until then. |
| §5.7 P0, §5.8 R budget | R phase on the critical path | Off the critical path. |
| §8 steps 8, 10, 11 | "owner" steps precede "PR B ready" | Step 11 needs only the Python rows. The owner steps form a separate step 12, the registration. |
| §10 why two PRs | "SDR's primary needs the R phase on the owner's machine" | This reason is gone. Keep two PRs for review size only, or merge them into one. |
| §7 docs | evidence pages | The `repeated-outcome-sdr` page marks the comparator pending. The fast-tier parity test skips a pending comparator and says so. |

Keep these, because the registration pairs on the same draws:

- `PRIMARY_N = 12,000`, which comes from the lmtp NA rule (`pairing_n.py`: 0.005 expected unseen-cell fits at `R = 2,400`; re-run reproduced it).
- The `ratio__<plan>__<node>` columns, the injected folds, and the `Y_{<t}` pairing learner.

What the merge gate loses, and the replacement. Without the parity gate, no sampled merge gate
sees a small error in the `SDR` correction:

- A 10% shortened correction moves the C2 `mechanism_correct` limit by 0.18 EIF-SE at
  `n = 2,000` for `never`. That is below the 0.25 margin.
- The primary truth gate cannot separate even the full plug-in in the rule cells (−0.15 and
  −0.24 EIF-SE at `n = 12,000`, `probes/limits_extra.out` item 4).

The exact-law witnesses E2 and E3 see any such error. Add mutation N8' to the fast tier: scale
the `SDR` correction by 0.9. It must fail E2 and E3 at every horizon, including the rule's. This
keeps the claim merge-blocking.

### M1. MEDIUM. C5 (booster) role

Plan §5.6 makes the booster arm "reported, not gated" for both estimators. Three problems:

1. **The IPSI argument is wrong.** "With a parametric `π̂` and an inconsistent `m̂`, the product
   is of order `n^{-1/2}`, so the interval is not covered at all." A product of `O(1)` and
   `O_P(n^{-1/2})` is a first-order term. The estimator stays `√n`-consistent and
   asymptotically normal, but its influence function is no longer `φ`. Theorem 5.1 then does
   not license the Wald variance. The interval is not guaranteed calibrated. It is not
   "not covered at all". `ψ(δ)` depends on `π`, so the projection argument that makes AIPW
   conservative does not apply, and the variance can err in either direction.
2. **The SDR argument supports a one-sided gate.** A Wald variance that is asymptotically
   conservative under correct parametric mechanisms implies coverage ≥ nominal. A coverage
   floor (0.90 lower bound) and a one-sided SE-ratio bound (ratio ≥ 0.93) test exactly that
   claim. Leaving the arm ungated tests nothing.
3. **Precedent.** X32a gated the identical booster arm for `LTMLE` on the same law. See
   `ltmle_repeated_properties.py:46-49` (C5) and the 28 gated cells at :175-183. The pilot SE
   ratios were 1.0073 to 1.0279, which is slightly conservative, as the SDR argument predicts.
   The plan neither cites this nor explains the change.

The booster arm is the only arm with a realistic learner. So the docs could not claim any
calibration evidence for one. That is the honest position when consistency is not established.
The plan should state it.

Fix:

- `SDR` C5: gate one-sided (coverage floor and SE ratio ≥ 0.93). Report the two-sided band.
- `IPSI` C5: keep it reported. Rewrite §5.6: "the influence function is not `φ`, so Theorem
  5.1 does not license the Wald variance; the direction of the error is not known".
- In §5.6, name the X32a difference and say why X32b's stricter reading applies to the new
  arms.

### M2. MEDIUM. Dropout handling has no sampled power and no mutation control

§5.1 lists "informative dropout given history" as a law requirement. §5.5 rejects the
`npcausal` pairing because it "would not test dropout, which is where the repeated-outcome law
matters". But no family and no listed mutation shows that the censoring weights matter.

Evidence: `probes/limits_extra.out` item 2. One-step limit with `ω := 1` (dropout weights
dropped), in EIF-SE at `n = 2,000`:

| `δ` | `h` | `W`-only `m` (single_robustness positive) | full `m` (primary, C1, C3) |
| --- | --- | --- | --- |
| 0.5 | 3 | −0.48 | 0.00 (exact) |
| 1 | 3 | −0.23 | 0.00 |
| 2 | 3 | +0.08 | 0.00 |
| any | 2 | −0.03 to +0.06 | 0.00 |

With a consistent `m`, the dropout weights do not move the limit at all. That is single
robustness in `ω`. With `W`-only `m`, the largest move is 0.48 EIF-SE at `n = 2,000`, which a
0.25 margin cannot power reliably at `δ = 2`. The §5.1 evidence for the requirement is the
history-free gap (−1.79 and +0.88). That gap measures `Y_s` as a confounder of treatment and
dropout together, not dropout alone. Censoring at `t ≥ 2` reads `(L_t, Y_{t−1}, A_t, Y_{t−2})`,
and `ω` is near 0.97 (`_REPEATED_C`, `src/cleverly/datasets/longitudinal.py:938`).

Fix:

- Add mutation N9: drop the `1{C_s = 1}/ω_s` factor from the `IPSI` weights and from the `SDR`
  ratio. It must fail E5 and E6 (IPSI), and E1 and E2 (SDR).
- Add a precondition to E6: under `ω := 1` the `W`-only one-step misses the truth by a declared
  nonzero amount. Exact witnesses detect the −0.006 absolute gap.
- Rewrite §5.1's "informative dropout" row with these numbers.
- Reword §5.5: the IPSI dropout claim is carried by exact witnesses, not by a sampled family.

### M3. MEDIUM. N1 at `n = 2,000` repeats the configuration X32a had to move to 8,000

Plan §5.3 N1 (`SDR`) and §5.4 N1 (`IPSI`) draw `n = 2,000`. The `SDR` N1 learner is
`CellMeansBackoff`, and the `IPSI` N1 outcome learner is not stated.

X32a's revision note: the absorbing control "did not reach `ABSORBING_LIMIT`" at 2,000. After
the switch to `CellMeansBackoff`, "over 150 draws at `n = 2,000` the backoff leaves a mean bias
of 0.0096 for the rule, near its margin". X32a therefore moved N1 to `ABSORBING_N = 8,000`.
See `ltmle_repeated_properties.py:131-145` and :236.

The X32b controls read the same max-outcome cells, which are degenerate wherever an earlier
`Y_s = 1`. Their only declared pilot (P3 and P6) sets replicates, not `n`. The red-cell route
forbids moving `n` after a verdict. So a pilot that repeats X32a's finding has no declared
route.

Fix:

- Declare N1 at `n = 8,000` for both estimators, as X32a did. The gaps grow to 22.8 to 36
  EIF-SE, and the cost is small.
- Or declare an escalation rule for N1 like N2's, with the H1 correction applied.
- State the `IPSI` N1 outcome learner.

### M4. MEDIUM. Each instrument is sized to 0.95 alone

§5.2 sizes the primary, the calibration families and the property families each to a
family-wise pass probability of 0.95. The control-discrimination checks (≥ 0.999 each) sit
outside all three products. A correct implementation therefore passes the whole study with
probability about 0.95³ ≈ 0.86. On X32a's pinned numbers the product is 0.95 × 0.9523 × 0.961 =
0.869 (`probes/familywise.out`).

A false red costs a diagnosis, fresh seeds and a full re-run. That delays the beta.

Fix:

- State whether 0.95 is per instrument or study-wide.
- For study-wide, allocate 0.95^{1/3} ≈ 0.983 to each instrument. On X32a's P1 the primary rule
  returns `R = 2,400` at both 0.95 and 0.983, because the other clauses bind
  (`probes/familywise.out`). The extra cost falls on calibration only, and P2 and P5 will
  price it.

### L1. LOW. Stale code anchors; F3 is already fixed

Commit `bc22d20c` ("Refuse SDR and IPSI on a repeated design in the CausalStudy method
listing") came after the plan.

- `_sequential_methods` (now `study.py:3266`) already returns `REPEATED_OUTCOME_REFUSAL` for
  `sdr` and `ipsi` on a repeated design.
- `REPEATED_OUTCOME_REFUSAL` now lives in `src/cleverly/methods.py:76` and names roadmap row X32b.
- Current anchors: `_warn_parameter_space` :267, `refuse_repeated_outcome` :543, `_run_sdr`
  :2639 with the key at :2682, `_run_ipsi` :2707 with the key at :2750, the call site :3413.

F1 is confirmed: unpatched `SDR` raises `KeyError: 'never @ t=3'`
(`probe_reduction_unpatched.out`). The patched fits reproduce the truncated fits with worst
difference 0.0 at 1 and 5 folds (`probe_reduction_patched.out`). F2 is confirmed:
`issubclass(SDR, LTMLE)` and `issubclass(IPSI, LTMLE)` are `False`, and
`_SequentialEstimator.__subclasses__()` is `[LTMLE, SDR, IPSI]`.

Fix: rebase F3, C2 and C6 on `REPEATED_OUTCOME_REFUSAL` and the new `_sequential_methods`
branch. C2 rewrites the constant (no roadmap row). C6 replaces the `is_repeated` branch with the
allowlist. Update the line numbers.

### L2. LOW. Several gated control limits are not stated

§5.2 requires every gated control to reach its own exact limit. The fast tier must pin these
limits, and the plan omits some (`probes/limits_extra.out` items 1 and 3):

| family | cell | limit |
| --- | --- | --- |
| SDR C2 `both_wrong` | `rule_vs_never_t3` | +0.82 EIF-SE at 2,000 |
| SDR `correction_necessity` | `rule_vs_never_t3` | +0.80 at 2,000 |
| SDR `correction_necessity` | `always_vs_never_t3` | +2.07 at 2,000 |
| SDR N3 | `rule_vs_never_t3` | +0.91 at 8,000 (the smallest N3 gap) |
| IPSI `single_robustness` control | `0.5 vs 1` at `t = 3` | −4.40 at 2,000 |
| IPSI `single_robustness` control | `2 vs 1` at `t = 3` | +4.29 at 2,000 |

Every one clears the 0.25 margin.

Each of the following stated limit was recomputed and matches:

- SDR `both_wrong`: −1.82, +1.03, −0.76, +2.07.
- SDR N3: −1.61, +0.97, −1.07, +1.86.
- `correction_necessity` means: −1.82, +1.03, −0.79.
- IPSI `single_robustness` control: −2.23, +1.94.
- IPSI not-DR: +0.0028 (0.21 SE).
- Markov mechanisms: 0.32 and 0.39 SE at 8,000.
- Absorbing gaps: 22.8 to 36.1 SE at 8,000.
- History-free gaps: −1.79 and +0.88 SE at 8,000.
- Contrasts: 5.26 to 6.67 SE.
- Truths and EIF SDs of the §5.1 table: all nine.
- Return-to-zero minimum: 0.1545.
- Cross-horizon correlations: 0.007, 0.25, 0.001.
- Fallback mass: 0.53% to 0.92% at node 3, `n = 8,000`.
- Pairing smallest cell: 0.0016.

Fix: add the six rows to §5.3 and §5.4, and to the C9 pin tests.

### L3. LOW. The pairing learner's limit and gaps cite a different key

§5.3 "why this learner" cites `sdr_limits.py`'s "pairing" row, which keys on `(W, Y_{<t})`. The
declared learner keys on `Y_{<t}` alone. Both limits equal the truth (known ratios make
`E[φ_1(m̄, r)] = ψ` for any `m̄`). So the claim holds. The "truth-gate necessity" gaps differ by
key, though.

At `n = 12,000` with the declared key (`probes/limits_extra.out` item 4):

| cell | gap (EIF-SE) |
| --- | --- |
| `never@1`, `always@1` | −0.57, +0.52 |
| `never@2`, `always@2`, `rule@2` | −1.24, +1.00, −0.15 |
| `never@3`, `always@3`, `rule@3` | −1.61, +1.21, −0.24 |

With `(W, Y_{<t})`, the `h = 3` gaps are −0.45 and +0.29. So the necessity covers six cells,
not two. The plan's −1.62 and +1.22 are the `y_only` row of `pairing_gap.py` scaled by √6.

Fix: cite one script with the declared key, list all six cells, and pin them.

### L4. LOW. M1 is listed as failing E4

§4.2 lists X32a M1 (the absorbing seed) as failing "E4/E6 (IPSI)". E4 compares two law-side
functionals and reads no cleverly code, so no source mutation can fail it.

Fix: list M1 as failing E6, E2 and W1.

### L5. LOW. Notation and source-wording corrections

- §2.1: Kim's `X_t` does not hold `Y_{t−1}`. Kim's history is
  `H_t = (X̄_t, Ā_{t−1}, Ȳ_{t−1})`, so `X_t` ↔ `L_t` and `Y_{t−1}` is a separate component.
- §2.3: Theorem 5.1 states convergence in `ℓ^∞(D)`. The `(δ_1, t_1), (δ_2, t_2)` covariance and
  the multiplier band's supremum over `δ ∈ D, 1 ≤ t ≤ T` give the joint index. Say that, rather
  than "uniform over `δ ∈ D` and `1 ≤ t ≤ T`" as the theorem's own wording.
- §5.1: `C_t` reads `W` only at `t = 1`. For `t ≥ 2`, `_REPEATED_C` holds `(L_t, Y_{t−1}, A_t, Y_{t−2})`.
- The name C5 means both a code change (§3) and the booster family (§5). The name `CONTINUOUS`
  means two laws (`tests/discrete_law_repeated.py` and `ltmle_repeated_law.py`). Rename one of
  each.

### L6. LOW. The IPSI `n` argument covers `BINARY` only

§5.4's `n = 8,000` argument cites a fallback-read mass of 0.5% to 0.9% at node 3. On
`CONTINUOUS` (the C6 arm) the node-3 key has 432 history-arm cells. The fallback-read mass at
`n = 8,000` is then 2.1% in sample and 2.7% at five folds (`probes/fallback_continuous.py`). By
single robustness this still enters only through the product term. But it is three times the
cited figure.

Fix: P5 reports the C6 fallback mass. Declare an escalation for C6 under the corrected H1 rule.

### L7. LOW. 400-draw primary pilots inflate `R` when a cell reads low

P1 and P4 draw 400 replicates. X32a's P1 drew 2,000. From `probes/sizing.py`:

| lowest pilot coverage | `R`, 400-draw pilot | `R`, 2,000-draw pilot |
| --- | --- | --- |
| 0.945 | 2,400 | 2,400 |
| 0.94 | 3,600 (SDR), 3,200 (IPSI) | 2,400 |
| 0.935 | 5,200 | 2,800 |

The cleverly-side pilot costs about one CPU-hour at 2,000 draws.

Fix: run P1 (cleverly side) and P4 at 2,000 draws. This also removes most of H1.

### L8. LOW. No exact witness of sequential double robustness at a mixed pattern

The docs will claim Díaz Lemma 4 per horizon. No sampled family can power it: SDR and LTMLE
differ by ≤ 0.34 EIF-SE (`sdr_limits.out`, `P_D2`). That makes the §5.3 decision sound. But an
exact witness costs little and is not vacuous:

- `SDR` under `P_D1` or `P_D2` nuisances on the exact `T = 2` law equals the truth.
- A non-sequential DR estimator with the same nuisances differs by a declared nonzero amount.

Fix: add the witness as E2b.

## Checks that pass

- The X32a law is a sound choice:
  - It is non-absorbing (return to zero ≥ 0.154).
  - It has depth-two history, informative mechanisms given `Y`, and exact enumeration.
  - The main-terms GLM mechanisms are correctly specified for `IPSI` too: `history_design(3)`
    holds `A_1, A_2`, and the true treatment logit is linear in `(W, L_t, Y_{t−1}, A_{t−1},
    Y_{t−2})`.
  - A new law would power only the not-DR and second-order-mechanism claims, which E7 records
    exactly.
- The SDR primary design is valid. Known ratios make the `Y_{<t}` learner's correction nonzero
  in every replicate, and they keep the truth and coverage gates valid. The lmtp cell at the
  shifted arm equals the cleverly follower cell, and `pairing_n.py` counts training-cell
  emptiness, an upper bound on the NA event. G1r confirms the lmtp side, and lmtp internals
  were not checked (see Sources).
- `IPSI` N2 uses coarse cell means for `π` and `ω` as well as `m`. All nuisances are coarse
  projections, so the one-step residual and mechanism terms have mean zero and the limit is the
  coarse tilt functional. `SDR` N2 needs only `m` coarse-correct (Lemma 4), as X32a's
  `history_free_fit` does.
- Mutations N1 to N7 and X32a M2, M3, M5', M6 to M9 each have a witness that sees a nonzero
  difference. The exceptions are L4 and the missing dropout mutation (M2).
- The `IPSI` `n = 8,000` argument (parametric `π̂`, `ω̂`, single robustness) is correct for
  `BINARY`. H1 and L6 concern its rules, not its reasoning.

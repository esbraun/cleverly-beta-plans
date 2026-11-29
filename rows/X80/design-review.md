# X80 design review: `option-ratio-trim-hazard` (declared at cleverly-tmle c50e270)

**Verdict: queue after fixes.** No blocker. Four should-fixes. Three of them change the
declaration, so they must land before the pilot or the run: the red-cell reading against the gate
(item 5), naming the primary truth row in the reading, and the vacuous node-2/3 share rows
(item 6). The law, truths, thresholds, gated limits, control power and replicate count hold. I
recomputed them independently, and a 100-draw probe settles item 3.

Probes (all under scratch, `/tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/dreview/`):
`independent.py` (own quadrature and own iterative TMLE, no law-module code), `probe.py` (100
draws at n = 2,000 on a private seed, three in-sample per-horizon fits, 38 s), `sizing.py`,
`counts.py`, `later_node_mutation.py`.

## Gated cells

Pass probabilities are at R = 1,000, with margin 0.25 SD at the 99% level
(`repeated_sizing.bias_equivalent_probability` / `bias_discriminated_probability`). For a
positive the bias is its true standardized bias. "Probe" values have a standard error of 0.10 SD,
so they are only indicative, and the pilot replaces them. A positive keeps a pass probability of at
least 0.90 up to a true bias of about 0.128 SD.

The smallest cell sizes are the same for every row of a fold setting:
- In sample, the arm-1 node-3 risk set has 496 rows and 17.6 events. The node-wise hazard fit
  (both arms pooled) sees at least 57 events, and the trimmed treated region (W < 0.747, A = 1)
  holds 320 units.
- Per 5-fold training split, the arm-1 node-3 risk set has 396 rows and 14.1 events. The hazard
  fit sees at least 46 events per node, and each held-out fold has 64 trimmed treated units.

| gated cell | role | pass probability at R = 1,000 | control power (gap, SD units) |
| --- | --- | --- | --- |
| hazard_trim_point/iterative_in_sample_always | + | probe b = +0.011: 1.0000; plan 0.05: 0.99991; 0.08: 0.9975 | n/a |
| hazard_trim_point/iterative_in_sample_policy | + | probe b = +0.030: 0.99999; plan 0.05: 0.99991 | n/a |
| hazard_trim_point/iterative_stacked_{always,policy} | + | plan 0.05: 0.99991; 0.08: 0.9975 | n/a |
| hazard_trim_point/one_step_in_sample_{always,policy} | + | plan 0.05: 0.99991; 0.08: 0.9975 | n/a |
| hazard_trim_point/one_step_stacked_{always,policy} | + | plan 0.05: 0.99991; 0.08: 0.9975 | n/a |
| hazard_trim_necessity/iterative_in_sample_always_trimmed | control | n/a | 1.0 at measured gap 3.18 (0.0428 / sampling SD 0.0135; 95% range 2.7 to 3.6) |
| hazard_trim_necessity/{iterative_stacked, one_step_in_sample, one_step_stacked}_always_trimmed | control | n/a | 1.0 (same limit within 2e-7; 2-draw probe of one_step_stacked gives the same spread). At the declared floor of 1.5 SD, power is 1.0 |
| hazard_trim_necessity/{iterative,one_step}_in_sample_{always,policy}_untrimmed | + | plan 0.05: 0.99991; 0.08: 0.9975 (exact limit 0, DR) | n/a |
| primary truth row (cleverly/LH/risk_regimen[always @ t=3], own stream) | + | same as the first row | n/a |

Family chance of at least one false red, taking the 13 gated positives as independent (an upper
bound, because they share draws):
- 0.0012 at 0.05 SD
- 0.033 at 0.08 SD
- 0.18 at 0.10 SD

The four controls add under 1e-100. Rule (i) at a 1,000-draw pilot keeps R = 1,000 up to pooled
pilot biases of about 0.05 SD. At 0.08 SD it raises R to 1,600 (point family) and 1,400
(necessity family), which the rule is allowed to do.

## Checks

1. **Law.** The estimand is well defined. Positivity is weak but bounded:
   - g(1 | W) ≥ 0.047 and g(0 | W) ≥ 0.27.
   - c ≥ 0.924, so the untrimmed weight is at most about 27, and `g_bounds` (0.01, 1) never binds.

   I recomputed every value independently in `independent.py` (dense Gauss-Legendre grid, own
   threshold root, own full-ε Newton iterative TMLE with W-blind node-wise λ̄_k(a)):
   - **Truths:** always 0.1521343, policy 0.1357091, never 0.0973838, equal to
     `test_the_truths`.
   - **Thresholds Q_0.95:** 2.126092, 1.488264, 1.731933. **Q_0.99:** 6.574654, 4.602258,
     2.959640. All six match `test_the_thresholds` to 1e-6. The probe's mean sample threshold
     is 2.1269.
   - **Node-1 trimmed shares:** 0.502172, 0.159677, 0.234122 at 0.95, matching the design
     test. The probe's sample mean is 0.5035.
   - **Gated limits (iterative, W-blind, 0.95):**
     - always −0.0428437156 against the declared −0.0428437075 (gap 8.0e-9);
     - policy −0.0329699952 against −0.0329700025 (gap 7.4e-9);
     - never +0.0062968599 against +0.0062968493 (gap 1.06e-8).
   - **Correct-hazard limits:** zero to 4e-16.
   - **WBlind** drops W and keeps A, node by node. This is confirmed because my construction
     makes that assumption and reproduces the declared limits.
2. **Controls.** The misspecified nuisance sits on the term the trim leaves. The W-blind hazard
   enters the remainder only through the trimmed share, and untrimmed double robustness removes
   it. The probe shows this on its draws:
   - W-blind trimmed always: bias −0.04303, SD 0.01348, against the limit −0.04284.
   - Correct trimmed always: +0.00023.

   The measured gap is 3.18 SD, so power is 1.0. The gate is magnitude only (see S3).
3. **Ladder.** At n = 2,000 every node, arm and fold keeps at least 14 arm-1 events per training
   split and at least 46 events per node-wise hazard fit (which pools both arms with 3
   parameters). That is adequate.
4. **Pass probabilities.** See the table. The study is designed with a chance of a red row of
   about 0.001.
5. **Something to measure.** Every gated cell measures. The node-2/3 share rows do not (S4).
6. **Comparator.** None is right. `lmtp` trims iterated-mean ratios and fits no hazard, and
   `survtmle`/`concrete` bound below. A different estimator's trimmed value would be no reference
   for this estimator's limit, while the exact truth and the exact limits are.
7. **Declaration.** It is declared before the run. The publication policy is `reporting`. It is
   inconsistent with the gate on one branch (S1) and silent on the primary truth row (S2).

## The six flagged items

1. **Pilot of 1,000 draws: accept.** At 200 draws with correlation one, rule (i) needs 2,200
   (point) and 1,800 (necessity) even at zero bias, and 4,600 at 0.05 SD. At 1,000 draws it
   needs 800 and 600 at zero bias and exactly 1,000 at 0.05 SD. The pilot costs about 1.9 CPU-h
   (6.8 CPU-s per draw of 16 fits). The correlation of one is the cautious choice: it gives the
   largest variance of the pooled pilot mean.
2. **Family names: accept.** `hazard_trim_*` cannot collide with the sibling's `trim_*` in
   `descriptions.PROPERTIES`, which is keyed globally.
3. **Pre-pilot control floor: settled, no change.** The probe's sampling SD of the W-blind
   trimmed always fit is 0.0135. It lies between the trimmed plug-in curve (0.0077, a gap of
   5.55) and the untrimmed efficient curve (0.0238, a gap of 1.80). The true gap, 3.18, clears
   the 1.5 floor with power 1.0, so the efficient-curve bracket was the safe side.

   The same probe shows something to narrate. For the correct trimmed fit the plug-in SE is 0.0078
   against a sampling SD of 0.0204 (ratio 0.38). The primary's published plug-in coverage will
   therefore read about 0.55 (see N2).
4. **D2 false-reading figure: correct.** At the exact smallest red value 0.168545 I get
   1.20e-27 (both `d2_finite_sample` and my own one-line normal computation), with power 0.935.
   `regenerate.py` says "about 1e-27", which is right. Plan section 5 (plan.md:446) says "below
   10^-27", which is wrong by a factor of 1.2 (N1).
5. **Gate against the reading: the gate is right and the declaration is wrong** (S1).
6. **Trimmed-share rows: vacuous at nodes 2 and 3, and the law never caps a later-node factor**
   (S4). A fast-tier witness covers the later-node cap. The law need not change.

## Findings

### S1 (should-fix, changes the declaration): the finite-sample branch for a bias positive contradicts the guide and the gate

- **The declaration.** `tests/canonical/option_ratio_trim_hazard/regenerate.py:52-54` (and
  plan section 5): "A finite-sample reading (D1 green, D2 shrinking) keeps the cell red, sends it
  to `reporting` with an owner row".
- **The guide.** `guide/studies.md:118-121` allows a finite-sample red only for a *calibration*
  row: "Any other red row is a defect suspect".
- **The gate.** `gating_findings` (`tests/studies/mtp_study_tools.py:305-310, 343-348`) enforces
  the guide. A red row outside the `interval_calibration` positives is reported as "a defect
  suspect" whatever the owner. Every gated row of this study is a bias row, so
  `test_no_gated_cell_reads_an_inadmissible_red` (`test_option_ratio_trim_hazard_design.py:550-554`)
  would fail on the committed tables of any finite-sample red.
- **The consequence.** The declared outcome could not be carried out without editing the gate
  after a verdict was seen.
- **Fix.** Delete the finite-sample owner-row branch. A red bias positive with D1 green and no
  defect found, whatever D2 reads, takes the defect-suspect end that is already declared: the
  composition leaves `G65` and the row returns to plan review. D2 stays as a diagnosis.
- **Also clarify D2.** A chance red (true bias near zero) reads near zero at 4n. That is
  "inconclusive" with probability 0.94 (`d2_finite_sample(2400, 0.1685, at_4n=0)` = 0.06 for
  the finite-sample reading). Name that outcome ("no bias at 4n") explicitly rather than folding
  it into "inconclusive".
- **Sibling.** The registered `option-ratio-trim` has the same text
  (`tests/canonical/option_ratio_trim/regenerate.py`, first bullet). That is out of scope here,
  but worth an ask.

### S2 (should-fix, changes the declaration): the primary truth row gates but the reading does not name it

- `test_no_gated_cell_reads_an_inadmissible_red` passes `truth_implementations=("cleverly",)`,
  so the point-only primary truth row gates (`mtp_study_tools.py:365-369`).
- `regenerate.py:20-22` lists only the 16 property cells.
- For that row the gate's finite-sample test reads the plug-in SE ratio and coverage. On a
  trimmed fit those are about 0.38 and 0.55, so a red primary is always a defect suspect. That is
  consistent with the guide but undeclared.
- **Fix.** Add the primary truth row to the reading (17 gated rows) with the same D1 to D3
  diagnosis and the defect-suspect end.

### S3 (should-fix, changes the declaration): a control passes on any large bias, of either sign

- `bias_role_verdicts` passes a control on `bias_discriminated` (`property_verdicts.py:284`),
  which is |gap| > margin (`repeated_sizing.py:198-211`).
- A broken trim that produced, say, +0.04 instead of −0.0428 would pass all four controls.
- The pilot pre-read (`test_each_control_reads_near_its_limit`, design test :495-502) checks the
  limit to 5 SE before the run, but nothing reads the run's own control means against
  `EXACT_BIAS`, which the summary already publishes.
- **Fix.** Add a post-run design-test check: each control's run bias has the sign of its exact
  limit and lies within 5 SE of it. The probe has −0.04303 against −0.04284, and the SE at
  R = 1,000 is 0.00043. Declare it in `regenerate.py`.

### S4 (should-fix, changes the declaration): 18 of the 27 share rows are structural zeros, and no study cell caps a later-node factor

- **Why no later factor is ever capped.**
  - Later-node factors are 1/c ≤ 1.0821 (`_option_trim_hazard_law.py:185-189`).
  - The smallest threshold is 1.488 (policy, 0.95).
  - A sample 1/ĉ would need ĉ < 0.67 to cross it, so no fit ever caps a factor at node 2 or 3.
  - The design test asserts these shares are exactly 0 (`:358-359`), and the probe's maximum over
    100 draws is 0.
- **Consequence.** The `share_*_node2` and `share_*_node3` rows (`canonical_option_ratio_trim_hazard.py:111-120`,
  `option_ratio_trim_hazard_properties.py:95-100`) are vacuous. They are reported only, so no gate
  is vacuous. The later nodes are still touched, through the carried node-1 cap.
- **A witness covers the later-node cap.**
  - The held-law hand check (`tests/unit/_hazard_ratio_trim_support.py:44-47`, QUANTILE 0.45,
    threshold below one) caps every later factor.
  - I applied a node-1-only cap mutation to `trimmed_level_weights` (`later_node_mutation.py`).
    It fails `check_held` for both algorithms, with 361/2,400 weights off (1.1378 against
    1.1111).
  - The study's consistency claim holds for any weight function (the martingale argument), so the
    law need not change.
- **Fix.**
  - Drop the node-2/3 share cells, which leaves 9 share rows and 57 cells, and update
    `test_the_record_declares_the_cells_the_module_builds` (16 + 32 + 27 becomes 16 + 32 + 9).
  - State in the declaration and the `G65` support row that the study's trim binds at node 1
    only, and that the later-node cap rests on the hand witness.
  - Optionally add that mutation as a named control in `RULE_MUTATIONS`. That is a fast-tier
    change and does not change the declaration.

### N1 (nit, plan text only): D2 figure

plan.md:446 should read "about 1.2e-27" (at 0.1685) rather than "below 10^-27".

### N2 (nit, no declaration change): published plug-in diagnostics

The primary's published plug-in coverage will be about 0.55 (SE ratio 0.38). The method-evidence
page should say so beside it so that it does not read as an interval failure.

### N3 (nit, comment only): the per-horizon limit is path-dependent

`_option_trim_hazard_law.py:103-111` says a per-horizon value "is fixed by its score equations".
My full-ε iterative TMLE solves the same trimmed score and lands at different points:
- at 0.99: always −0.01484533 against the declared −0.01483623 (9.1e-6); policy 2.0e-6 away;
  never 3.5e-8 away;
- at 0.95: within 1.1e-8, and never-treat sits just over the 1e-8 D1 tolerance.

D1 compares the package with itself, so nothing gated moves; these are reported cells. Reword the
comment ("fixed by its walk").

### N4 (nit, after the pilot): update the trim paragraph

`regenerate.py:64-66` quotes the control at "5.5 SDs of its trimmed influence curve". Once the
pilot lands, replace that with the sampling-SD gap (the probe gives about 3.2).

## Remediation (2026-11-29, cleverly-tmle c591c04, 8f1c709)

| finding | outcome | where | reason |
| --- | --- | --- | --- |
| S1 finite-sample branch | adopted | `regenerate.py` docstring ("The outcomes"); plan 5 red-cell reading; design test `test_the_reading_is_declared_before_the_run`, `test_no_row_of_the_study_has_an_owner` | Every gated row is a bias row; `guide/studies.md` keeps the finite-sample reading for calibration rows and `gating_findings` reports any other red property row as a defect suspect. The owner-row end is deleted: D1 green and no defect found, whatever D2 reads, leaves `G65` and returns to plan review. D2 is a diagnosis only and names *no bias at 4n* (interval contains 0 and lies below \|b\|/2): a chance red reads it with probability 0.935, a pure 1/n bias with 0.005, a nonzero limit with 7e-51 (`test_the_d2_no_bias_reading`). No D2 reading alone buys a rerun. |
| S1 sibling `option-ratio-trim` | not changed here | open | Out of scope (registered study); raised as an ask for the coordinator. |
| S2 primary truth row | adopted | `regenerate.py` ("The 17 gated rows"); canonical module docstring; README; plan 5; design test `GATED_TRUTH`, `gated_positives() == 13` | The gate passes `truth_implementations=("cleverly",)`, so the row gates. D1 (limit zero), D2 and D3 apply to it, and it takes the defect-suspect end; the gate's finite-sample truth branch needs an SE ratio near one, which the trimmed plug-in (about 0.38) lacks, and the reading does not use it. |
| S3 control sign | adopted | `regenerate.CONTROL_LIMIT_SE = 5.0`; design test `test_each_control_reads_its_exact_limit` (post-run, committed table), `test_the_control_limit_check`, pre-read `test_each_control_s_pilot_offset_keeps_the_limit_check`; plan 5 | Pass probability on the limit 1 - 5.7e-7; >= 0.9999 up to 0.04 SD offset; 0.90 up to 0.118 SD (a positive: 0.128). Probe offset 0.014 SD: > 1 - 1e-5. Raising R tightens it, so the pre-read re-reads it at the chosen R; a miss is a finding, not a tolerance change. Exercised on fake tables: on-limit passes, wrong sign and 0.3 SD off fail. |
| S4 node-2/3 shares | adopted | `PROPERTY_CELLS`, `SHARE_NODES = (1,)`, descriptions, README, regenerate "Trim", plan 5 "Trimmed share"; design test `test_the_trim_binds_at_node_1_only`, count 16 + 32 + 9 = 57 | 1/c <= 1.0821 < 1.488 (smallest threshold); a fitted c-hat would need < 0.672. Later-node cap named: `test_longitudinal_ratio_trim_hazard.py::TestTheHandConstruction::test_the_held_weights_equal_the_hand_construction`. |
| S4 optional mutation | adopted | `RULE_MUTATIONS["node_one_only"]` (c591c04) | The review's probe mutation, now a named fast-tier control; it fails the held check. |
| N1 plan D2 figure | adopted | plan 5 D2 | 1.2e-27 at 0.1685 (design test `pytest.approx(1.2e-27, rel=0.01)`). Power restated 0.93 (0.9347), was 0.94. |
| N2 plug-in diagnostics | adopted | `regenerate.py` "Published diagnostics", README, plan 5 Primary | SE ratio about 0.4, coverage about 0.55, stated beside the values on the method-evidence page (plan 7, when written). |
| N3 path-dependent limit | adopted | `_option_trim_hazard_law.py` `DECLARED_TOLERANCE` comment; plan 5 D1 | "fixed by the package's walk", with the 1.1e-8 / 9.1e-6 measurements; D1 compares the walk with itself. |
| N4 trim paragraph | adopted now | `regenerate.py` "Trim" | States the 5.5 / 1.8 SD bracket and the probe's 3.2 SD sampling gap; the pilot's SD replaces all three. |

Family chance of at least one red gated row (13 positives, 4 controls' discrimination and limit
checks, independent): 0.0012 at 0.05 SD, 0.033 at 0.08 SD (`test_the_family_false_red`); the
limit checks add about 2e-6.

# sparse-arm-support, revision F18: the step 6 declaration (DRAFT, revision 2)

**Status: draft revision 2, after the Opus design review 1 (`design-review-1.md`).** This is F18
plan step 6, which also carries X151-F5 0.2.12 plan sections 6 and 7. The fresh pilots' wave 1
sized every pilot cell at its base `R` ([section 7](#7-filling-the-pilot-sizes)). The registered
run still waits on the ATT input read ([section 5.1](#51-the-att-input-read-design-review-1-b-1-filed-before-any-draw)):
the study's `PENDING` names it, and `run` refuses a registered run until it is refiled. Then
Eric's go/no-go card ([section 7](#7-filling-the-pilot-sizes), last step). Nothing here has read a
registered draw.

- **Library:** cleverly-tmle branch `claude/x151-f5-v0212`.
  - Step 6 commits: `c6cacf52`, `9dc0d0e1`, `effed359`, `51c2c10e`, and the pilot fill and
    review 1 remediation `0a17f259e0d2a0a20c4463d41791393c83eb3261` (head).
  - All of them sit on top of step 5e at `96d25cc5`.
  - Nothing under `src/` changed. The pilots ran at `96d25cc5`.
- **Study files:**
  - `tests/studies/sparse_arm_support.py`
  - `tests/studies/sparse_arm_support_laws.py`
  - `tests/studies/sparse_arm_support_inputs.json`
  - test: `tests/unit/test_sparse_arm_support.py`
- **Probes and outputs:** `probes/` and `out/` beside this file.
- **Pilot read:** `../../F5/v0212/pilots/pilots-read-wave1.json`, read at the pilots' library
  `96d25cc5`. The step 6 study adds the scale cells to `CELLS` and `CALIBRATION`, and the pilot
  harness's `gated_readings()` adds them as well, so it was not read at the step 6 head.

## Changes since revision 1 (design review 1)

| finding | resolution | where |
| --- | --- | --- |
| B-1 | The ATT input read is filed with its decision rule before any draw; "larger R" is withdrawn from the options; rule 3′'s R is Eric's "twice R" call of 12-16, not E1; 0.462 is no longer attributed to `L0.01_noid`'s band | 5, 5.1, `att-read-brief.md`, `probes/att_read.py` |
| M-1 | `bare` is named the 0.2.11-interval witness. The factor's counted witnesses are the library's `test_arm_leverage.py` and `test_arm_leverage_derived.py`; the study reports the factor alone (`factor`) | 4 |
| M-2 | The five post-read control changes are declared departures D-7 to D-11, with D-12 for the null; the two earlier re-reads are committed; the bars and readings share `c6cacf52` | 4, 10 |
| M-3 | M2 and M3 are reported witnesses; M1 stays counted | 4 |
| M-4 | The null is reported, at R 2,400, with its 99% interval and mean √`shift`; the `MIN_POWER` statement is corrected | 4 |
| M-5 | The primaries test again holds every forecast to the target except a pinned `STATED` list; the family test pins the stated figure; the ATT pool test pins the held sums | 9 |
| M-6 | No pilot cell registers at N_max; the refiled family in both forms and the go/no-go card are filed | 5, 7 |
| m-1 | What `uncal` holds fixed, and why it fires | 4 |
| m-2 | `wrong_arm` is a wiring witness; its bar against the derivation | 4 |
| m-3 | Each low reading's R → ∞ predictive | 5 |
| m-4 | N = n / `supported_share`; `L0.04_id`'s held band counts keep their own 600 draws (`N_bands`); no cell moves to reported | 7 |
| m-5 | `DRTMLE_scale` at 800; the rounding, A3_ATT in sample and the DRTMLE configuration stated | 2 |
| m-6 | Cost basis: a10's measured SL time, `att3` at 0.72 s, the SL block gates nothing | 8 |
| m-7 | No change needed | — |
| m-8 | `att_rule1_pass` reads Holm's condition (`p(1) > α/m`); the forecast is unchanged at 0.462 | 5 |
| m-9 | Folded into M-4: the null is not counted, so no exemption remains | 4, 9 |
| m-10 | Folded into M-5 | 9 |
| m-11 | The run count is the band's expected count at E1's R; dev beside held | 5 |

## 1. What the run validates

**Constants** (step 5e, rule v3, `../../F5/v0212/results-v3.md`):

- R1s calibrated variance, k_min 20;
- the derived factor (`ARM_LEVERAGE_EXACT`), b 0 (card O-5);
- no clustered term (`CLUSTER_ARM_ALLOWANCE` 0; the bracket shape has no effect);
- the df cap on weighted fits only;
- C2 and the count floor;
- F 20, F_att 24 (D-5), F_is 160 (D-6).

The study pins these in `PINS` and `SWITCHES`.

**F5's replacement and the owned clauses each gate reads.** The step 7 gates read the
sparse-arm interval as shipped. Each gate's clauses are the registered ones (section 3). F5's owned
over-width reds are not gated by this study. Their owning studies read them at the library-wide
re-run, which Eric scheduled after 0.2.12 and disclosed as pending.

| owned red | clause (plan 5.5) | status at the shipped constants (held) | route |
| --- | --- | --- | --- |
| I1, J ≤ 6 | few-cluster clause 2, 99% upper end ≤ 1.20 | forecast minimum 3.3e-107 | card O-2: owned exception; those intervals stay wide |
| I1, J 7-20; I3; I5 | as I1; I3's floor-design clauses | not forecast-cleared from 600 draws | X151-F5, consolidated re-run |
| I6 | calibration verdict: SE ratio 99% interval in [0.93, 1.07], coverage in (0.92, 0.98) | clears (plug-in ≥ 0.90) | regenerated at the re-run |
| I7 | the 1.20 screen at the 99% end, and the learner-assessment coverage clause | clears | regenerated at the re-run |
| I8 | 99% upper end of the SE ratio ≤ 1.07, and its coverage clauses | routed to its own study | its study |
| **I9**, ctmle-oat kappa_cubic ATE | 99% upper end of the SE ratio ≤ 1.07, and its coverage clauses | **does not clear**: ratio upper clause 0.56, coverage upper clause 0.09 (plug-in); point 1.025, down from 1.068 | see below |

**I9 is a red that step 7 is not expected to clear** (plan 5.7). It stays under X151-F5's
exception (`OWNED_PARAMETRIC_KEY`, `EXCEPTION_DECISIONS`). The consolidated re-run reads it at its
registered R, and S-6 takes it after that (`../../F5/v0212/diagnosis-5c.md` section 5). If the
re-run clears it, the exception keys change in the same commit (F5 plan 8, item 7).

## 2. Cells

Every cell reruns on fresh seeds (registered streams, `crc32("sparse-arm-support|" + cell)`).
Revision 5.2's cells keep their laws and roles.

**Added** (F18 step 7's table), on the scale law `_mix(120, 0.9, 0.0065, J=400, M=20)` unless
stated:

| cell | role | estimands | R |
| --- | --- | --- | --- |
| `scale_L0.0065_noid` | gated | EY1, ATE in `CALIBRATION` (EY0 reported) | 2,000 (sized by the pilots) |
| `scale_L0.0065_id` (clustered) | gated | EY1, ATE | 2,000 (sized) |
| `scale_rigidQ` (P04 a6's Q: logistic on A, W0-W5, A·W3, without v) | gated under card O-4 | EY1, ATE | 2,000 (sized; O-4's bound is 6,000) |
| `scale_noise30` (30 N(0,1) columns in g's design; Q drops them) | gated | EY1, ATE | 2,000 (sized) |
| `ladder_n4000`, `_mix(60, 0.9, 0.013, J=200, M=20)` | gated | EY1, ATE | 2,000 (sized) |
| `scale_IS` (in sample) | **reported** (card O-3: F_is is 160) | ID3 | 2,000 |
| `A3_ATT`, `_arm3(0.03)`, the ATT of each arm against 0, in sample | **reported** (Eric, 12-21 16:06Z) | att[1 vs 0], att[2 vs 0] | 2,000 |
| `SL_scale` (default learner) | reported | ATE, EY1 | 400 |
| `scale_n32000`, `_mix(480, 0.9, 0.00323, J=1600, M=20)` | reported | ID3 | 400 |
| `DRTMLE_scale` (`DRTMLE`, least-squares reduced regressions) | reported | ATE, EY1 | 800 |
| `M1_identity` | counted control (section 4) | ATE, EY1 | 2,000 |
| `M2_shuffled`, `M3_complement` | reported witnesses (section 4) | ATE, EY1 | 400 / 400 |
| `null_v_only` (unpenalized logistic g on v) | reported witness (section 4) | ATE, EY1 | 2,400 |

**Resized by the predictive sizing** (section 5), from held draws. None of these is a pilot cell:

| cell | revision 5.2 R | revision F18 R | binding reading |
| --- | --- | --- | --- |
| `iid_equal100` | 8,000 | 10,400 | EY1 |
| `ATT30_0.9_noid` | 4,000 | 6,000 | ATT |
| `A3` | 8,400 | 8,800 | ate[1 vs 0] |

**Deviations from F18 step 7's table:**

- **R values are multiples of 400.** The study's `R` is a multiple of 400 (`R_STEP`), so:
  - 500 becomes 400 on `SL_scale`, `M2_shuffled` and `M3_complement`. On `SL_scale` that widens
    the reported intervals by about 12% against 500; a step up to 800 would cost about 33-51
    core-h more, which the reported cell does not buy;
  - 500 becomes 800 on `DRTMLE_scale` (review 1, m-5): about 0.5 core-h more;
  - 300 becomes 400 on `scale_n32000`;
  - 1,000 becomes 2,400 on the null (review 1, M-4: its 99% interval, about 0.09 wide, then sits
    inside its 0.15 band).
- **A3_ATT is fitted in sample.** It runs at n 2,000 as A3 does, the way the harness, the held
  block and the pilots fit it, which is what Eric's decision read. The table's "8,400" was A3's R,
  not its n. `arm3`'s ATT equals its ATE: the propensity reads v alone, Y reads (A, W), and W is
  independent of v.
- **`DRTMLE_scale` reads least-squares reduced regressions.** The default is impossible here: D2's
  outcome learner is a classifier, and `DRTMLE` refuses a classifier in its two signed slots.
  Linear reductions are not the flexible `Q_r` the library's docstring asks for in the
  treatment-correct regime, so the reported reading speaks for this configuration only.
- **The M1-M3 controls and the null are paired.** Each refits the first R draws of
  `scale_L0.0065_noid` (the null's draws 2,000-2,399 have no shipped partner and enter only its
  SE ratio). See section 4 for why.

## 3. Gates

Revision 5.2's gates are unchanged. **The new cells' gates use the registered lower-end reading**
(F5 plan 6.1), and this declaration **withdraws F18 step 7's point text** ("coverage ≥ 0.935 and
shipped SE/SD ≥ 0.93"). Each new gated reading is in `CALIBRATION` and passes when both hold:

- the 99% Clopper-Pearson lower end of supported coverage is at least 0.92;
- the 99% bootstrap lower end of the SE ratio is at least 0.92.

## 4. Mutation controls

**Why the controls change.** Re-read on the step 5c dev records at the shipped key
(`none|weighted|+0.0`, `probes/controls_reread.py`, `out/controls.json`). Power is the study's
predictive probability at the registered band counts (stratum about 17,200 con and 17,600 arm;
boundary about 13,500; near-floor about 9,800).

| revision 5.2 control | dev reading | P(fire) at registered n | why |
| --- | --- | --- | --- |
| `A0` (replay at κ = 0), stratum, either group | identical to shipped: con 0.9531, arm 0.9554 | 0.021 | κ = 0 is shipped (review 1, B-1) |
| `raw` (uncorrected), boundary band, both groups | con 0.9393 (988), arm 0.9424 (990) | 0.001 | the calibrated variance alone nearly covers at c_lab ≥ F |
| `wrong_arm`, coverage of newly supported fits on `L0.02_id` EY1 | 101/107 = 0.944 (refit at 5e reproduces it) | 0.39 | same |

**Candidates read for A0's replacement** (stratum, either group fails 0.935):

| candidate | con | arm | P(fire) |
| --- | --- | --- | --- |
| m = 1, the uncorrected interval (`t(ref_df)` on clustered fits) | 0.9379 | 0.9444 | 0.712 |
| **shipped interval, variance at the raw ĝ (half width / √shift)** | **0.9346** | **0.9373** | **0.930** |
| the exact uncalibrated replay (step 5c's `raw` variant) | 0.9346 | 0.9366 | 0.937 |
| neither fix | 0.9214 | 0.9179 | ≈ 1.0 |

The m = 1 row was read three ways (M-2): the committed re-read takes the library's own
uncorrected interval, the cluster rule's `t(ref_df)` on a clustered fit and the normal otherwise
(P 0.712). Two earlier re-reads, now committed as `out/controls_fork_normal.json` (the normal on
every fit, P 0.964) and `out/controls_fork_t99.json` (`t(99)` on every fit, P 0.919), read
narrower references. The committed one is the least powerful of the three and the only one that
is the library's interval.

**Counted controls** (`MUTATIONS`):

| control | what it reads | fires when | dev | held (forecast input) | power |
| --- | --- | --- | --- | --- | --- |
| **`uncal`** (replaces `A0`) | stratum, shipped interval with half width / √shift (`derived`) | either group's 99% lower end < 0.935 | con 0.9346 (1,514), arm 0.9373 (1,546) | con 0.9349 (1,491), arm 0.9337 (1,523) | 0.962 |
| **`bare`** (replaces `raw`): the 0.2.11 interval | near-floor band, uncorrected interval with half width / √shift (both fixes removed) | either group's 99% lower end < 0.92 (the band gate fails) | con 0.899 (713), arm 0.890 (712) | con 0.916 (706), arm 0.900 (699) | 0.999 |
| **`wrong_arm`** (re-specified): a wiring witness | `L0.02_id` EY1 labelled share, shipped minus mutated | drop ≥ 0.10 (`WRONG_ARM_SHARE_DROP`) | 0.178 → 0.002, drop 0.177 | drop 0.212 (sd 0.41 a draw) | 1.000 |
| `att_weight` (kept) | `mix6_noid` ATT, newly supported fits | 99% lower end < 0.92 on ≥ 200 fits | 478/545 = 0.877, lower 0.837 (refit at 5e) | the same | 1.000 |
| `weights_ignored` (kept) | `C4` EY1 | share drop ≥ 0.25 and median width ratio ≥ 1.05 | 0.79 and 1.094 (refit at 5e) | deterministic | read in the smoke |
| **M1** (identity calibration) | paired width ratio on scale_L0.0065_noid's draws | ≤ 0.95 on EY1 and ATE | 0.834, 0.840 (300 draws) | the same | 1.000 |

Every counted control's power is at least `MIN_POWER` (0.90), and the unit test holds each to it
with no exemption. Revision 1 said the null's 0.944 was "under `MIN_POWER`"; that was wrong
(`MIN_POWER` is 0.90), and the null is no longer counted.

**Reported witnesses** (`REPORTED_CONTROLS` and `factor`, in the report's `witnesses`; never
gated):

| witness | what it reports | dev | why reported |
| --- | --- | --- | --- |
| `factor` (M-1) | near-floor band under the uncorrected interval (the shipped one less the factor, calibrated variance kept), per group, and the median width multiplier, shipped over uncorrected | con 0.931 (713), arm 0.933 (712); P(fail) at registered n 0.535 near-floor, 0.08 boundary | the factor alone no longer fires a coverage gate |
| M2 (ĝ ranks shuffled) | paired width ratio, SE ratio, coverage, mean √shift | 0.931, 0.933; SE ratio 1.036 | M-3 |
| M3 (level sets fitted against 1(A ≠ a); rescaled on the true indicator) | as M2 | 0.942, 0.943 (bootstrap SD 0.0015); coverage 0.963 | M-3 |
| null (correct parametric g, R 2,400) | SE ratio point and its 99% interval against [0.95, 1.10]; mean √shift; paired width ratio | 1.110, 1.110 (300; shipped 1.113, 1.110 on the same draws) | M-4 |

**Notes:**

- **`uncal` vs `A0` (m-1).** `uncal` is the shipped interval with the calibration's variance
  shift divided out, computed from the stored `shift` (`PropensityCalibration.shift`, recorded per
  fit). It keeps the calibrated counts (c, the label and the support mask) and the df: a hybrid,
  not the exact uncalibrated fit. The exact uncalibrated replay reads P 0.937 against its 0.930,
  so the hybrid costs nothing. It fires because the shipped stratum (about 0.946) sits about one
  point above the bar, and at about 17,000 fits a true coverage near 0.935 reads a lower end of
  about 0.930. Unlike `A0`, it can fail under the shipped rule.
- **`bare` is the 0.2.11-interval witness (M-1).** It removes both fixes, so it tests the band
  gates against the interval 0.2.11 shipped before R1s and F5: a real regression scenario, read on
  the band's own semantics (the gate fails when either group fails). Revision 5.2's `raw` required
  both groups; on held, the both-groups form reads 0.847. The near-floor band replaces the
  boundary band, which reads 0.866 with both groups on dev.
- **The factor's witness (M-1).** No mutation that removes one fix alone reaches power on a band
  (the factor alone 0.535 near-floor; R1s alone, `raw` g with the shipped factor, 0.736). So the
  study now carries no counted witness of the factor, and that is itself a finding: under R1s the
  factor is worth about one coverage point at c_lab ≥ F. I chose to **name the library's
  `tests/unit/test_arm_leverage.py` and `test_arm_leverage_derived.py` as the factor's counted
  witnesses**, and to report the factor alone in the study, rather than add a count-form width
  check. The reason: no bar on the run's width can be fixed from the formula alone. The factor
  multiplies the **variance**; at c in [F, 4F/3) the first-order form gives a half width of at
  least √(1 + 2/c) ≈ 1.037, below the review's 1.05, so that bar would sit above what the formula
  guarantees. And the derived factor that ships reads each arm's leverage pieces and, on a
  contrast, the arms' residual shares, so its size on the band is a property of the draws, not of
  c. A bar set from the run would be a bar set from a read. The library tests check the derived
  factor against exact fixtures (`(1 + (1 + b)B) / (1 − 2A + B)`, the contrast's share-weighted
  combination, the cap) with nonzero witnesses; the study's parity gate checks that every shipped
  interval is the library's replay at the shipped constants.
- **`wrong_arm` is a wiring witness (m-2).** It fires only if the arm count is read from the
  right arm, and its drop is about the shipped labelled share (0.18-0.21) whatever the law does,
  so it says nothing about harm. Its bar of 0.10 was set beside the reading it quotes (D-8). The
  derivation the review suggests, half the shipped labelled share's 99% Jeffreys lower end on held
  (128 of 600: 0.173), gives 0.086. The filed 0.10 is above it and is kept: lowering it would
  loosen a bar. The newly supported fits' coverage is still reported; under R1s it no longer
  fails, which is itself a finding: the arm count no longer decides coverage.
- **M2 and M3 are reported (M-3).** `calibration_control` patches only `calibrate`, the
  level-set fit: M2 shuffles the score, M3 fits 1 − 1(A = a). `level_rescaled` then rescales each
  level set on the **true** indicator and keeps ĝ's shape, so both come out as a wrong partition,
  still balanced, and narrow the interval by only 6-7% against M1's 16%. Their bar has no
  derivation and sits 0.007-0.019 from their readings, and what they witness is already witnessed
  by the library's U4 tests (`test_propensity_calibration.py`) and by the study's
  `test_the_calibration_controls_change_the_fit`. M1 stays counted: it narrows by 16%, and its
  unpaired SE ratio is 0.93 on dev.
- **The null is reported (M-4).** At R 1,200 its SE ratio's 99% interval (about 0.12-0.16 wide)
  was wider than its band (0.15), so only the point could be read, and the only post-R1s reading,
  1.110 / 1.110, is outside [0.95, 1.10]. Revision 1's forecast of 0.944 passed only by pooling
  P03's 1,200 pre-R1s draws. The band was filed in F18 plan step 7 before any read and is not
  resized. At R 2,400 the reported interval is about 0.09 wide. The mean √`shift` on its fits is
  the paired, almost noise-free measure of what R1s does to a correctly specified g. If Eric wants
  a counted null, the only form this declaration would count is a √`shift` bar fixed from theory
  before any read; the SE-ratio point is not counted.

**Declared departures** (M-2). Each control below was re-specified after a read showed its
registered form would not fire. For a mutation control firing is passing, so each change makes the
control easier to pass, the guide's "Never game" test. Each was needed, because a control that
cannot fire under a working fix has to be replaced (X151-F5 diagnosis review 1, B-1). They are
post-hoc calls of the same kind as D-1 to D-6, and they go on Eric's go/no-go card
([section 7](#7-filling-the-pilot-sizes)).

| departure | control | registered form (rev 5.2 / F18 plan step 7) | read | new form | what it tests now |
| --- | --- | --- | --- | --- | --- |
| **D-7** | `raw` → `bare` | boundary band, both groups, factor removed | P 0.001 | near-floor band, either group, both fixes removed | the 0.2.11 interval, not the factor alone; the factor's counted witnesses are the library tests (M-1) |
| **D-8** | `wrong_arm` | coverage of the newly supported fits | 0.944 on 107, P 0.39 | labelled-share drop ≥ 0.10 | the arm count's wiring, not harm (m-2) |
| **D-9** | M1 | SE/SD ≤ 0.93 | dev 0.929 / 0.932, a coin flip | paired width ratio ≤ 0.95 | the same component (the calibrated variance off), read without sd(ψ)'s noise |
| **D-10** | M2 | SE/SD ≤ 0.90 | 1.036 | paired width ratio ≤ 0.95, **reported** | a wrong level-set partition, rescaled on the true indicator (M-3) |
| **D-11** | M3 | coverage ≤ 0.90 | 0.963 | paired width ratio ≤ 0.95, **reported** | as D-10 (M-3) |
| **D-12** | null | SE ratio point in [0.95, 1.10], counted | 1.110 / 1.110 post-R1s (300 draws) | reported at R 2,400, with its interval and mean √shift | over-width on a correct g, owned by X151-F5; not gated here (M-4) |

**Were the bars set before their readings?** No numeric bar was lowered on the same statistic:
`COVERAGE_BAR`, `STRATUM_BAR` and the null band are unchanged.

- `CONTROL_WIDTH_BAR` 0.95: `controls_cells.py` ran through `control_reading` with the bar in
  place (its output is stamped 18:12Z), so "set before the paired read" is consistent with the
  records. But **`c6cacf52` holds the bar and the readings in one commit**, so the history cannot
  show the order, and the unpaired M2 and M3 readings come from the same probe run.
- `WRONG_ARM_SHARE_DROP` 0.10: set beside the dev reading its comment quotes.
- From here on a control's bar is committed before the probe that reads it. The ATT read's
  decision rule (5.1) was committed (plans `f05e364c`) before its driver and before any of its
  draws.

**Every other control still fires under the shipped constants** (dev refits at 5e,
`probes/controls_refit.py`): `att_weight` P ≈ 1.0; `weights_ignored` fires.

## 5. Sizing and the forecast

**Rule** (`sized_R`, F5 plan 6.2 and diagnosis-5c section 6, review 1 M-3):

1. Each gated cell's R is the smallest multiple of 400, from its base R (`DECLARED_R`: revision
   5.2's, or 2,000 on the added cells) to N_max, at which every gated reading of the cell passes
   with **predictive** probability at least 0.95 (`SIZING_TARGET`).
2. If no such R exists, the cell registers at N_max when every reading's **plug-in** there is at
   least 0.90 (B-1).
3. Otherwise the departure is confirmed:
   - `scale_rigidQ` is reported under card O-4;
   - any other cell returns to review.

N_max is 6,000 on the n = 8,000 cells and 12,000 elsewhere, including `ladder_n4000`. The plug-in
is filed as the guide's standard. The predictive figure is the decision number. A unit test checks
every gated cell against this rule. **No cell takes step 2**: every gated cell sizes at its base R
by step 1 (`out/family_forms.txt`).

**Forecast inputs** (`inputs()`):

- D-F18-2's held block at the shipped constants (`probes/held_inputs.py`, `out/held_inputs.json`);
- the fresh pilots' readings in place of the eight pilot cells' (section 7): a scale cell's
  1,200 fresh draws alone (plan 5.7), every other pilot cell's held and fresh draws together;
- the ATT gates' inputs (`att_pool`, `att_rule1`, `rule3`'s shares) stay on held until the ATT
  input read refiles them (5.1).

**The filed pilot readings** (`../../F5/v0212/pilots/pilots-read-wave1.json`; every one sizes at
its base R):

| reading | source | n | coverage | SE ratio (sd) | R | predictive at R | plug-in at R |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `scale_L0.0065_noid` EY1 / ATE | fresh | 1,198 | 0.962 / 0.962 | 1.015 (0.020) / 1.010 (0.021) | 2,000 | 0.983 / 0.965 | 1.000 / 0.999 |
| `scale_L0.0065_id` EY1 / ATE | fresh | 1,199 | 0.958 / 0.958 | 1.050 / 1.041 | 2,000 | 0.996 / 0.995 | 1.000 |
| `scale_rigidQ` EY1 / ATE | fresh | 1,196 | 0.971 / 0.965 | 1.070 / 1.077 | 2,000 | 1.000 / 1.000 | 1.000 |
| `scale_noise30` EY1 / ATE | fresh | 1,198 | 0.953 / 0.955 | 1.017 (0.022) / 1.012 (0.021) | 2,000 | 0.952 / 0.961 | 0.999 |
| `ladder_n4000` EY1 / ATE | held + fresh | 2,989 | 0.962 / 0.964 | 1.007 / 1.006 | 2,000 | 0.989 / 0.981 | 0.998 / 0.996 |
| `L0.04_id` ATE | held + fresh | 2,999 | 0.958 | 1.031 | 4,000 | 1.000 | 1.000 |
| `ATT30_0.6_noid` ATT | held + fresh | 3,000 | 0.947 | 0.996 | 4,000 | 0.994 | 1.000 |
| `IS_S0.03_3` ATT / EY0 (coverage only) | held + fresh | 2,982 / 3,000 | 0.949 / 0.954 | — | 8,800 | 1.000 / 1.000 | 1.000 |
| `scale_IS` EY1 / ATE (reported) | fresh | 0 supported at F_is 160 | — | — | 2,000 | — | — |
| `A3_ATT` att[1 vs 0] / att[2 vs 0] (reported) | held + fresh | 3,000 | 0.944 / 0.950 | 0.976 (0.012) / 1.003 | 2,000 | (0.764 / 0.966) | (0.865 / 0.994) |

**Every gated forecast** (`out/family_forms.txt`, the predictive beside the plug-in). Every gated
reading but the two ATT gates forecasts at least 0.95 at its R. The lowest of the rest, with each
one's R → ∞ predictive (m-3), so a refile that tips one is not a surprise:

| reading | R | predictive at R | R → ∞ | plug-in at R |
| --- | --- | --- | --- | --- |
| `A3` ate[1 vs 0] (coverage) | 8,800 | 0.951 | 0.991 | 1.000 |
| `iid_equal100` EY1 | 10,400 | 0.951 | 0.990 | 1.000 |
| `scale_noise30` EY1 | 2,000 | 0.952 | 1.000 | 0.999 |
| `ATT30_0.9_noid` ATT (coverage) | 6,000 | 0.952 | 0.994 | 1.000 |
| `A3_0.12` ate[2 vs 0] (coverage) | 9,200 | 0.959 | 0.992 | 1.000 |
| `scale_noise30` ATE | 2,000 | 0.961 | 1.000 | 0.999 |
| mutation `uncal` | — | 0.962 | — | 1.000 |
| `scale_L0.0065_noid` ATE | 2,000 | 0.965 | 1.000 | 0.999 |

The `iid_equal100`, `A3` and `ATT30_0.9_noid` sizes sit on a flat curve: their predictive is
input-limited near the target and the plug-in is 1.0, so R is barely the lever there (m-3). The
extra draws cost about 15 core-min.

**Family** (`family()`, every gated reading and counted mutation), as filed after the pilot fill:

| | predictive | plug-in |
| --- | --- | --- |
| every gated reading and counted mutation | **0.191** | 0.927 |
| without ATT rule 1′ and rule 3′ (a) on the ATT | 0.564 | 0.991 |
| ATT rule 1′ | 0.462 | 0.939 |
| rule 3′ (a) on the ATT | 0.731 | 0.996 |

Revision 1 stated 0.006 with the pilot cells at placeholders and 0.217 over the rest. The
difference: the pilot cells now read their fresh draws, and the null (0.944), M2 and M3 left the
count (M-3, M-4).

**The two ATT gates** (B-1). Both read D-F18-2's held block, 600 draws a cell, read five or more
times.

- **ATT rule 1′: 0.462 predictive, 0.939 plug-in.** On held, `L0.01_noid` reads 132 of 144 =
  0.917 on its `[F_att, 2F_att)` band; dev reads 135 of 144 = 0.938, and D7 (pre-R1s, 2,400
  draws) 0.952. 576 is that band's expected count at E1's R (2,400 × 144 / 600), not a reading.
  The band does not drive the forecast: with its truth fixed at 0.917 or at 0.95 and every other
  band left predictive, rule 1′ reads 0.589 or 0.623. The rest is the Jeffreys posterior's tail
  over 20 small bands (47-511 fits) read off one block; on dev other bands carry the weight. The
  forecast form reads Holm's condition, as the verdict does (m-8); it gives 0.462 either way.
- **Rule 3′ (a) on the ATT: 0.731 predictive, 0.996 plug-in.** The law share has not moved: held
  0.9921, D5's pre-R1s thousands 0.9923, dev 0.9958. The forecast fell from 0.984 because its
  input fell from 2,000-4,000 draws to 600, and R is not the lever (0.738 at 4R, 0.740 as
  R → ∞). Its R is Eric's "twice R" call of 12-16, not E1; revision 1 attributed it to E1.
- **The options, on statistical merit** (B-1):
  - **a fresh read of the ATT inputs: chosen** (5.1). About 2.3 core-h;
  - larger R: **withdrawn**. It lowers rule 1′'s forecast (0.462 → 0.259 at 2R on held) and
    leaves rule 3′ (a) capped, and it buys replications;
  - a higher F_att: rejected. No evidence calls for it, it would be a second post-hoc floor call,
    and it fails rule 3′ (a);
  - reporting the ATT gates with a shortfall, as A3_ATT: rejected. No shortfall is measured here
    (the pooled points pass), unlike A3_ATT's consistent one;
  - running with the held figure stated (the 12-16 precedent): kept as the outcome of 5.1 when no
    shortfall is confirmed, but on fresh inputs.
- **Expected after the read** (review 1's `q4c.txt`, truth at the dev + held points): rule 1′
  predictive about 0.87 (q10-q90 0.71-0.98), rule 3′ (a) about 0.99. Rule 1′ will stay in the
  0.8s with good data, because it is a minimum over 20 small Holm bands: that is the forecast's
  limit, not evidence against the run.

### 5.1 The ATT input read (design review 1, B-1), filed before any draw

The ATT gates' held forecasts (rule 1′ 0.462, rule 3′ (a) on the ATT 0.731) come from one
600-draw block, read five or more times. Design review 1 (B-1) found them to be an artefact of
those inputs, not a measured shortfall. This read replaces the inputs with fresh draws. It is
filed here, with its decision rule, before any of its draws is fitted. The library commit that
holds the rule's code is the one `att-read-brief.md` names; the smoke fitted only replicates the
read never reads (from 100,000 on).

**What is drawn.**

- **Stream:** `SeedSequence([18, 8, root, rep])`, spawned into two children (the draw's
  generator and the fit's `random_state`, as the study's `replicate_seeds` spawns them), `root`
  the study's `seed_root(cell)`. Dev is 5, held 6 and the pilots 7; no selection, forecast or
  pilot read stream 8.
- **Cells:** the eight E1 cells of `ATT_POOL` (`SATT0.02_3`, `SATT0.03_3`, `ATT30_0.9_noid`,
  `ATT15_0.85_noid`, `ATT15_0.8_noid`, `L0.01_noid`, `L0.02_noid`, `L0.03_noid`) and the three
  rule 3′ cells (`iid_equal100`, `iid_equal100_noid`, `ct_equal100`).
- **Draws:** replicates 0 to 2,399 of each, 26,400 in all, fitted through the step 6 study's
  `one_rep` (`run_unit`) at the brief's library commit, on two shards.
- **Driver:** `probes/att_read.py` (`run`, `status`, `smoke`, `read`).

**What is read, and nothing else.** From the fresh draws, per cell:

- each E1 cell's ATT, supported and covered counts in rule 1′'s four bands and in the ATT pool's
  two bands (`att_pool_counts`, as `summarize` reads them);
- each rule 3′ cell's share with `c_lab` at its floor on every estimand of `ATT4`, over the
  replicates that did not error (as `_rule3` reads it).

No other reading of these draws is taken. The calibration, coverage and band readings of the
eleven cells are not read, and rule 3′ (b)'s multiplier stays on held.

**What is refiled.** `inputs()["att_pool"]` (the eight E1 entries), `["att_rule1"]` and
`["rule3"]["shares"]` become held + fresh: counts summed, `N` 600 + 2,400. D7's four filed cells
keep their held entries. The development block (`probes/review1/devatt.json`) was the selecting
block; it is read as a sensitivity only, never pooled into the filed inputs.

**Decision rule** (on held + fresh, 3,000 draws a cell):

1. **Card to Eric**, on a confirmed shortfall, if any of these holds:
   - rule 1′ itself rejects a band: each band of at least `ATT_RULE1_MIN` (200) supported fits
     tests `binom.cdf(x, n, 0.935)`, one Holm family at 0.01 over every tested band of the eight
     cells, as `att_rule1` reads the run;
   - `L0.01_noid`'s `[F_att, 2F_att)` band reads a point coverage under 0.92;
   - rule 3′ (a)'s law share, `((iid_equal100 + iid_equal100_noid) / 2 + ct_equal100) / 2`, is
     under 0.99 on any estimand (the ATT is the one at issue).

   Only then is a stated limit consistent with A3_ATT's on the table. The card carries the
   reading, its 99% interval, the predictive and the plug-in, and the dev sensitivity.
2. **Otherwise, run at E1's R** (and the rule 3′ cells at their R), under the 12-16 precedent,
   with both forecasts stated for both gates: the predictive and the plug-in on held + fresh,
   and dev + held + fresh beside them as a sensitivity.

A replicate that errors is counted in no band and in no share. A cell with more than 0.5%
errored replicates (`ERROR_FLAG`) is reported to the row thread for diagnosis before the refile;
that alone does not route to Eric.

The read moves no `R`, no floor, no threshold and no bar. Larger R is not an option (B-1:
it lowers rule 1′'s forecast), nor is a higher F_att or moving the ATT gates to reported.

**Run and read.** `att-read-brief.md` is the runner brief: two Claude Cloud shards of 132 units
(13,200 draws) each, at most 2.5 core-h a shard. The smoke (24 draws a cell on replicates from
100,000 on, library `0a17f259`) measured 0.17-0.41 s a draw, about 0.31 on average, so the read is
about 2.3 core-h on this container and under 3.5 on the runners. The row thread runs the reader
afterwards (the brief's last section): it prints the decision and both forecasts, and with
`--write-inputs` refiles the inputs in the library.

## 6. Stated limits

- **A3_ATT** (Eric, "Report it with its 3% shortfall", 12-21 16:06Z): the three-arm ATT contrasts
  are reported, not gated. Held + fresh (3,000 draws) reads att[1 vs 0] SE/SD 0.976 (sd 0.012)
  with coverage 0.944; held alone read 0.971 and 0.942. Three-arm ATT intervals carry an SE about
  2-3% short; the docs (step 8) state this as a limit.
- **scale_IS** (card O-3): reported because F_is is 160, where no held or fresh fit is supported.
  In-sample scale fits are labelled.
- **I9** stays red (section 1).
- **`scale_rigidQ`** (card O-4) is gated: its fresh pilot sizes it at 2,000 (predictive 1.000 on
  both readings), within O-4's bound of 6,000. The held block had read 0.961 / 0.968 SE ratios on
  600 draws; the 1,200 fresh draws read 1.070 / 1.077.
- **The factor alone** no longer fires a coverage gate under R1s (section 4); its witnesses are
  the library's leverage tests.

## 7. Filling the pilot sizes

**Done** (library `0a17f259`), from `pilot-read` on wave 1 at library `96d25cc5`. Nothing was
flagged, so there was no wave 2.

1. **Refiled the readings.** Each pilot reading's `readings[cell/est]` in
   `sparse_arm_support_inputs.json` became:
   - `nsup` = n, `x` = round(coverage × n), `r` = ratio, `sb` = ratio_se;
   - `N` = round(n / `supported_share`), since `pilot-read` reports no draw count (m-4), and
     `share` = `nsup` / `N`;
   - `source` = "fresh pilot" (scale cells, N 1,200) or "held + fresh" (N 3,000).

   `pilot-read` reports no band counts and no median `c_lab`; a refiled reading drops them, except
   `L0.04_id` ATE, the one refiled reading that is a band member (near-floor and stratum,
   contrasts). It keeps its held band counts on their own 600 draws (`N_bands`), which
   `band_counts` reads, so its bands keep their held weight rather than being scaled by 600/3,000
   (m-4). `_source` says so. The study's forecasts reproduce `pilot-read`'s figures at each
   declared R to four decimals.
2. **Set each pilot cell's R to `sized_R`.** Every one sizes at its base R: the scale cells and
   `ladder_n4000` 2,000, `L0.04_id` and `ATT30_0.6_noid` 4,000, `IS_S0.03_3` 8,800. No `None`, so
   no cell moves to reported (had `scale_rigidQ` done so, it would also have left `CALIBRATION`
   and `DECLARED_R`; m-4).
3. **Emptied the pilot list** (`PILOT_PENDING` is gone; `PENDING` now names only the ATT read),
   restated the family in the module docstring (0.191, pinned by the unit test) and filled
   sections 5 and 8.
4. **M-6: the go/no-go.** With the pilots sized at their base R, M-6's concern falls away: **no
   gated cell registers at N_max** under B-1's plug-in fallback, and every gated reading but the
   two ATT gates forecasts at least 0.95 (section 5). The go/no-go point stays:
   1. after the ATT read (5.1), refile and restate the family in both forms (predictive and
      plug-in), and list any reading at N_max with its predictive (today: none);
   2. bring Eric the go/no-go card **before the GCP brief is finalized**. It carries: the ATT
      read's outcome and route; the family in both forms with and without the ATT gates; the
      declared departures D-7 to D-12 (section 4); whether he wants a counted null (only a
      √`shift` bar fixed from theory); the cost; and that **the gated verdict's risk sits in the
      core block** (about 17 core-h), while the SL block (about 96-114 core-h) is reported only
      and gates nothing (m-6).

## 8. Cost and placement

On the study's `COST` basis (`plan --shards 4 --sl-shards 4`):

| block | core-h (`COST` basis) | notes |
| --- | --- | --- |
| core (every cell but the default learners) | 11.4 | revision 1's 10.6 at the same R, plus `DRTMLE_scale` at 800 (+0.5), the null at 2,400 (+0.15) and `att3` at the runners' 0.72 s (+0.2) |
| sl (SL_L0.02_noid 2,000 at 114 s; SL_scale 400) | 114 | SL_scale at 456 s a fit is **scaled**, 4 × the 12-10 smoke's single 114 s SL fit. F18 probe P04's arm a10 (default library, g and Q cross-fitted, n 8,000, the same law) **measured** 296 s of wall time a fit (276-323 s over 120 fits; threading not recorded), which puts SL_scale at about 33 core-h, not 51, and the block at about 96 |
| ATT input read (5.1) | about 2.3 (smoke) | 26,400 draws at about 0.31 s; planned under 3.5 on the runners |

`COST` comes from the 12-10 smoke, and today's single-draw times run about 1.5 times it on scale
cells. Plan on about 17 core-h core and 96-114 sl. **5.6 (d)**: the sized core block is 11.4
against the declared 8.5, a ratio of 1.34, under the bound of 2. **The SL block gates nothing**:
every SL cell is reported, so the run's pass/fail risk costs the core block only.

**On 4 GCP Spot `c3d-standard-8` VMs (32 vCPUs):** about 0.5 h of core work and 3.0-3.6 h of SL
work a VM. With an hour for set-up and upload, reserve 4 × 6 = 24 VM-hours, about USD 3
(`guide/study-vm.md`). The driver supports any `--shard i/k` per block. Use k = 4 for both blocks,
one VM per index, `--jobs 8`. `gcp-runner-brief.md` gives the steps. It is a **DRAFT**: it needs
a privately provisioned runner, a laptop Remote Control session and Eric's go/no-go.

On two Claude Cloud runners (8 cores), the same work takes about 14-17 h of wall time.

## 9. Implementation notes

**Shared-test edits** (pre-approved), in `tests/unit/test_sparse_arm_support.py`:

- **Updated** for revision F18:
  - `test_cells_and_sizes_are_declared`: the added reported R (`DRTMLE_scale` 800, the null
    2,400); `DECLARED_R` covers the gated cells. The 172,400 total is gone; R is now 194,000.
  - `test_att_pool_mirrors_d7s_gated_cells`: the held inputs, with no D7 sums, and **the held
    sums pinned** (m-10): `[F_att, 2F_att)` reads 1,734 of 1,821 over the E1 eight and 2,645 of
    2,777 over D7's twelve. The ATT read's refile restates the pin.
  - `test_primaries_are_over_the_minimum_and_likely_to_pass` (M-5): every primary has its
    expected count over `MIN_SUPPORTED`; **every forecast** (calibration, coverage, bands, the ATT
    pool, rule 1′, rule 3′ and the counted mutations) reaches `SIZING_TARGET` except those in a
    named `STATED` dict, each held to its declared value to 3 dp with the decision it rests on:
    `att_rule1` 0.462 and `rule3a att` 0.731 (B-1, the ATT read pending).
  - `test_the_family_forecast_is_the_stated_one` (M-5): the family equals `STATED_FAMILY`
    (0.191) to 3 dp, sits under `FAMILY_BAR`, and the docstring states it.
  - `test_coverage_readings_are_the_in_sample_and_mostly_supported_rows`: `forecast_reading`.
  - `test_mutation_controls_have_power`: every counted mutation, **with no exemption**; M2, M3
    and the null are in `REPORTED_CONTROLS` and not in `MUTATIONS`.
- **Replaced:** `test_wrong_arm_reads_only_the_fits_it_newly_supports` by
  `test_wrong_arm_reads_the_labelled_share_drop`.
- **Added:**
  - `test_each_gated_cell_registers_at_its_predictive_size` (every gated cell, none pending)
  - `test_run_guard_refuses_a_registered_run_while_inputs_are_pending` (`PENDING` is the ATT
    read)
  - `test_the_derived_intervals_read_the_raw_propensity_variance` (nonzero witness at shift 1.44)
  - `test_the_stratum_and_near_floor_controls_fire_on_their_derived_intervals` (a group-wise
    witness for `uncal` and `bare`)
  - `test_the_calibration_controls_change_the_fit` (each of M1-M3 moves the width, and leaves ψ
    and the shipped fit unchanged)
  - `test_the_paired_controls_read_their_width_ratio`
  - `test_the_reported_witnesses_read_the_factor_and_the_null` (the factor's median multiplier
    at 1.1 and the null's mean √shift at 1.1; neither fires)
  - `test_the_f18_laws_draw_and_fit`

`test_the_committed_record_passes_every_gate_at_the_library_pins` stays red until step 7, as at
5e. The rest of the module passes (34 of 35), as do `test_study_seed_roots`,
`test_study_provenance`, `test_test_tiers` and `test_docs_map`. Ruff is clean. Mypy reports no
errors beyond the files' existing ones.

**Library code changes:** none. The study reads `PropensityCalibration.shift` and patches
`TMLE._calibrates_variance` and `_propensity_calibration.calibrate` from the test side, for M1-M3.

**Docs:** `docs/technical-reference/inference.md` and `docs/roadmap.md` quote revision 5.2's
record. Step 8 updates them after step 7.

## 10. Probes

Each probe is under `probes/` and writes to `out/`:

| probe | what it reads | output |
| --- | --- | --- |
| `controls_reread.py` | step 5c dev records: shipped, A0, raw, wrong_arm and the candidate replacements | `controls.json` |
| (earlier runs of the same probe, M-2) | the m = 1 candidate's uncorrected interval at the normal, and at `t(99)`, on every fit | `controls_fork_normal.json`, `controls_fork_t99.json` |
| `controls_refit.py` | 600 dev draws of `mix6_noid`, `C4` and `L0.02_id` through the study at 5e | `controls_refit.json` |
| `m1_reread.py` | M1 on step 5c's scale records (dev and held, k20 against raw) | `m1.json` |
| `controls_cells.py` | 300 dev draws of the scale cell and M1-M3 and the null, paired, through the step 6 study | `controls_cells.json` |
| `held_inputs.py` | the held block at the shipped key: the study's `inputs()` | `held_inputs.json`, `forecast_table.txt` |
| `family_forms.py` | the filed inputs after the pilot fill: every gated forecast, predictive and plug-in, both families, and each cell's R against N_max | `family_forms.txt` |
| `att_read.py` | the ATT input read (5.1): `run`, `status`, `smoke`, `read` | the read's JSON (the brief) |
| `review1/` | design review 1's reruns | `review1/*.txt`, `devatt.json` |

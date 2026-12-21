# sparse-arm-support, revision F18: the step 6 declaration (DRAFT)

**Status: draft for the Opus design review.** This is F18 plan step 6, which also carries X151-F5
0.2.12 plan sections 6 and 7. The `R` of eight gated cells waits on wave 1 of the fresh pilots
(`../../F5/v0212/pilots-brief.md`). The study refuses a registered run until those values are
filled ([Filling the pilot sizes](#filling-the-pilot-sizes)). Nothing here has read a registered
draw.

- **Library:** cleverly-tmle branch `claude/x151-f5-v0212`.
  - Step 6 commits: `c6cacf52`, `9dc0d0e1`, `effed359` and
    `51c2c10ed3b5dff3bd9ac3074000a06f43177145` (head).
  - All four sit on top of step 5e at `96d25cc5`.
  - Nothing under `src/` changed. The pilots still pin `96d25cc5`.
- **Study files:**
  - `tests/studies/sparse_arm_support.py`
  - `tests/studies/sparse_arm_support_laws.py`
  - `tests/studies/sparse_arm_support_inputs.json`
  - test: `tests/unit/test_sparse_arm_support.py`
- **Probes and outputs:** `probes/` and `out/` beside this file.
- **Run `pilot-read` at the pilots' library, `96d25cc5`, not at the step 6 head.** The step 6
  study adds the scale cells to `CELLS` and `CALIBRATION`. The pilot harness's
  `gated_readings()` adds those cells as well, so reading at the step 6 head would list them
  twice.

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
| `scale_L0.0065_noid` | gated | EY1, ATE in `CALIBRATION` (EY0 reported) | pilot |
| `scale_L0.0065_id` (clustered) | gated | EY1, ATE | pilot |
| `scale_rigidQ` (P04 a6's Q: logistic on A, W0-W5, A·W3, without v) | gated under card O-4 | EY1, ATE | pilot, at most 6,000 |
| `scale_noise30` (30 N(0,1) columns in g's design; Q drops them) | gated | EY1, ATE | pilot |
| `ladder_n4000`, `_mix(60, 0.9, 0.013, J=200, M=20)` | gated | EY1, ATE | pilot, at most 12,000 |
| `scale_IS` (in sample) | **reported** (card O-3: F_is is 160) | ID3 | 2,000 |
| `A3_ATT`, `_arm3(0.03)`, the ATT of each arm against 0, in sample | **reported** (Eric, 12-21 16:06Z) | att[1 vs 0], att[2 vs 0] | 2,000 |
| `SL_scale` (default learner) | reported | ATE, EY1 | 400 |
| `scale_n32000`, `_mix(480, 0.9, 0.00323, J=1600, M=20)` | reported | ID3 | 400 |
| `DRTMLE_scale` (`DRTMLE`, least-squares reduced regressions) | reported | ATE, EY1 | 400 |
| `M1_identity`, `M2_shuffled`, `M3_complement` | controls (section 4) | ATE, EY1 | 2,000 / 400 / 400 |
| `null_v_only` (unpenalized logistic g on v) | control | ATE, EY1 | 1,200 |

**Resized by the predictive sizing** (section 5), from held draws. None of these is a pilot cell:

| cell | revision 5.2 R | revision F18 R | binding reading |
| --- | --- | --- | --- |
| `iid_equal100` | 8,000 | 10,400 | EY1 |
| `ATT30_0.9_noid` | 4,000 | 6,000 | ATT |
| `A3` | 8,400 | 8,800 | ate[1 vs 0] |

**Deviations from F18 step 7's table:**

- **R values rounded to multiples of 400.** The study's `R` is a multiple of 400 (`R_STEP`), so:
  - 500 becomes 400 on `SL_scale`, `DRTMLE_scale`, `M2_shuffled` and `M3_complement`;
  - 300 becomes 400 on `scale_n32000`;
  - 1,000 becomes 1,200 on the null.
- **A3_ATT is fitted in sample.** It runs at n 2,000 as A3 does, the way the harness and the
  pilots fit it. The table's "8,400" was A3's R, not its n.
- **The M1-M3 controls are paired.** Each refits the first R draws of `scale_L0.0065_noid`. See
  section 4 for why.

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

**The replacements, as declared** (`MUTATIONS`):

| control | what it reads | fires when | dev | held (forecast input) | power |
| --- | --- | --- | --- | --- | --- |
| **`uncal`** (replaces `A0`) | stratum, shipped interval with half width / √shift (`derived`) | either group's 99% lower end < 0.935 | con 0.9346 (1,514), arm 0.9373 (1,546) | con 0.9349 (1,491), arm 0.9337 (1,523) | 0.962 |
| **`bare`** (replaces `raw`) | near-floor band, uncorrected interval with half width / √shift (neither fix) | either group's 99% lower end < 0.92 (the band gate fails) | con 0.899 (713), arm 0.890 (712) | con 0.916 (706), arm 0.900 (699) | 0.999 |
| **`wrong_arm`** (re-specified) | `L0.02_id` EY1 labelled share, shipped minus mutated | drop ≥ 0.10 (`WRONG_ARM_SHARE_DROP`) | 0.178 → 0.002, drop 0.177 | drop 0.212 (sd 0.41 a draw) | 1.000 |
| `att_weight` (kept) | `mix6_noid` ATT, newly supported fits | 99% lower end < 0.92 on ≥ 200 fits | 478/545 = 0.877, lower 0.837 (refit at 5e) | the same | 1.000 |
| `weights_ignored` (kept) | `C4` EY1 | share drop ≥ 0.25 and median width ratio ≥ 1.05 | 0.79 and 1.094 (refit at 5e) | deterministic | read in the smoke |
| **M1** (identity calibration) | paired width ratio on scale_L0.0065_noid's draws | ≤ 0.95 on EY1 and ATE | 0.834, 0.840 (300 draws) | the same | 1.000 |
| **M2** (ĝ ranks shuffled) | as M1 | as M1 | 0.931, 0.933 | the same | 1.000 |
| **M3** (calibrated against 1(A ≠ a)) | as M1 | as M1 | 0.942, 0.943 (bootstrap SD 0.0015) | the same | 0.9997 |
| null (v-only g) | SE ratio point | in [0.95, 1.10] on EY1 and ATE | 1.110, 1.110 (300; shipped 1.113, 1.110 on the same draws) | pooled with P03 (1,200): 1.039, 1.025 | 0.944 |

**Notes for the reviewer:**

- **`uncal` vs `A0`.** `uncal` is the shipped interval with the calibration's variance shift
  divided out. It is computed from the stored `shift`
  (`PropensityCalibration.shift`, recorded per fit). The exact uncalibrated replay reads 0.937
  against its 0.930 on dev. It can still fail under the shipped rule, which `A0` cannot.
- **`bare` vs `raw`.** `bare` drops both fixes, so it tests the band gates against the interval
  0.2.11 shipped before R1s and F5. It fires on **either group**, because the band gate fails
  when either group fails. Revision 5.2's `raw` required both. On held, the both-groups form
  reads 0.847, under `MIN_POWER`. The near-floor band replaces the boundary band, which reads
  0.866 with both groups on dev.
- **`wrong_arm` is now a count control, like `weights_ignored`.** The newly supported fits'
  coverage is still reported. Under R1s it no longer fails, which is itself a finding: the arm
  count no longer decides coverage.
- **M2 and M3 are weak in the library form of R1s.** F18 step 7 expected gross failures (P04's
  M2 read SE/SD 0.18-0.21 of known g). P04's prototype used the calibrated values directly. The
  library rescales each level set and keeps ĝ's shape inside it (`level_rescaled`), so a wrong
  grouping only falls back toward the raw variance. Paired on the same draws, M2 and M3 narrow
  the interval by 6-7%. M1 narrows it by 16%.
  - The step 7 point thresholds would not fire on these readings: M2 "SE/SD ≤ 0.90" reads
    1.036; M3 "coverage ≤ 0.90" reads 0.963.
  - Read unpaired, each control's SE ratio carries the sampling noise of sd(ψ), and the shipped
    cell's own reading moved from 0.994 (held) to 1.113 (these 300 dev draws). Hence the
    pairing.
  - **`CONTROL_WIDTH_BAR` 0.95 was set before the paired read.** M3 clears it by 0.008, about
    5 bootstrap SDs.
  - **The reviewer should decide** whether M2 and M3 stay counted at this bar, or are reported
    as witnesses that the level sets are read in rank order and against the right indicator.
- **The null is a two-sided point check.** Its 99% interval at R 1,200 (about 0.16 wide) is
  wider than its band (0.15). Its 0.944 is under `MIN_POWER`. It is counted in the family but
  not held to `MIN_POWER` (the unit test exempts it). Its R stays at the table's 1,000 rounded up
  to 1,200.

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
every cell outside `PILOT_PENDING` against this rule.

**Forecast inputs.** `inputs()` holds D-F18-2's held block at the shipped constants
(`probes/held_inputs.py`, `out/held_inputs.json`). The fresh pilots replace these readings:

- the scale cells take their fresh draws alone (plan 5.7);
- the other pilot cells take held and fresh draws together.

**Held readings at the shipped constants** (`out/forecast_table.txt`). Rows marked "pilot" wait on
wave 1, so their R is a placeholder:

| reading | held n | coverage | SE ratio (sd) | pass at placeholder R | held-only sizing |
| --- | --- | --- | --- | --- | --- |
| `scale_L0.0065_noid` EY1 / ATE (pilot) | 600 | 0.958 / 0.957 | 0.994 (0.028) / 1.004 (0.028) | 0.844 / 0.890 | 5,600 |
| `scale_L0.0065_id` EY1 / ATE (pilot) | 600 | 0.970 / 0.965 | 1.038 / 1.034 | 0.988 / 0.985 | 2,000 |
| `scale_rigidQ` EY1 / ATE (pilot) | 600 | 0.950 / 0.950 | 0.961 (0.031) / 0.968 (0.032) | 0.431 / 0.484 | 6,000 (predictive 0.676 / 0.728; plug-in 0.951 / 0.985, so gated under O-4) |
| `scale_noise30` EY1 / ATE (pilot) | 598 | 0.975 / 0.978 | 1.081 / 1.079 | 1.000 | 2,000 |
| `ladder_n4000` EY1 / ATE (pilot) | 599 | 0.952 / 0.960 | 0.973 / 0.974 | 0.603 / 0.681 | 12,000 (predictive 0.887 / 0.913; plug-in 1.0) |
| `L0.04_id` ATE (pilot) | 600 | 0.942 | 0.996 | 0.774 | 12,000 (predictive 0.898) |
| `ATT30_0.6_noid` ATT (pilot) | 600 | 0.947 | 0.997 | 0.869 | 11,600 |
| `IS_S0.03_3` ATT / EY0 (pilot; coverage only) | 594 / 600 | 0.931 / 0.947 | — | 0.621 / 0.966 | 12,000 (predictive 0.656; plug-in 0.975) |
| `scale_IS` EY1 / ATE (reported) | 0 supported at F_is 160 | — | — | — | — |
| `A3_ATT` att[1 vs 0] / att[2 vs 0] (reported) | 600 | 0.942 / 0.943 | 0.971 / 0.996 | — | — |

Every other gated reading passes at least 0.95 at its R. The lowest is `iid_equal100` EY1 at
0.951. The ATT pool reads 0.982.

**Family** (`family()`, every gated reading and counted mutation):

- 0.006 with the pilot cells at their placeholder R;
- **0.217 over the readings that do not wait on the pilots.**
- Two non-pilot readings carry that figure:
  - **ATT rule 1′: 0.462.** On 600 held draws, `L0.01_noid` reads 0.917 on its [F_att, 2F_att)
    band, at a run count of 576, against the Holm null of 0.935. Its [2F_att, 4F_att) band reads
    0.935. `ATT30_0.9_noid`'s [F_att, 2F_att) reads 0.933.
  - **Rule 3′ (a) on the ATT: 0.731.** The law share is 0.9921 against 0.99; held
    `iid_equal100_noid` reads 0.9867.
  - Without them the product is 0.642.
  - Revision 5.2 read the same two at 0.974 and 0.984. Those readings came from D7's and D5's
    thousands of draws, at the earlier constants and before R1s, which moves the counts.
- **The ATT gates' R is fixed by scope E1** (D7's R, Eric 2026-12-16), so step 6 cannot size
  them. This needs Eric before step 7. The options are:
  - run with the figure stated, as on 12-16;
  - extend a pilot on the ATT pool cells, if a fresh read is to replace the held one;
  - or re-open E1.

  None of these loosens a gate.

**What the pilots change.** Wave 1 refits all eight pilot cells and `A3_ATT`. Wave 2 runs only
for a scale reading whose fresh plug-in at R 2,000 is under 0.90, which the held numbers predict
for `scale_rigidQ` and possibly `scale_L0.0065_noid`. The forecast section is refiled from
`pilot-read` ([below](#filling-the-pilot-sizes)).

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

## 6. Stated limits

- **A3_ATT** (Eric, "Report it with its 3% shortfall", 12-21 16:06Z): the three-arm ATT contrasts
  are reported, not gated. Held reads att[1 vs 0] SE/SD 0.971 (pooled dev and held 0.970 ±
  0.020) with coverage 0.942. Three-arm ATT intervals carry an SE about 3% short; the docs (step
  8) state this as a limit.
- **scale_IS** (card O-3): reported because F_is is 160, where no held fit is supported. In-sample
  scale fits are labelled.
- **I9** stays red (section 1).
- **`scale_rigidQ`** (card O-4): gated only if its R is at most 6,000 (B-1). Otherwise it is
  reported with its shortfall, and the claim narrows on rigid-Q laws.

## 7. Filling the pilot sizes

After `pilot-read` on wave 1 (and wave 2 if run), at library `96d25cc5`:

1. **Refile the readings.** For each pilot reading, replace `readings[cell/est]` in
   `sparse_arm_support_inputs.json` with:
   - `nsup` = n;
   - `x` = round(coverage × n);
   - `r` = ratio;
   - `sb` = ratio_se;
   - `share` = supported_share;
   - `N` = draws read;
   - `source` = "fresh pilot" (scale cells) or "held + fresh".

   Keep the held band counts (`nb1`…`xcf`) of `L0.04_id` (`pilot-read` does not report bands),
   and say so in `_source`.
2. **Set each pilot cell's R to `sized_R`.** Treat a `None` as follows:
   - `scale_rigidQ` moves to reported, with its R kept at 2,000;
   - any other cell stops for review.
3. **Empty `PILOT_PENDING`, update the family figure** in the module docstring (the unit test
   checks it), and fill the tables of section 5 and the cost of section 8.

## 8. Cost and placement

On the study's `COST` basis (`plan --shards 4 --sl-shards 4`):

| block | at placeholders | with held-only sizing | notes |
| --- | --- | --- | --- |
| core (every cell but the default learners) | 10.6 core-h | about 13.7 | the sizing adds about 3,600 scale_noid, 4,000 rigidQ and 10,000 ladder draws at 0.45 s, plus L0.04_id, ATT30_0.6_noid and IS_S0.03_3 |
| sl (SL_L0.02_noid 2,000 at 114 s; SL_scale 400 at about 456 s) | 114 | 114 | SL_scale's cost is **scaled, not measured** (4 × SL at n 2,000) |

`COST` comes from the 12-10 smoke, and today's single-draw times run about 1.5 times it on scale
cells. Plan on about 20 core-h core and 114-170 sl, which is 135-190 core-h in all. F5 plan 7
budgets about 20-24 plus about 83 for the SL row, plus up to 3 for O-4. The SL row grows by
SL_scale, which the plan's 83 did not price. **5.6 (d)**: the sized core block is about 13.7
against the declared 8.5, a ratio of 1.6, under the bound of 2.

**On 4 GCP Spot `c3d-standard-8` VMs (32 vCPUs):** about 0.5-0.7 h of core work and 3.6-5.3 h
of SL work a VM. With an hour for set-up and upload, reserve 4 × 7 = 28 VM-hours, about USD 3
(`guide/study-vm.md`). The driver supports any `--shard i/k` per block. Use k = 4 for both blocks,
one VM per index, `--jobs 8`. `gcp-runner-brief.md` gives the steps. It is a **DRAFT**: it needs
a privately provisioned runner and a laptop Remote Control session.

On two Claude Cloud runners (8 cores), the same work takes about 17-24 h of wall time.

## 9. Implementation notes

**Shared-test edits** (pre-approved), in `tests/unit/test_sparse_arm_support.py`:

- **Updated** for revision F18:
  - `test_cells_and_sizes_are_declared`: the added reported R; `DECLARED_R` covers the gated
    cells. The 172,400 total is gone, and R is now 192,400 at the placeholders.
  - `test_att_pool_mirrors_d7s_gated_cells`: the held inputs, with no D7 sums.
  - `test_primaries_are_over_the_minimum_and_likely_to_pass`: every non-pilot reading ≥ 0.95.
  - `test_the_family_forecast_is_the_stated_one`: the docstring states `family()`.
  - `test_coverage_readings_are_the_in_sample_and_mostly_supported_rows`: `forecast_reading`.
  - `test_mutation_controls_have_power`: every counted mutation except the null.
- **Replaced:** `test_wrong_arm_reads_only_the_fits_it_newly_supports` by
  `test_wrong_arm_reads_the_labelled_share_drop`.
- **Added:**
  - `test_each_gated_cell_registers_at_its_predictive_size`
  - `test_run_guard_refuses_a_registered_run_while_sizes_are_pending`
  - `test_the_derived_intervals_read_the_raw_propensity_variance` (nonzero witness at shift 1.44)
  - `test_the_stratum_and_near_floor_controls_fire_on_their_derived_intervals` (a group-wise
    witness for `uncal` and `bare`)
  - `test_the_calibration_controls_change_the_fit` (each of M1-M3 moves the width, and leaves ψ
    and the shipped fit unchanged)
  - `test_the_paired_controls_read_their_width_ratio`
  - `test_the_f18_laws_draw_and_fit`

`test_the_committed_record_passes_every_gate_at_the_library_pins` stays red until step 7, as at
5e. The rest of the module passes (33 of 34), as do `test_study_seed_roots`,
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
| `controls_refit.py` | 600 dev draws of `mix6_noid`, `C4` and `L0.02_id` through the study at 5e | `controls_refit.json` |
| `m1_reread.py` | M1 on step 5c's scale records (dev and held, k20 against raw) | `m1.json` |
| `controls_cells.py` | 300 dev draws of the scale cell and M1-M3 and the null, paired, through the step 6 study | `controls_cells.json` |
| `held_inputs.py` | the held block at the shipped key: the study's `inputs()` | `held_inputs.json`, `forecast_table.txt` |

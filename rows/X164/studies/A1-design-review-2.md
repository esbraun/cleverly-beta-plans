# X164 A1 design review 2 (plan Rev 3, plans commit 5c9df767)

**Verdict: fix blockers first.** Rev 3 resolves all three first-review blockers and most of the
should-fix items. Two new blockers remain. In both, the reader can route a run to the wrong
outcome:

- **BL1.** A missing or short rung closes A1.
- **BL2.** G3 turns a conservative or finite-sample dense reading into "F5 major", and G3 is ignored
  whenever G2 passes.

Both are cheap to fix. BL1 is a reader change plus one line of declaration. BL2 changes the G3
definition and the routing order, and should also raise the dense R (about 1.7 extra
core-hours). The ladder, seeds, law, truths, refusal handling and flag definition are sound.

Scratch probes are in /tmp/x164/review2: `trend_sim.py` (trend-rule error rates), `g3_band.py`
(G3 band split at R = 3,000 and 6,000) and `pilot/` (a copy of the pilot that the reader was run
on). Inline probes exercised `route()` on mixed real and synthetic inputs (results below).

## 1. First-review items

| item | Rev 3 | evidence |
| --- | --- | --- |
| B1 W read truncated text | **resolved** | `a1_driver.py:78` records `sparse_fired`; `a1_read.py:63-65` sets `flagged = sparse_fired & over_threshold`; W is unflagged coverage with a 500-fit minimum (`a1_read.py:31,156-163`; plan 154-156). `named_in_text` is kept as a reading only (plan 127-128). |
| B2 no sparsity/defect separation | **resolved, with new defects** | Dense law (`_law5.py:156-159`; driver 48-51; plan 62-69, 120, 147-148); trend rule (plan 149-153; reader 117-155); conditional 128k rung declared with seeds (plan 121-124); cross-fit 32k in C (reader 167-169). New problems: BL2, SF1. Trend is in-sample only and reads 8k to 32k only (the first review suggested 2k/8k/32k and both arms). |
| B3 vacuous controls | **resolved** | Calibrated baseline and flip tests (`a1_read.py:218-265`). On the pilot the baseline passes G2 and G3 with G1 quiet, and each control flips its gate. W and the trend computation still have no control (SF2). |
| S1 band fair only at 1 | **partly** | Ratio grid in `a1_design.py:72-80` and plan 174-177. G2 low/high split in `a1_read.py:97-100,138-141`. G3 has no split (BL2). The "conservative reading" is not the guide's definition, and the finite-sample red reading is not declared (SF3). |
| S2 routing by eye | **resolved, gaps** | `route()` (`a1_read.py:175-208`) is emitted as `routing` (171). The self-test table has 13 cases (268-288). It does not cover missing or short rungs (BL1). |
| S3 no correct arm | **resolved** | Plan 62-69 (exemption declared; dense control named). |
| S4 wrong effective counts | **resolved** | Plan 32-40 (264 / 1,044; IC-Kish 15/18 and 257/156). The dense "about 383" is from 2 fits; the pilot median is 342 (N2). |
| S5 refusal crash | **resolved** | `a1_driver.py:65` catches `CleverlyError`. The whole replicate is dropped (early return) and counted (`a1_read.py:211-215`). |
| S6 W boundary | **resolved** (via B1) | `UNFLAGGED_MIN = 500`; short means <= 0.935. |
| N1 L2 default | **resolved** (text) | Plan 54-56. The driver still uses the `LogisticRegression` default, consistent with the text. |
| N2 quadrature truth | not adopted (none needed) | 4M-draw MC kept. The design test gives a seed gap of 1.4e-4 at h5. See N6 for 128k. |
| N3 SDR = LTMLE | **resolved** (text) | `a1_design.py:74-75` labels p^k a lower bound. |
| N4 G1 power at 0.90 | **open** | Plan 168 and `a1_design.py:35-38` still quote 0.90 (N5). |

## 2. Checklist

1. **Law and truths: pass.** (a) Under a static regime `_simulate` sets `a = regime`, never draws
   from `g`, and skips the censoring draw (`_law5.py:160,165`). So `truth()` does not depend on
   `dense`; the dense truths are `_law5.truth()` by construction, not just within 1e-4. The
   outcome law, the L law and retention are unchanged. Only the treatment intercept (1.8) and the
   dropped clip differ. The dense law is denser at n = 2,000 than the main law is at 32k
   (pilot median IC-Kish 342 against 156 to 383; `variance_rel_sd` 0.049), and nothing warned.
   It isolates sparsity for the `always` level only. It does not exercise `never` or the
   contrast's joint influence curve, which are the cells that fail most at 32k (N1). The design
   test passes (`DESIGN TEST PASS`, rerun here; truth gap 0.00014).
2. **Controls.**
   - G3: the shrink control flips G3 from a passing baseline (not vacuous). But G3's own fail
     rule over-fires (BL2).
   - C: a reading only, so it needs no control.
   - Self-test flips: (d) `a1_read.py /tmp/x164/a1pilot --self-test` exits 0 on a copy. All 6
     detection checks and all 13 routing cases pass, and the 0.95 shrink at 32k flips G2.
     The detection controls start from a baseline that passes (G1 quiet, G2 and G3 pass), so the
     flips are real.
   - The trend computation (deficit, ratio, read) never runs on data in the self-test: the pilot
     has no 8k rung, so the trend code is only reached through hand-built gate dicts. W has no
     detection control either (SF2).
3. **Ladder and cells: pass.** 2k / 8k / 32k (+128k conditional) and dense 2k. The smallest
   cell (never followers at 2k) is adequate (first review).
4. **Replication and pass probabilities: pass for G1 and G2.**
   - The design test reproduces the plan's numbers. G2 family at ratio 1 is 1.000 and G3 family
     is 0.956, which meets the guide's sizing rule.
   - The trend rule has no stated error rates (SF1).
   - At R = 3,000 the G3 band fails a true 0.97 with probability 0.21 and a true 1.03 with
     probability 0.37 (`g3_band.py`). Under the current routing both outcomes go to F5 major
     (BL2).
5. **Something to measure: yes.**
   - W measures something real at 32k: all fits are unflagged there (pilot median relative SD
     0.06), and coverage reads 0.915 to 0.93.
   - At 2k, W is empty: every short cell is flagged in 100% of fits, and the flag rate is
     reported.
   - The trend's "gone" branch is effectively unreachable: deficit >= |bias|/sd, whose noise
     floor is about 0.015. This is harmless.
6. **Routing coded: mostly.** Coded and self-tested for the declared rows, but it fails on rungs
   that are missing or short (BL1) and on the G3 order (BL2).
7. **Seeds: pass.** Main streams 200,000-202,999, 210,000-212,999, 220,000-223,999,
   230,000-231,999 and dense 240,000-242,999 are pairwise disjoint. They are also disjoint from
   the probes (1000-1199, 99,000-99,999), the smoke run (290,000-290,003), the pilot
   (291,000-291,199), the truth seeds (12345, 54321) and the reader's bootstrap and self-test
   seeds.

### Specific checks

- **(a) Dense truths:** equal by construction, as above. Isolation of sparsity holds for `always`
  only (N1).
- **(b) Trend deficit:** max(1 - SE ratio, |bias|/sd) is a reasonable single scalar. The 1.5 /
  1.15 thresholds are acceptable as a classification. The stated justification ("a ratio near 2")
  is weak, though:
  - Jensen bias of sqrt(V-hat) and an own-observation term both fall like 1/n_eff, which
    predicts about 4 per 4x n.
  - The pilot's own pace (never: 0.32 to 0.115 over 16x) is 1.67 per 4x, just above 1.5.
  - The classification uses point ratios with the worst reading over the failing cells, and it
    includes the `always` cell. That cell's deficit is small (0.045 at 32k, MCSE about 0.011) and
    not monotone in the pilot (2k ratio 1.04, 32k 0.955).

  Simulated trend reading (`trend_sim.py`; R as declared; one cell per estimand, since SDR and
  LTMLE coincide):

  | truth | plateau (F5 major) | unclear (128k rung) | shrinking |
  | --- | --- | --- | --- |
  | n^-1/2 from the 32k pilot deficits, 3 cells | 0.013 | 0.113 | 0.875 |
  | n^-1/2, never and contrast only | 0.000 | 0.003 | 0.998 |
  | pilot pace 1.67 per 4x, 3 cells | **0.086** | **0.44** | 0.47 |
  | never/contrast n^-1/2, `always` flat at 0.955 | 0.51 | 0.08 | 0.40 |
  | true plateau | 0.989 | 0.011 | 0 |

  Under the pilot's own trajectory, a false "F5 major" has probability about 9%, and the
  25-core-hour 128k rung is triggered about 44% of the time. See SF1.
- **(c) `flagged`:** matches the library. `warn_sparse_influence` fires iff some row of
  `influence_report({e for e in estimates if e.supplies_inference})` has
  `variance_rel_sd > SPARSE_INFLUENCE_THRESHOLD = 0.125` (`src/cleverly/inference/sparse.py:80,
  137-139, 510`; call site `src/cleverly/longitudinal/estimator.py:7660-7686`). Its gating
  conditions (not BCa, no cluster, no MSM) all hold here. The driver recomputes
  `influence_report` on the same estimates with the same threshold (`a1_driver.py:69,82`).
  - In the pilot (36k rows): no row is over the threshold without the warning firing, and no
    fit fires without a row over the threshold.
  - So `flagged` is equivalent to `over_threshold` in this design. The conjunction is harmless.
  - The message names only 5 rows (`sparse.py:515-519`), which is why the text is correctly kept
    as a reading.
- **(d) Self-test:** passes (exit 0, 26 s). The detection controls are not vacuous: each flips a
  gate from a passing calibrated baseline. The gaps are W and the trend computation (SF2).
- **(e) Reader mis-routes:** confirmed by probes:
  - 32k files absent, real 2k data, calibrated dense: `close A1: slow sparsity-driven
    calibration` (BL1).
  - 2k files absent: `close A1: the alarm was a 200-draw chance reading` (BL1).
  - Main-law G2 failing and dense SE x1.06 (coverage 0.965, interval [1.02, 1.10]): `F5 major:
    the dense control fails too` (BL2).
  - G2 passing and dense shrunk to 0.8 (G3 False): `close A1: finite-sample sparsity` (BL2).
  - Run on the pilot directory itself, the reader writes a routing ("F5 major") at R = 200. It
    has no R or completeness check (BL1).

## Blockers

**BL1. A missing, short or duplicated rung routes to a closing outcome.**
- `G1_alarm_confirmed` requires `len(small) == 6` and is otherwise False
  (`a1_read.py:111`), so a missing 2k rung returns "close A1".
- With 32k absent, `failing = []` and `trend_reading = None`, so `route()` falls through to "close
  A1: slow sparsity-driven calibration" (`a1_read.py:139-154, 204-208`).
- `load()` concatenates every `fits-*.csv` with no dedupe and no check against `DECLARED_R` or the
  declared seed streams (`a1_read.py:46-49`). Overlapping concatenations double-count, and a short
  run is read as final.

**Fix (reader):**
- For each declared (law, n), require all h5 cells (6 main, 2 dense) for both arms.
- Require unique (law, n, seed, arm, est, estimand).
- Require seeds inside the declared stream and successful replicates >= 0.99 x declared R.
- Otherwise route "inconclusive: rung <law n> missing or short" before G1. The 128k rung is
  checked only when present.
- Add self-test cases: 2k missing, 32k missing, dense missing, and a rung at half R.

**Declaration:** add the routing row "a declared rung missing, short or duplicated → inconclusive"
(text only).

**BL2. G3's fail rule and position in the routing do not match the plan's own principles.**
- `_nominal(dense, 2)` requires band == "inside" (`a1_read.py:103-104,116`). So a high band (the
  conservative side, which the plan explicitly does not count as failing for G2, plan 142-145) and
  a low band with nominal coverage (which plan 180-181 says "does not route to a finding" for G2)
  both make G3 False. That routes to "F5 major" (`a1_read.py:188-190`).
- At R = 3,000 this happens with probability 0.37 at a true dense ratio of 1.03 and 0.21 at 0.97
  (`g3_band.py`). The dense pilot (0.99 to 1.00 at R = 200, SD about 0.05) does not exclude
  either value.
- Separately, the G3 check sits after the G2-close row, so a G3 coverage failure is ignored
  whenever G2 passes.

**Fix:**
- Classify G3 with the G2 rule:
  - fail = coverage < 0.935, or an SE interval wholly below 1 (the guide's defect suspect);
  - high = noted;
  - low with the interval containing 1 and nominal coverage = "inconclusive: dense control
    finite-sample red, diagnose" (guide "Red cells": diagnose before calling a defect).
- Read G3 before the G2-close row, or require "G3 not failing" in that row.
- Raise the dense R to 6,000 on 240,000-245,999 (about 1.7 core-hours more). The low-band rate
  at 0.97 falls to 0.03 and the high-band rate at 1.03 to 0.06 (`g3_band.py`). Redo the G3 lines
  of `a1_design.py` and the plan's error-rate paragraph.

**Declaration:** changes the G3 definition, the dense R and seeds, and the order of the routing
rows.

## Should-fix

- **SF1. The trend rule has no declared error rates and reads noisy point ratios** (numbers in
  (b)).
  - Fix: bootstrap each failing cell's deficit ratio (resample replicates within each rung).
  - Read *plateau* only when the ratio is <= 1.15 and its upper 95% bound is < 1.5.
  - Read *shrinking* only when the ratio is >= 1.5 and its lower bound is > 1.15. Anything else is
    *unclear*, which sends the run to the 128k rung, not to a finding.
  - Optionally require a 32k deficit >= 3 MCSE (about 0.035) for a cell to enter the trend.
  - Add the trend's error rates to `a1_design.py` under n^-1/2, the pilot pace (1.67) and a flat
    plateau.
  - Correct the plan's "a ratio near 2" (1/n mechanisms predict about 4; the pilot pace is 1.67).
  - Changes the declaration (trend rule and its error rates).
- **SF2. W and the trend computation have no detection controls.** The self-test checks `route()`
  on hand-built dicts only (`a1_read.py:268-288`), and the calibrated baseline has no 8k cells, so
  `gates()`'s trend code is never run on data.
  - Fix: synthesise 8k cells (sd interpolated from 2k and 32k).
  - W controls: a 0.85 shrink at 32k puts all six cells in `W_unflagged_short`; marking those fits
    flagged empties it.
  - Trend controls: SE ratios 0.8 at 8k and 0.9 at 32k read shrinking; 0.9 at both reads plateau.
  - Check the end-to-end `routing` of each.
  - Changes the declared control list (text) and the reader.
- **SF3. The red-cell vocabulary does not match the guide.**
  - Plan 144-145 calls a high band "the guide's conservative reading". The reader's "high" only
    means the upper end is above 1.07. The guide's conservative reading requires the interval
    wholly above 1, a lower end <= 1.07 and an exact 99% coverage lower end >= 0.92, plus designed
    chances at a true 1.10.
  - The finite-sample red reading is not declared.
  - `G2_any_interval_wholly_below_1` is reported but used by no routing row.
  - Fix: either implement the guide's definitions, or call the class "high band" and state that
    this alarm study registers no calibration row. State that G3 plus the trend is the declared
    diagnosis for a defect suspect.
  - Declaration text, plus a reader change if the definitions are implemented.

## Nits

- **N1.** The dense control covers only the `always` level. `never` and the contrast, the worst
  cells at 32k, have no dense analogue and rest on the trend alone. State this limit, or add a
  dense-never law (no clip, a low treatment intercept, `never` only), which is cheap.
- **N2.** Plan 67: "about 383" comes from 2 fits; the pilot median over 200 fits is 342.
- **N3.** Plan 80: cross-fit 2k coverage reads "0.905 to 0.975". The minimum is 0.900 (LTMLE
  never).
- **N4.** The truth-shift control (`a1_read.py:259-264`) shifts every cell that shares an estimand
  name (32k, dense and LTMLE), not only 2k SDR. G1's check is unaffected; fix the label or the
  scope.
- **N5.** First-review N4 is still open: quote G1 power at the plausible 0.92 rather than 0.90
  (plan 168, `a1_design.py:35-38`).
- **N6.** If the 128k rung runs, the truth MC error (seed gap 1.4e-4) is about 0.015 to 0.03 sd
  units, the same size as the |bias|/sd noise floor. Use the review's quadrature truth for that
  rung, or note it.
- **N7.** The dense cross-fit cells are fitted but read by nothing. Add them to the C reading.

**Verdict: fix blockers first.**

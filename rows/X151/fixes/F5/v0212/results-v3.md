# X151-F5 0.2.12 step 5c, official re-read under rule v3

Eric chose "Corrected rule on the same draws" on 2026-12-21 at 16:06Z. Rule v3 is the 5.6 rule
with the six post-hoc departures D-1 to D-6 of `diagnosis-5c.md` (section 4), named in
`d2_select.py` (`DEPARTURES`). It reads the same dev and held draws as `results.md`; no draw was
added or rerun.

**The rule chooses. It does not return to review.** The printed constants are:

| constant | value | source |
| --- | --- | --- |
| clustered term | none (κ = 0; shape `bracket`, inert) | rule v3, preference (ii) |
| df-cap scope | `weighted` | rule v3; every `every` candidate fails rule 3′ (b) |
| b | 0 | card O-5 |
| F | 20 | rule v3 floor step |
| F_att | 24 | **D-5** (the floor step outputs 20) |
| F_is | 160 | **D-6** (the floor step outputs 40; rung 40 fails held) |
| k_min | 20 | k re-read: no fails at 1, 5, 10 or 20 |

`chosen_by` is "rule v3 (departures D-1..D-6 declared)". These are the values library step 5e
ships (cleverly-tmle `claude/x151-f5-v0212` at `96d25cc5a922a92cb3005d010d42cfc53523874d`):
`ARM_LEVERAGE_EXACT = True`, `CLUSTER_ARM_ALLOWANCE = 0.0`, `CLUSTER_ARM_SHAPE = "bracket"`,
`ARM_DF_CAP_SCOPE = "weighted"`, `ARM_LEVERAGE_ALLOWANCE = 0.0`, `ARM_SUPPORT_FLOOR = 20.0`,
`ATT_ARM_FLOOR = 24.0`, `ARM_SUPPORT_FLOOR_IN_SAMPLE = 160.0`, k_min 20.

The registered rule's own step 5 fallback (`results.md`) picked the same candidate and floors.

## Provenance

- **Rule v3 harness:** plans `claude/x151-f5-v0212-diag` at
  `ecb1e7208fc720bbb7b251653400c5c171ab035b` (`d2_select.py`). Against `D2_REV`
  (`36a770df8c2c479e26ef67a43289ab1646fe7eb9`) and the read branch it changes only the read path:
  `RULE_VERSION`, `DEPARTURES`, `clause_forecast`, `_plugin`, `evaluate`, `_att_pool`, `_owned`,
  `_steps_1_2`, `select` and `selftest`. `run`, `_unit` and `compact` are unchanged. The later
  commit that adds the `pilot` and `pilot-read` commands (`pilots-brief.md`) touches no read
  path.
- **Library imported by the read:** cleverly-tmle `RUN` =
  `0419733615182989efbbd3327f440ea5576bfa83`. The read fits nothing.
- **Draws:** shard 0 at plans `claude/x151-f5-v0212-out-0` `3171a480`, shard 1 at
  `claude/x151-f5-v0212-out-1` `afc34896`, as `results.md` lists them. The load drops the same 555
  duplicate dev copies (all equal to their first record but for timing) and skips the same 23
  stale `.jsonl` files.
- **Commands** (one process at a time; peak RSS 10.0 GB for `select`):
  - `d2_select.py select select-v3.json <out-0> <out-1>`: 16:12:43-17:02:50Z, which also writes
    `d7-v3.json` (renamed here);
  - `d2_select.py forecast constants-v3.json forecast-v3.json <out-0> <out-1>`:
    17:03:25-17:10:02Z, on the constants above.
- **Outputs, in this folder:** `select-v3.json`, `d7-v3.json`, `forecast-v3.json`,
  `constants-v3.json`, `held-gated-v3.json` (the held plug-in and predictive pass of every gated
  reading at the chosen constants; `probes/diag5c/heldpred.py`).
- `selftest` passes (`ratio_1.06_upper` 0.039, `coverage_0.985_upper` 1.3e-7, `clean_min` 0.9992,
  `upper_at_1.03` 0.755).

## Step 1: shape and scope (dev)

| candidate | eligible | fails | owned reds cleared (i) | mean SE/SD (ii) | added draws (iii) |
| --- | --- | --- | --- | --- | --- |
| **none, weighted** | **yes** | 0 | I7, I1 21-39 | **1.0229** | 2,400 |
| K1 1.21, weighted | yes | 0 | I7, I1 21-39 | 1.0241 | 2,400 |
| K1 2.42, weighted | yes | 0 | I7, I1 21-39 | 1.0253 | 2,400 |
| T 2.42, weighted | yes | 0 | I7, I1 21-39 | 1.0265 | 2,400 |
| K0 1.21, weighted | yes | 0 | I7, I1 21-39 | 1.0274 | 2,400 |
| K0 2.42, weighted | no | `S:L0.04_id:ate` SE/SD width 1.144 (D-1 guard) | I7 | 1.0319 | 2,400 |
| each shape, every | no | rule 3′ (b): ATT width median 1.020, p90 1.047 | I7, I1 21-39 | 1.0229 | 2,000 |

Five candidates are eligible and tie on (i). Preference (ii) picks no clustered term. Under the
chosen candidate:

- pooled coverage 0.9571; the unaffected rise 0.0172; rule 3 passes on every estimand (ATT width
  median 1.013, p90 1.031);
- the ATT pool passes, and `_att_pool`'s band clause, new in v3, fails nothing (`att:4/3`:
  969 of 1,018 covered; `att:2`: 3,188 of 3,323);
- the clustered stratum (D-2, on `STRATUM_CELLS`) passes; its contrast group's 99% lower end is
  0.937 against the 0.935 bar (`diagnosis-5c.md` 2.2 gives the margin);
- the sized sparse-arm-support run (d) costs 8.77 core-h against a declared 8.54, a ratio of 1.03,
  under the bar of 2;
- B-1 sizes `W:A3_ATT` at 3,600 (`att[1.0 vs 0.0]`) and 2,800 (`att[2.0 vs 0.0]`); every other
  read gated reading passes at its declared R. `S:scale_IS` is unread at F_is 160 (O-3: it is
  reported).

**The registered width guard, reported only (D-1).** On the chosen candidate the registered
half-width ratio is over 1.10 on `S:L0.04_id:ate` 1.141, `S:SATT0.01_3:ate` 1.153,
`S:SATT0.02_3:att` 1.168, `W:W_heavy_cl:ate` 1.248 and `W:W_heavy_cl:ey0` 1.273. The other
eligible candidates list 6 to 10 such readings. `diagnosis-5c.md` 2.1 files the persistent part as
owned over-width reds: W_heavy_cl to the few-cluster df owner, the SATT readings to X151-F18.

**The b sweep, reported only (O-5 fixes b at 0).** At b = −1 the stratum fails in both groups
(contrasts 1,437 of 1,514); at −0.5 the contrast group fails (1,438 of 1,514); +1 passes with mean
SE/SD 1.035.

## Step 2: floors (dev, at the chosen candidate)

`floors_by_rule` prints the floor step's own output: **F 20, F_att 20, F_is 40**. Rule v3 reads
rule 3′ at the shipped floors only (review 1, B-2), so the F_att step no longer returns to review.

- **F:** 15 fails the near-floor bands and the stratum (`diagnosis-5c.md` 3.2); 20 and 25 pass.
  The rule's 20 ships.
- **F_att:** the step selects 20. **D-5** declares 24, today's value: the sub-band [20, 24) reads
  99% lower ends 0.909-0.911 (n about 350), and widening a claim needs positive evidence.
- **F_is:** rung 20 fails three readings (in-sample n 24,125); rung 40 passes dev (n 17,603). The
  step selects 40. **D-6** declares 160, today's value: on held, rung 40 fails (the three-arm
  in-sample arms read SE/SD 0.874; `diagnosis-5c.md` 3.2).

`fails_at_shipped_floors` is empty: the chosen candidate passes every bar at F 20, F_att 24,
F_is 160. At those floors the in-sample group reads 9,633 supported fits with 9,123 covered.

## Step 3: k re-read, D7 and the O-2 trigger (dev, at F_is 160)

- **k re-read** (review S-3): 0 failures at k = 1, 5, 10 and 20, so k_min stays 20.
- **D7** (`d7-v3.json`): no witness fires. ATT30_0.6_noid's ATT reads coverage 0.948 (n 600).
- **O-2:** the J ≤ 6 forecast minimum is 3.3e-107, so the trigger fires and O-2's owned exception
  applies: few-cluster intervals at J ≤ 6 stay wide (Eric, 2026-12-20).
- **Unread validity:** none. **Listed, not counted (D-4):** six H readings the shipped label
  covers: `cc_design_ii_j2` ATE, EY1 and RR (600 of 600 labelled), `la_L1_1000` P-ok2 ATE (459 of
  600), `oat_kappa_cubic` ATE and EY0 (558 of 600). No H cap stop.

## Held read (`forecast-v3.json`)

At the chosen constants the held block shows **one failure: `S:ATT30_0.6_noid:ey0` SE/SD 0.927**
(dev 1.040). F5 cannot move it: the same held draws read 0.926 under known g. `diagnosis-5c.md`
2.4 routes it to X151-F18 under S-6.

- Unread validity: none. The same six H readings are listed under D-4 (`la_L1_1000` 461 of 600
  labelled; `oat_kappa_cubic` 556).
- Pooled coverage 0.9577; unaffected rise 0.0148; rule 3 passes; the ATT pool and its bands pass.
- The registered width guard lists `W:W_heavy_cl:ate` 1.212 and `W:W_heavy_cl:ey0` 1.190.
- (d): 8.81 core-h against 8.54, a ratio of 1.03.
- Owned reds: I6 and I7 clear. I8 is routed. **I9 does not clear** (its ratio upper clause 0.56,
  coverage upper clause 0.09 under the plug-in); plan 5.7 lists it in the declaration as a red step 7
  is not expected to clear, with its route (`diagnosis-5c.md` section 6).
- 144 held C-c units are cap-stopped across 12 cells (`results.md`); the held read covers what is
  present.

### Held gated readings (B-1, plug-in and predictive)

Every read gated reading sizes within its N_max under the plug-in. Those above their declared R,
and those whose predictive pass cannot reach 0.95 by N_max (step 7 sizes on the predictive form,
`diagnosis-5c.md` section 6):

| reading | n | coverage | SE/SD | plug-in at R | predictive at R | plug-in N (0.90) | predictive N (0.95) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `S:scale_rigidQ:ey1` | 600 | 0.950 | 0.961 | 0.476 | 0.444 | 4,800 | > 6,000 |
| `S:scale_rigidQ:ate` | 600 | 0.950 | 0.968 | 0.592 | 0.495 | 4,000 | > 6,000 |
| `S:scale_L0.0065_noid:ey1` | 600 | 0.958 | 0.994 | 0.981 | 0.828 | 2,000 | > 6,000 |
| `W:ladder_n4000:ey1` | 599 | 0.952 | 0.973 | 0.780 | 0.597 | 2,800 | > 12,000 |
| `W:ladder_n4000:ate` | 599 | 0.960 | 0.974 | 0.858 | 0.689 | 2,400 | > 12,000 |
| `W:A3_ATT:att[1.0 vs 0.0]` | 600 | 0.942 | 0.971 | 0.691 | 0.457 | 3,200 | > 12,000 |
| `W:A3_ATT:att[2.0 vs 0.0]` | 600 | 0.943 | 0.996 | 0.924 | 0.645 | 2,000 | > 12,000 |
| `S:IS_S0.03_3:att` | 594 | 0.931 | 0.968 | 0.905 | 0.621 | 8,800 | > 12,000 |
| `S:L0.04_id:ate` | 600 | 0.942 | 0.996 | 0.998 | 0.768 | 4,000 | > 12,000 |
| `S:ATT30_0.6_noid:att` | 600 | 0.947 | 0.997 | 1.000 | 0.845 | 4,000 | > 12,000 |

R is the declared R (2,000 on the scale cells, `ladder_n4000` and `A3_ATT`). `S:scale_IS` is
unread at F_is 160 (O-3, reported). The fresh pilots read every row of this table
(`pilots-brief.md`). A3_ATT's ATT contrasts are reported with their 3% shortfall, not gated (Eric,
2026-12-21 16:06Z), and the pilots still read them.

## What changed from `results.md`

| reading | rule v2 (`results.md`) | rule v3 |
| --- | --- | --- |
| width guard | every candidate fails | reads SE/SD (D-1); the registered guard is reported |
| clustered stratum | fails on the bar-reading subset | reads `STRATUM_CELLS` (D-2) and passes |
| B-1 | predictive form; four dev failures | plug-in (D-3); none |
| owned clauses | predictive form | plug-in (D-3); the pick is unchanged |
| labelled H readings | counted as unread validity | listed (D-4) |
| F_att, F_is | returned to review / 40 | the step outputs 20 / 40; D-5 and D-6 declare 24 / 160 |
| choice | returns to review; fallback none, weighted, b 0 | none, weighted, b 0, chosen |

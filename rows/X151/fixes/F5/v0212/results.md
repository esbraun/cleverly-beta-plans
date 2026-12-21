# X151-F5 0.2.12 step 5c results: the rule returns to review

The 5.6 rule, read over both shards' dev block, finds **no eligible candidate**. Step 5 of 5.6
applies: it takes the candidate with the fewest failures, lists the failures, and ships nothing.
That candidate is **no clustered term, df cap on weighted fits only, b = 0**. Its floors stay at
today's values (F 20, F_att 24, F_is 160), because no grid value passes the bars, and k_min stays
at 20. The held read and D7 add no new reason to return, but they confirm the dev failures.

## Provenance

- **Library:** cleverly-tmle at `RUN` = `0419733615182989efbbd3327f440ea5576bfa83`, on branch
  `claude/x151-f5-v0212`. The read imports this commit. It fits nothing.
- **Run harness:** `d2_select.py` at `D2_REV` = `36a770df8c2c479e26ef67a43289ab1646fe7eb9`.
- **Read harness:** plans `claude/x151-f5-v0212-read` at `66ac5ecad7b`, which changes `load`
  and `main` only. The reasons:
  - Dedupe draws by (sub-block, rep), keeping the first. The read refuses unless every later
    copy matches on every field except the timing.
  - Skip a `.jsonl` when its `.gz` exists.
  - Slim records in memory. The dev read is 3.1 GB of JSON and ran out of memory at 15 GB as
    plain objects; its peak RSS is now 10.0 GB.
  - Make select's cap stops dev-only.
- **Shard 0:** plans `claude/x151-f5-v0212-out-0` at `3171a480`, 46.3 core-h.
  - 555 duplicate draws sit in 24 dev C-e units, from a second driver. Every copy matches its
    first record except in `seconds`, so the read dropped them.
  - The read skipped 23 stale `.jsonl` files.
  - `cap-stop-C-0.json` lists 5 dev units. All 5 are complete (they have a `.gz`), so R1's
    filter drops them.
- **Shard 1:** plans `claude/x151-f5-v0212-out-1` at `afc34896`, 46.8 core-h.
  - `cap-stop-C-1.json` lists 144 held C-c units, 8 of them partial. They run from
    `equal10_share:plain:j8` onward.
- **Runners:** both used scikit-learn 1.10.0.
- **Cap stops:** 0 dev units are cap-stopped. The 144 held units are listed under
  `held_cap_stops` and read as absent. Selection reads dev only, so they do not trigger a
  return.
- **Files:**
  - `select.json`: steps 1-4 on dev. It holds every candidate's readings, band-forecast keys
    and owned clauses.
  - `d7.json`: step 4.
  - `forecast.json`: the held read (5.7) at the fallback constants.

## Step 1: shape, κ and scope (dev)

Every candidate fails at least 14 bars. Under "every fit" scope all six shapes read identically,
because inside the cap's scope the clustered term is K1 whatever the shape.

| candidate | failures | owned reds cleared | pooled coverage | mean SE/SD | added draws | (d) ratio |
| --- | --- | --- | --- | --- | --- | --- |
| **none, weighted** | **14** | 2 (I7, I1 21-39) | 0.9571 | 1.0229 | 40,800 | 1.25 |
| K1 1.21, weighted | 15 | 2 (I7, I1 21-39) | 0.9573 | 1.0241 | 40,400 | 1.25 |
| K1 2.42, weighted | 15 | 2 (I7, I1 21-39) | 0.9575 | 1.0253 | 38,800 | 1.24 |
| T 2.42, weighted | 16 | 1 (I7) | 0.9577 | 1.0265 | 38,800 | 1.24 |
| K0 1.21, weighted | 18 | 1 (I7) | 0.9577 | 1.0274 | 37,200 | 1.22 |
| K0 2.42, weighted | 23 | 1 (I7) | 0.9585 | 1.0319 | 36,800 | 1.22 |
| any shape, every fit | 20 | 2 (I7, I1 21-39) | 0.9582 | 1.0229 | 33,600 | 1.23 |

The fallback's 14 failures fall into three groups.

| group | failures | holds on every candidate? |
| --- | --- | --- |
| width guard (point − 1.28·SE > 1.10) | S L0.04_id ATE 1.141; SATT0.01_3 ATE 1.153; SATT0.02_3 ATT 1.168; W_heavy_cl ATE 1.248 and EY0 1.273 | yes, and the K0, T and every-fit candidates add more cells (ATT30_0.85_id, ct_equal100 up to 1.578) |
| clustered stratum (99% lower end < 0.935) | contrasts 346/366, arm means 333/352 | yes, 344-351/366 |
| B-1 (needs N > 12,000) | L0.02_id ATE; A3_0.12 ATE[1 vs 0] and EY[2]; IS_iid_equal100_noid ATE and ATT; A3_ATT ATT[1 vs 0] and ATT[2 vs 0] | yes, with small differences (L0.02_id ATE passes under some) |

Three notes on these failures:

- **The width failures are the df cap's t quantile at small c_S.** For example, `W_heavy_cl`
  has c_S of about 12 and an over-width share of 0.32-0.36. Plan 5.5 counts this width as real.
- **The stratum bar cannot pass at this n.** With about 360 fits, a 99% lower end of 0.935
  needs observed coverage of about 0.965. The observed 0.945 does not get there.
- **The B-1 readings sit at a coverage point of 0.935-0.947.** The coverage clause then needs
  more than N_max draws, whatever the shape.

## Step 2: floors

| floor | result |
| --- | --- |
| F | no grid value of {15, 20, 25} passes. Reported at today's 20 |
| F_att | no value passes. Reported at today's 24 |
| F_is | no read rung passes. Failures by rung: 20: 18, 40: 13, 80: 14, 160: 14. In-sample n is 24,121 at rung 20 and 9,633 at rung 160. Reported at 160 |

The floors fail on the same width, stratum and B-1 bars as step 1. Those bars do not depend on
the floor.

## Step 3: k_min re-read

On S′, W and C, D-F18-2's bars give 0 failures at every k in {1, 5, 10, 20}. k stays at 20 and
steps 1-2 are not repeated.

## O-5's other levels of b (the fallback shape, k20, S′/W/H)

| b | failures | pooled coverage | mean SE/SD |
| --- | --- | --- | --- |
| −1 | 13 (adds B-1 scale_L0.0065_id EY1 > 6,000) | 0.9549 | 1.0102 |
| −0.5 | 12 | 0.9561 | 1.0166 |
| 0 | 14 | 0.9571 | 1.0229 |
| +1 | 22 | 0.9588 | 1.0352 |

No level of b is eligible either.

## Step 4: D7

D7 does not fire on its 91 witnesses at k = 20.

- The lowest well-populated witness is ATT6_0.9_noid EY0, at 0.935 over 587 fits, with a gap
  of −0.003 and SE 0.002.
- mix6_noid ATT reads 0.921 but has only 38 jointly supported fits and no gap.

## Unread validity readings (a third return-to-review reason)

Six H readings have fewer than 200 supported fits, because their fits carry the I10 in-sample
composition label at F_is 160:

| reading | dev n | held n |
| --- | --- | --- |
| cc_design_ii_j2: case_control ATE, EY1, RR | 0 | 0 |
| la_L1_1000: P-ok2 ATE | 141 | 139 |
| oat_kappa_cubic: cubic ATE, EY0 | 42 | 44 |

The owned-clause forecasts below read every fit, so they are unaffected.

Block W's in-sample weighted cells read no supported fit at F_is 160:

- W, W0.03, W0.08, W0.16 and IS_L0.05_noid (`cross_fit=False` in the study, c_lab about
  20-70).
- So block W's weighted-fit readings rest on W_heavy, W_heavy_cl, C4, ladder_n4000 and A3_ATT.

The rule lists these as unread. It does not count them as unread validity readings.

## Owned reds (fallback candidate, dev)

A red is cleared when every clause of its owning verdict forecasts at least 0.90 at the owning
study's registered R.

| red | cleared | the binding clause |
| --- | --- | --- |
| I1, J 4-6 | no | 30 of 31 keyed readings under 0.90. Lowest: C-a equal10 J4 stacked EY1, ratio 1.525, forecast 2e-11 |
| I1, J 7-10 | no | 57 of 117 under 0.90. Lowest: C-a unequal_informative J9 drtmle EY1, ratio 1.268 |
| I1, J 11-20 | no | 7 of 66 under 0.90. Lowest: C-d cluster_covariate V2 J12, t reference, EY1, ratio 1.175, forecast 0.50 |
| I1, J 21-39 | **yes** | all 4 keyed readings ≥ 0.957 |
| I3 | no | 2,654 of 4,962 keyed readings under 0.90. The OR and three-arm contrasts read ratios of 2-4 |
| I5 | no | C-f covariate EY1: ratio 1.049, upper ratio clause 0.39, upper coverage clause 0.79 |
| I6 | no | case_control ATE upper ratio clause 0.76, RR 0.68, EY1 lower ratio clause 0.81 |
| I7 | **yes** | P-ok2 ATE, ratio 1.056; every clause ≥ 0.98 |
| I8 (routed) | — | mar_l3 coverage clause 0.23-0.27 |
| I9 | no | cubic ATE: upper ratio clause 0.25, upper coverage clause 0.53 |

The held read gives the same pattern: I7 and I1 21-39 are cleared, nothing else.

## J ≤ 6 few-cluster clause 2 (card O-2)

The lowest J ≤ 6 forecast is 1.8e-11 on dev and 2.3e-10 on held, so **O-2 fires**. Eric's
choice applies: an owned exception, with those intervals staying wide.

Block C's own validity bars all pass, both shown coverage and the C-e SE/SD floor:

- The 4.2 sparse-arm witness: ATE 10,372 of 10,800, EY1 10,266 of 10,800.
- By J: J6 2,276 and 2,251 of 2,400.

## scale_IS (card O-3)

F_is stays at 160. There, scale_IS EY1 and ATE have no supported fit on dev or held, so they are
unread. Under O-3 they are **reported, not gated**. Only EY0 reads (dev 0.994, held 1.018).

## The scale cells, dev and held (fallback, k20)

| cell | estimand | dev coverage / SE/SD | held coverage / SE/SD | sized N, dev / held |
| --- | --- | --- | --- | --- |
| scale_L0.0065_id | EY1 | 0.948 / 0.999 | 0.970 / 1.038 | 4,000 / 2,000 |
| | ATE | 0.957 / 1.003 | 0.965 / 1.034 | 2,400 / 2,000 |
| scale_L0.0065_noid | EY1 | 0.960 / 1.026 | 0.958 / 0.994 | 2,000 / 3,200 |
| | ATE | 0.967 / 1.023 | 0.957 / 1.004 | 2,000 / 2,400 |
| scale_noise30 | EY1 | 0.970 / 1.022 | 0.975 / 1.081 | 2,000 / 2,000 |
| | ATE | 0.962 / 1.009 | 0.978 / 1.079 | 2,000 / 2,000 |
| **scale_rigidQ** | EY1 | 0.963 / 1.046 | **0.950 / 0.961 ± 0.030** | 2,000 / **> 6,000** |
| | ATE | 0.963 / 1.045 | **0.950 / 0.968 ± 0.031** | 2,000 / **> 6,000** |
| scale_IS | EY1, ATE | unread | unread | — |

**scale_rigidQ (card O-4)** repeats the dev-to-held drop that 6.4 saw (1.045 to 0.960).

- At its held level the B-1 plug-in does not reach 0.90 by 6,000 draws, so on held numbers
  O-4 would report it rather than gate it.
- Per 5.7, the scale cells' forecasts come from the fresh 1,200-draw pilots. Their held numbers
  do not decide O-4, and those pilots have not run.

## Registered-run sizing (fallback, dev B-1, by 6.2)

- **Cost on the study's `COST` basis:** 10.7 core-h against a declared 8.5. The ratio is 1.25,
  so (d) passes. That is about 17.5 core-h on the plan's measured basis, where the declared run
  is 14.
- **On held numbers:** 12.0 core-h, ratio 1.40.
- **Unsized readings** are costed at N_max.

| cell | dev N (declared) |
| --- | --- |
| L0.02_id | ATE > 12,000 (fails B-1); EY1 and EY0 10,400 |
| A3_0.12 | ATE[1 vs 0] and EY[2] > 12,000 (fail B-1); others 9,200 |
| IS_iid_equal100_noid | ATE and ATT > 12,000 (fail B-1); EY0 and EY1 7,600 |
| ATT30_0.9_noid ATT | 6,000 (4,000) |
| scale_L0.0065_id | EY1 4,000, ATE 2,400 (2,000) |
| W ladder_n4000 | EY1 2,400 (2,000) |
| W A3_ATT | both ATT contrasts > 12,000 (fail B-1) |
| every other gated reading | its declared N |

On held numbers the B-1 failures move:

- New failures: L0.04_id ATE, IS_S0.03_3 ATT, ladder_n4000 EY1, A3_ATT ATT[1 vs 0], and
  scale_rigidQ both estimands (over 6,000).
- New sizes: ATT30_0.6_noid ATT 6,800 and ladder_n4000 ATE 9,200.

## Held read (5.7) at the fallback constants

There are 10 held failures:

- ATT30_0.6_noid EY0 SE/SD 0.927. On dev it read 1.040, so this is a held failure of a
  dev-passed bar, which 5.7 sends back to review.
- W_heavy_cl ATE and EY0 width (1.212 and 1.190).
- Stratum contrasts 367/384.
- B-1 on the six readings above.

Pooled coverage is 0.9577 and mean SE/SD 1.0186. The ATT pool and rule 3′ pass.

## Diagnostics

- **Over-width:** the share of fits whose SE exceeds the cell's SD by 15%.
  - 34 of 127 well-populated readings are over 0.20.
  - The highest are SATT0.02_3 ATT 0.41, W_heavy_cl EY0 0.36 and SATT0.01_3 ATE 0.35.
- **Largest calibrated weight over the auto ceiling:** quantiles 5, 50, 95 and 100% per reading
  are in `select.json` `diagnostics`.
  - The 95th percentile is above 1 on 129 of 189 readings; the median 95th percentile is 1.22.
  - The highest are L0.01_id and L0.01_noid, with a 95th percentile of 2.2-2.3 and a maximum of
    3.6.
- **First-order error of C2:** the highest 95th percentile is ct_equal100 at 0.08-0.16, with a
  maximum of 0.9. Elsewhere it is under 0.04.

## What returns to review

1. **No eligible candidate (5.6 step 5).** Every shape and scope fails the width guard, the
   clustered-stratum bar and B-1, with 12 to 23 failures each.
2. **No floor value passes (step 2).**
3. **Six unread H validity readings.** They are labelled at F_is 160.
4. **One held failure of a dev-passed validity bar (5.7).** ATT30_0.6_noid EY0 SE/SD 0.927.

No library default changes. Step 5e waits for review.

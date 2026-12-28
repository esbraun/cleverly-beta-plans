# Batch G review of the whole change

**Verdict — Request changes. X298 has two needless-refusal cases and three gaps in the memory forecast.**

**Counts — 2 blockers, 3 major, 2 minor.**

## X194 — Explain the final Riesz ATE support label

**Minor — The capabilities guide needs to qualify the representer.**  
`docs/user-guide/capabilities.md:154–157`

The new paragraph says binary arm effects read `experimental` with `sparse_arm_plugin`. That is true for the default direct representer. On the same binary ATE with `AnalyticRepresenter()` and logistic treatment and outcome learners, I obtained `supported`, `influence_curve`, row `T02.binary`.

The preceding paragraph introduces both representers, so the distinction matters.

**Confidence:** High.  
**Smallest fix:** Begin the paragraph with “With the default direct representer” and qualify the interval statement by convergence and eligibility for inference.

## X255 — Reject incompatible targeting groups

**No finding.**

## X297 — Qualify exact Riesz solve counts

**Minor — The fitted-estimate regression check depends too tightly on the outcome optimizer.**  
`tests/unit/test_riesz_direct.py:548–558,602`

The new test compares the ATE with `pytest.approx(0.2352531921)`, allowing approximately \(2.35\times10^{-7}\).

On its exact witness, changing only logistic regression's stopping tolerance from `1e-4` to `1e-5` gave the following results.

| Outcome tolerance | ATE | Optimizer calls | Converged | Chosen penalties |
|---|---:|---:|---:|---|
| `1e-4` | 0.2352531921 | 140 | 139 | 0.75, 1.25, 0.75, 0.75 |
| `1e-5` | 0.2352604997 | 140 | 139 | 0.75, 1.25, 0.75, 0.75 |

The difference is about 31 times the assertion tolerance. This demonstrates sensitivity to outcome-learner stopping behavior, although I did not run another library version.

**Confidence:** Medium.  
**Smallest fix:** Use an explicit absolute tolerance justified by outcome-learner precision, or a tightly converged outcome learner with a corresponding reference value. Keep the independent penalty, path, convergence and warning checks.

## X298 — Budget for projection width

### Blocker — Charges a replicate-weight band that cannot run

`src/cleverly/estimators/tmle.py:6361–6368`  
`src/cleverly/estimators/_memory.py:218–222`

**Input:** 1,000 rows, three Linear terms, two folds, 80 JK1 replicate columns, equal full-sample weights, default simultaneous setting, one job.

| Draws | Old forecast | New forecast | Traced peak | Band returned |
|---|---:|---:|---:|---|
| 1 | 572,400 | 9,344,592 | 419,730 | No |
| 2 | 939,601 | 9,582,192 | 594,692 | No |

All figures are bytes. A one-million-byte budget newly refuses both fits.

`inference/replicate.py:850–856` assigns the design reference df, 79 here. `inference/influence.py:1515–1519` bars the default band whenever a member has `reference_df`, including with the t band reference. `estimators/tmle.py:5884` applies that rule.

The forecast nevertheless reserves 6,641,920 bytes of replicate-band workspace before the margin. With `simultaneous=False`, the single-draw prediction falls to 572,498 bytes.

**Confidence:** High.  
**Smallest fix:** Exclude linearized replicate-weight projections from the automatic band charge under the current eligibility rules. Add a real JK1 projection test covering preview, admission and absence of the band.

### Blocker — Substantially overprices clustered correction blocks

`src/cleverly/estimators/_memory.py:199–205`  
`src/cleverly/inference/_projection_leverage.py:1080–1092,1268–1294`

**Input:** 6,000 rows, 1,000 equal clusters of six, 18 Linear terms, binary treatment and outcome, two folds, one job, default band.

| Measurement | Bytes |
|---|---:|
| Old forecast | 28,706,401 |
| New forecast | 60,532,013 |
| Traced peak | 23,377,166 |

A 40 MB budget newly refuses this fit. Even applying 1.35 to the observed peak gives approximately 31.56 MB.

The forecast uses `min(b, clusters)` for the number of simultaneous cluster roots. Here `b=882`, so it charges 882 roots. Instrumenting `_unit_roots` showed batches of **147 and 118**. The largest batch is exactly \(882/6\).

The root allowance alone is therefore 27,433,728 bytes instead of 4,572,288 bytes using the forecast’s own twelve-matrix factor.

**Confidence:** High.  
**Smallest fix:** Carry the actual maximum number of units in a correction block, accounting for cluster sizes and fold or stratum divisions. Size row tiles and unit roots separately. Retain the specified margin and largest-phase rule.

### Major — Stratified targeting omits simultaneously live covariate matrices

`src/cleverly/estimators/_memory.py:190–191,208–213`  
`src/cleverly/estimators/tmle.py:10533–10560`  
`src/cleverly/fluctuation/submodel.py:1960–1974`

**Input:** 4,000 rows, five Linear terms, ten baseline strata, four treatment arms, contrast 1 versus 0, two folds, band disabled.

- Forecast including margin — **18,887,040 bytes**
- Traced peak — **25,735,154 bytes**

`_stratified_submodel` builds a full-row submodel per stratum. `stratify` retains those pieces while constructing scaled blocks and stacking the final arrays.

Each collection holds five matrices per stratum, counting the observed matrix and the four counterfactual arm matrices. The three collections alone require

\[
3\times10\times5\times4{,}000\times5\times8
=24{,}000{,}000\text{ bytes}.
\]

The arm slices share a backing allocation, which this calculation counts once. These arrays alone exceed the final forecast.

I also reproduced the shortfall with binary treatment and twenty strata, with 23,733,540 bytes predicted against 30,419,864 traced.

**Confidence:** High.  
**Smallest fix:** Add a distinct stratified-targeting peak for the input pieces, scaled blocks and stacked result. Include the live marginal submodel and handle the separate stratified log-ratio construction. Test actual stratified fits with binary and multi-arm treatment.

### Major — Clustered correction can also underestimate the peak

`src/cleverly/estimators/_memory.py:202–205`  
`src/cleverly/inference/_projection_leverage.py:1103–1115,1268–1294`

**Input:** 1,000 rows, distinct cluster IDs, twelve Linear terms, two folds, band disabled.

- Forecast including margin — **25,656,221 bytes**
- Traced peak — **27,055,976 bytes**

The root batch really does contain 1,000 units here. The twelve-matrix allowance misses overlap between the root calculation, its caller’s reductions and maps, and temporaries retained from the preceding piece or block. `_unit_roots` holds several eigensystems and matrix powers concurrently.

This reproduces at other widths. With 1,600 rows and twenty terms, the prediction was 53,784,000 bytes against approximately 55,403,400 traced.

**Confidence:** High for the shortfall, medium for attribution of every temporary.  
**Smallest fix:** Inventory the live root calculation together with its caller, including previous loop outputs. Use the actual unit-batch dimension from the preceding blocker. Add a singleton-cluster case and a multiple-rows-per-cluster case so correcting one direction cannot conceal the other.

### Major — Bootstrap workers always use the original row count

`src/cleverly/estimators/_memory.py:632–642`  
`src/cleverly/inference/bootstrap.py:701–719`  
`src/cleverly/data/causal_data.py:2008–2016`

**Input:** 1,000 rows, 400 adjustment columns, three projection terms, fifty clusters of sizes 510 and 49 × 10, 1,000 cluster bootstrap draws, seed 0, one job, band disabled.

The complete forecast was **9,550,538 bytes**. A read-only probe of the bootstrap index generation found that zero-based draw 435 contains **3,000 rows**. Its resampled covariate matrix alone allocates

\[
3{,}000\times400\times8=9{,}600{,}000\text{ bytes}.
\]

That exceeds the entire margined prediction before the worker fits anything. The parent, other resampled arrays, training gathers and projection workspace are additional.

The worker formula uses `n` throughout. Cluster sampling draws a fixed count of clusters, but the number of rows varies with their sampled sizes.

**Confidence:** High.  
**Smallest fix:** Resolve bootstrap worker dimensions from the cluster resampling design, preserving its random streams, and use those dimensions for the resampled data and active worker phases. Account for concurrently live workers. Keep the existing fixed-row calculation for IID resampling.

## What I checked and found sound

- **X194:** The documented default direct ATE reproduced `RZ01`, `experimental`, `sparse_arm_plugin`, ATE **0.2160700512**, interval **[0.1748464599, 0.2561830625]**, and the F44 explanation. Missing-outcome ATE matched `RZ02`. Missing-outcome RR and OR carried the experimental status without a matching study row. No inference safeguard changed.
- **X255:** Generic `Targeting(max_iter=23)` raises `MethodConfigurationError` at construction with both type names. Typed and flat forms produced identical plan rows and identical fitted ATEs. The separate appendix pass setting remains intact.
- **X297:** The theorem and appendix bounds follow the actual path loops and successful-penalty requirements. Fixed theorem penalties and fixed appendix penalties with limits one and two are exact. The default witness reproduced **26–146 total fits**, 140 optimizer calls, 139 converged calls and the four declared penalties. I checked repeat aggregation, longitudinal regimen and horizon multiplication, and the unchanged warning and solver paths.
- **X298:** The shared-level preview now passes the level count used by admission. The original wide triangle overcharge is removed. The two rank-one pieces at 10,000 rows and 466 terms require 74,560,000 bytes of row factors. The ordinary Mammen, Rademacher and normal workspace calculations follow their respective multiplier algorithms. The blocked X159-F5 coefficient solve remains unchanged. Rank validation still precedes budget comparison.
- **Route exclusions:** Projection jackknife and replicate refits are already refused at `estimators/tmle.py:2394–2395`. Linearized replicate weights remain reachable. Intermediate levels with baseline strata are separately refused. I found no changed fitting arithmetic, intervals, support classifications or warnings on admitted fits.
- **Evidence:** The new X298 synthetic count tests do not expose the allocation failures above. In particular, replacing counts with `dataclasses.replace` does not exercise cluster packing, stratified targeting, survey band eligibility or unequal-size bootstrap draws. These need actual-route regression cases.

**New refusal scope:** The increased forecasts affect multi-term single and repeated projections, enabled multiplier bands, band-disabled correction workspaces, shared intermediate levels, clustered and stratified projections, and bootstrap fits. They also affect linearized replicate-weight fits unnecessarily. A new refusal occurs when the applicable budget lies between the old and increased forecasts.

I read the requested plans and complete library diff. I ran only short, read-only probes, with no test suite or study. Traced peaks are allocation measurements, not RSS guarantees. No file or folder access was denied.

**Commit reviewed:** `512c6212f2e05ca565beda2659f78da35b5880de`, against `45645f681277...HEAD`.

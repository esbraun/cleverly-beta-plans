# X151-F5 0.2.12 step 5c: diagnosis of the returned selection

2026-12-21. This is a diagnosis and a route proposal. It fits no new draws, and it changes no
library default.

It answers the step 5c read (`results.md`, plans `claude/x151-f5-v0212-read` at `db60fb8e`): no
candidate was eligible, no floor passed, and the rule returned to review.

**Amended after adversarial review 1** (`diagnosis-review-1.md`, `494c5004`). On 2026-12-21 at
16:06Z Eric chose "Corrected rule on the same draws". The remediation table at the end of the
review lists every change.

**Verdict.**

- **The registered rule and the corrected rule pick the same candidate.** The registered rule
  returned to review, and its step 5 fallback (fewest failures) was already **no clustered term,
  weighted scope, b = 0** (`results.md`, step 1). Under the corrected bars the rule picks the same
  candidate, on (ii) either way. It still picks it when the owned clauses take the plug-in. The
  corrections decide only one thing: whether 0.2.12 ships that candidate or returns to review.
- **There are six post-hoc departures**, each a judgement call made after the read, not rule
  output (section 4):
  - D-1 to D-4 are the bar corrections C-1 to C-4;
  - D-5 declares F_att at 24;
  - D-6 declares F_is at 160.
- **Every departure loosens the rule or keeps today's claim, and none tightens it.** No threshold
  moved. The one tightening fix found, `_att_pool`'s band clause, is now in the rule; it changes
  nothing on these draws (`results-v3.md`).
- **As corrected, the rule did not itself output the shipped floors.** Read with rule 3′ (a)
  across the grid it returned to review on F_att (28 and 32 fail rule 3′ (a), so no value passes
  the monotone check). Rule v3 reads rule 3′ at the shipped floors only, and its floor step then
  outputs F 20, F_att 20 and F_is 40 (`results-v3.md`, `floors_by_rule`); rung 40 fails held.
  F_att 24 and F_is 160 are D-5 and D-6.
- **Not every failure was an artefact.** The width guard's failures hold on every candidate, so the
  guard cannot rank them. Part of that width is real, though: W_heavy_cl's few-cluster quantile
  and the SATT steep-tail readings. Both are filed as owned over-width reds (section 2.1), not as
  artefacts. The stratum and B-1 failures are bar artefacts at this R.
- **The held block agrees.** It shows one failure, and F5 cannot move that reading.
- **Step 7's forecast does not depend on the choice.** It is the same under today's constants and
  under the selected ones, so decoupling buys no step 7 safety.
- **Recommended route: (a), a disclosed post-hoc correction on the same draws.** The independent
  checks are the fresh pilots and step 7's fresh seeds. Rule v3 encodes the six departures by name
  in `d2_select.py`; `results-v3.md` is its official re-read.

## 1. What was re-read

| input | where |
| --- | --- |
| S′ and W records, dev and held (47 cells, 28,200 draws a block) | plans `claude/x151-f5-v0212-out-0` (`3171a480`) and `-out-1` (`afc34896`), deduplicated as the read does |
| block C and H records (the corrected `select`) | the same branches |
| today's constants: R1s at k = 20 with K0, κ = 2.42, b = 0, the first-order factor and EXACT off | D-F18-2's committed records, plans `claude/x151-f18-d1-out-0` (`b49b1822`) and `-out-1` (`bb684010`). They hold the same S seeds, and their ψ equals S′'s |
| harness | `d2_select.py` at `66ac5ecad7b` (the read's). Its `reading`, `arrays`, `candidate_record` and `evaluate` are imported unchanged |
| library | `claude/x151-f5-v0212` at `0492aac8` (src-only changes since `RUN` `04197336`; `tests/studies/` identical) |

There are two kinds of re-read:

- **Cheap re-reads.** `probes/diag5c/diag.py` re-reads S′/W under every candidate. Loading one
  block of S′/W takes about 20 s. It reads both the registered bars and the corrected ones (section
  4).
- **One full corrected `select`.** It runs `d2_select.py` with the four hunks of
  `probes/diag5c/d2c_select.diff`. It took about 50 minutes and 9.95 GB RSS, run once on dev.
  `probes/diag5c/out/select_c_summary.json` holds the output.

Every number below is dev unless marked held.

## 2. The failure classes

| class | kind | key number |
| --- | --- | --- |
| width guard | **cannot rank**: every failure holds on all candidates, and the bar counts the designed t quantile; the persistent part is real width, filed as owned reds (2.1) | on SE/SD alone, 0 failures on every b = 0 candidate except K0 2.42 (L0.04_id ATE 1.144 ± 0.031). A perfectly calibrated t(11) interval reads a width of 1.123 |
| clustered stratum | **artefact**: wrong population, and no power at that n | the harness reads n 366 of the registered study's 1,514. P(pass ∣ true 0.95) is 0.076 at n 366 and ≈ 1 at the registered run's n of about 17,000. On the right population every b = 0 candidate passes (99% lower end 0.937-0.952) |
| B-1 | **artefact**: a predictive sizing rule at a 600-draw pilot | the plug-in of plan 6.2 gives 0 failures. The failing cells pool, dev and held, to coverage 0.942-0.956 (z −1.32 to +0.81 against 0.95) |

### 2.1 Width guard: it counts the designed t widening (D-1 redefines it)

The guard (plan 5.5) fails a reading when its width ratio less 1.28 SE exceeds 1.10. The width
ratio is mean((hi − lo)/2)/(1.96 · sd ψ), so it includes the t quantile.

For an interval calibrated at df ν, the expected width ratio is (t_ν/1.96)·E[SE]/sd. A perfect SE
therefore reads t_ν/1.96:

| ν | 9 | 10 | 11 | 12 | 13 | 15 | 20 | 25 | 35 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| t_ν/1.96 | 1.154 | 1.137 | 1.123 | 1.112 | 1.102 | 1.088 | 1.064 | 1.051 | 1.036 |

The guard fails a correct interval outright at ν ≤ 12. At ν = 24-35 the quantile spends a third to
a half of the 10% allowance before the SE is read.

On the fallback's five failures, the width splits into three parts:

| reading | coverage | SE/SD ± SE | width | t/z | SE/SD − 1.28 SE | base SE/SD: known g → k20 |
| --- | --- | --- | --- | --- | --- | --- |
| L0.04_id ATE | 0.972 | 1.100 ± 0.030 | 1.141 | 1.037 | 1.062 | 1.038 → 1.061 |
| SATT0.01_3 ATE | 0.975 | 1.095 ± 0.035 | 1.153 | 1.053 | 1.049 | 0.951 → 1.073 |
| SATT0.02_3 ATT | 0.981 | 1.128 ± 0.035 | 1.168 | 1.035 | 1.084 | 1.041 → 1.095 |
| W_heavy_cl ATE | 0.980 | 1.077 ± 0.029 | 1.248 | 1.159 | 1.039 | 1.015 → 1.012 |
| W_heavy_cl EY0 | 0.983 | 1.097 ± 0.036 | 1.273 | 1.160 | 1.050 | 1.017 → 1.015 |

Notes on the table:

- "Base" is mean(`se_ic`)/sd ψ, before any factor (`probes/diag5c/decomp.py`). It is an SE mean,
  so on range-logit and MOVER intervals it can differ from the interval-based SE/SD by up to 0.02.
- W_heavy_cl is a few-cluster law. Its df is F1's few-cluster reference, median 10.7, which binds
  below the cap c_S − 1 of about 12.
  - Its t/z of 1.159 alone exceeds 1.10 + 1.28 × 0.036, so it fails at SE/SD = 1.00.
  - It reads the same under every candidate: inside the cap's scope the term is K1 = 0 (plan 4.3).
  - So it cannot separate candidates. It also cannot pass under any candidate.

**On SE/SD alone**, with the t quantile divided out, the same guard reads as follows:

- Every b = 0 candidate passes except **K0 2.42, weighted** (L0.04_id ATE 1.144 → 1.104).
- Today's constants on D-F18-2's records fail at the same reading (1.149).
- The plan's own probe read the guard this way: `probes/sel2.py` computes `r = mean(hw)/sd` with
  hw = (hi − lo)/(2·t) and tests `r − 1.28·sb > 1.10`. The plan's statement that every candidate
  passes the bars (6.4) rests on that reading.
- The harness then read 5.5's words, "the width the user receives", literally.
- 5.5's example, K0's κ/c in the variance, sits in the SE, so an SE/SD guard sees it.

**What is real.** Review 1 (M-1) showed that the dev table above lists extremes. Pooled with the
held block, the width splits as follows (no term; held numbers from `forecast.json`):

| reading | dev SE/SD, coverage | held SE/SD, coverage | width with t, dev / held | persistent? |
| --- | --- | --- | --- | --- |
| L0.04_id ATE | 1.100, 0.972 | 0.996, 0.942 | 1.141 / 1.033 | no: dev noise |
| SATT0.01_3 ATE | 1.095, 0.975 | 1.027, 0.971 | 1.153 / 1.082 | yes, about 1.06 pooled |
| SATT0.02_3 ATT | 1.128, 0.981 | 1.073, 0.959 | 1.169 / 1.112 | yes, about 1.10 pooled |
| W_heavy_cl ATE | 1.077, 0.980 | 1.041, 0.975 | 1.248 / 1.212 | yes: the quantile |
| W_heavy_cl EY0 | 1.097, 0.983 | 1.021, 0.970 | 1.273 / 1.190 | yes: the quantile |

The persistent width is real width that users receive, and the registered guard was written to see
it. It is filed as **owned over-width reds**, not called an artefact:

- **W_heavy_cl:** the width comes from F1's few-cluster df (about 10.7) on a weighted cluster
  design. Coverage is 0.97-0.98 on both blocks. It goes to the **few-cluster df owner**.
- **SATT0.01_3 ATE and SATT0.02_3 ATT:** this is R1s's level calibration on the steep-tail laws
  (base 0.951 → 1.073 on SATT0.01_3). It goes to **X151-F18**.

None of this is a validity defect, and as a conservative cost it is acceptable for 0.2.12.

**D-1 is a redefinition, not a restoration.** Plan 5.5's guard row says "It reads the width the
user receives", in answer to plan review 1's M-1, and review 4's M4-1 defines that phrase as the
width ratio. Only the exploratory `probes/sel2.py` divided the quantile out. The reason for the
change is different: **every failure of the registered guard holds identically on all twelve
candidates**, so the guard cannot rank F5's candidates, and its failures belong to their owners.
The registered width-ratio guard is still reported per candidate (`width_guard_registered` in
`select.json`).

Under D-1 the guard is blind to width that sits in the quantile, which is M4-1's mechanism for the
"every fit" scope. **The scope rule's tie to "weighted fits only" and rule 3′ (b) must therefore
stay**, because the guard no longer backs them (review 1, S-8).

The rest of what is real:

- SE/SD of 1.08-1.13 with coverage 0.964-0.983 on the dev extremes is conservative width; held
  regresses L0.04_id to 1.00.
- R1s's level calibration adds most of it on the steep-tail and ATT laws (SATT0.01_3 ATE: base
  0.951 → 1.073).
- F5's b = 0 factor adds 3-8% of SE, and K0's κ adds about 4% more.
- None of this breaks validity, and none of it exceeds the guard on SE/SD.

The every-fit scope's quantile is also real width:

- ct_equal100 reads 1.42-1.58 at df 9-15, with coverage 0.977.
- An SE/SD guard is blind to it. M4-1's rule already makes "weighted fits only" the default scope,
  so the scope cannot win on that blindness.
- Under the corrected rule, every "every fit" candidate fails rule 3′ (b) anyway (median
  multiplier 1.020).

### 2.2 Clustered stratum: the population is not the registered one

**The population.** The harness reads the stratum only on the 45 gated bar readings that fall in
clustered cells:

- L0.02_id ATE, EY0 and EY1;
- L0.04_id ATE;
- L0.12_id;
- scale_L0.0065_id.

That population has n 366 (contrasts) and 352 (arm means).

The registered study defines the stratum differently, in `sparse_arm_support.BANDS["stratum"]` and
`STRATUM_CELLS`:

- the cells L0.02_id, L0.03_id, L0.04_id, L0.12_id, iid_equal100, and ATT30_0.7/0.8/0.85_id;
- the ATE for contrasts, and EY1 and EY0 for arm means.

On the same draws that population has n **1,514 / 1,546**. The plan's probe read the bar-role
cells, n 3,064 pooled (`probes/out/bands.txt`). The narrowing came in with the fix for
implementation review 1's M3. That review asked for the bands to read `d1.bar_readings()`, and the
same restriction was carried over to the stratum.

**Power.** The table gives exact binomial probabilities that the 99% Clopper-Pearson lower end
reaches 0.935:

| n | true 0.94 | 0.945 | 0.95 | 0.955 | 0.96 |
| --- | --- | --- | --- | --- | --- |
| 366 (harness) | 0.013 | 0.033 | **0.076** | 0.158 | 0.294 |
| 1,500 (registered population, dev) | 0.033 | 0.154 | **0.436** | 0.775 | 0.959 |
| 3,000 | 0.065 | 0.363 | 0.811 | 0.986 | 1.000 |

The read's observed 0.945 at n 366 is therefore no evidence of a shortfall.

The registered run reads the stratum at its registered R, about 17,000 fits a group. There, the
predictive pass probability is:

- 0.985 for the contrasts on no-term's dev pilot;
- 0.995 for the arm means;
- 0.9998 for the contrasts on the held pilot.

**On the registered population** (`probes/diag5c/out/diag_*.json`), each cell gives covered/n and
the 99% lower end:

| candidate | dev contrasts | dev arm means | held contrasts | held arm means |
| --- | --- | --- | --- | --- |
| none, weighted | 1443/1514, 0.937 | 1477/1546, 0.940 | 1433/1491, 0.946 | 1460/1523, 0.944 |
| K1 1.21 / K1 2.42 / T 2.42 | 0.939 / 0.940 / 0.940 | 0.942 / 0.943 / 0.943 | 0.948 | 0.944 |
| K0 1.21 / K0 2.42 | 0.942 / 0.947 | 0.945 / 0.952 | 0.951 / 0.957 | 0.947 / 0.952 |
| every-fit scope (all shapes) | 0.941 | 0.945 | 0.950 | 0.946 |
| none, b = −1 / −0.5 | **0.933 / 0.934** | **0.935** / 0.938 | 0.939 / 0.943 | 0.937 / 0.941 |
| today (D-F18-2 records) | 0.948 | 0.951 | 0.957 | 0.951 |

Every b = 0 candidate passes on dev and held. The b < 0 rows fail on dev, which supports O-5.

Three further points (review 1, C-2):

- **The pass is narrow.** No term passes the dev stratum by **0.0023** (lower end 0.9373). At n
  1,514 a true 0.95 still fails this bar more than half the time (P(pass) 0.451). This is a narrow
  margin, not a demonstration. K1 2.42 (dev 0.9395) is the recorded fallback if a fresh reading of
  the stratum comes in short.
- **Implementation review 1's M3 did ask for a restriction:** "clustered, non-control, cross-fit bar
  cells … as `sel2.py` does". The harness narrowed further than that, to `d1.bar_readings()` pairs,
  which drops L0.03_id and the three ATT30 cells. The control exclusion is immaterial here:
  iid_equal100 adds 1 fit of 1,514.
- **D-2's reason is the registered definition alone.** An earlier draft added "kept because it
  keeps F at 20", which was an outcome-aware reason and is withdrawn.

### 2.3 B-1: a predictive sizing rule cannot be met from a 600-draw pilot

`_plugin` uses `sparse_arm_support.p_coverage` (Jeffreys beta-binomial over the pilot) and
`p_ratio` (the pilot SD sits in the denominator). Both are predictive.

Plan 6.2 writes a different formula: P(CP99 lower ≥ 0.92 ∣ coverage) × Φ((r − 0.92)/(sd·√(n/N)) −
2.576). That is the dev point taken as truth, as `probes/sel2.py` computed it.

**Why the predictive form cannot be met.**

- As N → ∞, the predictive form tends to P(true coverage > 0.92 ∣ pilot) × Φ((r − 0.92)/sd).
- At n ≈ 400-600 and points of 0.935-0.941, that limit is 0.91-0.96.
- It also converges slowly. Below N_max = 12,000 it stays under 0.90 for any pilot point at or
  below about 0.94, whatever the truth.
- `guide/studies.md` ("Sizing", Eric 2026-11-13) names this case: "When pilots of a few hundred
  draws leave that SD near half the band, the rule cannot size the family at any R; then size each
  arm at target …, extend the pilot of any arm whose plug-in pass probability is below 0.90".
- 5.7's fresh pilots are that extension.

The fallback's seven B-1 failures:

| reading | dev n, coverage (z vs 0.95), SE/SD | predictive at declared R; limit | plug-in N | held coverage / SE/SD | dev + held: coverage (z), SE/SD; predictive N |
| --- | --- | --- | --- | --- | --- |
| L0.02_id ATE | 492, 0.941 (−0.91), 1.037 | 0.868; 0.961 | 10,400 | 0.958 / 1.079 | 0.949 (−0.12), 1.057; 10,400 |
| A3_0.12 ATE[1 vs 0] | 600, 0.935 (−1.69), 0.979 | 0.759; 0.915 | 9,200 | 0.960 / 1.036 | 0.948 (−0.40), 1.004; 9,200 |
| A3_0.12 EY[2] | 557, 0.935 (−1.58), 0.952 | 0.751; 0.913 | 9,200 | 0.961 / 0.997 | 0.948 (−0.29), 0.975; 9,200 |
| IS_iid_equal100_noid ATE | 469, 0.940 (−0.96), 0.983 | 0.820; 0.952 | 7,600 | 0.955 / 1.052 | 0.948 (−0.35), 1.012; 7,600 |
| IS_iid_equal100_noid ATT | 402, 0.938 (−1.12), 0.954 | 0.723; 0.910 | 7,600 | 0.974 / 1.064 | 0.956 (+0.81), 1.005; 7,600 |
| A3_ATT ATT[1 vs 0] | 600, 0.947 (−0.37), 0.969 | 0.486; 0.943 | 3,600 | 0.942 / 0.971 | 0.944 (−0.93), 0.970 ± 0.020; **8,400** |
| A3_ATT ATT[2 vs 0] | 600, 0.940 (−1.12), 1.026 | 0.641; 0.968 | 2,800 | 0.943 / 0.996 | 0.942 (−1.32), 1.011; 4,000 |

Neither the dev nor the pooled coverage is significantly below 0.95. With the pooled pilot of
821-1,200 draws, the harness's own predictive form sizes every reading within N_max.

**The texts point both ways (review 1, C-3 and M-2).**

- **For the plug-in:**
  - Plan 6.2 writes its formula.
  - Plan 5.6 (b) says "dev plug-in pass probability".
  - The guide's Sizing section says "plug-in".
  - The harness's own `_plugin` docstring states the plug-in formula while the code called the
    predictive `p_coverage` and `p_ratio`. That is a plain code-against-docstring bug, and it is the
    strongest support for D-3.
- **For the predictive form, both written before the outcome:**
  - Plan review 1, B-1, which created the clause: "a dev **predictive** pass probability of at
    least 0.90 … (`p_coverage`, `p_ratio`)".
  - Implementation review 2 accepted the predictive form for the owned clauses as "the formula
    plan 5.5 asks for ('the same formula as the gated readings')".
- **D-3 is applied evenly.** Plan 5.5 asks the owned clauses to use "the same formula as the gated
  readings (6.2)", so rule v3 moves them to the plug-in too. Review 1 recomputed them, and the pick
  does not change:
  - I6's minimum clause rises from 0.683 to 0.896, still under 0.90.
  - I9 falls from 0.252 to 0.153.
  - I7 stays cleared.
  - On block C, K0 1.21 now also clears I1 at J 21-39. It ties no term on (i), and no term wins
    on (ii).
- **D-3 leaves pilot uncertainty unpriced.** 5.7 re-pilots only a reading whose held plug-in is
  under 0.90. A reading that clears the plug-in on dev and held carries its pilot uncertainty
  straight into step 7, which is why the predictive family reads 0.43. The pilots brief therefore
  reads the fresh pilots under the predictive form as well, and step 6 sizes by it (review 1, M-3).

**The one real item is A3_ATT ATT[1 vs 0].** Its SE/SD is 0.970 on both blocks, so it needs about
3,600-8,400 registered draws against the declared 2,000.

- It reads the same under every candidate.
- It is an F18 step 7 cell (multi-arm ATT, D9), so it is a sizing item for the declaration, not a
  candidate failure.
- Pooled dev and held, SE/SD reads 0.970 ± 0.020: a consistent 3% SE shortfall. The predictive
  form reaches 0.95 only at 17,200 draws, past N_max.
- **Eric chose "Report it with its 3% shortfall"** (2026-12-21 16:06Z). A3_ATT's ATT contrasts are
  reported, not gated, in the step 6 declaration, and the shortfall is filed as a stated limit for
  three-arm ATT contrasts. The fresh pilots still read it.

### 2.4 The other return reasons

- **Six unread H readings** (cc_design_ii_j2 case_control ATE, EY1 and RR; la_L1_1000 P-ok2 ATE;
  oat_kappa_cubic ATE and EY0):
  - They have 0, 141 and 42 supported fits of 600, because the shipped I10 label covers those
    fits at F_is 160.
  - Plan review 4's m4-1 was written for cap stops, where the draws are missing. Implementation
    review 1's M2 was wider: it collected "every validity band with n < 200", and plan 5.4 says a
    reading under 200 supported fits is unread. D-4 therefore narrows M2. Its argument is that here
    the draws exist, and the claim on those fits is the label: there is no interval to validate.
  - Rule v3 restricts D-4 to readings whose shortfall comes from the label: n plus the labelled
    fits reaches 200. It also refuses to run if any block H unit is cap-stopped.
  - The owned clauses (I6, I7, I9) read all 600 fits.
  - So they are listed, not counted as a reason to return.
  - **I7 counts as cleared on all 600 fits, but 459 of them ship labelled at F_is 160** (141
    supported). Every candidate shares this, so the ranking holds. But "I7 cleared in 0.2.12" is a
    claim about intervals that most users of that design will not receive.
  - Case-control design II j2 fits will ship labelled. That is a claim change for step 7's
    regeneration to read.
- **Held failure ATT30_0.6_noid EY0 (SE/SD 0.927; dev 1.040).** F5 does not move it:
  - The factor's median there is 1.0027 (c_fac ≈ 750), so F5's share of the SE is 0.0013 against
    an excess of about 0.04. The plan's S-6 rule routes such a red.
  - The same held draws read 0.926 under known g and 0.927 under today's constants.
  - Held ψ's SD is 0.01414 against 0.01262 on dev (+12%). The robust SD differs by 3%, so a few
    tail draws drive the gap.
  - The dev-held gap is z ≈ 2.7. Among about 140 dev-held pairs, about 0.8 such gaps are expected
    by chance.
  - The registered study does not gate this reading. It gates the ATT, which reads 0.997 on held.
  - D-F18-2 already listed it at coverage 0.932. Route it to X151-F18's held forecast, as a
    reported reading.
  - The S-6 rule was written for over-width reds. Here it is extended to an under-width held
    failure.
  - Known g also under-covers (0.926), so the cause is the IC SE on that law, not R1s. F18 owns it
    only as the study's owner.
  - It does not threaten F18's registered run. The study gates only this cell's ATT
    (`CALIBRATION`), which reads 0.997 on held. Rule 4′ files EY0 only if its point is below 0.92,
    and held reads 0.932.
  - Among about 140 pairs, the chance of at least one gap this size is 0.97 two-sided (0.49
    one-sided).
- **The floors.** In the read, the floors failed on the same three bars. Under the corrected bars,
  section 3 gives the outcome.

## 3. The corrected rule on the same draws

### 3.1 Candidates

The corrected `select` (`select_c_summary.json`) reads 0 failures on dev for these weighted-scope
shapes:

- no term;
- K1 1.21 and K1 2.42;
- T 2.42;
- K0 1.21.

K0 2.42 fails the SE/SD guard. Every "every fit" candidate fails rule 3′ (b).

Ranking:

- (i) Owned reds cleared: none, K1 1.21 and K1 2.42 clear two (I7, and I1 at J 21-39). T and K0
  clear one.
- (ii) Mean SE/SD then gives none 1.0229, K1 1.21 1.0241, K1 2.42 1.0253.
- So the rule picks **no clustered term, weighted scope, b = 0**.

The rest of the corrected run:

- The k re-read keeps 20. Failures by k: 1 has 2, 5 has 1, 10 has 0, 20 has 0. That run ended at
  F_is 40; rule v3 re-reads the k re-read, D7 and (d) at F_is 160 (`results-v3.md`; review 1,
  S-3).
- D7 does not fire.
- The J ≤ 6 forecast is 1.8e-11, so O-2's owned exception applies.
- The sized sparse-arm-support run costs 1.03 times its declared size (8.8 core-h against 8.5 on
  the `COST` basis).
- At b = −1 there are 4 failures (A3 EY[2] SE/SD 0.911, IS_L0.05_noid ATT 0.929, both stratum
  groups). At b = −0.5 there are 2. At b = +1 there are 0.

How the candidates compare on the readings that are not artefacts:

| candidate | corrected dev failures | S′/W coverage / mean SE/SD | block C I1 J 7-10: keyed < 0.90, median ratio | I1 J 11-20 | I1 J 4-6 median |
| --- | --- | --- | --- | --- | --- |
| **none, weighted** | 0 | 0.9571 / 1.0229 | 57/117, 1.118 | 7/66, 1.052 | 1.271 |
| K1 1.21, weighted | 0 | 0.9573 / 1.0241 | 69/117, 1.129 | 9/66, 1.060 | 1.276 |
| K1 2.42, weighted | 0 | 0.9575 / 1.0253 | 74/117, 1.142 | 13/66, 1.071 | 1.281 |
| T 2.42, weighted | 0 | 0.9577 / 1.0265 | 117/117, 1.224 | 34/66, 1.122 | 1.440 |
| K0 1.21, weighted | 0 | 0.9577 / 1.0274 | 108/117, 1.194 | 28/66, 1.102 | 1.393 |
| K0 2.42, weighted (today's shape, EXACT on) | 1 (L0.04_id ATE SE/SD 1.144) | 0.9585 / 1.0319 | 117/117, 1.266 | 48/66, 1.150 | 1.505 |
| today (EXACT off; D-F18-2, S′ cells only) | 1 (L0.04_id ATE 1.149) | 0.9584 / 1.0336 on the 117 common S readings (none: 0.9568 / 1.0231) | the committed records: 1.34-1.70 at J 4-10 (plan section 2) | | |

**Block C is the only reading on which the candidates differ materially.** There, no term or K1
removes a large part of today's few-cluster over-width:

- The J 7-10 median falls from 1.266 to 1.118.
- Every shape keeps shown coverage above the 0.90 bar. The lowest band is 0.930 for no term and
  0.942 for K0 2.42.
- The C-e sparse-arm witness passes: ATE 10,372/10,800, EY1 10,266/10,800.

**What R1s alone does against today's F5 constants on these draws.** That is, today's constants on
D-F18-2's records:

- No S validity failure on dev. On held, only the F5-unreachable ATT30_0.6_noid EY0 fails.
- The registered stratum reads 0.948/0.951 on dev and 0.957/0.951 on held.
- B-1 shows 0 plug-in failures.
- It fails the SE/SD guard on one reading.
- It is about 0.01 wider in mean SE/SD on S′ than no term (1.0336 against 1.0231), and it keeps every F5 red and the I6/I8/I9
  bounds.

So R1s with today's F5 is valid but wide. The selected constants are equally valid and narrower.

### 3.2 Floors

| floor | corrected dev read | held | disposition |
| --- | --- | --- | --- |
| F | 15 fails the near-floor bands and the stratum (contrasts 363/389, arm means 368/392). 20 and 25 pass | | **20**, by the monotone rule |
| F_att | 20 and 24 pass every bar. 28 and 32 fail only rule 3′ (a) (control share 0.9875 and 0.9821 < 0.99), so the monotone rule finds no value | 20 and 24 pass; D7 does not fire at either | **24** (section 6, design call) |
| F_is | rung 20 fails (W0.03 ATE / EY1 SE/SD 0.878 / 0.858 at n 212 / 218, IS_L0.02_noid EY1 0.924). Rung 40 passes | **rung 40 fails**: A3 ATE[2 vs 0] and EY[2] SE/SD 0.874, two held failures of dev-passed bars (5.7). Pooled in-sample coverage over 40 ≤ c_lab < 160 is 0.9503 on dev and 0.9458 on held, n ≈ 8,490 | **160** |

On F_att, the two passing values differ in margin:

- At F_att 20, the ATT near-floor band [20, 26.7) reads 0.954 on dev and 0.947 on held. Its 99%
  lower ends are 0.928 and 0.9205.
- The sub-band [20, 24) reads 0.948-0.949, with 99% lower ends of 0.909-0.911 at n ≈ 350.
- At 24, the band [24, 32) reads 0.951-0.955, with lower ends of 0.931-0.936.

F_is 20 and the held failure at 40 are **true method shortfalls**: in-sample weighted and
three-arm sparse arms under-cover below 160. So the in-sample floor stays.

**These are not rule outputs (review 1, B-2).** The corrected rule returned to review on F_att, and
it chose F_is 40 on dev; plan 5.7 sends a held failure of a dev-passed bar back to review. With the
monotone fix that rule v3 adds (rule 3′ read at the shipped floors only), F_att's floor step selects
**20**. F_att 24 then rests on the sub-band [20, 24), which is not a registered bar (99% lower ends
0.909-0.911 at n ≈ 350). Both choices keep today's claim, because widening a claim needs positive
evidence. They are post-hoc departures D-5 and D-6, declared as inputs in rule v3, which prints the
floor step's own output beside them (`floors_by_rule`).

## 4. The six departures, and what must confirm them

All six are post hoc: they were made after the read, and each is a judgement call, not rule
output. None moves a validity threshold: the coverage bar at 0.94, the SE/SD floor at 0.97, the
stratum's 0.935 and B-1's 0.90 are untouched. Each loosens the rule or keeps today's claim; none
tightens it. Rule v3 (`d2_select.py`, `DEPARTURES`) names each one.

| # | departure | its basis | the texts against it |
| --- | --- | --- | --- |
| D-1 (C-1) | **Redefines** the width guard as SE/SD (`se_ratio`, t divided out) − 1.28 SE > 1.10. The registered width-ratio guard is reported, not gated | every registered-guard failure holds identically on all twelve candidates, so the guard cannot rank them; t_ν/1.96 alone fails a correct interval at ν ≤ 12. Persistent width is filed as owned reds (2.1) | plan 5.5 ("the width the user receives"), review 4 M4-1, implementation review 1 m7 |
| D-2 (C-2) | The stratum reads `sparse_arm_support`'s `STRATUM_CELLS` (ATE for contrasts; EY1 and EY0 for arm means), at the same 99% lower end ≥ 0.935 | the registered study's own band, which step 7 gates | implementation review 1 M3 asked for a restriction (bar cells, as `sel2.py`); the harness narrowed further |
| D-3 (C-3) | B-1 **and the owned clauses** use plan 6.2's plug-in (the dev point as truth) | plan 6.2, 5.6 (b), the guide's Sizing, and `_plugin`'s own docstring | plan review 1 B-1 and implementation review 2 wrote the predictive form |
| D-4 (C-4) | An H reading unread only because the shipped label covers its fits is listed, not counted as unread validity; restricted to label-caused shortfalls, with no H cap stop allowed | the claim on a labelled fit is the label | implementation review 1 M2 and plan 5.4 count every reading under 200 |
| D-5 | F_att declared at 24 | today's claim; [20, 24) reads 99% lower ends 0.909-0.911 | the corrected monotone rule selects 20 (with rule 3′ read only at the shipped floors) |
| D-6 | F_is declared at 160 | today's claim; rung 40 fails held (A3 in-sample SE/SD 0.874), rung 20 fails dev | the corrected rule chose 40 on dev |

Rule v3 adds two further fixes, neither of which changes the outcome here (`results-v3.md`):

- `_att_pool` reads D7 rule 2′'s band clause, "or a band's 99% lower end < 0.92". Before, it ran
  Holm only. This one tightens the rule.
- The floors' monotone checks read the bars restricted to fits at or above each value, with rule 3′
  read only at the shipped floors.

**Disclosure.** The selection is a post-hoc correction: six departures made after seeing the
result. The dev numbers chose them only in the sense that the read exposed them. No threshold was
tuned. **The registered rule's own fallback picked the same candidate.**

**What must confirm it independently:**

1. **The held re-read under the corrected bars** at the chosen constants. It is done
   (`diag_held.json`): one failure, the F5-unreachable ATT30_0.6_noid EY0; the stratum reads
   0.946/0.944; B-1 has 0 plug-in failures.
   - The held block has now been read four times, so this check is weak.
   - Held block C is partial: 144 C-c units from `equal10_share:plain:j8` on were cap-stopped
     (review 1, S-7). They are shard 1's half of 12 cells, so those cells read about 300 of 600
     held draws: equal10_share plain J8 (8 of its 12 units partial); unequal_share plain J6, J8, J10,
     J15, J20, J30 and J39; and equal10_strata and unequal_strata, stratum_cluster and stratum_row,
     at J39. No held C band is wholly unread, but "the held block agrees" covers those cells at half
     their draws.
2. **5.7's fresh pilots** on seeds `[18, 7, ...]`:
   - 1,200 draws on each of the five scale cells;
   - 2,400 each on A3_ATT, ladder_n4000 and IS_S0.03_3 ATT.
   - Each must reach a plug-in of at least 0.90 at a sized N ≤ N_max. These draws have never been
     read.
3. **Step 7's registered run on fresh seeds.** This is the confirmatory test of the claim. The
   selection only chooses which constants it tests.
4. **The consolidated post-0.2.12 re-run.** It reads few-cluster validity and the owned reds at
   their registered R.

## 5. Routes

The step 7 forecast below applies to all three routes. It is the family of gated readings, sized
per reading to 0.98 on the pooled dev + held pilot (`probes/diag5c/fam.py`).

| constants | plug-in product | predictive product | added draws |
| --- | --- | --- | --- |
| today's | 0.934 | 0.45 | 13,600 |
| no term | 0.934 | 0.43 | 13,600 |

At the bare 0.90 sizing the products are 0.815 and about 0.35. On the held pilot alone they are
0.87 and 0.04-0.05. The binding readings are A3_ATT, ladder_n4000, scale_rigidQ and IS_S0.03_3 ATT:
F18's cells and R1s's level, not F5. The fresh pilots sharpen the predictive figure.

**The decision number is the predictive figure** (review 1, M-3): 0.434 pooled, and 0.035 on the
held pilot alone. The plug-in 0.934 assumes the pilot points are true. Sized by the predictive form
to 0.95 per reading, the family rises to 0.64, at 27,600 added draws (`probes/review1/fam_pred.py`);
A3_ATT ATT[1 vs 0] tops out at 0.931 at N_max. These figures still leave out the study's other
gates: mutations (A0 cannot fire, section 8), rule 3′, the bands, the ATT pool and implementation.

| | (a) corrected rule, same draws | (b) decouple: R1s now with today's F5, F5 in 0.2.13 | (c) new selection study with fresh draws |
| --- | --- | --- | --- |
| statistical case | every failure is an artefact (section 2). The corrected rule's choice is valid on dev and held, and narrower where it matters (block C J 7-10: median 1.266 → 1.118). The claim rests on step 7's fresh seeds | today's constants are also valid on these draws. They are wider (fail the SE/SD guard at L0.04_id ATE; keep all 540 F5 reds and the I6/I8/I9 bounds). D10's reason was that a separate F18 run would be invalidated by F5's re-selection. That still holds: step 7 and the F5-moved studies would run twice | a clean pre-registration. But the existing draws already settle the only material comparison (block C), and the same bars would need the same corrections. New draws buy process, not information |
| what step 7 gates | sparse-arm-support revision F18 at sized N under R1s k20, no clustered term, b 0, C2/C3/count floor, df cap on weighted fits, F 20 / F_att 24 / F_is 160 | the same cells under R1s k20 with K0 2.42, the first-order factor and the old bounds | as (a), after the new study |
| forecast (step 7) | 0.93 plug-in, about 0.43 predictive, before the fresh pilots | 0.93, about 0.45 | the same, at best |
| cost | correction review and official re-read about 1 core-h; fresh pilots about 14 core-h; step 7 about 20-28 core-h | step 7 about 20-28 core-h now. In 0.2.13: a second step 7 run (about 20-28) and a re-run of the F5-moved studies (the 12-13 card put the few-cluster P0-P11 rows alone at about 1,100 core-h), unless the consolidated re-run waits for 0.2.13 | about 60-110 core-h of new draws plus a harness revision, then (a)'s pilots and step 7 |
| time to a step 7 result | about 2-3 days (review, pilots, 5e, step 6 declaration and review, run) | about 1.5-2 days (no F5 5e or correction review) | about 5-7 days |
| what stays red, and under whom | I1 J ≤ 6 (O-2 owned exception) and X151-F5's other few-cluster keys (I1 J 7-20: 57/117 and 7/66 keyed under 0.90; I3: 2,654/4,962) to the consolidated re-run. I5 (1.049), I6 (now 0.99-1.02) and I9 (1.025) are not forecast-cleared at a 600-draw pilot; they stay X151-F5 until the re-run, then S-6. I8 is routed to its study. ATT30_0.6_noid EY0 goes to X151-F18. F_is evidence (in-sample A3, W0.03) is filed under X151-F5. A3_ATT sizing goes to the F18 declaration | all 540 X151-F5 keys and the I6/I8/I9 bounds, under X151-F5, into 0.2.13 | as (a), later |

## 6. Recommendation

1. Redefine the width guard (D-1) and correct the stratum, B-1 and the labelled H readings to the
   plan's and the registered study's own definitions (D-2 to D-4). Declare F_att 24 and F_is 160
   (D-5, D-6). Disclose all six as post hoc, and file the persistent width as owned over-width
   reds.
2. On the same draws the rule then selects **no clustered term, weighted scope, b = 0**, as the
   registered rule's fallback already did. F 20 is the rule's output; F_att 24 and F_is 160 are
   D-5 and D-6; k stays 20. The held block agrees.
3. Do not decouple. Step 7's forecast is identical under today's constants. Decoupling saves about
   a day now and costs a second registered run and a second F5 pass over the few-cluster studies.
4. Next steps:
   - Opus review of C-1 to C-4.
   - The rule v3 harness and the official re-read.
   - 5.7's fresh pilots.
   - 5e: κ = 0 removes the clustered term and its shape constant, and the floors are unchanged.
   - Step 6 sizes each gated reading to 0.98, and A3_ATT to about 3,600-8,400.
5. 0.2.12 is still gated by step 7. Its risk sits in F18's own cells, not in F5's choice.

**Design calls made on merit**, not cards:

- **No term over K1 2.42.** The rule's order picks no term. K1 is the derived form, 0.0024 wider
  in mean SE/SD, with a little more stratum margin (dev 0.940 against 0.937). Both pass. Overriding
  the rule would be a second post-hoc change, so the rule's choice stands. K1 2.42 is the recorded
  fallback if a fresh reading of the clustered stratum comes in short.
- **F_att stays at 24.**
  - The literal rule fails only through rule 3′ (a) at 28 and 32.
  - Dropping rule 3′ from the monotone check would select 20.
  - At 20 the sub-band [20, 24) cannot show 0.92 at 99% (0.909-0.911 at n ≈ 350), and the band
    [20, 26.7) clears it by 0.0005 on held.
  - A claim widening needs positive evidence, and these draws do not give it.
- **F_is stays at 160.** Rung 40 passes dev but fails held on in-sample three-arm arms. Rung 20
  fails dev on weighted in-sample arms. Both are true shortfalls.
- **The six labelled H readings** are listed, not counted as a reason to return (D-4).
- **ATT30_0.6_noid EY0's held reading** is routed to X151-F18 (S-6: F5's share 0.0013).
- **Step 7 sizing target** (amended per review 1, M-3). After the fresh pilots, size each gated
  reading by the **predictive** form on held plus fresh draws, to at least 0.95, capped at N_max,
  and cost the result against 5.6 (d)'s 2× bound before declaring. File the plug-in as the guide's
  standard and the predictive figure as the decision number. A3_ATT is reported, not gated (Eric,
  2026-12-21), so it leaves the gated family.

## 7. Decision card for Eric

**Ship F5's re-selection in 0.2.12 by a corrected rule on the same draws?**

| option | consequence |
| --- | --- |
| Corrected rule on the same draws | 0.2.12 ships no clustered term with b and every floor unchanged, disclosed as a post-hoc bar correction that the fresh pilots and step 7 must confirm. |
| Decouple: F18 now, F5 in 0.2.13 | 0.2.12 ships R1s with today's wider F5 constants and all 540 F5 reds, and 0.2.13 needs a second step 7 run and a re-run of the F5-moved studies. |
| New selection study, fresh draws | A pre-registered repeat of the selection costs about 60-110 core-h and a week before step 7, and should land on the same candidate. |

**Decided 2026-12-21 16:06Z: "Corrected rule on the same draws".**

Recommend **Corrected rule on the same draws**: Every failure is a bar no valid interval passes at
this R. Fixed to the plan's own definitions, the rule picks no clustered term, held agrees, and
step 7's fresh seeds test it.

No other choice here is goal-level. O-2 to O-6 stand as decided:

- O-2 fires: the J ≤ 6 owned exception.
- O-3: scale_IS is reported at F_is 160.
- O-4: scale_rigidQ is gated at a sized N ≤ 6,000. Its pooled reading, 0.957 / 1.001, sizes at
  2,000; the held reading alone sizes at 5,200.

## 8. Not resolved

- **The predictive step 7 family figure, about 0.43-0.45.** Several F18 cells sit near their bars.
  The fresh pilots decide whether any is a confirmed departure, and O-4's rule then applies.
  A3_ATT now has its card: Eric chose to report it with its 3% shortfall (2.3).
- **The A0 mutation control cannot fire under κ = 0** (review 1, B-1). A0 replays
  `CLUSTER_ARM_ALLOWANCE = 0`, which is now the shipped shape. The step 6 declaration must replace it
  with a control that can still fail under the shipped rule (the `raw` replay, or m = 1 on stratum
  fits). Pick it by a cheap re-read of S′'s replayed variants, with a firing probability of at
  least 0.90 at the registered stratum n. 5e keeps the constant (at 0.0) so that the replay table
  still runs; the step 7 forecast leaves this gate out until then.
- **W_heavy_cl covers 0.98.** This is F1's few-cluster t at df ≈ 11 on top of C2. The weighted
  cluster form is unverified (plan section 10). It is reported, not selected on.
- **The I6, I9 and I5 clearances.** Their points moved toward 1 (I6 1.04 → 0.99-1.02, I9 1.068 →
  1.025). The owned-clause forecast cannot clear them from a 600-draw pilot. The consolidated
  re-run reads them at their registered R.
- **The held block** has now been read four times. Only the fresh pilots and step 7 are
  independent.

## Scripts

`probes/diag5c/`:

- **How they run.** From the library worktree with `PYTHONPATH=src:.`. Paths use `<scratch>` for
  the session scratchpad. The record roots are the two output branches' `rows/X151/fixes/F5/v0212/out`.
- `loadsw.py`: loads the S′/W records of one block and pickles them.
- `diag.py`: re-reads S′/W per candidate under the registered bars and the corrected ones. It also
  reads the stratum on both populations, B-1 in both forms, and the stratum power table. With `d1`
  it reads D-F18-2's records (today's constants). Outputs: `out/diag_{dev,held}.json`.
- `decomp.py`: splits each width failure into base SE, factor and t quantile.
- `strat.py`: the stratum's population per reading.
- `att06.py`: ATT30_0.6_noid EY0, dev against held, raw, known and k20.
- `fam.py`: the step 7 family forecast, plug-in and predictive, at sized N (0.90 target).
- `fam2.py`: the same with the sizing target read from `TGT` (0.98 gives the 0.934 / 0.43 above;
  review 1, S-4).
- `fatt.py`, `heldc.py`, `fis.py`, `d7att.py`, `attband.py`: the floors under the corrected bars,
  on dev and held; the newly supported in-sample band; D7 and the ATT bands at F_att 20 and 24.
- `d2c_select.diff`: the four hunks C-1 to C-4 against `d2_select.py` at `66ac5ecad7b`. The full
  corrected `select` ran once on dev; `out/select_c_summary.json` holds its output.

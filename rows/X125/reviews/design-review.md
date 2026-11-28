# X125 design review

Reviewer: independent design review, 2026-11-26. Design under review: `rows/X125/design.md`
(draft of 2026-11-26) and `rows/X125/probes/`. Code read at cleverly-tmle `origin/main`
`ece0ee6de` (detached worktree `/home/user/x125-review`). Between the design's `d09c3ce2d` and
`ece0ee6de`, nothing changed in `src/cleverly/variable_importance.py`, `_support.py`,
`_support_rows.py` or `tests/studies/evidence/`. Probes were run with
`PYTHONPATH=/home/user/x125-review/src`, and their scripts are in the session scratchpad. The
full suite was not run.

## Verdict

**Approve with changes.** The law family, the exact truths, the learners, the seeds and the compute
estimate hold up, and I reproduced each of them. Four findings block the declaration commit, and
none of them needs new compute.

1. The two "pairs" laws do not stress BH, because a theorem already covers them.
2. Outcome (A) is defined too loosely.
3. The proposed supported FDR key admits rows that have no per-estimate support.
4. The planned BY switch would certify on the same draws that chose it.

## What I checked

| item | how | result |
| --- | --- | --- |
| exact truths, `nulls_beside_signals` | 10^6-row Monte Carlo of E[Q(1,·) − Q(0,·)] from the sampler, separate from the enumeration | MC `[0.1214, 0.1205, 0.1204, −0.1132, 0 ×8]`, exact the same to 4 dp (MC sd ≈ 2e-4) |
| ρ = −0.51 of the J = +3 pairs | 600 replicates of `negative_pairs_null`, in sample, n = 2,000, real `variable_importance` fits, empirical correlation of ψ̂/SE | pairs −0.479, −0.538, −0.496, −0.521 (each ±0.03), against exact −0.512. Z:1–Z:2 0.373 against 0.334. Cross-pair −0.04 ± 0.04 against 0. FDR 0.0467 / 0.095 against oracle 0.0494 / 0.0983 |
| exact correlation, all laws | `Law.exact()` | ranges as stated in design.md:102-104 |
| cross-fitted behaviour | 320 replicates of `independent_mixed`, 5 folds | pooled coverage 0.955, per row 0.928–0.972; SE ratio 0.96–1.08; FDR 0.0249; Z:1 power 0.75 |
| output shape | one run per configuration | 12 entries. Binary rows `T01.binary` (in sample) / `T02.binary` (cross-fitted). Z rows `T08` / **no row** (cross-fitted). Parameter names `ate`, `ate[1.0 vs 0.0]`, `ate[2.0 vs 0.0]` |
| sizing | reran `probes/sizing.py` | 83 cells per configuration. The design's figures are the squares (166 cells): 0.955 at 0.950 and 0.985 at 0.945 / 3,600, as stated |
| seeds | computed `replicate_seed` and `stream_seed` for primary × 1,000, property × 3,600 and pilot × 800 over the 5 laws, both scenario orders | 27,000 seeds, no collision |
| \|Z\| MTP2 per law (Karlin–Rinott sign-balance test on R⁻¹) | sign-balance test on the exact R | full vector MTP2 for `independent_null`, `negative_pairs_null`, `positive_pairs_null`; not for `independent_mixed` (its nulls are independent of all rows) or `nulls_beside_signals` |

## Findings

### 1. BLOCKING. The "BH stress" laws already fall under a theorem, and only `nulls_beside_signals` lies outside one

design.md:102-103 calls `negative_pairs_null` the "BH stress: negatively correlated two-sided
nulls", and design.md:36 makes it `diagnostic` under (B). In both pairs laws the statistics
form independent 2 × 2 blocks: exact cross-pair correlation is 0 (`vi_law2.py:75` with
`design_calc.py:17-20`), and the empirical value was −0.04 ± 0.04. For a bivariate normal the
pair (|Z₁|, |Z₂|) is TP2 whatever the sign of ρ (Abdel-Hameed and Sampson 1978; Karlin and Rinott
1981). The test is that a sign flip D makes D R⁻¹ D non-positive off the diagonal, which a 2 × 2
block always admits. A product of independent MTP2 blocks is MTP2, so the two-sided p-values are
PRDS, and Benjamini and Yekutieli (2001) Theorem 1.2 gives BH FDR ≤ q·m0/m. None of these sources
was read first-hand here. My sign-balance check on the exact R gives MTP2 for both pairs laws and
for `independent_null`, and the Gaussian oracle agrees (0.0494 and 0.0481 ≤ q).

What this changes:

- Call the pairs laws "dependence covered by PRDS", not stress. The evidence page (§12 item 4)
  must not say that negative dependence was stress-tested.
- Send `sources.md` Q1 the specific question: does the MTP2 of absolute bivariate normals, with
  BY 2001 Theorem 1.2, cover block-diagonal R with 2 × 2 blocks? If it does, the pairs laws join
  the theorem-backed, gated column in both outcomes, as the independence laws do (design.md:37).
- Only `nulls_beside_signals` sits outside every theorem I know of. Its oracle FDR is q·8/12.
  Say plainly that the family cannot produce a counterexample. I tried triangles of mutually
  associated candidates, which are not MTP2: J = 2, 3, 4 give within-block ρ of −0.17, −0.09 and
  −0.04, and oracle FDR = q. They add nothing, so the design rightly leaves them out.
- §14.7 decides between BH and BY by whether "the dependence laws show inflation". Four of the
  five laws cannot show it by theorem, so this rule carries almost no information (see finding 4).

### 2. BLOCKING. Define outcome (A) as a theorem for any correlation, not "this correlation"

design.md:34 defines (A) as "a theorem covers BH for two-sided jointly normal statistics with
this correlation". A user's run has an unrestricted estimated R that the user cannot check.
`supported` for the configuration (design.md:308) therefore needs a theorem that holds for every
correlation matrix of two-sided Gaussian statistics at fixed m, with both signs allowed. A partial
result counts as (B) for the label. Examples are PRDS or MTP2 structures only, or m = 2, where
(|Z₁|, |Z₂|) is always TP2. A narrow supported key could follow from m = 2 rows, but that belongs
in a later row. Write this test into §2 now, before `sources.md` lands, so the verdict cannot be
fitted to the reading.

### 3. BLOCKING. A supported FDR label must not rest on rows whose own intervals are experimental

design.md:295-297 keys `VI02.cross_fitted` on "candidates binary or three-level … every candidate
estimate inferential". The probe and design.md:26-27 show that a cross-fitted three-level
candidate's rows carry **no** per-estimate row (`support.row is None`, label `experimental`).
Those rows enter the BH family (design.md:184-186), so the FDR claim would read `supported` while
its inputs read `experimental`. That contradicts `combine_support` (`src/cleverly/_support.py`,
the docstring at about line 190: "When any input is experimental, the result is experimental").
The fix is either of these:

- restrict `VI02` to binary candidates;
- condition the adjustment label on every entry's per-estimate support being `supported`.

The notebook's five binary practices stay covered either way. Also drop the cross-fitted Z
coverage cells, which are diagnostic, from the sizing family. `probes/sizing.py:70-74` counts
them as gated.

### 4. BLOCKING. The BY switch would certify on the draws that selected it

design.md:60-64 says that after a switch "the BY cells become the gated ones. The fits do not
move". §14.7 (design.md:424-427) chooses BY when these draws show inflation. That is selection
followed by certification on the same draws, which
`docs/architecture-invariants.md:28-31` ("Keep feature selection separate from statistical
certification") forbids. Changing a cell's role after its result is also listed as gaming in
`method-benchmarking.md` "Red cells" ("dropping or relabelling a cell"). State now that a switch
PR declares its BY cells `positive` on a fresh property stream (a new label, for example
`property_sample/by`), regenerates them, and leaves the BY arm here diagnostic forever. Declare the
BH/BY decision rule on theoretical grounds (finding 1), not on this study's FDR readings.

### 5. NON-BLOCKING. Laws, truths and learners are correct

- The truths, the IC covariance and ρ were checked above. The covariance formula
  `EHH + Cov(P)` (`vi_law2.py:75-79`) is the EIC covariance, because the cross term
  E[H_j(Y−Q)P_k] = 0.
- The learners are correctly specified. Every conditional of the Ising law is a main-terms logit
  in (W, the other X, Z as a number). Z | rest is a multinomial logit whose two log-odds are
  linear. Y is a main-terms logit. All four learner roles are `LogisticRegression`, an exact
  parametric class (`src/cleverly/_support.py:625-649`).
- `independent_null` is not fully independent, because Z:1–Z:2 have ρ = 0.33. Its FDR is ≤ q by
  PRDS, not "q (BH equality under independence)" (design.md:100). The oracle gives 0.0498, so the
  band stands. Fix the wording.
- `adjust_for_other_candidates=True` is the right setting: it makes the null rows exact nulls of
  the declared estimand (design.md:122-128). The `False` run is a fair **estimand witness** but not
  a fair *FDR* failure control. Under `False` the "false" discoveries are true discoveries of that
  run's own estimand, so the cell shows that the adjustment set matters, not that the FDR
  instrument detects a BH failure. Compute the `False` truths exactly by enumeration (W-only
  adjustment), publish them, and describe the cell as the adjustment witness on the page.
- Positivity: the default `g_bounds="auto"` is 5/(√n log n) = 0.0147 at n = 2,000. That is below
  the 0.1% propensity quantile of 0.023–0.039 (design.md:106-107), so the bound binds on under 0.1%
  of candidate-rows. Write "rarely binds", not "no g-bound binds".

### 6. NON-BLOCKING. Gate the mixed laws at q·m0/m·(1 + δ), not 1.5q

δ = 0.5q is sensible against the absolute 0.05 `type_i_margin`
(`tests/studies/evidence/registry.py:62`, `property_verdicts.py:444`). Under PRDS or independence
the bound is q·m0/m, though. At 1.5q, `nulls_beside_signals` would accept an FDR 2.25 times its
theoretical value. The ceiling q·(m0/m)·(1 + δ) equals 1.5q on the complete-null laws and costs
nothing on the mixed ones. For `nulls_beside_signals` at q = 0.05 it is 0.050: planning FDR
0.0331, FDP sd 0.082, R = 2,400, a 99% upper bound of about 0.037, pass ≈ 1. Answer to open
question 2: keep δ = 0.5q, applied to q·m0/m.

### 7. NON-BLOCKING. Plan the sizing per row and propagate pilot uncertainty, as `band-t-reference` does

- The pass probability is a product over cells (`probes/sizing.py:84-86`), and the power cells are
  planned per row from the oracle. Good. Coverage, however, takes **one common planning value**
  for all 120 rows (`sizing.py:70-74`, design.md:217-221). That is the group-averaged planning
  the project lesson warns against. design.md:229 promises per-row pilot values for the declared
  design test. Raw per-row readings from 800 pilot replicates (SE ≈ 0.008) are too noisy on their
  own, so specify `band_t_reference.family_pass` with `pooled=True`
  (`tests/studies/band_t_reference.py:340-378`), which shrinks per-row readings and propagates
  their uncertainty.
- Plan the cross-fitted configuration from its own pilot rows. Squaring the in-sample product
  assumes equal planning values. My cross-fitted probe ran slightly conservative (SE ratio up to
  1.08, row coverage up to 0.972), so the **upper** edge of the [0.92, 0.98] band can bind there.
  The sweep at design.md:217-221 covers only planning values ≤ 0.952.
- `sizing.py:61` builds the independence band as target ± 0.5q, but design.md:174 declares
  [0.5, 1.5] × q·m0/m. These agree on `independent_null` and differ on `independent_mixed`
  ([0, 0.05] against [0.0125, 0.0375]). Pass is still ≈ 1 at R = 2,400, but make the code match the
  declaration.
- Compute the controls' pass probabilities in the design test rather than writing "≈ 1". Count
  only gated cells (finding 3).
- The rule is applied correctly as stated: R = 2,400 is the smallest multiple of 400 at ≥ 0.95
  (0.955 at a planning coverage of 0.950; 2,000 gives 0.791), primaries are at 1,000, and one
  n = 2,000.

### 8. NON-BLOCKING. Derived controls must use the shipped test arithmetic, and the property rows should keep the raw inputs

The shipped p-value is not 2Φ(−|ψ̂/SE|). `wald_statistic` reduces the distance by
`residual_margin` (`src/cleverly/inference/delta.py:617-657`; `inference/influence.py:1847-1853`).
In the probe, X8 has p = 0.04498 against 0.04462. Build `shrunken_se` (z/0.8) and `one_sided`
(1 − Φ(z)) on the same margin-reduced statistic, or through `estimate.wald_test`. Store ψ̂, SE,
`residual_margin` and the raw p per row and replicate in `property-replicates.parquet`. Then BY,
or any later adjustment, can be recomputed by a re-summary without a refit. The identity gate
stays as designed. `tests/unit/test_variable_importance.py:27` already covers `_bh_adjust`.

### 9. NON-BLOCKING. The support surface needs no new kind, family or `FAMILY_THEORY` anchor

A `Support` is per estimate and a `Kind` is what a row licenses for one fit
(`src/cleverly/_support.py:101-127`). `FAMILY_THEORY` anchors target families of a fit key
(`_support_rows.py:7372-7394`). A cross-fit adjusted p-value fits neither. The repository
already has a lighter precedent:

- **(B)**, the likely outcome: add one `EXEMPT_STUDIES` entry for `variable-importance`
  (`_support_rows.py:7150`, as `boundary-node-ltmle` and `few-cluster-fold-variance` read: "No
  support row was declared … licenses none"). Add one sentence to the summary note
  `vocabulary.NOTE_TEXTS["multiple_testing"]` (`src/cleverly/_summary/vocabulary.py:4015-4018`,
  which already states the PRDS condition) naming the study. That sentence is an X124-type
  message change. No new API.
- **(A)**: add one function, `variable_importance_support(...)`, modelled on
  `continuous_survival_support` (`src/cleverly/survival/result.py:293`). Expose it as
  `VariableImportanceResult.adjustment_support`, and add the `EXEMPT_STUDIES` entry naming that
  function (precedent `_support_rows.py:7320-7324`). Add an `evidence.md` row for the BH/BY
  identity instrument in either outcome, since the identity test checks a deterministic step
  whatever the theorem says.

Answer to open question 1: take this route, not a `VI` family with kind `fdr`.

### 10. NON-BLOCKING. The property coverage cells duplicate the primary gates

The 72 dependence-law `candidate_coverage` floor cells (design.md:179) repeat the primary
coverage floor (≥ 0.90) that the same laws already pass at R = 1,000 (design.md:161-163). Choose
one of these:

- a band on every law's rows, which is where C2 matters;
- drop the duplicates.

Prefer the existing `interval_calibration` family (S5 SE-ratio band and S2 coverage band,
`method-benchmarking.md:202`) over a new `candidate_coverage` family. It catches a constant SE
inflation that coverage alone misses, and it needs no new verdict function or clause bindings.

### 11. NON-BLOCKING. Gaps in the registration list

- `StudyRecord` (design.md:338-341) omits `modules=`. The provenance test needs
  `variable_importance_law.py` and `_properties.py` in it (`method-benchmarking.md`,
  "Registration and acceptance").
- Declare `DERIVED_CELLS` for `unadjusted`, `shrunken_se` and `one_sided`
  (`method-benchmarking.md:111`). Give the adjustment mutation its own multi-cell key at R = 1,000,
  paired with the declared replicate ids, so `cells_of` matches.
- Declare `differential_cells()` and `DIFFERENTIAL_BUDGET` up front, not "if needed"
  (design.md:336-337). The property-differential job already stands at 91% of its timeout
  (`method-benchmarking.md:274-276`), and this study adds about 200 cells with S10 columns.
- Check cases: each control and check case needs its own cell name, a `descriptions.py` entry and
  a stated seed source (shared draws, paired). The design names the draws but not the cells of the
  smoke and identity checks. Also state that the smoke run reads the declared streams' first
  12 replicates and goes to `--output`, never to the committed directory.
- Add R `vimp` (Williamson et al.) to the comparator survey as rejected, because it targets a
  different, variance-based estimand (design.md:320-327).
- Small corrections:
  - line references are about 4 lines off: `_bh_adjust` is `variable_importance.py:486-497`, and
    the adjustment-set extension is `:592-595`;
  - the shape-gate keys must be `ate[1.0 vs 0.0]` and `ate[2.0 vs 0.0]`, not `Z[1 vs 0]`;
  - an all-supported in-sample `to_frame()` has no `support` column (`variable_importance.py:328-330`).
    C2's "where it is said" (design.md:21) should name `entry.estimate.support`.

### 12. NON-BLOCKING. The seeds are sound, and the design test should widen one check

- The streams are distinct and named. Property streams follow the `band_t_reference_properties`
  pattern (`stream_seed(STUDY, "property_sample", …)`, `band_t_reference_properties.py:287`).
  The salted pilot stream follows `PILOT_STREAM` (`band_t_reference.py:93-94`). Over 27,000 seeds
  I found no collision. `stream_seed` returns a 32-bit seed (`seeds.py:79`), so the planned
  distinctness assertion is not vacuous: the birthday chance is about 5% at this count.
- The salted stream avoids the integer `PILOT_SEED` pattern, which already collides on main.
  `20261115` appears in both `tests/studies/option_patience_pilot.py:42` and
  `option_markov_order_pilot.py:38`. `20261131` appears in both
  `tests/studies/isotonic_binding_pilot.py:50` and `learned_rule_ep_pilot.py:48`. These are
  outside X125's scope; report them to the owner of those studies. Extend the design test's
  entropy check beyond `StudyRecord` seeds to every module-level `PILOT_SEED` constant.
- Pilot first: yes (open question 6). Commit the pilot CSV and its module hash, as
  `band_t_reference_pilot.csv` is.

### 13. NON-BLOCKING. The compute estimate is sound and slightly conservative

My timings on this container were about 0.61 CPU-s per in-sample replicate (600 runs in 92 s on 4
processes) and 0.96 CPU-s per cross-fitted one, against the design's 0.68 and 1.27. The 15 (19)
vCPU-hour budget and the 25 vCPU-hour ceiling are adequate. "A local CPU-hour does about 1/3 of a
cloud vCPU-hour" (design.md:260) has no source and runs against the usual direction. Drop it, or
measure it.

### 14. NON-BLOCKING. Theory and comparators: the A/B treatment follows the rule, apart from findings 1 to 4

Under (B), C1 stays `experimental` whatever is measured, C2 and C3 are still gated, and the record
stays `gated`. A missing theorem blocks only the claim it affects, as `architecture-invariants.md`
"Theory and comparators" requires. No comparator is wrongly put in place of theory. The BY arm is
sound. BY 2001 Theorem 1.3 holds under arbitrary dependence, and the residual margin only makes
the p-values conservative. For `sources.md` Q2, the asymptotic transfer at fixed m is short: the
FDP of BH or BY is a bounded function of the p-values, continuous off a null set of the Gaussian
limit, so FDR converges by continuous mapping and bounded convergence. That makes it a documented
natural extension, not new theory.

## Open questions

| # | design's question | recommendation |
| --- | --- | --- |
| 1 | label surface | no `VI` family or `fdr` kind. Under (B): an `EXEMPT_STUDIES` entry and a summary-note sentence. Under (A): one `continuous_survival_support`-style function and a property (finding 9) |
| 2 | δ = 0.5q | keep it, relative to q·m0/m on every cell (finding 6) |
| 3 | one record or two | one record |
| 4 | learner family | resolved: `LogisticRegression` at any C is the exact parametric class (`_support.py:625-649`), so the notebook's C = 1 matches the key. No extra run |
| 5 | cross-fitted three-level rows | keep them diagnostic. Remove them from the sizing family and from the `VI02` supported key (finding 3) |
| 6 | planning coverage | run the declared pilot on both configurations first, commit it, and size with pooled per-row `family_pass` (finding 7) |
| 7 | follow-up under (B) | decide BH or BY on theory, not on these draws (finding 1). A switch certifies BY on a fresh stream (finding 4) |

## Rev 2 review

Reviewer: the same independent reviewer, 2026-11-26. Under review: `rows/X125/design.md` rev 2,
`rows/X125/runner-briefs.md`, `rows/X125/sources.md` §2, §3 and §6, and the new probes
(`sizing2.py`, `plan_rev2.json`, `maxt_pilot_is_n2000.log`, `maxt_pilot_is_n4000.log`). Code read at
`ece0ee6de`.

What I reran or checked:

- I reran `probes/sizing2.py plan_rev2.json`. It reproduces 0.957 at R = 3,200 (0.952 at a planning
  coverage of 0.945). It counts 29 gated cells per configuration, 58 in all.
- `influence_covariance` (`src/cleverly/inference/cluster.py:360-393`) is the centred covariance,
  per row or per cluster sum, as §2.1 step 1 says.
- I read `sources.md` against each theorem the design cites.
- I estimated the size of the stored R̂ columns in Parquet.

### Verdict

**Approve with changes.** All four rev-1 blockers are fixed. The max-T procedure is sound, and the
cited theorems cover it as the code will compute it, with two steps the design already marks as
derivations. One new finding blocks: the supported key has no sample-size floor, although the
design moved n to 4,000 because max-T's FWER was liberal at n = 2,000.

### Rev-1 blockers

| rev-1 finding | status | where |
| --- | --- | --- |
| 1. the pairs laws were mislabelled as BH stress | fixed. MTP2 table, `dobriban_like` added, `positive_pairs_null` dropped, the evidence page says plainly that the study cannot produce a BH counterexample, and the procedure is chosen on theory | design.md:183-207, 253-254, 426 |
| 2. the definition of (A) | fixed, word for word, and applied per procedure | design.md:171-181 |
| 3. three-level rows in the cross-fitted key | fixed. Cross-fitted runs are binary only, every entry's label must be `supported`, and no such cell enters the sizing | design.md:321-323, 363-366 |
| 4. certification on the selecting draws | fixed. A fresh `property_sample/<procedure>` stream, and BH and BY stay diagnostic forever | design.md:419-428, 444 |

Rev-1 non-blocking findings 7, 8, 9, 10, 11 and 12 are applied (design.md:325-341, 351-380, 399-404,
430-451, 494-504). The 1/3 local-to-cloud ratio of finding 13 stays, now marked unmeasured, which is
acceptable.

### Findings

**R2-1. BLOCKING. The supported key needs n ≥ 4,000, or it labels runs the study did not cover.**
design.md:286-295 moves n from 2,000 to 4,000 because max-T's FWER on `nulls_beside_signals` was
0.080 at α = 0.05 at n = 2,000, and `dobriban_like` gave 0.070 (`maxt_pilot_is_n2000.log`). These
are 400-replicate readings, about 2 standard errors over α. The cause is the finite-sample
liberality of the per-candidate tests that are tied to signals. Moving n before any declaration is
legitimate design. The key in §8 (design.md:358-366), however, has no sample-size condition, so a
run at n = 2,000 would read `supported` while the design's own probe shows it liberal. The user
guide's example runs at n = 1,000 (`docs/user-guide/variable-importance.md:18`). The notebook runs at
n = 4,000 (`make_discharge_practices(n=4_000)`) and is therefore unaffected.

The fix:

- add `n ≥ MEASURED_N` (the declared n) to `variable_importance_support`, as
  `continuous_survival_support` carries `MEASURED_N` (`src/cleverly/survival/result.py:313-318`);
- have the reason name the floor;
- have the evidence page report the n = 2,000 probe as the reason for the floor;
- in §15, either raise the user guide's example to n = 4,000 or let it show the experimental label
  and say why.

A second, reporting-only record at n = 2,000 would turn that probe into registered evidence. It is
optional.

**R2-2. NON-BLOCKING. The theorem citations cover the computed procedure; tighten two wordings.**

- DvdLP Part II Theorem 1 (step-down max-T, assumption AT1) with Theorem 6 (cut-offs from a
  consistent estimate of Q0) is the closest fit. The code's null law N(0, R̂) is a consistent
  estimate of Q0 = N(0, R), the limit of the studentized statistics (Theorem 3's construction with
  unit variance). Its successive maxima over the remaining rows are exactly the step-down max-T of
  Part II.
- CCK Theorem 5.1 covers the same draws read as a Gaussian-multiplier bootstrap. Its conditional law
  given the data is N(0, R̂) only when the multipliers act on curves scaled by the same σ̂_j that
  R̂ is normalized by. State this.
- Comment 5.1 gives the "any dependence" claim, and CCK's pairs of inequalities give the two-sided
  max. Both are first-hand per `sources.md` §0.
- design.md:82-84 says that "rescaling each curve by a fixed constant is harmless". The code
  rescales by an *estimated* σ̂_j. At fixed m the step needs Slutsky (σ̂_j/σ_j → 1), not a fixed
  constant, so word the derivation that way.
- Step 2's o_P(1) argument (the MOVER p-value against the Wald p-value) is a sound derivation for
  the null rows. Non-null rows only need to diverge.
- The guarantee is pointwise in the law, which is the reason R2-1 matters. CCK's uniform version
  needs condition (M) at rates the study does not check, so cite the pointwise statement.
- The complete-null band (design.md:304) is justified: the first step of the step-down is
  single-step max-T, whose FWER tends to α exactly. With strong signals the partial-null FWER also
  tends to α. With moderate ones (`dobriban_like`) it stays below, so a ceiling there is right.

**R2-3. NON-BLOCKING. The API is sound; implementation details to settle in the code PR.**

- Compute t_j as `norm.isf(p_j / 2)`, not Φ⁻¹(1 − p_j/2). The latter returns `inf` for any
  p_j < 1e-16. The probe already has rows with p ≈ 0.
- The Cholesky refusal catches an exactly singular R̂. A near-singular one, for example the
  0.9-correlated candidates of `collinear_pair`, passes it and can be numerically unstable. Use an
  eigenvalue tolerance and name the rows in the refusal.
- The "fewer than 40 clusters" refusal can be decided from the data before any fit, and so can be
  made in the plan. Only the fold-evaluated `reference_df` case needs the fits (design.md:144).
- The `keep_fits=False` docstring ("memory no longer grows with the number of candidates") becomes
  approximate, because m length-n curves are kept. Update the docstring.
- Fixed weights: `influence_covariance` does no reweighting. Correct only if each weighted
  estimate's curve already carries its weights, so that var = mean(IC²)/n. Add a fast test. The
  configuration is experimental in any case.
- A fixed `multiplier_seed=0` across replicates (design.md:439, 446) makes the Monte Carlo error of
  the critical value common to all replicates. That is about ±0.002 in level at B = 10,000, under a
  tenth of the 0.025 margin. Have the design test report the oracle FWER of that fixed draw matrix
  on each law's exact R, so the published FWER is read against it.

**R2-4. NON-BLOCKING. Sizing: the arithmetic holds; three corrections.**

- design.md:406 says "58 gated cells per configuration, 116 in all". `sizing2.py:62` squares a
  29-cell product, so there are 58 in all. R = 3,200 stands.
- `sizing2.py` omits the `one_sided` power controls and the `noise_control` of the calibration
  cells. Add them to the declared design test.
- FWER planning: `family_pass(pooled=True)` shrinks coverage readings toward a common mean. That
  suits the calibration cells, but FWER cells of different laws have different true values. Plan
  each FWER cell from its own pilot reading, unpooled, with its binomial uncertainty, and take the
  larger of the pilot and the oracle values.
- The SE-ratio pass curve (κ = 0.756) is borrowed from another study's figures. Have the declared
  test fit κ from this pilot's calibration cells.

**R2-5. NON-BLOCKING. Is n = 4,000 with R = 3,200 justified? Yes as a design choice, on thin evidence that the pilot must confirm.**

The n = 4,000 readings are 400 replicates on two laws: 0.050 on `nulls_beside_signals` (95%
interval about 0.029 to 0.071) and 0.037 on `dobriban_like`. That cannot rule out an FWER near
0.065, where the 1.5α ceiling passes with probability of only about 0.6 at R = 3,200. The stop rule
at design.md:293-295 (report rather than raise n again) is the right guard. Keep it in the
declaration commit. R = 3,200 follows from the rule as stated: the interval-calibration cells bind,
and FWER cells at oracle values pass with probability ≥ 0.99. Compute rises to about 25
vCPU-hours, which is fine.

**R2-6. NON-BLOCKING. Runner briefs: complete in scope; four safety fixes.**

- Checkpoints and logs sit in `/tmp` (runner-briefs.md:46, 56-64, 85). A machine restart, the case
  the brief plans for, can clear `/tmp`, and resume then silently refits from zero. Put `--raw`,
  `--output` and the logs under `$HOME` (for example `~/x125-runs/`), and have the report state the
  reused-checkpoint count.
- "Foreground sleep-and-check polling" (runner-briefs.md:23-26): in this agent environment a
  foreground `sleep` is blocked. Tell the runner to start the job with `run_in_background` and poll
  with the Monitor tool or short checks.
- The artifact size needs a check before the run. Storing R̂ as 66 columns on every row
  (design.md:338-339) adds about 28 MB to a `property-replicates.parquet` of about 456,000 rows (my
  write test: 51 MB against 24 MB without it). That is under GitHub's 100 MB limit but a large
  share of it, and the biggest committed file is 93 MB (`few_cluster_floor_tmle`). Store R̂ once
  per replicate in its own `property_artifacts` file. Have the smoke run print a projected size,
  and have the brief stop if it projects over 90 MB, since the `push_files` fallback has the same
  limit.
- The commit list for brief 2 (runner-briefs.md:99-104) should be read from the run's own list
  (`git status -s` restricted to `tests/canonical/variable_importance/`), with the named files as
  the expected set. A missing expected file then becomes a stop-and-report, not a silent omission.
  Seeds, the pilot stream, no PR, no edits and no reruns to change a result are all correct.

**R2-7. NON-BLOCKING. Open questions.**

1. Keep the study modules on the row branch if the registry refuses an artifact-less record. I
   expect it will, because the method-evidence tests read each record's artifacts. The function
   then returns experimental everywhere until step 4.
2. Changing the default is the coordinator's call. The release note must also say that adjusted
   p-values now depend on `multiplier_seed`.
3. m ≤ 12: agreed, a later row.
4. Agreed: stop and report, and add the n floor of R2-1.

## Rev 3 review (2026-11-28): sizing after the pilot, before the extension and the declared run

Read: `rows/X125/design.md` §9a (rev 3), `runner-briefs.md` briefs 1b and 2, cleverly-tmle
`claude/x125-max-t` at `c790d4b4b` (pushed; tree clean; `tests/unit/test_variable_importance_design.py`
39 passed). Probes, all small, in `/tmp/claude-0/x125-review/`: `sizing_probe.py`, `within.py`,
`stop.py` (sizing arithmetic only), `primary_probe.py` and `primary2.py` (primary floor
arithmetic), `size_probe.py` (12 fits, artifact projection).

### Verdict: queue after fixes

**Brief 1b (the extension) can queue as is.** It is a planning read, its CSV feeds every fix
below, and none of the fixes changes what it fits. **The declaration and brief 2 wait** for one
blocker and three should-fix items. B1 is that 120 gated primary coverage cells sit outside the
family product, and at R_primary = 1,000 they carry 3% to 12% false-red probability by
themselves.

### Gated cells at the forecast R = 6,000 (R_primary = 1,000)

Planning: FWER at the larger of oracle and pilot (`planning_fwer`), power at the oracle (pilot
reads 1.0 on every gated power row), calibration arms at the test's probe-plus-pilot readings
(`test_variable_importance_design.py:146-151`, kappa 0.686, 4,000 draws).

| cell group (both configurations) | cells | pass probability at R = 6,000 | control and its power |
| --- | --- | --- | --- |
| `fwer_calibration` band | 8 | 0.9998 (lowest: `independent_null` α = 0.05 planned at the pilot's 0.055, 0.9999 each) | `unadjusted` (0.42) and `shrunken_se` (0.20) lower bound > 1.5α: pass ≥ 0.9999 each |
| `family_wise_error` ceiling | 12 | ≈ 1.0000 | as above |
| `power` floor 0.80 | 25 | ≈ 1.0000 (oracle ≥ 0.917; pilot 1.0) | `one_sided` (0.0) upper < 0.80: 1.0000 |
| `interval_calibration` X1, X5 (4 arms) | 4 | **0.956 pooled-all (as coded); 0.936 pooled within configuration; 0.917 unpooled**; plug-in at the readings 0.994 | `shrunken_se_control` (coverage ≈ 0.874 at 0.8 × 0.975) and `noise_control` (SE ratio ≈ 1.41): ≥ 0.9999 |
| everything above, the family the code sizes | 69 | **0.956** (0.936 / 0.917 under the other two pooling choices) | |
| primaries: coverage CP 99% lower bound ≥ 0.90, R = 1,000 (`performance.py:194-199`) | 120 (10 gated scenarios × 12 estimands) | **0.969 if every row covers 0.950; 0.879 at the probe's in-sample mean 0.947 on the five in-sample laws (cross-fitted 0.952)** | none needed (floor gate) |
| primaries: standardized bias ≤ 0.25 SD, SE ratio in [0.80, 1.20] | 240 | ≈ 1.0000 (probe bias ≤ 0.03 SD; SE ratio lower margin 5.4 SD) | |
| **all gated cells** | | **0.84 to 0.93** under the coded rule (P(at least one false red) 7% to 16%); 0.81 with unpooled arms | |

After the smallest fixes (R_primary 1,600; calibration pooled within configuration, R = 6,800),
every gated cell together passes with probability ≈ 0.954. That is a false-red probability of
about 4.6%.

### Checks

1. **Law.** No finding (rev 2 accepted; nothing in rev 3 touches the laws).
2. **Controls.** No finding. Every control fails its gate with power ≥ 0.9999 at R ≥ 3,200 (table).
3. **Ladder.** No finding. One n = 4,000. The in-sample SE shortfall is a finite-sample feature
   inside the band (finding S4).
4. **Pass probability.** Blocker B1. Should-fix S1 and S3.
5. **Something to measure.** No finding. The calibration cell resolves a ratio of 0.975 against an
   edge at 0.93, and its two controls fail it.
6. **Declaration.** Should-fix S2: the red-cell reading is not declared, and the guide's reading
   cannot class a red in-sample arm as finite-sample.

### Findings

**B1. BLOCKER. The family pass leaves out the 120 gated primary coverage cells, and at
R_primary = 1,000 they alone give a 3% to 12% chance of a false red.** Changes the declaration.
`cell_passes` and `family_pass` (`variable_importance.py:532-582, 727-750`) take the product over
property cells only. The record gates every primary estimand of the 10 gated scenarios
(`variable_importance.py:984`, `scenarios=dict.fromkeys(SCENARIOS, ESTIMANDS)`, `Margins()`), each on
CP 99% lower bound ≥ 0.90 (`tests/studies/evidence/performance.py:194-199`). The cross-fitted
three-level rows are gated there too: no per-estimand exclusion exists. The per-row false-red
probability at R = 1,000 is 0.00026 at coverage 0.950, 0.0021 at 0.946, 0.0076 at 0.943 and 0.031
at 0.939 (`pass_floor`, `primary2.py`). The rev-3 probe's in-sample rows cover 0.939 to 0.953, with
a mean of 0.947 (`coverage_rev3_summary.csv`). The 12 primary rows of `nulls_beside_signals` in
sample alone fail with summed probability 0.059 at the plug-in readings and 0.125 with their
reading noise (`primary_probe.py`). Over 120 cells the union is 3.1% under perfect calibration and
12.1% if the five in-sample laws cover like the probe (0.946, cross-fitted 0.952). The guide's
sizing rule is a product over gated cells, and the run would have to be repeated or a correct
cell would end `reporting`. This is the "Sizing" rule ("Primaries ... 1,000 or more") read as a
floor, not a size. The smallest fix is `PRIMARY_REPLICATES = 1_600`, plus a primary-coverage factor
in `family_pass` planned at 0.946 in sample (or at the extension's per-row readings) and 0.952
cross-fitted. At 1,600 the union is 0.02% at 0.946 and 4% at a pessimistic 0.939 on every
in-sample row. The cost is +2.4 vCPU-hours. Add a design-test assertion that the primary factor is
≥ 0.99.

**S1. SHOULD-FIX. Pooling across configurations shrinks the binding in-sample arm toward
cross-fitted arms that are systematically higher, so the rule's 0.956 at R = 6,000 overstates the
pass.** Changes the declaration (R about 6,800). The implementation is correct as written.
`tau_bound` (`variable_importance.py:650-664`) solves the Q-profile at `chi2.ppf(0.20, 3)`, which is
the one-sided 80% upper bound. `_predictive` (`:667-679`) gives each arm the standard Morris
empirical-Bayes posterior: mean μ + B(y − μ), variance vB + (1 − B)²·Var(μ̂). `calibration_pass`
(`:682-711`) draws planning values, binomial coverage with CP, and a normal SE-ratio interval with
the arm's own kappa, as `se_ratio_pass` does. Treating an arm's coverage and SE-ratio events as
independent, and the arms as independent, is conservative because the true dependence is positive.
At 40,000 draws the Monte Carlo SD is 0.001, against a margin of 0.006 at 6,000.
`plug_in_arm_pass` and the trigger are right: they fire on the committed pilot at 0.165, 0.652
and 0.772, as §9a says.

The problem is exchangeability. On the probe, the in-sample SE ratios average 0.991 over 12 rows
(9 of 12 below 1) and the cross-fitted ones 1.016 (11 of 12 at or above 0.997). Theory predicts
the sign of that gap: in-sample residuals shrink, out-of-fold residuals do not. Configuration is
therefore a known covariate, not exchangeable noise. On the test's readings, the pooled fit gives
τ = 0.025, μ = 0.992 and B = 0.84 (`sizing_probe.py`). That pulls in-sample X1 from 0.975 toward
0.992. The Q statistic also assumes independent readings. All four arms are read on the same
4,000 samples (X1 and X5 in one fit; both configurations through `scenario_seed_owners`), and the
positive error correlation understates both τ and Var(μ̂). Both effects bias the rule optimistic.
At R = 6,000 the calibration pass is 0.956 pooled across all arms, 0.936 pooled within each
configuration, and 0.917 unpooled. The smallest R with a pass of at least 0.95 is 6,000, 6,800 and
7,200 (`within.py`). The smallest fix is to pool within configuration: run `_predictive` per
configuration on its two arms, or add configuration as a fixed effect. The guide's rule allows
this, since pooling borrows only across exchangeable arms. The cost is about +2.7 vCPU-hours at
6,800.

**S2. SHOULD-FIX. The red-cell reading is not declared, and the guide's reading cannot class a
red in-sample calibration arm as finite-sample.** Changes the declaration (text only). §8's
outcome table (`design.md:384-389`) says "diagnosed finite-sample (no defect)" but does not
declare the guide's criterion ("Red cells": the 99% interval of the SE ratio contains 1, coverage
consistent with 0.95, no defect). §9a now asserts the in-sample arms' true ratio is about 0.975.
At R = 6,000 the SE-ratio interval's half-width is 0.023, so the interval contains 1 only when the
observed ratio is ≥ 0.977 (probability 0.41 even when the cell passes). It never contains 1 when
the cell is red for its SE ratio (observed < 0.953). A red in-sample arm would therefore be a
"defect suspect" that no fix can clear, and "an unfixed defect never ends as an owner row". The
smallest fix is to declare the guide's reading in §8 now and state that a red in-sample arm is
routed through it as a defect suspect, with the §9a diagnosis as its documented starting point.
Alternatively, ask the coordinator now, before the run, for a declared exception.

**S3. SHOULD-FIX. The extension stops the declaration with probability about 0.25, and half of
that comes from reusing the 800 pilot draws that triggered it.** Changes the declaration if
adopted. `seed()` (`variable_importance_properties.py:377-386`) and `payloads(pilot_total=...)`
(`:432-458`) are correct. Replicates below 800 take `variable-importance/pilot` and those from 800
take `variable-importance/pilot-extension`, both configurations fit the same samples, the original
pilot's seeds are unchanged, and `test_every_seed_of_the_declared_run_is_distinct` covers 6 × 1,000
primary + 6 × 8,000 property + 5 × 800 + 4,000 pilot seeds with no collision. The probe stream is
disjoint by label. The reuse cannot bias the declared run, which draws on `property_sample`.
It does bias the planning reading. The extension ran because those 800 draws read low (0.949 on
in-sample X1, against 0.981 on 3,200 fresh probe draws), so they pull the 4,000-draw reading
down by about 0.006. That direction is conservative: it never makes a false pass, but it raises R
and the stop risk. Under the coded rule, an in-sample X1 reading ≤ 0.969 gives no R up to 8,000
(`stop.py`). The forecast reading is 0.975 with SD 0.0097, so P(stop) ≈ 0.25 from this arm alone.
On fresh draws only, it is about 0.13. §9a step 5 says "stop and report", but no fallback is
declared, and §6 says the thread does not raise n by itself. The smallest fix is to read the arms
on the 6,400 fresh draws: the extension's 800..3,999 plus the probe's 3,200 on `probe/rev3-coverage`,
both disjoint and both verdict-free. This needs `payloads` to start at 800 and `read_arms` to
combine two frames. Also declare now what a stop leads to. If not adopted, at least state the
stop probability in §9a.

**S4. NIT (diagnosis sound, wording not).** Does not change the declaration. The diagnosis's
conclusion holds. On 3,200 fresh draws the arms read 0.981 and 0.982 in sample and 1.004 and
1.013 cross-fitted. Both are well inside [0.93, 1.07], bias is ≤ 0.03 SD, and the gap has the sign
an in-sample IC variance predicts. A missing IC term would show in both configurations, because
they share the IC code. So the cell's claim (band, not exactness) is true, and no estimator change
is due. Two corrections are needed:

- "about 2% on every row" is wrong. The in-sample mean is 0.991, the range 0.974 to 1.014, and 3
  of 12 rows sit above 1. Only X1, X4, X5 and X10 are near 2%.
- The mechanism ("usual finite-sample shrinkage") is asserted, not shown. A degrees-of-freedom
  factor for about 13 parameters at n = 4,000 explains only 0.2%. Say "measured, mechanism not
  isolated", or add a 400-draw n = 2,000 versus 8,000 in-sample check; the shortfall should
  scale about as 1/n.

**N1. NIT. Artifacts and CPU fit, with little margin at the ceiling.** Projected from 12 fits
(`size_probe.py`, `projected_megabytes`): each split CSV is 58.8 MB at 6,000 and 77.2 MB at 8,000,
and `property-replicates.parquet` is 30.9 and 40.8 MB. All are under the 90 MB stop. CPU at
2.39 CPU-s per law-replicate pair (§12):

| R_property, R_primary | vCPU-hours | with 25% overhead | against the 45 ceiling |
| --- | --- | --- | --- |
| 6,000 and 1,000 | 25.8 | 32 | under |
| 6,800 and 1,600 | 31.0 | 38.8 | under |
| 8,000 and 1,600 | 35.1 | 43.9 | close to the ceiling |

All run well under 24 hours on 4 vCPUs. If S1 and B1 push R to 8,000, raise the ceiling to 50 in
the same commit.

**N2. NIT. The briefs leave a few things to a mechanical runner.**

- Brief 1b still reads `<EXT_COMMIT>`. Fill it with `c790d4b4b751e9b9be27df46b1c364dd01d7af6b`,
  which is pushed and equals `origin/claude/x125-max-t`.
- After the runner commits the extension CSV, `test_the_declared_run_waits_for_the_pilot_and_the_declaration`
  (`assert study.read_extension() is None`) goes red on the branch. The declaration commit must
  update it. Say so in the row thread's handoff, so nobody reads the red as a runner error.
- Brief 1b says nothing on a nonzero `failure records:` line, or on a nonzero exit when
  `declared_replicates` raises after the CSV is written. Add: "a RuntimeError after the CSV exists
  is the expected stop. Commit the CSV, report the failure count."
- Brief 2 checks the 90 MB limit only after a run of about 9 hours. Add a pre-run `--smoke` at the
  declaration commit (it projects at `DECLARED_REPLICATES`) with the same stop rule as brief 1.
- Brief 2's file list should be generated from the run's output listing, not typed. It is correct
  today, but it must change if `REPLICATES_FILES` changes.

### Counts

1 blocker (B1), 3 should-fix (S1, S2, S3), 3 nits (S4, N1, N2). B1, S1 and S3 change the
declared numbers or the rule's inputs. S2 changes the declaration text. Every one of them is
fixed before the declaration commit, and the extension can run now.

### Disposition (row thread, 2026-11-28)

All fixed before the extension, at cleverly-tmle `6cfe8d16c`:

- B1: `PRIMARY_REPLICATES` 1,600; `primary_pass` joins `family_pass` (120 floors at 0.946 in sample, 0.952 cross-fitted); design test asserts 1,000 fails and 1,600 passes.
- S1: `calibration_pass` pools within configuration; probe-plus-pilot readings now size at 6,800 (6,400 fails), probe-only at 5,600.
- S2: the guide's red-cell reading is declared in design §9a, with the in-sample arm's route as a defect suspect.
- S3: the extension reads 4,000 fresh draws (replicates 800 to 4,799 on its own stream), leaving out the pilot's 800; a stop goes to Eric with options, and its probability (about 0.13) is stated.
- S4: wording corrected; an n-scaling check (n = 2,000 and 8,000 in sample, 3,200 draws each) runs on the probe stream.
- N1: CPU ceiling 50; sizes and CPU restated in §9a.
- N2: brief 1b names its commit and the expected RuntimeError; the "no extension" assertion is dropped from the design test; brief 2 gains a pre-run smoke and a generated file list.
## Declaration re-review (rev 3.1, 2026-11-28)

# X125 declaration re-review (rev 3.1, commit 763bb356b)

**Verdict: run after fixes.** 0 blockers, 2 should-fix, 4 nits. Nothing found forces a rerun of
anything already run. Both should-fix items are a brief edit and a docstring commit. The docstring
commit changes the `<COMMIT>` that brief 2 names.

Reviewed: `git diff 6cfe8d16c..763bb356b`, plans `rows/X125/design.md` §9a and §9b (uncommitted
rev 3.1), `rows/X125/runner-briefs.md` brief 2 (uncommitted), `tests/studies/variable_importance*.py`,
`tests/canonical/{declared_run,regenerate}.py`, `tests/canonical/variable_importance/regenerate.py`.
Probes are in `/tmp/claude-0/x125-rereview/probe{1..4}.py`. Logs: `design-test.log`, `smoke.log`.

## 1. Declared R and the diff: no finding

- `declared_replicates(read_pilot(), read_extension())` at this commit returns **(12000, 0.9535)**.
  10,000 gives 0.930 and 11,600 gives 0.948, so 12,000 is the smallest passing multiple of 400.
  The margin over 0.95 is about 3 Monte Carlo SEs of the 40,000-draw `calibration_pass`, and the
  result is deterministic per R. Every extension `coverage_by_configuration` row reads
  `replicates = 8000`. Planning FWER is the maximum of oracle, pilot and extension, as declared.
- `pytest tests/unit/test_variable_importance_design.py`: 41 passed. The new test ties
  `DECLARED_REPLICATES` to the rule.
- What the diff changes: `DECLARED_REPLICATES` 12,000, `MAXIMUM_REPLICATES` 20,000 (Eric's range),
  `PILOT_EXTENSION_REPLICATES` 8,000 (commit 85a65e77a, described in §9b), `RUN_CPU_CEILING_HOURS`
  75, `REPLICATES_FILES` keyed by (configuration, law), `split_records`, `projected_megabytes`, a
  docstring and the tests. Unchanged: fits, learners, n, laws, property, primary, pilot and
  extension seed streams, gates, margins, cells, `PRIMARY_REPLICATES` 1,600, reported and witness
  counts. Nothing result-determining is changed beyond what §9b lists.

## 2. Pass probabilities at R = 12,000 and R_primary = 1,600: no finding

| group (per configuration unless noted) | pass |
| --- | --- |
| `fwer_calibration` bands (planning 0.055 / 0.111 independent_null, 0.0525 / 0.1009 negative_pairs) | ≥ 0.99999 |
| `family_wise_error` ceilings and FWER controls | ≥ 0.99999 |
| `power` floors and `one_sided` controls | ≥ 0.99999 |
| `interval_calibration` shrunken_se and noise controls | ≥ 0.99999 |
| 120 primary coverage floors at 1,600, both configurations together | 0.99977 (0.878 at 1,000) |
| four calibration arms, pooled predictive | 0.9537 |
| of which cross-fitted X5 alone (others set to target) | 0.955. The other three arms are ≥ 0.9999 |
| **family** | **0.9535** |

Family chance of a false red: **0.047** under the declared predictive rule. Nearly all of it is the
cross-fitted X5 SE ratio crossing the 1.07 edge. If the extension readings are taken as the
truth (plug-in), the chance is 0.0044 (X5-cf plug-in pass 0.9958). The arm's sensitivity to its
true ratio is steep: pass 0.9995 at a ratio of 1.03, 0.96 at 1.04, 0.86 at 1.045 and 0.64 at
1.05. The 8,000-draw reading is 1.034 with SD about 0.008.

## 3. Red-cell reading: should-fix S1

The §9a reading (the guide's rule) is declared, but it has two gaps:

- **S1a.** `tests/canonical/variable_importance/regenerate.py` still carries the rev-2 "Red-row
  reading, declared before any run". It says a red `interval_calibration` row is finite-sample
  when "its interval contains the planning value". §9a says the SE-ratio 99% interval must
  contain 1 and the coverage must be consistent with 0.95. The committed record therefore
  declares two different readings. **Fix:** replace that paragraph with the §9a reading, or a
  pointer to it, before the run. This is a result-neutral docstring edit, and it moves `<COMMIT>`.
- **S1b.** The most likely red (about 4.5%) is cross-fitted X5 failing the *upper* SE-ratio edge.
  Its interval would then exclude 1, so the guide makes it a defect suspect. But §9b already
  calls the 3.4% excess "a finite-sample feature of fold-wise variance estimation", and §9a's
  red-cell paragraph discusses only the in-sample arms. **Fix:** add one sentence to §9b
  declaring how an upper-edge red of a cross-fitted arm reads (under the guide, a defect suspect)
  and where its diagnosis starts (the two extension readings, 1.040 at 4,000 and 1.034 at 8,000,
  and the fold-wise variance estimator). No margin moves.

## 4. Seeds: no finding

`test_every_seed_of_the_declared_run_is_distinct` covers property replicates 0 to 19,999 of all
six laws, 1,600 primaries per law, pilot 0 to 799 per law, and extension 800 to 8,799. It passes.
I recomputed the set directly: 142,400 seeds, all distinct. The seeds are 32-bit
(`generate_state(1)`), so the collision-free result is particular to these labels; the test
guards it. Extension 1 (800 to 4,799) is a subset of extension 2. Outside the test, the plans
probe streams (`probe/rev3-coverage[/n2000|/n8000]`) share one seed with a used property seed:
probe n=2000 in_sample r=2902 and `dobriban_like` r=11,768. The law and n differ, so the data
differ, and the probe enters no verdict. Not a finding.

## 5. Artifact split and brief 2 mechanics: should-fix S2, nits

- The pre-run smoke runs at this commit: `exit 0`, "identity gate: passed", 24 fits at 1.19 s
  per fit, 0 failure records. Projections: 21.6 MB per replicates file (23.4 MB for the two
  `nulls-beside-signals` files, which carry the witness), 1.8 MB per `collinear-pair` file, and
  `property-replicates.parquet` 35.4 MB. All are under 90 MB.
- `generate_property_artifacts(budget=1)` (14 fits) returns exactly the 12 names of
  `STUDY.property_artifacts`. Witness records land in the `nulls-beside-signals` files, and every
  file is non-empty and writes. `regenerate._property_artifacts` checks
  `set(extras) == set(record.property_artifacts)`. The output `paths` and `publish_run`'s copy list
  both include `property_artifacts`, so all 12 are written and copied.
- The guard passes: HEAD 763bb356b equals `origin/claude/x125-max-t`, and the tree is clean.
  `declared` takes `--output` and `--jobs`, refuses a non-empty output (hence `vi-run-2`, `-3`),
  and the resume key does not include the output path, so a relaunch reuses checkpoints. The
  relaunch-trap step is harmless. Under the declared form the tree gets files only at the end,
  through the copy.
- **S2 (should-fix). Brief 2 does not cover a red gated cell.** With `publication_policy="gated"`,
  a red cell makes the driver copy every file into `tests/canonical/variable_importance/` and
  then raise `RuntimeError("... gates failed: ...")`, so the run exits nonzero. Brief 2 commits
  only "on success", and its failure bullet says to stop on a traceback. A runner would stop
  without committing a valid 15-hour result. If the container is then reclaimed, the run has to
  be repeated. **Fix:** add a bullet to brief 2: when `run.log` shows "copied N files" followed by
  "gates failed", treat it as a result. Commit and push exactly the untracked list, as on
  success, and report the failed-gate text verbatim without interpreting it. Brief 1b handles its
  expected `RuntimeError` the same way.

## 6. Anything that forces a rerun

Nothing beyond S2. The compute (about 48 vCPU-h, about 60 with overhead) matches the smoke's
1.19 s per fit times about 143,200 fits. That is 120,000 gated property fits, 2,000
`collinear_pair` fits, 2,000 witness fits and 19,200 primary fits, giving 47 vCPU-h, under the
75 ceiling.

## Nits

- N1. Brief 2's ceiling has no executable test: no command prints a projected total. Add: stop
  if the smoke's "s per fit" × 143,200 / 3,600 > 75, that is, above about 1.88 s per fit.
- N2. Stale docstrings: `regenerate.py` says "Declared, not run ... `requested` refuses the property
  phase". The module docstring of `variable_importance.py` says the extension reads "4,000 draws".
  Fold both into the S1a commit.
- N3. §9b projects `property-replicates.parquet` at about 62 MB. The smoke measures 35 MB.
- N4. Brief 2 could list the twelve file names exactly. They are hyphenated
  (`...-in-sample-nulls-beside-signals.csv`), not `<configuration>-<law>` with underscores. It
  could also ask for `property_passed` beside `passed`, since the gate reads both.

### Disposition (row thread)

S1a fixed in `013b36b86` (regenerate.py reading). S1b declared in design §9b. S2 added to brief 2 ("Red gates are a result"). Nits: CPU-ceiling test added to brief 2; docstrings fixed; §9b parquet estimate corrected.

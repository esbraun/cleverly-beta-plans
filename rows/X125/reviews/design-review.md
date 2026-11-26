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

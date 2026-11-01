# X59 plan: long-horizon comparator parity for `LTMLE` and `SDR` (rev 2.1)

Row X59 (after beta) adds the R comparator readings that X39 deferred on 2026-10-14. Rev 1 was
written 2026-11-01 against cleverly-tmle `origin/main` `3a17ea5f`; rev 2 remediates its Opus
medium review (`reviews/x59/plan-review-rev1.md`) and scopes the row to the owner's cap.

**Owner constraint (Eric, 2026-11-01 04:49Z and 04:50Z): "lets figure out a 24 hour study at
most", "scope with that constraint".** The whole local R run, smoke included, must fit 24 hours
of wall time on the laptop (about 12 free cores). Full pairing of every committed replicate would
take 3,652 to 5,335 CPU-h (rev 1 section 7, confirmed by the review), so rev 2 pairs a declared
prefix of replicates and adds small-n parity scenarios. Eric sees the reviewed budget before
anything is queued.

**Rev 2.1 (2026-11-01 13:2xZ, after Eric asked why the non-exact pairs differ from R).** None of
the three non-exact pairs is a different estimand (thread reply of 13:2xZ). Two changes:

1. **Path-interacted `lmtp` learner (adopted).** `lmtp` cannot stratify a label node; it fits one
   GLM on all units with the arm as a covariate. A new R learner,
   `lmtp_path_interacted_learner.R` (in `extra_files`, dispatched through the hook of
   `lmtp_sdr_adapter.R:142-166`), fits the node GLM separately in each observed treatment path
   `(A_1..A_t)` (quasibinomial at every node for S2; least squares on the transform before the
   horizon for S3, as each module declares) and predicts each row from its own path's fit. For a
   GLM, the fit within the plan's path equals `cleverly`'s stratified fit on that plan's followers,
   and predictions at other paths reach the estimate only through rows whose ratio is zero.
   Rows whose path has no training rows get a declared finite filler; G0 asserts the filler never
   reaches a row with a nonzero cumulative ratio. If G0 confirms the identity on the exact frame
   (max abs difference at most 1e-10 for every label, rule, `mixlast` and `taper` plan at K = 3
   to 5) and on the smoke set, those cells move from descriptive margins to G1, and their
   per-replicate cost is measured in smoke. If it fails, they stay descriptive and the
   declaration states why.
2. **Logit MSM parity cell (to audit).** The parity study `long-horizon-ltmle-parity` may add a
   logit-link duration MSM cell paired with R `ltmleMSM` (weighted quasibinomial pooled
   projection). It enters only if the design audit shows `ltmleMSM`'s pooled fluctuation is the
   same update as `cleverly`'s at the logit link and declared weights; otherwise it is not added.

The five-fold `cleverly`/`lmtp` pair keeps no exact counterpart: `cleverly` fits the pooled update
of Diaz et al. (2023, Section 5.2 Step 3) and has no per-fold longitudinal option (roadmap X61).

## 0. Sources read

As rev 1 (X39 plan rev 3.1 at `de1af65` sections 3.4, 5.4-5.6; `X39-plan.md` "Deferred to X59";
the three study modules; `regenerate.py`; `study_harness.R`; the two-node adapters), plus the
review's locators: `tests/discrete_law_longitudinal_horizon.py:352-362, 418-421` (`mixlast`,
`taper` label nodes), `canonical_stochastic_categorical_ltmle.py:9-27`,
`canonical_longitudinal_sdr.py:30-41`, `lmtp_sdr_adapter.R:142-166` (learner dispatch hook),
`lmtp_policy_adapter.R:150-157` (bound check), `registry.py:204, 270` (`reference_scenarios`,
`paired_role`), `regenerate.py:412-429, 653-748` (`leaf_key`, calibration, worker cap),
`longitudinal/estimator.py:6187-6206` (fold partition).

## 1. Scope

Ships:

1. Working comparator runners at the three stub paths, and two parity-only studies (section 5).
2. The `lmtp` pin decision through gate G0.
3. A reference-only mode of the shared driver that reuses the committed Python rows, re-draws the
   paired replicates from their seeds, and runs only R (section 3).
4. Exact parity gates G-P, G-C and G1, with nonzero mutation witnesses, held in a committed
   `parity.csv` per study and recomputed by a fast test.
5. Margins rows of every other pair, published as descriptive (section 4.4).
6. Each record moves `pending_reference` to `reference`; pages, grid and `docs/references.md` say
   exactly which claims are comparator-backed and which comparator readings stay open.

Out of scope: any change to Python estimators, laws, seeds, scenario n or committed Python rows;
re-pointing the shipped two-node `lmtp` studies; a comparator for S1 `coin`/`coinlast` (`ltmle`
takes no stochastic plan); the S2 five-fold scenario's comparator (section 4.4). The pages state
each gap.

## 2. Runners and images

### 2.1 S1 `long-horizon-ltmle`: R `ltmle` 1.3-0

Image `cleverly-ltmle-reference:1.3-0`, unchanged. New `long_horizon_ltmle/run_study.R` and
`ltmle_horizon_adapter.R`, both in the record's `Reference.extra_files` (M8).

- **Inputs from Python.** Observed nodes (`W`, `L2..LK`, `A1..AK`, `C1..CK`, `Y`); per node the
  law's `P(A_t = 1 | H_t)` and retention probability (numeric `gform`); per deterministic plan the
  assigned arm `abar_<plan>_t` evaluated on the observed history by
  `tests.discrete_law_longitudinal_horizon.plan`. R re-implements no rule.
- **Call.** `ltmle(..., abar = <n x K>, gform = <numeric>, Qform = <per node>, stratify = TRUE,
  variance.method = "ic", gbounds = c(1e-8, 1), estimate.time = FALSE)`, targeted and then
  `gcomp = TRUE` per plan.
- **Qform mapping (M3).** `ltmle` names each Q regression by its L or Y node (`L2..LK`, `Y`), one
  index after `cleverly`'s treatment node t. Each formula regresses on the history before that
  node, without A terms (stratified fits), with `W` numeric as the rules read it (`W >= 2`). The
  adapter writes the mapping out per K and the design test checks it on the exact frame.
- **Q bounds (M3).** No mapping: both sides count predictions outside `[5e-4, 0.9995]` and the
  runner stops if any exists, as `lmtp_policy_adapter.R:150-157` does for `lmtp`. On these laws the
  bound should never bind; a bind is a design defect.
- Warning policy and cumulative-g-bound stop from `ltmle_regimen_adapter.R`, unchanged.
  Contrasts: differences of plan fits with their IC differences. `initial_estimate`: mean of
  `fit$Q[[1]]` predictions, the convention of `long_horizon_primary._initial_mean`.
- **MSM `binary_k5_msm`:** projected per-plan TMLEs against `cleverly`'s pooled MSM
  fluctuation, a different estimator of a shared target: descriptive margins only (section 4.4).
- `__bca`, `coin`, `coinlast` are declared unpaired in `reference_scenarios` (m1).

### 2.2 S2 and S3: R `lmtp`

Rev 3.1 audit stands; **pin `9996b04`** with new `lmtp_9996b04_crossfit_adapter.R` and
`lmtp_9996b04_policy_adapter.R` (no read of `regressions$fits`; a structure guard on its
`data.table`; `initial_estimate = NA`, reason recorded), the shipped `lmtp_sdr_adapter.R`
unchanged, image `cleverly-lmtp:9996b04` (`tests/canonical/lmtp_9996b04/Dockerfile`: `9996b04`
archive, `origami` and `collapse` from the CRAN archive, all pinned by sha256;
`packageVersion('lmtp') == '1.5.5'`; `/opt/cleverly/r-packages.tsv`). S2 and S3 `regenerate.py`
point at it (M8). No shipped adapter's bytes change. **Declared fallback:** if G0 fails, pin
`f04a2b4` with the shipped adapters; the declaration commit says so before any run.

**Learner (B3).** S2 fits `QuasiBinomialGLM` at every node; `lmtp`'s `SL.glm` fits the fractional
pseudo-outcome before the horizon with the gaussian family. A new R learner file
(`lmtp_quasibinomial_learner.R`, in `extra_files`) supplies a quasibinomial GLM through the
dispatch hook of `lmtp_sdr_adapter.R:142-166`. S3 keeps least squares on the transform before the
horizon, as `lmtp` fits it and as the S3 module declares. G0 checks each learner against one
`cleverly` node fit on the smoke replicate.

Runners generalize the two-node runners from `trt = c("A1","A2")` to `paste0("A", 1:K)` and
`time_vary` to `L2..LK`, reading the same Python-written columns plus the fold column.

## 3. Driver: reference-only regeneration

`--reference-only` (offered when a reference exists):

1. Reuse committed subject rows, records and failures as `_committed_subject` does, with its
   manifest-hash checks.
2. Re-draw the paired replicates from their seeds with each study's `draw_scenario` (no fit),
   build the R input columns, and write one sample archive in replicate order, replicate-major
   across scenarios, for the declared prefix only (M6: no interleaving; at the section-6 sizes the
   archive is about 15-25 GB, and `study_stream` reads it in chunks).
3. Run the reference with the driver's existing calibration, checkpoints and
   `CLEVERLY_R_WORKER_CAP`.
4. Write reference rows, `equivalence.csv`, `parity.csv` and a manifest that carries the committed
   `generated_with.subject` and `study_module_sha256` forward unchanged and adds the reference
   hashes (B4; re-stamping would describe bytes that never ran).
5. Subject rows and property files keep their bytes.

New record field `reference_replicates` (per scenario): the paired prefix. Pairing reads only
those replicates; the equivalence and parity tables record the count.

Unit tests on a small synthetic study: reference-only gives the same reference rows as a full run
at the same seeds; subject rows and property files are unchanged; a prefix pairs exactly those
replicates; a run killed mid-reference resumes from its checkpoints.

## 4. Gates and readings, declared before the run

### 4.1 Smoke gates (local queue row A, before the declaration commit)

| gate | rule |
| --- | --- |
| G0 | image builds; version assertion; locators resolve; structure guard; one-fold byte identity of the `9996b04` adapters against the shipped ones on `cleverly-lmtp-crossfit:1.5.4`; byte identity of `lmtp_sdr_adapter.R` output across the two images at one and five folds; package lists agree; five-fold validation-row score zero to `1e-8`; each R learner equals one `cleverly` node fit to 1e-8 |
| identity (B4) | on the eight smoke replicates of every scenario, refit `cleverly` Wald-only at HEAD: estimate, SE and `initial_estimate` equal the committed rows within 1e-12. The R input's fold column equals the fitted result's folds. A failure stops the row: the committed rows no longer describe the code that draws R's inputs |
| memory (M7) | one worker fits one full chunk of `categorical_k4` (128,000 x 4 copies x K = 4) and of `sdr_policy_k5_mix`, inside a container with `--memory`; read the cgroup `memory.peak` (cgroup v2, kernel 5.19+; check the WSL2 kernel, else poll `memory.current`). Worker count w = min(12, floor(container memory / (1.25 x peak))) |
| mutations (M2) | declared R-side mutations (drop the node-K fluctuation; scale the node-2 gform by 1.05) and one `cleverly`-side mutation from `long_horizon_mutations.py`; each must fail G-P, G-C or G1 by at least 10 x tau on the smoke set |
| timing | R seconds per replicate per scenario, for section 6 |

### 4.2 Exact gates (primary)

| gate | cells | rule |
| --- | --- | --- |
| G-P | S1 `binary_k3`, `_k4`, `_k5`: every Wald estimand (`never`, `always`, `respond`, `switch` means and contrasts), estimate and SE | per replicate, abs difference at most tau_P = max(1e-6, 10 x smoke max), declared before the run (M1) |
| G-C | the same cells: `ltmle(gcomp = TRUE)` against `long_horizon_common.untargeted_plugin` on the same replicate | the same form; isolates the Q-form mapping from targeting |
| witness strength | per scenario | the RMS targeting move (committed estimate minus `untargeted_plugin`, computed on the re-drawn replicates) is at least 100 x tau_P on at least one estimand, else the scenario's G-P carries no targeting claim and the page says so |
| G1 | `ey_regimen[mix]` in S2 one-fold scenarios and S3 one- and five-fold scenarios; `ey_regimen[coin]` in S3 `sdr_binary_k*` (B1, B2) | per replicate, abs difference at most 1e-6, estimate and SE |

`parity.csv` holds per cell: count, max abs difference, its replicate, RMS, tau, verdict. A fast
test recomputes it from `replicates.parquet` (M5). One replicate over tolerance fails the gate.

### 4.3 Declared red-cell reading

A failed G0 switches to the fallback before any run. A failed identity gate stops the row for
diagnosis. A failed G-P, G-C or G1 blocks registration: diagnose, fix a defect, re-run under a
fresh declaration. No tolerance, replicate count or seed moves after a verdict.

### 4.4 Margins rows: descriptive

At the replicate counts the cap allows, the coverage leg needs about 8,700 x the discordant-
coverage rate (260 to 520 replicates) and the calibration leg is usually unresolved (review,
"24-hour cap" (a)). So every non-exact pair (S1 MSM, S2 label and rule plans and `mixlast`, S3
`taper` and the label plans, contrasts with `low`) is declared `paired_role="descriptive"`
(`registry.py:270`) and published with its four legs and no verdict. The design test computes and
records each leg's pass probability at the declared count, so the page can say which legs were
resolvable. S2 `categorical_k5_crossfit` gets no comparator pairing (different estimator, margins
only, about 39 CPU-h for a descriptive row); the page states the gap.

## 5. Small-n parity studies, fitted fresh on both sides

Two parity-only records with their own seed streams and no truth claim, fitted Wald-only (no
bootstrap), so the Python side costs seconds per replicate:

| record | comparator | cells | n | replicates |
| --- | --- | --- | --- | --- |
| `long-horizon-ltmle-parity` | R `ltmle` | K = 5, m = 2, `L_R`: the four deterministic plans and contrasts | 4,000 | 500 |
| `long-horizon-lmtp-parity` | R `lmtp` `9996b04` | K = 5, m = 3, `L_R`: `mix` through `lmtp_tmle` at one fold and through `lmtp_sdr` at one and five folds | 8,000 | 500 |

Small n reaches the rare paths where implementations diverge (sparse strata, `no.Y.variation`,
near-separation), and the M2 mutations run here cheaply. Gates G-P, G-C and G1 as section 4.2.
A refusal on either side counts as a recorded failure under `FAILURE_BOUND`, never a skip.

## 6. Budget under the 24-hour cap

Priority tiers (per-replicate R CPU-h at rev 3.1's upper rates, from the review):

| tier | cells | CPU-h per replicate |
| --- | --- | ---: |
| 1 | smoke: G0, identity, memory, mutations, timing | 25 to 35 in all |
| 2 | exact cells: S1 `binary_k3..k5` (four plans, both calls) 0.146; S2 `mix` in `categorical_k3`, `_k4`, `_k5`, `_k5_mix` 0.221; S3 `coin` in binary, `mix` in `sdr_categorical_k5`, its five-fold copy, `sdr_policy_k5`, `_k5_mix`, `sdr_categorical_k5_mix` 0.546 | 0.91 |
| 3 | section 5 parity studies | about 17 in all |
| 4 | descriptive pairs: S1 MSM, S2 and S3 label and rule plans | 0.99 |

**Sizing rule, fixed in the declaration commit.** Inputs are only the smoke timings t_s and the
memory-gated worker count w, never a gate or margins output. Budget B = w x 21 h (3 h reserve).
Tier 2 takes the largest R_ref in {50, 100, 150, 200, 300} with sum of t_s x R_ref at most
0.65 x (B - tier 1 - tier 3); tier 4 takes the largest in {25, 50, 100} that fits the rest. The
pairs are always the first R_ref replicates. The run prints no gate value while it runs. If the
wall cap is hit, the completed prefix is published with its count; a tier-2 claim needs at least
50 replicates per scenario. Nothing re-runs to raise R after a verdict.

**Examples at rev 3.1 rates.** w = 12: B = 252, minus tiers 1 and 3 (about 47) leaves 205;
tier 2 at 100 (91 CPU-h, since 150 needs 137 > 0.65 x 205), tier 4 at 100 (99): about 237 CPU-h,
about 19.8 h on 12 workers. w = 8: B = 168, 121 left; tier 2 at 50 (46), tier 4 at 50 (50): about
143 CPU-h, about 17.9 h on 8 workers. The smoke timings replace these rates.

## 7. Registration and docs

As rev 1: `pending_reference` becomes `reference`, `pending_reason` cleared, `reference_replicates`
set, `regenerate.py` names the real runner, image and `extra_files`; module docstrings rewritten
with the section 4 reading; pages and grid label G-P, G-C and G1 claims comparator-backed, margins
descriptive, and list each gap (S1 stochastic plans, S2 five-fold, the replicate prefix);
`docs/references.md` gains the pin; `method-benchmarking.md` documents `--reference-only` and
`reference_replicates`; X59 leaves `docs/roadmap.md`; LF Dockerfile and `run_*.R`; prose ledger.

## 8. Order of work

1. Cloud: this rev 2, a short re-review of the changes, then Eric's go on section 6.
2. Cloud: implement sections 2, 3 and 5 with unit tests (no R in the cloud; CRAN is blocked).
3. Local queue row A: smoke (tier 1), about 3 h.
4. Cloud: pre-queue study design review with the measured numbers; declaration commit with tau_P,
   w and every R_ref from the section 6 rule.
5. Local queue row B: the reference-only runs and the parity studies, under 21 h.
6. Cloud: read gates, register, docs, PR, merge.

# X59 plan: long-horizon comparator parity for `LTMLE` and `SDR` (rev 1)

Row X59 (after beta) adds the R comparator readings that X39 deferred on 2026-10-14. Rev 1 written
2026-11-01 against cleverly-tmle `origin/main` `3a17ea5f`. It re-derives the comparator part of
X39 plan rev 3.1 (`git show de1af65:X39-plan.md`, sections 3.4, 5.4, 5.5, 5.6) from the shipped
rev-4.4 studies and answers the three review notes A, B and C recorded in `X39-plan.md`, section
"Deferred to X59".

**Owner decision pending.** Eric deferred these runs as too long. He has a card in the X59 thread
(posted 2026-11-01 04:4xZ): build, then come back with the reviewed budget before anything is
queued (recommended). Nothing is queued until he answers. Section 7 holds the budget he decides on.

## 0. Sources read

| source | locator | used for |
| --- | --- | --- |
| `docs/roadmap.md` | X59 (lines 1223-1241 at `3a17ea5f`) | scope and acceptance |
| X39 plan rev 3.1 (`de1af65`) | 3.4, 5.4, 5.5, 5.6 | the comparator design this plan updates |
| `X39-plan.md` (rev 4.4) | 1.1, 3.4, 5.5, "Deferred to X59" | the pending state and review notes A to C |
| `tests/studies/canonical_long_horizon_{ltmle,categorical_ltmle,sdr}.py` | SCENARIOS, PRIMARY_REPLICATES, docstrings | the shipped scenarios: S1 4 scenarios x 3,000 replicates; S2 10 x 2,000; S3 12 x 1,200 |
| `tests/canonical/long_horizon_*/run_study.R`, `regenerate.py` | whole files | the stubs and the declared `Reference` |
| `tests/canonical/regenerate.py` | 834-905 (`_arguments`), 933-1003 (`_python_phase`), 1006-1056 (`_committed_subject`), 653-755 (`_run_resumable`) | what the driver can and cannot do today |
| `tests/canonical/study_harness.R` | 939-1001 (`study_stream`) | the chunked R reader |
| `tests/canonical/ltmle_regimen_adapter.R` | whole file | the two-node `ltmle` call, warning policy, g-bound check, `initial` convention |
| `tests/canonical/lmtp_crossfit_adapter.R`, `lmtp_policy_adapter.R`, `lmtp_sdr_adapter.R` | headers, fold and ratio checks | the shipped `f04a2b4` adapters |
| `tests/studies/long_horizon_primary.py` | 208-318 | `initial_estimate` is the first node's regression of the targeted later node, as `ltmle`'s `fit$Q[[1]]` |
| committed `replicates.parquet` of the three studies | read in the cloud | per-estimand RMS of `estimate - initial_estimate` (section 4, note A) |

## 1. Scope

Ships:

1. Working comparator runners in place of the three stubs, at the stub paths.
2. The `lmtp` pin decision (`9996b04` against `f04a2b4`) through gate G0, with the image and
   adapters the decision needs.
3. A reference-only regeneration mode of the shared driver, so the committed Python rows are reused
   and only R runs (section 3). Without it, a regeneration refits every Python primary, including
   the B = 199 BCa bootstraps, for no new information.
4. Parity gates G-P (S1) and G1 (all-policy plans, S2 and S3), declared before the run, and the
   four-leg margins rows of `tests/studies/evidence/comparison.py` for every other pair.
5. Each record moves `pending_reference` to `reference` and clears `pending_reason`; pages, grid
   and `docs/references.md` say which claims are comparator-backed.

Out of scope: any change to the Python estimators, laws, seeds, scenario n or the committed Python
rows; re-pointing the shipped two-node `lmtp` studies to `9996b04`; a comparator for S1's `coin` and
`coinlast` (R `ltmle` takes no stochastic intervention; S3's `sdr_binary_k5` `coin` is the
all-policy comparator at K = 5 for SDR, and no `lmtp_tmle` binary scenario exists since rev 4
dropped `binary_policy_k5`). That gap is stated on the S1 page.

## 2. Runners and images

### 2.1 S1 `long-horizon-ltmle`: R `ltmle` 1.3-0

Image: the shipped `cleverly-ltmle-reference:1.3-0` (`tests/canonical/ltmle/Dockerfile`), unchanged.

New files: `tests/canonical/long_horizon_ltmle/run_study.R` (replaces the stub) and
`tests/canonical/ltmle_horizon_adapter.R`.

- **Inputs from Python, not re-derived in R.** The R input carries, per unit, the observed nodes
  (`W`, `L2..LK`, `A1..AK`, `C1..CK`, `Y`), the law's treatment probability `P(A_t = 1 | H_t)` and
  retention probability per node (numeric `gform`), and per deterministic plan the assigned arm
  `abar_<plan>_t` evaluated on the observed history. Python computes them with
  `tests.discrete_law_longitudinal_horizon` (`plan`, `conditionals`), so R never re-implements a
  rule. A rule is evaluated on the observed `L_t`; on a followed path that equals the intervened
  history, and off it the follower mask zeroes the unit, as `ltmle_regimen_adapter.R` documents.
- **Call.** `ltmle(data, Anodes, Cnodes, Lnodes, Ynodes, abar = <n x K matrix>, gform = <numeric>,
  Qform = <per-node quasibinomial GLM on the history, as cleverly's declared outcome model>,
  stratify = TRUE, variance.method = "ic", gbounds = c(1e-8, 1), estimate.time = FALSE)`. Two calls
  per plan in the `binary_k*` scenarios: targeted, then `gcomp = TRUE` (the `ltmle` targeting move,
  published as a summary, never a gate). The warning policy and the cumulative-g-bound stop are the
  two-node adapter's, unchanged.
- **Initial Q bounds.** `ltmle` 1.3-0 clips every Q on the link scale (`R/ltmle.R:1824-1826`);
  the implementation step checks that the bound and `cleverly`'s `alpha=0.9995`
  (`estimator.py:4035` at the rev-3.1 commit, re-located at implementation) give the same bounds,
  and the design test states the mapping. A mismatch is fixed on the R side by the documented
  argument, never by changing `cleverly`.
- **Contrasts.** Contrast rows are differences of the two plan fits with the difference of their
  influence curves, as the shipped two-node runners do.
- **MSM scenario `binary_k5_msm`.** One targeted call per duration plan `dur0..dur5`, projected
  onto intercept + duration with the joint influence curves, identity link, unit weights
  (`ltmle_msm/run_study.R:42-63` pattern). This is a different estimator of a shared target
  (pooled MSM fluctuation against projected per-plan TMLEs), read under margins only, excluded from
  G-P.
- **`initial_estimate`.** `fit$Q[[1]]` predictions averaged, as the two-node adapter does; the
  same convention as `long_horizon_primary._initial_mean`.
- **BCa rows.** R publishes Wald rows only. The `__bca` estimands carry no pair; the equivalence
  table lists them as unpaired.

### 2.2 S2 and S3: R `lmtp`, the pin decision

Rev 3.1's audit (section 5.5) stands: `f04a2b4` and `9996b04` differ only in `R/tmle.R` and
`R/utils.R` among the R files; at one fold both fit the fluctuation on the same rows; at five
folds `9996b04` targets each fold on its validation rows (mean-zero stitched curve) and `f04a2b4`
on training rows, which upstream withdrew as a bug. Neither runs `cleverly`'s pooled update.

**Decision (unchanged from rev 3.1): pin `9996b04`** through new adapters
`lmtp_9996b04_crossfit_adapter.R` and `lmtp_9996b04_policy_adapter.R` (no read of
`regressions$fits`; a structure guard on its `data.table` columns `time`, `fold`, `level`,
`learner`, `risk`, `coef`; `initial_estimate = NA` with the reason recorded in the scenario
metadata) and the shipped `lmtp_sdr_adapter.R` unchanged, in a new image `cleverly-lmtp:9996b04`
(`tests/canonical/lmtp_9996b04/Dockerfile`: the `lmtp_crossfit` Dockerfile with the `9996b04`
archive pinned by sha256, `origami` and `collapse` from the CRAN archive pinned by sha256, an
assertion `packageVersion('lmtp') == '1.5.5'`, and `/opt/cleverly/r-packages.tsv`).
**Declared fallback:** if G0 fails, pin `f04a2b4` (`cleverly-lmtp-crossfit:1.5.4`) with the
shipped adapters and the training-fold label; the declaration commit states it before any run.

Runners: `tests/canonical/long_horizon_categorical_ltmle/run_study.R` (label and rule plans through
the crossfit adapter at one or five folds with the realized Python fold assignment; `mix` and
`mixlast` through the policy adapter, four copies per unit) and
`tests/canonical/long_horizon_sdr/run_study.R` (`lmtp_sdr` through `lmtp_sdr_adapter.R` with the
supplied exact density ratios). Both read the same Python-written per-node probability and ratio
columns as S1, plus the fold column. They generalize the shipped two-node runners
(`categorical_ltmle_runner.R`, `stochastic_categorical_ltmle_runner.R`,
`longitudinal_sdr_runner.R`) from `trt = c("A1","A2")` to `paste0("A", 1:K)`, and the
`time_vary` list to `L2..LK`.

## 3. Driver: reference-only regeneration

Today `--reuse-subject` exists only when no reference runs (`regenerate.py:865-872`), because a
reference reads samples the subject phase writes. X59 adds `--reference-only`:

1. Reuse the committed subject rows, records and failures exactly as `_committed_subject` does,
   with the same manifest-hash checks.
2. Re-draw each replicate from its seed with the study's own `draw_scenario` (no fit), compute the
   R input columns of section 2, and write them in replicate order.
3. **Interleaved chunks (note C).** Python writes chunk `c` (ten replicates at n at most 64,000,
   five above) while R fits chunk `c - 1`, and each chunk is deleted after R checkpoints it. Disk
   in flight stays near two chunks (under 100 MB) instead of the full archive (rev 3.1: 12, 85 and
   73 GB at 1,200 replicates; more at the shipped 3,000 and 2,000). A resumed run re-draws a
   missing chunk from its seeds and checks its sha256 against the per-replicate digest table.
4. The archive keeps one summary row per replicate (seed, n, sha256 of its R input bytes, followers
   per plan and node) and the first eight replicates of each scenario in full, the smoke set.
5. Write the reference rows, the equivalence table and a manifest with the reference hashes.
   Property files and subject rows keep their bytes (round-trip float parsing, as today).

A unit test proves on a small synthetic study that `--reference-only` reproduces byte for byte
the reference rows of a full run at the same seeds, and that subject rows and property files are
unchanged. The interleaving is the one new piece of concurrency; the test also kills the run
between chunks and resumes it.

## 4. Gates and readings, declared before the run

| gate | where | rule |
| --- | --- | --- |
| G0 | local smoke, before the declaration commit | rev 3.1 G0: image builds, version assertion, locators resolve, structure guard, one-fold byte identity of the `9996b04` adapters against the shipped ones on `cleverly-lmtp-crossfit:1.5.4`, both images' package lists agree, five-fold validation-row score zero to `1e-8`. Plus the memory gate below |
| memory (note B) | local smoke | one worker fits one full chunk of the largest-n scenario of each study inside a container run with `--memory` set; the cgroup peak (`memory.peak`) is read, not the R high-water mark. Workers per study = floor(container memory / (1.25 x peak)), declared. The run passes the same `--memory` |
| G-P | S1 `binary_k*` | per replicate, max over r of abs(`cleverly_r - ltmle_r`) at most tau_GP = max(0.01 x RMS(move), 1e-6), for estimands whose RMS move exceeds 1e-4. **Note A:** the move is `cleverly`'s targeted estimate minus `long_horizon_common.untargeted_plugin` on the same replicate, from a 400-replicate Python pilot on the declared seeds, run in the cloud. It is not `estimate - initial_estimate` (that is the first-node step only; its RMS is 1e-6 to 1.9e-3 across S1's estimands). The design test lists excluded estimands. Smoke gate on the eight smoke replicates, primary gate on all |
| G1 | S2 `mix`, `mixlast` (one and five folds); S3 `coin`, `mix` (one and five folds), `taper` where the plan is all-policy | max over r of abs(`cleverly_r - lmtp_r`) at most 1e-6 |
| margins | every other pair | the four legs of `comparison.py` (similarity 0.15 SD, RMSE ratio 1.10, coverage difference -0.025, calibration 0.05). Each pair's design reading (stratified against pooled at one fold; pooled against per-fold update at five folds; projected per-plan TMLE against pooled MSM) is written in the module docstring |

**Declared red-cell reading.** A failed G0 switches to the declared fallback, before any run. A G-P
or G1 failure blocks the registration: diagnose, fix a defect, re-run under a fresh declaration.
A red margins row is diagnosed; if it reads as the declared design difference, it gets an owner
row declared before any re-run; otherwise it is a defect suspect. No tolerance, margin, replicate
count or seed moves after a verdict.

## 5. Replicate count of the comparator (decision for the review and Eric)

The driver pairs R with every primary replicate: 3,000 (S1), 2,000 (S2), 1,200 (S3). The
comparator's claims are parity (G-P, G1) and the margins legs. Two readings:

- **F, full pairing (default; the driver as it is).** Every replicate is paired. Strongest
  per-replicate reach of G-P and G1 over rare paths.
- **S, a declared comparator subset.** R runs on the first R_ref replicates of each scenario, sized
  so that every margins leg passes with probability at least 0.90 under exact equivalence (the
  AGENT-BRIEF calibration rule), computed from the committed paired SDs where a two-node pair
  exists and from the Python rows otherwise. Needs a record field `reference_replicates` and the
  pairing code to read it. G-P and G1 reach shrinks: a defect present on a fraction p of replicates
  is missed with probability (1 - p)^R_ref.

The review judges whether S loses any claim the comparator is there to support. Under the project
rule (best on merits, never cheaper with poorer results) F stays the default unless the review
finds that S gives the same claims; Eric decides with section 7's numbers.

## 6. Registration and docs

Per study: `pending_reference` becomes `reference`, `pending_reason` is cleared, `regenerate.py`
names the real runner and image (S2, S3: the pinned `lmtp` image), the module docstring's
comparator paragraph is rewritten, and the evidence page and validation-grid row label the
claims each gate covers as comparator-backed (`docs/architecture-invariants.md`, Theory and
comparators). `docs/references.md` gains the `9996b04` pin (or records the fallback).
`docs/development/method-benchmarking.md` documents `--reference-only`. X59 leaves
`docs/roadmap.md`. The Dockerfile and `run_*.R` files are LF and enter `reference_sha256`. Prose
ledger per CLAUDE.md.

## 7. Budget

R CPU-h from rev 3.1's unit model (per replicate n x K x plan units; a policy plan 4; five folds
4x; `ltmle` 2 calls per plan in `binary_k*`, 1 in the MSM; per-unit rates 1.44-2.88 S1,
1.85-2.56 S2, 1.63-2.31 S3 per 1,200 replicates), at the shipped scenarios and replicate counts:

| study | units | replicates | R CPU-h (F) |
| --- | ---: | ---: | ---: |
| S1 | 108.8 | 3,000 | 392 to 783 |
| S2 | 673.7 | 2,000 | 2,077 to 2,874 |
| S3 | 726.1 | 1,200 | 1,183 to 1,677 |
| total | | | **3,652 to 5,335**: 9.5 to 13.9 days on 16 cores, 12.7 to 18.5 on 12 |

The two `*_k5_crossfit` scenarios are 725 units, about half. Python in reference-only mode only
draws and writes inputs (no fit), estimated under 1 percent of the R phase; smoke measures it.
Smoke and gates: about 20 CPU-h. These rates are rev 3.1 estimates; the smoke row measures the
per-replicate R time on each scenario and the declaration replaces them.

## 8. Order of work

1. Cloud: plan review (Opus medium), remediation.
2. Cloud: implement section 3 (driver, with its unit tests) and section 2 (runners, adapters,
   Dockerfile, Python input writer). No R in the cloud (CRAN blocked), so R code is checked only
   by `Rscript --version`-free static review and the local smoke.
3. Cloud: the note-A Python pilot (400 replicates per S1 `binary_k*` scenario) for tau_GP.
4. Local queue row A (smoke, about 20 CPU-h): build the image, G0, memory gate, G-P and G1 smoke on
   the eight smoke replicates, per-scenario R timing.
5. Cloud: pre-queue study design review (Opus medium) with the measured numbers; fix findings;
   declaration commit; Eric's go on the budget.
6. Local queue row B: `--reference-only` runs, S1 then S3 then S2, each resumable.
7. Cloud: read the gates, register, docs, PR, merge.

## 9. Open points for the review

1. Section 5, F or S.
2. Whether the G-P tolerance's 1 percent of the move is the right resolution when many S1 moves
   are below 1e-4 (median RMS of the first-node step is 1.7e-5).
3. Whether the S2 crossfit scenario, a different estimator of a shared target read under margins
   only, earns its share of the budget (the two crossfit scenarios are about half of all R units), or whether its margins reading carries no claim the
   one-fold scenarios do not.
4. The Q-bound mapping between `ltmle` 1.3-0 and `cleverly` at K up to 5.

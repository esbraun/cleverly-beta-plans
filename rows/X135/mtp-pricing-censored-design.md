# X135 (2): the `lmtp` comparator of `mtp-pricing-censored` (design, 2026-12-03)

Code: cleverly-tmle branch `claude/project-thread-nybilo` @ f5d8def7:
`tests/studies/mtp_pricing_censored_reference.py` (inputs, mutations, NumPy mirror),
`tests/canonical/lmtp_mtp_censored_adapter.R` (new), `tests/canonical/mtp_pricing_censored/run_study.R`
(new), the record hooks in `tests/studies/canonical_mtp_pricing_censored.py`
(`COMPARATOR_DECLARATION`, `REFERENCE_ENVIRONMENT`, `REFERENCE_METADATA`, `PARITY`,
`reference_sample`), `regenerate.py` (`REFERENCE`, `--reference-only` routing), the manifest's pending
`comparator` block, `provenance-revisions.md`, `tests/unit/test_mtp_pricing_censored_reference.py`.
Sources: `lmtp` 1.5.4 at f04a2b47 read first-hand (`R/tmle.R`, `R/sdr.R`, `R/eif.R`, `R/theta.R`,
`R/Task.R`, `R/Vars.R`, `R/utils.R`, `R/sl.R`, `R/checks.R`, fetched from raw.githubusercontent.com in
the cloud).

## What the record already declares

X77 registered `mtp-pricing-censored` (1,000 replicates, n = 2,400, law P-C: pricing law P at three
nodes with monotone dropout after each price) on Python evidence, with `lmtp` pending. Its docstring
fixes the comparator's claim: `lmtp` reads the per-node joint ratio this package computed (price
ratio times `1{C_t = 1} / P(C_t = 1 | A_t, H_t)`) and the censoring columns, so the paired rows are
exactness witnesses of the censored recursion **given the ratio**, blind to a wrong retention model
(the necessity pairs and exact-law witnesses carry that). The placeholder runner
(`mtp_pricing_runner.R`) knows no censoring column, and the committed run kept no samples.

## Design

- **Reference-only** (X59 machinery, as X91 part A and X7 S3): keep the committed subject rows,
  re-draw each replicate from its seed, run only R.
- **Inputs.** `reference_sample` refits the scenario's own subject (0.1 to 0.6 s) and reads the
  joint ratio off it, because the retention is learned. This departs from the X59 convention that an
  input needs no subject fit; the refit equals the committed fit (fast test: mirror on the refit
  inputs equals `replicates.parquet` to 1e-9; the ratio equals `pairing_columns` to 1e-13 relative).
  Columns: natural `W1, L_t, A_t, C_t, Y` (missing after leaving), `shift__<plan>__<t>` (missing
  exactly where `A_t` is), `ratio__<plan>__<t>`, `design__mutation`.
- **R side.** A new adapter (the two existing ones are hashed by other studies and refuse a missing
  shifted value): `LmtpTask` with `C = C1..C3`, one fold (training = validation), `cf_tmle` or
  `cf_sdr` and `theta_dr` on the supplied ratios, `SL.glm`, `.trim = 1`, `k = Inf`, no
  `cf_density_ratios`. Screens outside any stage: ratio finite and non-negative, zero wherever
  `C_t != 1`, first-node mean within 5 SE of one, shift missing iff `A_t` missing.
- **Why one number.** `lmtp` fits node t on `C_t = 1` and predicts on `C_{t-1} = 1`; history
  `W1, L1, A1, ..., Lt, At`; binomial GLM at the last node and least squares before; TMLE clips
  predictions to [1e-5, 1 - 1e-5] (the subject's `PRIMARY_ALPHA`), fluctuates with weight = cumulative
  ratio; `eif` sums weighted residuals with `na.rm`. A NumPy restatement (`mirror`) of these steps,
  fed only the R columns, matches the committed subject over **all 1,000 replicates**: max |diff|
  1.2e-12 (LTMLE estimate), 1.1e-14 (SE), 4e-16 (SDR).
- **Gate.** G1 (estimate and SE within 1e-6, every paired replicate) on all three estimands of both
  scenarios; `reference_replicates` = 1,000 each. The record's `Margins()` read too, as for any
  reference.
- **Mutations** (`CLEVERLY_X77_MUTATION`, Python side, nodes 2 and 3 only so the first-node screen
  does not stop the smoke): `drop_censoring_factor` (no inverse retention; reading: every
  `std_error` row moves >= 1e-5; mirror minimum over 10 replicates 9.3e-4) and
  `swap_censoring_factors` (nodes 2 and 3 exchange retention; reading: every `ey_regimen` estimate
  moves >= 1e-5; mirror minimum 1.9e-3).

## Cost

Per input: one subject refit (0.1 to 0.6 s, Python, `--jobs`). Per scenario-replicate in R: two plans
x three `SL.glm` node fits (SuperLearner 2-fold) plus the fluctuation, at n = 2,400: expected 1 to 3 s.
2,000 scenario-replicates: about 1 to 2 local CPU-h. Stop rule 10 local CPU-h.

## Open for the design review

1. Is the subject refit inside `reference_sample` acceptable (the ratio is a learned factor the
   record declares the comparator reads), and is the fast test of refit = committed enough?
2. Do the two mutations exercise what G1 claims here (the censoring path given the ratio)? Should
   a risk-set mutation be added (for example, the R side fitting node t on `C_{t-1} = 1`), which
   needs an R-side switch?
3. Anything in `lmtp`'s censoring path the mirror does not reproduce (SuperLearner with one learner,
   `fix_censoring_ind`, `make_folds` with V = 1 overridden by `fold_list`)?
4. Docs: the method-evidence page's comparator paragraph stays accurate until registration; any
   change needed now?

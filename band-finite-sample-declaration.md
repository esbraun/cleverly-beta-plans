# band-finite-sample: declaration of the re-declared `six_regimens` band cell (PR 1)

Status: declaration, 2026-11-11, written before any fresh draw of the declared stream. Plan:
`band-finite-sample-plan.md` rev 2.1, section 7. Code: cleverly-tmle branch
`claude/project-thread-obrtl5` (the declared commit is named in the runner brief). Joint run with
the `X4-finite-sample` re-declaration of the same study (its own declaration, branch
`claude/project-thread-8qp0iz`), merged into this branch before the run.

## What changed in the library

- `simultaneous_bands()`, `median_bands()` and every estimator with a band take
  `band_scale: {"identity", "logit"}` (default `"identity"`, unchanged). Under `"logit"` a bounded
  estimate's band is `f^-1(f(psi) +/- c se f'(psi))` with `f = logit((psi - a)/(b - a))`: the
  logit band for a probability, the `atanh` band for a difference of probabilities.
- `ParameterEstimate.bounds`, from each target's `bounded` declaration (mean or difference) when
  the outcome is binary; the longitudinal levels and contrasts set it the same way.
- A bounded estimate on or outside its range with SE > 0 has no logit band:
  `simultaneous_bands()` raises `CapabilityError` (`INFERENCE_GAP`), and a fit skips its band and
  says why in `summary()`.
- The Mammen multiplier fill draws one uint32 per element against an integer threshold (exact
  moments within 5.2e-10). `multiplier_critical_value` takes `kind` and `n_replicates` as
  required keywords.
- The support key no longer holds `multiplier_kind`; a row lists the band options its cells
  measured (support-registry slice, PR 1 description lists every row that lost `band`).

## The cell

The scale and the multiplier were chosen on the 2,000 registered draws of this cell (the
diagnosis). That choice is disclosed here; the fresh rows replace the old 2,000 in full and are
never pooled with them. Optimism replay: a bootstrap of the best of the 30 scale and
critical-value candidates over the 2,000 draws (2,000 resamples, seed 20261111) gives a mean
optimism of 0.0004 (SD 0.005); the chosen band is not the best-scoring candidate.

| item | value |
| --- | --- |
| law, estimator, n | unchanged: `tests.discrete_law_longitudinal`, `SDR` through `discrete_fit(..., simultaneous=True)` (five folds, so the fit is cross-fitted), n = 2,000, the 11 band estimands |
| seeds | `_seed(JOINT, "six_regimens/band-finite-sample", r)` = `stream_seed(STUDY, "property_sample", "simultaneous_coverage", "six_regimens/band-finite-sample", r)`, constant `BAND_STREAM` |
| fit options | `band_scale="logit"`, `multiplier_kind="mammen"`, `n_multiplier=10_000`, `random_state=0` (`BAND_OPTIONS`) |
| replicates | R = 13,600 (`BAND_REPLICATES`), the smallest multiple of 400 at which the arm-pooled predictive rule gives family pass at least 0.95 (plan section 7) |
| a refused band | counts as not covered: band row `estimate = critical + 1.0`, `std_error = critical`, `covered = 0`. Not a failed replicate |

Cells on the same fits (`scale_coverage_rows`):

| cell | role | rule |
| --- | --- | --- |
| `six_regimens__simultaneous_band` | positive | 99% exact joint-coverage interval inside (0.92, 0.98), unchanged |
| `six_regimens__pointwise_joint_control` | control | 99% upper endpoint below 0.95, unchanged |
| `six_regimens__identity_scale_control` | `scale_control` | the identity band at the band's own critical value (the harness asserts equal critical values). Passes when the 99% lower bound of the paired coverage gain of the band over it, `coverage_gain_interval` with seed `stream_seed(STUDY, "simultaneous_coverage", "six_regimens/scale_gain")`, is at least 1e-4 |
| `six_regimens__shipped_band_reporting` | diagnostic, no verdict | identity, Rademacher, 2,000 draws |
| `six_regimens__rademacher_band_reporting` | diagnostic, no verdict | logit, Rademacher, 10,000 draws |
| `six_regimens__refused_band` | diagnostic, no verdict | `estimate` and `covered` the refusal indicator of the positive band, `std_error` its critical value |

Every band and control row records the max-t statistic on the scale of its own intervals and
asserts `covered == (estimate <= std_error)` before it returns (tolerance 1e-9 relative at a tie).
The failure accounting adds clause `S7s` (aligned fill: a lost band replicate uncovered, a lost
identity-control replicate covered) for the scale control.

**Gain clause.** At R = 13,600 the floor 1e-4 is 1.4 replicates, and the bootstrap means move in
steps of 1/13,600, so the clause needs a lower bound of at least 2 net replicates. It detects a null transform, which gains exactly
0 on every replicate. It is not the coverage gate and claims no size of gain. Rev 1's 0.002 floor
was a planning value never declared; with it the clause would pass with about 0.977 and the
family with about 0.93.

**Publication.** The study stays `reporting`. This cell's family is declared gated for PR 1: PR 1
merges only when the band and its two controls pass. The multiplier kind is not gated (plan 3.5,
review M6); the Rademacher reporting row shows the difference on fresh draws.

## Route: one complete Python rerun (deviation from plan section 7)

The plan named a targeted record (this cell new, every other cell inherited). This declaration
uses a complete Python rerun instead: `python tests/canonical/longitudinal_sdr/regenerate.py
--skip-reference`, which refits every Python cell and reuses the committed `lmtp` reference rows.
Reasons: the `X4-finite-sample` re-declaration adds cells to the same study in the same run, so a
targeted record would have to splice two selections; `method-benchmarking.md` allows a complete
rerun in place of a targeted record; and the cells the two declarations do not touch become a
replay witness.

**Replay witness, declared.** Every property row of a cell neither declaration changes, and every
primary replicate row, must equal the committed row at `3fa0ff10` (manifest commit `1510e6ff`) to
1e-9 absolute on each numeric column, with identical `covered`, `rejected` and verdict columns.
The cells that change are the six above and those the `X4-finite-sample` declaration names. A
difference beyond the tolerance stops the run's registration and is reported, not committed. The
comparison is scripted (`replay_witness.py` in the runner brief).
Cost: about 12 CPU-h for the existing cells plus about 2.1 CPU-h for this cell (0.55 s a
replicate measured on the branch), plus the X4 cells.

A fit that raises stops the run as it did before (for example a band estimand under a
constant-node status, which makes the harness's identity band refuse); the runner reports it and
nothing is registered. A logit band refused for an out-of-range level is not a raise: the fit skips
it and the harness counts it.

The SDR band option on support row `G23.cross_fitted` is supported only at 10,000 draws or more
(`BAND_OPTION_DRAWS`), the count the cell measures.

## Smoke (before the declared run, on its own stream)

20 band replicates on the stream `"six_regimens/band-finite-sample-smoke"`, never the declared
stream, in one process (the stream is set on the module, which worker processes would not see), merged with the committed rows of the other families and summarized by
`summarize_properties` and the failure-accounting differential. Pass: the six cells appear, the
summary handles the sentinel and the refused cell, the run-time assertions hold, the differential
is empty. Report the refused count, any `ParameterSpaceWarning`, and timings.

## Plan corrections found in implementation

- The band cell's fits are cross-fitted (`n_folds=5`), so the cell maps to support row
  `G23.cross_fitted`, not `G23.in_sample`. `G23.in_sample` stops licensing `band`; the
  `("mammen", "logit")` option and the shipped-band shortfall live on `G23.cross_fitted`. Sections
  4.1 and 4.4 read `G23.cross_fitted` in place of `G23.in_sample`.
- The shipped SDR band is "supported with a stated limit" today, not experimental (plan 4.4 said
  experimental). After the run its shortfall sentence reads the fresh
  `six_regimens__shipped_band_reporting` coverage, and it turns experimental by the 4.4 rule.

## After the run

Read the six rows; if the band family passes, `G23.cross_fitted` keeps `("mammen", "logit")`
supported, the shipped band's shortfall is filled from the reporting row, `six_regimens` leaves
the red-cell ledger and `test_band_shortfall_reading.py`, and PR 1 opens. If it fails, plan
section 10 applies: publish red under `reporting` with the owner row, no rerun.

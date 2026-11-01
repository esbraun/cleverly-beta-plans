# X59 implementation notes (not committed)

Branch `claude/project-thread-70tw4k` in /home/user/cleverly-tmle. Plan: X59-plan.md rev 2.1.

## Commits

| sha | what |
| --- | --- |
| d18ba1a1 | driver `--reference-only`, `--reference-prefix`, `--reference-jobs`; `reference_replicates`; `parity.py` (G-P, G-C, G1, witness, sizing, worker count); unit tests |
| 2b367fbc | `tests/studies/long_horizon_reference.py`: every R input from seeds; study-module hooks (REFERENCE_SCENARIOS, COMPARATOR_DECLARATION, REFERENCE_TIERS, PARITY, reference_sample); builder tests |
| 48bff271 | R: `ltmle_horizon_adapter.R`, the 3 run_study.R, `lmtp_9996b04_{crossfit,policy}_adapter.R`, `lmtp_horizon_learners.R`, `long_horizon_lmtp_adapter.R`, `lmtp_9996b04/{Dockerfile,g0.R}`; `x59_smoke.py`; `parity.smoke_declaration` |
| 337672d1 | the two section 5 parity records, runners, regenerate dirs, tests |
| 8fa27f7e | method-benchmarking.md section; `x59_smoke subject-mutation` (skip_update at node K, LTMLE only); refreshed declared digests |

## Deviations from the plan, with reasons

1. **Learner (B3).** The plan named one `lmtp_quasibinomial_learner.R` (pooled). cleverly fits each
   node on the plan's followers with W, L numeric plus arm dummies only at policy nodes; lmtp pools
   all observed rows with A1..At. They agree only for plans stochastic at every node (mix, coin).
   `lmtp_horizon_learners.R` therefore states cleverly's regression: followers read from the
   supplied ratios (cumulative ratio > 0), node read from the A columns in the history, design
   from `horizon_state`. `SL.horizon.quasibinomial` (S2), `SL.horizon.sdr` (S3: IRLS at K,
   least squares before), `SL.horizon.pooled` (declared fallback; S3 fallback is `SL.glm`),
   selected by `CLEVERLY_X59_LEARNER=stratified|pooled`. Margins stay descriptive regardless.
2. **9996b04 fits.** Learner objects carry `summary.lmtp_horizon_glm` returning a data.table,
   because 9996b04 tmle.R stores `summary(fit, time, fold)`. Columns time, fold, learner, risk,
   coef, rows: an assumption, checked only by G0's structure guard (`is.data.table`, nrow > 0).
3. **M2 mutations.** Declared as inputs: `gform_node2` (S1 gA2 x1.05, capped 1-1e-6; S2/S3
   node-2 ratio /1.05) and `qform_node_k` (drop W from the node-K regression; S1 via Qform,
   S2/S3 in the learner). The plan's "drop the node-K fluctuation" is not offered by ltmle or
   lmtp without editing the package; dropping W at node K is a nonzero witness on every
   estimand. The cleverly-side mutation is `skip_update({K})` from `long_horizon_mutations.py`
   (`x59_smoke subject-mutation`), LTMLE scenarios only: SDR has no fluctuation and its G1 cells
   (mix, coin) are followed by every observed unit, so no follower-mask mutation moves them.
   Fast test: on a committed binary_k3 row it moves G-P by 0.0175.
4. **Paired role is record-wide**, so all three primary records and both parity records are
   `paired_role="descriptive"`; the exact claims live in `parity.csv`.
5. **Smoke tolerance.** A `--reference-prefix` run writes its parity table under
   `parity.smoke_declaration` (undeclared tolerances at the 1e-6 floor), so maxima are on disk
   before tau is declared. Verdicts of that table are not read.
6. **Pending manifests.** The new runners source files the committed pending manifests did not
   list, which `test_every_file_a_runner_sources_is_hashed_by_its_own_manifest` refuses. I updated
   only `comparator.declared_sources_sha256` of the three pending manifests (ungated digests,
   described in tests/canonical/provenance-revisions.md "Runners that a pending study names").
   Rows, property files and artifact hashes untouched. Script: /tmp/claude-0/declare_sources.py.
7. **Q-bound stop is fatal** (outside study_stage) on both sides, as the plan says "a bind is a
   design defect". For the small-n parity records this could stop a run rather than record a
   failure; the smoke will show whether it binds at n = 4,000 / 8,000.
8. **G-C for S1 only.** lmtp exposes no gcomp; S2/S3 publish `initial_estimate = NA` for the
   9996b04 tmle adapters (plan), SDR publishes the shipped adapter's initial.
9. **Parity records** are pending records with COMPARATOR_DECLARATION and an empty properties
   module; subject first (`regenerate.py`), then `--reference-only`. A real 500-replicate subject
   run writes a header-less `properties.csv` (summary of an empty phase); check before committing.
10. **identity gate** lives in `x59_smoke.py` (`identity_report`), and a 1-replicate version runs in
    the fast tier (`tests/unit/test_x59_smoke.py`) for binary_k3, sdr_binary_k3,
    categorical_k5_switch: all pass at 1e-12.

## Smoke commands (local queue row A)

```
docker build -t cleverly-lmtp:9996b04 tests/canonical/lmtp_9996b04   # fails until the 4 TODO sha256 are filled
python -m tests.canonical.x59_smoke g0 --out runs/x59/g0              # PASS: score <= 1e-8, 4 byte identities, 3 learners <= 1e-8
python -m tests.canonical.x59_smoke identity {ltmle,categorical,sdr}  # PASS: max diff <= 1e-12, folds and ratios match
python -m tests.canonical.x59_smoke run {ltmle,categorical,sdr,ltmle-parity,lmtp-parity} --out runs/x59/<s>
      # prints smoke maxima, M1 tolerances, witness reach; PASS if G1 <= 1e-6; writes declared-tolerances.json
python -m tests.canonical.x59_smoke mutations <s> --out runs/x59/<s>  # PASS if every mutation moves a gate >= 10 tau
python -m tests.canonical.x59_smoke subject-mutation <s> --out runs/x59/<s>  # PASS if skip_update(K) moves G-P/G1 >= 10 tau
python -m tests.canonical.x59_smoke memory <s> --container-mb <MB>    # prints per-worker peak and w
python -m tests.canonical.x59_smoke timing <s> --out runs/x59/timing  # writes timing-<s>.csv (CPU-h per replicate)
python -m tests.canonical.x59_smoke sizing --timings runs/x59/timing --workers <w> --tier1 <h> --tier3 <h>
```

## Checks run

ruff format/check whole tree clean; mypy clean on touched files; targeted tests: test_x59_* (5 files), registry, failure accounting, manifest configuration, runner parity, line endings, comparator pending, study provenance, canonical regenerate/resume, method_evidence -k long_horizon (185 passed), documentation prose and links. `python -m tests.prose --update`: 9 findings, 0 undecided, ledger unchanged. `nox -s docs`: fails only on intersphinx inventories (network blocked); no warning from a docs page.

## Open items

- Fill the 4 TODO-at-first-build values in `tests/canonical/lmtp_9996b04/Dockerfile` (lmtp
  tarball sha256 and full commit, origami 1.0.7, collapse 2.0.19; confirm both versions).
- No R was run anywhere (R absent, CRAN and the lmtp GitHub repo blocked). Every R file is
  read-checked only. Unverified internals: lmtp passes the user id column values to
  `run_ensemble`'s `id`; `fit$fit$Q` exists for `gcomp = TRUE`; ltmle emits no unexpected warning
  for `gcomp = TRUE` (the warning policy would stop the run); lmtp SDR before the horizon does not
  clip the gaussian learner's prediction.
- Logit-MSM `ltmleMSM` cell: not added; needs a source audit of ltmle 1.3-0 `ltmleMSM` (not
  available here).
- No cleverly-side mutation for SDR scenarios (see deviation 3).
- Memory probe reads the driver's calibration file; a `--memory` container limit is not set by the
  smoke (set it through the driver's docker options if needed).
- Declaration commit: tau_P and tau_C from smoke maxima, `reference_replicates` from the sizing
  rule, then registration (not done here, per brief).
- `test_x59_parity.py::test_the_committed_parity_table...` is vacuous until a study commits
  parity.csv.
- The policy adapter's zero-pattern screen is tautological (supplied ratios against themselves);
  only the first-node mean screen bites.

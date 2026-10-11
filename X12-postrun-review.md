# X12 post-run review (2026-10-07)

Scope: `agent/beta-x12` at `56e57960` (PR #269), commits since `c89e6e4c`. Read under the
RED-CELL RULE CHANGE of 2026-10-07. No repo file was edited. Probes (not committed) live beside
this file: `_x12_postrun_bins_probe.py`, `_x12_postrun_categorical_probe.py`,
`_x12_postrun_halve_probe.py` (+ `.log`), `_x12_postrun_relabel_probe.py`.

## Verdict

Science is sound: no algorithm defect found in either red reading. Two things must change before
merge: the CI-breaking CRLF runner hashes (H1), and the S2 cross-fit pair's reading, which
misstates why it is red (H2). H2 is better fixed than reported (see below). The rest is medium/low.

## Findings

### H1. Both MTP manifests record CRLF hashes of their R runners; CI (Linux, LF) will fail
- `git ls-files --eol`: `tests/canonical/policy_point_mtp_runner.R` and
  `tests/canonical/longitudinal_mtp_runner.R` are `i/lf w/crlf` (attr `eol=lf`), so the
  Windows worktree bytes are CRLF. The manifests' `reference_sha256` record the CRLF hashes
  (`e2553423...`, `8df2968f...`); the LF blobs hash to `7a362b80...` and `0361795c...`.
- `tests/unit/test_method_evidence.py::test_the_manifest_hashes_every_published_result` gates
  reference hashes against `read_bytes()`. It passes locally (CRLF) and must fail on CI for
  `policy-point-mtp` and `longitudinal-mtp` (no ledger row). CI tests were still pending at review.
- 60 other tracked files are also CRLF in this worktree (src, tests, docs; edit scripts wrote
  `\r\n`). The Python `study_module_sha256` entries are CRLF hashes too (ungated), while the three
  rows added in 7fb6aa17 record LF blob hashes (e.g. `tests/longitudinal_mtp.py` 4a6db7f2 LF vs
  db151664 worktree). One manifest now mixes both conventions.
- Fix (cheap, honest): delete and re-checkout the CRLF files so the worktree is LF, then add two
  rows to `tests/canonical/provenance-revisions.md` (runner, recorded CRLF digest -> LF digest,
  "result-neutral: line endings only; R parses CRLF and LF identically; blob unchanged since run
  commit dc269d3e"). Do not edit the manifest digests. A re-run is the alternative (~85 min).

### H2. S2 `crossfit_overfitting`: the reading is wrong, and the red is a design defect
Committed rows: positive SE ratio 1.167 [1.146, 1.188], coverage 0.977 (passes its own rule);
control SE ratio 0.741 [0.728, **0.754**] vs ceiling 0.75; **paired coverage gain
[0.116, 0.136] vs floor 0.15**.
- The joint clause fails on the gain as well as on the control. The gain misses at its point
  estimate (0.126), so no budget would pass it. Yet the roadmap row, the page (line 183), the
  study docstring and `test_the_in_sample_control_sits_at_its_ceiling` all read it as "control
  near its ceiling ... at this law and budget". None states the gain failure.
- Cause, structural: `continuous_learners("overfit_*")` keeps the **oracle** dose hazard, so only
  the outcome regressions overfit. With an exact ratio the in-sample fit stays nearly unbiased
  (bias -0.0016) and its SE understatement is bounded by the plug-in share. That gives 0.741, where
  every sibling pair that also learns g reads 0.27 to 0.49 (lmtp_ltmle 0.353, policy_ltmle 0.275,
  survival 0.404, msm 0.388, categorical 0.271). The cross-fitted arm is conservative (1.167)
  because fully grown out-of-fold trees are inconsistent and inflate the IC variance.
- Run 1 already showed this control at 0.745/0.759. The fresh declaration 1b409b1c re-measured
  other control limits but not this one. By the F1 sizing lesson a control must reach its ceiling
  pre-declaration, so this is a design-sizing defect, not finite-sample.
- Recommendation (rule-compliant, not gaming): fix under a fresh S2 declaration. Learn the dose
  mechanism with the same overfit learner in **both** arms (pooled-hazard density or classifier
  ratio with a fully grown tree), as the sibling pairs do. Keep law, seeds, budget and margins
  (0.75, 0.85, 0.15, 1.2). Record a pre-run paired probe (>= 200 draws) of both SE ratios and
  the gain before the declaration commit. The positive arm's task becomes strictly harder (it
  must also survive a learned, cross-fitted ratio), so this replaces an oracle rather than
  substituting one. If the positive then fails, publish it.
- Minimum if the S2 re-run is declined: correct the reading everywhere (roadmap row, page line
  183 + limits row, study docstring, reading test asserting `coverage_gain_ci_upper < 0.15`).
  Call it "insufficient discrimination by design (oracle ratio)", not "near ceiling at this budget".
- Procedural: the pre-repeat routing commit dc269d3e owned only `in_sample_control`.
  `cross_fitted_mtp_ltmle` (property_passed False) was added to the owner in 7fb6aa17, after the
  repeat. The declarer read `passed`, not `property_passed`. The repeat is byte-identical, so only
  the ledger is affected, but the history should say so.

### M1. The growing default makes large-n fits memory-infeasible (n^(5/3))
Default learners keep the indicator block: about n(K+1)/2 records x (p+K) columns x 8 B.
| n | K default | design (approx.) | old K=20 |
| ---: | ---: | ---: | ---: |
| 100k | 93 | 3.5 GB | 0.17 GB |
| 300k | 134 | 22 GB | 0.5 GB |
| 1M | 200 | 162 GB | 1.8 GB |
`bin_design="index"` is an undocumented opt-in for oracles only. A user fit that ran at n=300k
before ebe8e62e now OOMs, with no guard or disclosure (the brief's own X12 OOM trap). Fix: cap
the default, or refuse/warn with the estimated bytes, and disclose in the bin-count paragraphs.

### M2. Nothing tests the default rule through the package
- `test_an_explicit_count_is_honoured` checks the default at n=400, where the rule gives 20, the
  old default. A mutation `if n_bins is None: n_bins = 20` in `fit_conditional_density` passes
  every test. The tail witness and its mutation call `default_density_bins` and `bin_edges`
  directly and never reach `fit_conditional_density`, `TMLE` or `LTMLE`. This is a blind witness
  by CLAUDE.md's rule.
- Wiring is correct today: the probe gives 26 bins at n=2,000 (rule 26). By inspection, TMLE and
  LTMLE forward `None`. Add one n>=1,001 assertion through `fit_conditional_density` and one
  through an LTMLE/TMLE fit's density diagnostics (`n_bins`).

### M3. S1 halve calibration (SE ratio 1.0429): chance, not a defect, and not "finite-sample"
- A fresh-seed diagnostic ran the identical fit (`study.fit`, halve pair, both_correct, n=2,000)
  for 2,000 draws on seeds the study never reads (`_x12_postrun_halve_probe.log`, 70 s). It gave
  SE ratio **0.981 [0.944, 1.020]**, empirical/bound 1.021, reported/bound 1.0018, coverage
  0.947 and bias -1.6e-5. The registered 1.0429 (empirical/bound 0.9606) is a Monte-Carlo
  excursion: about z=2.5, one-sided p of about 0.005 under the predicted 0.9998. Reporting is
  the right route. No defect.
- The reading is mislabelled. "finite-sample limit" and "a limit of its budget" imply a size
  effect, or that more replications would pass. Neither was shown, and the second invites buying
  replications. Relabel as a Monte-Carlo excursion, and cite a declared diagnostic like the one
  above, recorded as a diagnostic that cannot flip the verdict. The test's 0.03-0.10 check is the
  prior false-fail probability, not evidence about this draw. The closing condition "a re-declared
  cell ... passes" is a redraw. State it as a re-declared cell whose budget is fixed before the
  run and no larger than 2,000, or keep the owner open.
- `HALVE_SE_RATIO` is a pinned literal. It is not read from `properties.csv`, unlike S2's reading
  tests, so it can drift silently.

### M4. Stale "run pending" statements in reader docs
`point-treatment-tmle.md:791` ("its run is pending"), `longitudinal-tmle.md:399` (same), and
`scope-and-refusals.md:416` ("declared and not yet run"). Both studies ran and are recorded.

### L1. replay_committed changes: honest, slightly weaker than they could be
- Measured against origin/main (`_x12_postrun_relabel_probe.py`): worst column-scaled diff
  4.7e-13 (equivalence). Per-element relative reaches 4.5e-5 only on near-zero derived columns
  (`se_ratio_difference`), so column scaling is justified. The check passes at 1e-12 and fails
  (49 diffs, ULP-level) at 0. Missing-text equality is benign (NA vs nan).
- RESAMPLED: the bootstrap streams hash the estimand label, so a rename must redraw them. The
  bounds moved by up to 6% (calibration_excess_upper) and every verdict column stayed equal. The
  check does not weaken any claim. It does stop verifying those columns, though: a change to the
  bootstrap code would pass unnoticed. Stronger: recompute the RESAMPLED columns from the new rows
  under the old label's seed and require equality.
- Latent hole: `scale = nanmax(|a|,|b|)` is `inf` when a column holds an inf, and every finite
  difference then passes. No shift-policies column holds inf today. Use the finite maximum.
- Committed with the regeneration it judged (603ccf69) and a CLI only, with no unit test.

### L2. S2 categorical cell: reading holds; one wording fix
The probe (`_x12_postrun_categorical_probe.py`) gives reported/bound of the declared fit at
1.01-1.19 (n=2,000), 1.02 (20k) and 0.99-1.01 (80k). |psi_declared - psi_saturated| x sqrt(n)
is below 2e-9: the saturated mechanism makes the declared fit equal the saturated one. The cell
is finite-sample, as read. The page still says "both nuisances are correctly specified", but the
outcome GLM is logit-linear on a linear-probability law. Say so, and say why the estimate is
unaffected.

### L3. Small doc and claim accuracy
- The ModelSpec docstring and references.md say a growing count makes the density "consistent".
  A growing count is necessary, not sufficient, because the hazard learner must also be
  consistent.
- longitudinal-tmle.md says the error "halves each time the count doubles". That is true of the
  tail error in the witness, but the table beside it shows the IC excess falling 0.62 -> 0.14 ->
  0.04. Name the quantity.
- `cleverly_worktree_clean: false` in all three manifests is the known harness gap
  (`declared_run.py`). These studies do not use the declared-run form. Note it in the PR body.

## Verified correct
- Density fix: rule `max(20, ceil(2 n^(1/3)))` (n<=1000 -> 20, 8000 -> 40). n is the masked
  fitting rows (`fit_mask`), edges are on the full sample, an explicit count passes through
  unchanged, and `None` is accepted by TMLE, LTMLE, ModelSpec and fit_nuisances. Ties still drop
  bins rather than raise.
- No registered study, diagnostic, notebook cell or doc number uses the default count. Studies,
  RM18, the notebook (`density_bins=40`) and the user guide all pass explicit counts. The default
  change moves no committed artifact. The notebook re-executes under `--check`.
- Order: declaration 1b409b1c 12:07:34 -> S1 fresh run 12:07:47 -> S1 routing 24d960b7 12:22:18
  -> S2 fresh run 12:22:25 (at 24d960b7; S1-only diff) -> S2 routing dc269d3e 13:32:25 -> both
  repeats from 13:32:34 at dc269d3e -> record 7fb6aa17. Routing preceded every repeat.
- Repeats: all six artifacts of each study are byte-identical between the fresh-run copies and
  the committed blobs, and are LF. The manifests differ only in policy, commit and module hashes,
  as expected.
- The RM18 rerun ran at a clean pushed 0df91b92 (`run.log`). The reading is unchanged. The bound
  moved 0.065856 -> 0.064762 by the label reseed.
- The oracle bins growing as n^(2/3) and the index-only design are a legitimate fix under the
  rule: a fixed-count "correct" oracle measured binning, not targeting. The disclosure that the
  default estimated density is untested is present on both pages.

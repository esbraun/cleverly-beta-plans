# X8 post-run review (commits db387d2e..cf20f3f2, PR #263)

Reviewer: read-only. Nothing edited or committed in the worktree. Tests: see the end.

## Verdict

The run handling is sound. Policies were declared before the re-runs, every re-run reproduces
its refused run byte for byte, the artifacts are LF and match their manifests, and S2 lost no
replicate. Before merge, fix two things:

- **Merge conflict.** PR #263 is CONFLICTING/DIRTY against main, so no CI ran.
- **Overstated readings.** Two red-cell readings are worded more strongly than their rows
  support. One is `X8-drtmle-one-sided-bias`. The other is the v2 cell of
  `X8-logit-small-stratum`. These are wording problems, not defects.

## 1. Merge order with main (BLOCKING for merge)

- Main moved on after X8 merged 3d40d123. Main now has 9f94ec28, d964ce76, fbd84ced and the
  merges #261/#262. 3d40d123 is an ancestor of main. 1cc41035 is not on main, which is fine.
- `git merge-tree HEAD origin/main` shows conflicts only in `docs/roadmap.md`. There are two
  hunks:
  1. The red-cell owner intro paragraphs. Main's fbd84ced moved and rewrote the
     `composite-high-arm` paragraph after `F4-calibration-draws`. X8 appended its own paragraph.
     To resolve, keep main's paragraph and then the X8 paragraph.
  2. The owner table. Main rewrote the `composite-high-arm` row, adding the reading-test link and
     an efficiency-bound sentence. Take main's row, then keep the four X8 rows.
- These files auto-merged: red_cells.py, red-cells.md ("Five study modules"), method-evidence
  index.md, and the F21 sentence. The F21 sentence takes main's wording ("A cross-fitted `DRTMLE`
  fit with `delta=`, and any cross-fitted fit with a missing treatment"), which is correct.
- After the merge, re-run these:
  - `python -m tests.studies.evidence.document` for the ledger.
  - `test_composite_high_arm_reading.py` and `test_mar_attributable_method_study.py` (new on
    main).
  - `test_method_evidence` and the prose ledger.

## 2. Git order and the red-cell route

| study | declaration before first run | first run | route commit | re-run | byte check (scratch vs committed) |
| --- | --- | --- | --- | --- | --- |
| S1 `canonical-stratified-incremental-msm` | db387d2e module: `gated`, plus the reporting route stated in the docstring | a1b01d5f, refused (2 calibration cells) | 003448e7 `reporting` + owner + diagnostic + reading test | ecb9654b at 003448e7 | all 5 data artifacts identical to `_x8_runs/s1_gated_attempt`. properties.csv at ecb9654b is identical to the gated properties |
| S1b `canonical-stratified-msm-identity` | db387d2e module: `gated` only, **no route in the repo** | ecb9654b, refused (1 calibration + 1 paired) | d92f7a21 `reporting` + owner + reading test | 70005d5b at d92f7a21 | all 6 data artifacts identical to `s1b_gated_attempt` (properties.csv too) |
| S2 `canonical-stratified-drtmle` | `reporting` declared in the module before any run | 70005d5b, published f4195364 | 51c9a6ea diagnosis + 2 study fixes | 951f1dbd at 1b907b94 | primary artifacts identical. Per-cell diff of property-replicates: only the 4 `*__both_correct` robustness cells moved, and all 4 pass before and after |
| S1 republish | | | 51c9a6ea (efficiency bounds removed from shared verdicts) | 1b907b94 at 51c9a6ea | properties.csv equals the gated run minus the 6 efficiency columns. Every other column is equal. EFFICIENCY_RATIO_BAND was None, so no verdict moved |

**The S1b route is legitimate**, with one note on the record:
- The repo module declared only `gated` and had no red route in the repo. The route was declared
  before any run in `X8-plan.md`, under "Red-cell policy, declared before any run", item 3: "a
  finite-sample reading with no defect in a gated study: commit `reporting` first, re-run once
  with the same seeds...". That item covers every gated X8 study.
- The route is also the project's only admissible one, with precedents F4-calibration-draws and
  composite-high-arm.
- The move to reporting was committed before the re-run. The manifest records `reporting`. The
  re-run is byte-identical, so nothing was tuned, and the red cells are published, not passed.
- The repo record is thinner than S1's, whose docstring carried the route. Optional: add one
  sentence to the S1b docstring saying the route was declared in the plan, the same as S1's.
  This is not blocking.

The two study fixes are legitimate:
- They are forced by a test (test_method_evidence forbids shared streams) or by a declaration
  (`calibration_efficiency_ratio=False`).
- They were committed before their re-runs.
- They moved only cells that were green before and after.

## 3. Artifacts, manifests, provenance

- `git ls-files --eol`: every file under the three canonical directories and the two diagnostic
  directories is `i/lf`.
- Every committed artifact hash equals its scratch run copy, including manifest.json and run.log.
- Manifests: the commit equals the run HEAD (51c9a6ea, d92f7a21, 1b907b94). The upstream is
  equal, `cleverly_worktree_clean: true`, every thread variable is 1, and the policy is
  `reporting` in all three.
- The study module files at HEAD hash-equal the files at each recorded run commit. No
  result-neutral edit followed a run, so no provenance-revisions entry is needed.

## 4. S2 re-run and the OOM episode

- The run took 11,385 s of wall time on 16 jobs and exited 0.
- `failed_replicates` is 0 on all 41,600 property rows. Every cell has its declared count (2,000
  or 800). Each implementation has 7,200 primary rows.
- The primary artifacts are byte-identical to the first S2 run. A lost or re-seeded worker would
  have broken that, so **there was no worker loss**.

## 5. Diagnoses

### 5a. X8-logit-small-stratum (MEDIUM: misstatement)

The v2 cell is described as a near-miss in three places:
- the roadmap owner row: "The SE-ratio intervals end at 0.927 and 0.939 against a floor of 0.93";
- `stratified-incremental-msm.md` line 272, with the same wording;
- the 003448e7 commit message.

It is not a near-miss. `logit_v2_a__correctly_specified` has an SE-ratio interval of
**0.782 to 0.939**, with a point estimate of 0.862. The failing end is the lower one, 0.782. The
study docstring states it correctly. Reword the row and the page, for example: "lower ends 0.927
and 0.782, SE ratio 0.967 and 0.862".

The diagnosis itself is credible. The subset arm reproduces `fit_msm`'s configuration (logistic
C=1e6, in-sample, max_iter 100, tol 1e-10). Notes:
- Pooled 0.867 vs subset 0.896 is about 1.3 SE apart on unpaired draws, so "alike" is fair. The
  stratified fit is not shown to be equal to the subset fit at n_s≈400.
- The diagnostic covers stratum 2 only. `logit_v1_a` (stratum 1, about 600 rows, interval 0.927 to
  1.010) is undiagnosed. It is a plausible chance near-miss, and the owner text should say the
  diagnostic reads stratum 2.
- The S1 property run printed 3 targeting ConvergenceWarnings (relative score 5e-4,
  separation/singular Hessian). The replicate rows carry no convergence flag, so they cannot be
  attributed to cells. Low priority: confirm none sits in a logit_v2 replicate.

### 5b. X8-identity-small-stratum (credible)

The reading test rebuilds every quoted number: 0.964, 0.983/0.985, 1.022, 6e-6, 0.0523, and
inconclusive. One nit: "because it fits a Gaussian `Lrnr_glm`" is an attribution that nothing
tests. "Consistent with the declared nuisance difference" is accurate.

### 5c. X8-drtmle-one-sided-bias (MEDIUM: overclaims; no defect)

These numbers come from my own reading of `tests/diagnostics/x8_drtmle_treatment_correct/`
(400 draws; contraction 200 draws). Arms: C = stratified, S = unstratified subset, R = R drtmle on
the same arrays, M = unstratified marginal.

| quantity | value |
| --- | --- |
| paired C−R, ate[V=0] | +0.0022 (SE 0.0011, z≈1.9) |
| paired C−R, ate[V=1] | +0.0003 |
| **paired C−R, ate[V=2]** | **+0.0080 (SE 0.0018, z≈4.5)**: R's bias is 0.0157 vs the package's 0.0237 |
| paired C−S, ate[V=1] | −0.0057 (SE 0.0013, z≈4.3) |
| marginal C bias/spread | 0.56 (99% CI ≈0.43–0.69) at n=2,000; 0.43 (99% CI ≈0.25–0.61) at n=8,000 |
| ate[V=2] C bias | 0.0237 → 0.0108 (2.2x for 4x n, about the root-n rate) |
| M (unstratified marginal) bias | 0.0029 → 0.0031 (no contraction) |

What this means for the text:
- "Carry the same positive bias" is too strong. In stratum 2 the package's bias is significantly
  larger than R's on identical arrays, and the stratified and subset fits differ in V=1. In
  RM18's own vocabulary the reading is `shared` in V=0/V=1 and `mixed` in V=2.
- "Falls faster than its spread" rests on point estimates whose CIs overlap. Stratum 2 shows no
  measurable fall in standardized bias. The labels `finite-sample, contracting` are not
  established.
- C == S in V=2 (diff 2e-5), so the excess is the shipped DRTMLE's behaviour at n≈400, not the
  stratification. The owner and the no-defect conclusion stand.
- Reword the roadmap row and `stratified-dr-tmle.md` lines 109–118:
  - say the bias is shared in direction and mostly in size;
  - name the V=2 package-vs-R gap;
  - drop "faster than its spread", or state it as a point reading with its CI.
- The reading test asserts only `min(arm bias) > 0.009` and point biases. Optionally add the
  paired C−R V=2 difference so the gap is recorded.

### 5d. X8-drtmle-small-stratum (credible)

The reading test rebuilds 0.900/0.8925, 0.985/0.973 and 0.9294, and the bias is shared with R.
For the record: `v2_ate__correctly_specified` has an empirical efficiency ratio of 1.080 (CI 1.035
to 1.124). This does not gate, because the verdict fails only when the lower end exceeds 1.10.

## 6. Owners are red-cell owners, not beta gates

Main's roadmap paragraph says each owner "is a standing record of a reading" and that "neither
gates the beta release", the same as the RM18/F4/composite owners. All four are in
`red_cells.CLAIMS` and the red-cells ledger. OK.

## 7. Method pages, grid, evidence

- All three pages render from the committed artifacts (cf20f3f2), and the counts in the grid
  match.
- The S2 page states the stop-rule difference and that the marginal is unpaired.
- The identity grid row now names sl3 `0e8f236`.
- The page issues are 5a and 5c only.

## 8. Roadmap

- The X8 section is gone, and no `#x8-` links remain in docs/src/tests.
- X28 is present (priority row 3.7 and section line 750).
- The F21/F5 edits came in with the F20/X23 merge. The F21 sentence is replaced by main's on
  merge.
- The 4 X8 owner rows are present.

## 9. The "efficien"/"coefficient" matcher

- `(?<!co)efficien` is a strict narrowing: the only text it stops counting is "coefficient(s)".
- It has two call sites: the grid claim and the generated tables. There are no other `"efficien"`
  substring gates in tests/ or src/.
- It has a witness test (positive and negative).
- The two MSM grid rows that passed only through "coefficient" now name the exact-EIF efficiency
  comparison that their committed properties carry. The gate is stronger, not weaker.

## Tests run (-n 4)

See the appended line below.
- `pytest -n 4` of test_band_shortfall_reading, test_method_evidence and test_study_provenance at
  cf20f3f2 gave 2680 passed and 215 skipped (28 min). The log is `_x8_postrun_tests.log`. An
  earlier attempt at the same command lost its xdist workers when my shell timed out. That was
  not a code failure.

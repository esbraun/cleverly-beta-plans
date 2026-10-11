# X13 post-run review (PR #270)

Reviewer: opus (high effort), 2026-10-07/08. Scope: `agent/beta-x13` at `7809aeba` against the
pre-merge main `30fa501e`. Worktree venv; `cleverly.__file__` under the worktree. Nothing in the
repo was edited, committed or pushed. Probes live in this folder: `_x13_postrun_probe1.py`
(paired in-sample vs 5-fold, 150 fresh draws, log `_x13_postrun_probe1.log`),
`_x13_postrun_probe2.py` (tail draws), `_x13_postrun_probe3.py` (weighted cell, 1,000 fresh
draws, log `_x13_postrun_probe3.log`). All ran single-process or at `n_jobs=2`, under 4 minutes
each and well under 4 GB.

**State change during the review.** PR #270 was merged into `main` at 2026-10-08T04:34Z
(merge `5149315d`) while this review ran. Its CI `tests (3.11/3.12/3.13)` jobs had failed
(finding 1). Every remediation below is therefore a follow-up PR against `main`.

## Verdict

**Merge after remediation** (now: a follow-up PR on `main`). No re-run is required. Both red-cell
diagnoses hold under independent probes, no band, margin or replicate count moved after a run,
and the evidence artifacts are intact. Finding 1 is a blocker for `main` (the fast suite is red on
every Python). Finding 2 is a major scientific-reporting gap in the new hazard-zero reading. The
rest are minor or informational.

| # | severity | title |
| --- | --- | --- |
| 1 | blocker | Fast suite red: `TimeToEvent` missing from the pinned root API; merged with failing CI |
| 2 | major | Event-free node: zero-width interval, NaN p-value and one-arm contrast SE with no runtime flag |
| 3 | minor | Study B diagnosis is right, but one argument in the page is wrong and the probe is not in the repo |
| 4 | minor | Study A diagnosis is right; add the fresh-draw replication; 1,600-replicate calibration cells fail ~20% of the time when calibrated |
| 5 | minor | Learner change is a genuine fix; the replay is a weak proof, the structural argument is the real one |
| 6 | minor | In-fold constant reads leave no omission row, and the e2e test that exercises them asserts nothing about it |
| 7 | info | Items checked and found correct |

---

## 1. Blocker: the fast suite fails on every Python; the PR merged with red CI

**Where.** `tests/unit/test_estimator_contract.py:172`
(`test_the_beginner_facing_root_is_pinned`); `src/cleverly/__init__.py` adds `TimeToEvent` to
`__all__`.

**Evidence.** CI run 37727667145 on the PR: `tests (3.11)`, `(3.12)`, `(3.13)` all FAILURE with
`1 failed, 17089 passed`; the one failure is `Extra items in the left set: 'TimeToEvent'`. It
reproduces locally (`pytest tests/unit/test_estimator_contract.py -k beginner` fails). The PR
body leaves the fast-suite box unchecked, and the progress log says the full fast suite was
deferred. `lint`, `typecheck`, `docs` and `package` passed.

**Remediation.** Add `"TimeToEvent"` to the expected set in that test, in a follow-up PR to
`main`, and run the full fast suite (`pytest -q -n auto --dist loadgroup`) before the next merge.
Process: do not merge a PR whose `tests` jobs are red.

## 2. Major: the hazard-zero reading reports degenerate inference with no runtime flag

**Where.** `src/cleverly/longitudinal/sequential.py:1336` (`_fit_node_regression` reads a 0/1
target), `:1573` (fluctuation skipped), `:1651` (`constant_target`); the summary and estimate
objects.

**Evidence.** The point estimate is sound: an all-zero (or all-one) target has that value as its
MLE regression, the skipped fluctuation has score zero, and in the cross-fitted path (per-fold
untargeted recursion, then one pooled fluctuation per node, `sequential.py:2275-2293`) a
sample-wide constant implies every training complement is constant, so the stitched initial
equals the constant and the skip is consistent. The inference is not. On the test law of
`tests/unit/test_event_free_node.py` (n = 600, arm 0 has no event at nodes 1-2), a plain fit
prints, with **no warning of any kind**:

```
risk_regimen[control @ t=1]            0.0000    0.0000      [0.0000, 0.0000]    nan
ate_regimen[control vs treated @ t=1]  -0.1804   0.0224      [-0.2243, -0.1365]  <1e-4
simultaneous band  risk_regimen[control @ t=1]  [0.0000, 0.0000]
```

The control arm had about 300 followers with zero events at node 1; an exact one-sided 97.5%
upper limit is about 1.2%, not 0. The contrast interval carries the treated arm's variance only,
so it is anticonservative. Before X13 this case was refused. The docs do state "an interval of
width zero" (`data.py:533`, `study.py:772`, `longitudinal-tmle.md:528`,
`user-guide/longitudinal.md:267`), so it is documented, but nothing at fit or print time tells the
reader which rows are boundary rows, and the default `TimeToEvent` grid makes such rows common.
CLAUDE.md: "Do not silently return a convenient approximation." `survtmle` parity explains the
point estimate; it does not license an unflagged Wald interval at the boundary.

**Remediation.** Keep the point estimate. Then either (a) give each parameter whose influence
curve is identically zero because of a 0/1 constant target a non-inferential status through the
existing inference-status table (CI and p-value unavailable, with the reason), and mark every
contrast, RMST/RMTL and band row that includes such a parameter; or (b) at minimum emit one
warning per fit naming the regimen, cause and horizons, and print a marker in `summary()`. Add a
test that asserts the flag on the parameter and on its contrast. No registered study reaches the
path (the replay found zero triggers), so nothing regenerates.

## 3. Minor: study B's red cell is finite-sample; fix one argument and commit the probe

**Where.** `docs/technical-reference/method-evidence/cross-fitted-point-treatment-survival.md:65-84`;
`docs/roadmap.md:279` (`X13-finite-sample`); probe `_x13_b_probe.py` (outside the repo).

**Evidence that the diagnosis holds.**

- *Fold-local update (a)*: ruled out by the code, not by the probe. The cross-fitted path fits an
  untargeted recursion per outer fold, stitches it, and solves **one** fluctuation per node over
  every follower (`sequential.py:2275-2293`, `epsilon[{label}, t={time}]` has one coefficient).
  X13 does not touch that path, and `canonical-ltmle-survival-crossfit` exercises it.
- *Mis-scaled or mis-centred curve (b)*: the cell's SE ratio is 1.008 (0.965-1.056), so the
  reported SE tracks the empirical spread; per-fold centring would lower the reported SE, not
  raise it. A constant scale error would persist at n = 8,000, where the agent's probe reads
  1.0085.
- *Truth or bound (c)*: the same law, truth and bound pass in sample in study A
  (`three_arm_t3`: reported ratio 0.9995, empirical 1.006, bias equivalent).
- *My probe 1* (150 fresh draws, each fitted in sample and at 5 folds on the same frame): mean
  reported SE over the bound 0.9989 in sample and 1.0634 at 5 folds (study: 1.0674); median paired
  ratio 1.042. Held-out rows that hit an unseen training cell are 0.02% (so `CellMeans.default_`
  is not the driver); rows predicted from a training cell of fewer than 5 rows are 1.7%.
- *My probe 2* (tail draws): about 1% of 5-fold fits have SE about twice the bound (study
  replicates: 99th percentile 1.85, max 2.34; in sample max 1.05). On those draws five held-out
  units carry 67-75% of the influence-curve variance, with max |IC| 69-81 against about 4 in
  sample on the same frame: sparse training cells give a few held-out units a near-floor
  out-of-fold cumulative probability.
- The bulk shift (about 4%) matches the O(cells/n) out-of-fold noise of saturated cell estimates:
  scaling 4.2% by a quarter predicts about 1.01 at n = 8,000, as measured. The precedent
  `mtp-longitudinal-limits` (1.07 at n = 2,000 to 1.02 at n = 8,000, saturated learners) is the
  same phenomenon.

So reporting under `X13-finite-sample` is the right route; a fix-and-re-run is not warranted.

**What is wrong.** Line 81-82 says "A fold-local update or a mis-scaled curve would keep it at
every size." A fold-local (CV-TMLE-style) update is asymptotically equivalent to the pooled one,
so its excess would also vanish with n; the n-trend cannot separate (a) from a finite-sample
cost. The roadmap row and the page also quote probe numbers that no repo artifact reproduces
(the probe sits in the plans folder). CLAUDE.md requires evidence for each material claim, and
the RM18 owners keep their diagnostics under `tests/diagnostics/`.

**Remediation.** Reword: the update is pooled by construction (cite the code), and the probe
separates (b) and (c) from a finite-sample cost. Commit the probe (and optionally the paired
decomposition above) as `tests/diagnostics/x13_crossfit_three_arm/` with its output, and cite it
from the page and the owner row. No artifact changes.

## 4. Minor: study A's red cell is Monte Carlo resolution; strengthen the evidence

**Where.** `docs/technical-reference/method-evidence/point-treatment-survival.md:178-185`;
`docs/roadmap.md:279`.

**Evidence that the diagnosis holds.** The reported SE equals the exact weighted bound (1.0007).
I checked the bound: `point_survival_common.efficiency_sd` uses $w D^*(P_w)$ with $w$ normalised to
mean one under $P$; for a weight that depends on $W$ only this is the EIF of
$\psi_w = E[w \bar Q(W)]/E[w]$, so it is a true efficiency bound, and a regular estimator cannot sit
below it asymptotically. *My probe 3* (1,000 fresh draws, the study's own fit and bound): SE ratio
1.0216, empirical efficiency 0.9785, reported 0.9997, coverage 0.957, bias -0.0012. Pooled with
the run (2,600 draws) the empirical ratio is about 0.976 with a standard error of about 0.014
(z about -1.7): no significant deficit, and the same direction as the run, which is what chance
gives about one time in ten. The unweighted `survival_t5` cell (9,600 draws) reads 1.0046. A
reported SE equal to the bound with the empirical spread 2.5% below it is consistent with
calibration; the red is the SE-ratio interval crossing 1.07 by 0.006.

**Design note.** At 1,600 replications the 99% SE-ratio half-width is about 0.046 (normal theory;
0.048 measured), so the gate passes only when the point lies in about (0.978, 1.022). The point's
SD is about 0.018, so a perfectly calibrated cell fails this gate 17-24% of the time. Study A
carries five such cells (B one more), so about one red was the expected count. The owner row's closure ("a
re-declared cell, with its size or replications declared before its run, passes") then reads
close to "adding replications to cross a bound", which the red-cell rule forbids.

**Remediation.** Add the fresh-draw replication to the page and the owner row (precedent:
`mtp-point-calibration`), committed as a diagnostic. Reword the closure: the cell closes when it
is re-declared with a replicate count chosen *before* the run by a stated sizing rule (for example,
pass probability at least 0.90 under exact calibration, which needs about 1,800-2,400 replications
for the ±0.07 band at 99%), not when a larger run happens to pass. Consider adding that sizing rule
to `method-benchmarking.md` beside the power-cell rule.

## 5. Minor: the learner change is a genuine fix; restate why no other study moves

**Where.** `tests/studies/fractional_glm.py:74-98`; `tests/unit/test_fractional_glm.py`;
PR body "Evidence".

**Evidence.**

- Not gaming. The first run aborted in a primary replication before any summary or property
  verdict existed (properties run after primaries). The learner raised where R's `glm`, the
  comparator's fitter, returns the separated fit with a warning. The new rule is R's
  `glm.control` deviance criterion, $|D_k - D_{k-1}|/(|D_k| + 0.1) < 10^{-8}$, applied only when
  the coefficient loop is exhausted; an unsettled fit still raises
  (`test_a_deviance_that_has_not_settled_still_raises`). Re-declaration `f1a8743a` precedes run 2,
  and the separated replications are declared in A's and C's docstrings.
- Bit-identity holds by construction: inside the loop only `previous = coefficient` was added,
  which no arithmetic reads; all other changes sit in the `for ... else` branch that used to raise.
  The test pins it on six unweighted laws; the weighted path is the same code.
- No other registered study can move, but not for the reason the PR gives. The replay (5 primary
  replications per study, property families not replayed) cannot see a rare event (4 in 1,600 in
  A) and is blind wherever an exception is swallowed: `SuperLearner` drops a raising candidate
  (`learners/super_learner.py:384`) and the bootstrap drops a raising replicate under
  `simplefilter("ignore")` (`inference/bootstrap.py:319`), so a warning-as-error there reproduces
  the old behaviour. The sound argument is structural, and I checked it: (i) no committed
  `properties.csv` has `failed_replicates > 0` and no summary or performance artifact records a
  failure, so no committed run reached the raising branch; (ii) no registered study puts
  `QuasiBinomialGLM` inside a `SuperLearner` library or a bootstrap refit (the only
  bootstrap-heavy study, `full-refit-bootstrap-and-derived-contrasts`, fits `CellMeans`).

**Remediation.** In the PR record (or the follow-up PR body) state the structural argument (i)
and (ii); keep the replay as supporting evidence only. Nothing regenerates.

## 6. Minor: in-fold constant reads are silent and their test asserts nothing about them

**Where.** `src/cleverly/validation/longitudinal.py:829` (omission only for a sample-wide
constant); `tests/e2e/test_ltmle.py:1726` (`test_a_rare_cause_fits_at_one_fold_and_at_two`).

**Evidence.** Under cross-fitting each outer fold's untargeted recursion calls
`constant_target` on its training rows. A spy on `constant_target` during that e2e test records
three in-fold reads of 0 (on 52, 33 and 52 training rows); the held-out rows of those folds start
the pooled fluctuation at 0, which the bounded submodel moves to 5e-4. The nuisance report shows
no omission for those folds (the censoring analogue has
`LONGITUDINAL_NO_CENSORING_IN_FOLD`), and the test asserts only finiteness, so a seed change
could make it stop exercising the path unnoticed. CLAUDE.md asks for a witness where a term can
vanish.

**Remediation.** Record a fold-level omission (for example `LONGITUDINAL_CONSTANT_TARGET_IN_FOLD`
with regimen, cause, horizon and fold), assert it in the e2e test, and add a mutation control
(disable the in-fold reading and see the old one-class refusal or a moved estimate).

## 7. Info: checked and found correct

- **No post-run change to any declaration.** `point_survival_properties.py` and
  `point_survival_crossfit_properties.py` last changed in the declaration commit `95015153`;
  `point_survival_policies_properties.py` in `69944c35`. After `95015153` the canonical modules
  changed only in docstrings (initial-estimate note, separation rule, red-cell rule), all before
  the runs, except one result-neutral docstring edit to `canonical_point_survival_crossfit.py` in
  `7809aeba` after B's run. Margins in the manifests are the defaults (SE band 0.93-1.07,
  coverage 0.92-0.98, 99% level); efficiency band 0.90-1.10. Runs: A on `f1a8743a`, B on
  `35c27d86`, C on `b06a42a8`, identical `src/`.
- **Manifests.** Every `sha256` artifact hash equals the committed blob (6/6 per study). The
  gated `reference_sha256` entries (Dockerfile, both R runners, `study_harness.R`) equal both the
  run commit and HEAD. The only module-hash difference is B's post-run docstring (not gated).
  `git ls-files --eol`: 84 added text files `i/lf w/lf`, 6 binary `.gz`.
- **Cells.** `declared_cells()` equals the published cells for B (12) and C (6). A publishes 35
  against 33 declared: the two extra are the derived `root_n_rate` rows that the shared verdict
  adds, as elsewhere; `test_method_evidence` accepts them. Reds: one per A and B, none in C.
- **Grid and index.** Counts match the artifacts: A 42/42 truth, 21/21 paired, 34/35 cells; B
  17/17, 0 paired, 11/12; C 36/36, 18/18, 6/6. `test_method_evidence`, `test_red_cell_ledger`,
  `test_study_provenance`, `test_registry`, the three method-study tests, `test_fractional_glm`,
  `test_event_free_node` and the prose tests: 436 passed, 21 skipped at `-n 2`.
- **Ledger and roadmap.** `X13-finite-sample` names both cells in `red_cells.py`, `red-cells.md`
  and the roadmap owner table. The X13 row and section are gone; no `X13`/`#x13-` reference
  remains except the owner name; X14 depends on "the shipped point-treatment survival design",
  X6 and X22(h) point at the held design and `survtmle` `bounds`.
- **Converter.** `_event_node` puts $T \in (g_{k-1}, g_k]$ at node k; `_censor_node` observes a
  unit censored at $g_j$ through node j (event first, the `survtmle` order); R1 refuses
  non-positive, missing or infinite times; R11 refuses a censoring strictly inside $(0, g_K)$ off
  the grid, including below $g_1$, which is also why node 1 never has censoring on this path; a
  time at or after $g_K$ is the administrative end. Floor-binning and censor-first mutations fail
  the exact identity. The roadmap's "refuse an event time outside the grid" became R1/R11 plus
  the administrative end, which the PR body records; that reading is standard.
- **Held design.** Identity nodes have factor one in numerator and denominator, add no design
  block, follow node 1 on reachable rows, and resolve every plan on node 1; R9 refuses multi-node
  plans before any learner. Witnesses: the penalised-learner held-vs-copied test, the
  policy-node mutation, the swapped cause map, the third-arm mechanism and the no-censoring
  guard's crash-return controls. Both comparator studies (survtmle, lmtp via K copied columns)
  pass every paired test.
- **`msm=` refusal.** The check sits in the shared backward pass of `fit_regimens_msm`
  (`msm.py:662-684`), which serves both fold counts; it is tested at `n_folds=1` only (nit).
- **Docs and standards.** No compatibility code in the `src` diff (no `getattr` fallbacks,
  `__setstate__` or aliases). No em dash or `--` in added docs; the prose ledger is unchanged and
  its tests pass; the `docs` CI job (`-W`, numpydoc) passed.
- **Comparator noise.** Study A's R log carries thousands of "'speedglm' ran into an error in
  estimateCensoring. 'glm' will be used instead." This is `survtmle`'s documented fallback to the
  same model; one sentence on the page would pre-empt a reader's question (optional).

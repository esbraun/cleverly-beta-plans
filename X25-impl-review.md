# X25 implementation review

Reviewer: Opus, high effort. Scope: `git diff agent/beta-x24...HEAD` in
`cleverly-tmle-beta-x25` (ea4c608b, b8cc5244 merge, 9ebfadeb, 76cdf531, e94ff058). Nothing edited
or committed in the worktree.

Checks run: the six X25-touched test modules at `-n 2` (302 passed, 42 s). One single-process
probe on off-declared streams (`_x25_impl_review_probe.py`, logs `_x25_impl_review_probe_{A,B}.log`):
600 draws per Study B cell and 300 draws of the Study A primary law, recording only SE ratios and
failures.

## Verdict

The code change is correct and small. The refusal is gone, and nothing else in the recursion
changed. The studies are well designed, with one pre-run defect in Study A's cell naming (finding
1). No finding blocks the run except finding 1, which must land before it because cell names enter
the artifacts.

### Verified (no action)

| check | evidence |
| --- | --- |
| refusal lifted | `_refuse_cross_fitted_design` → `_refuse_unbounded_cross_fitted_scale`, cluster branch deleted (`estimator.py:3156`); stale-name grep of `src/`, `tests/`, `docs/` finds only the deferred roadmap X25 section (finding 9) |
| whole-cluster outer folds, every target | one `self._folds` draw serves all targets; `TestEveryTargetKind` asserts `scheme == "grouped"` and whole clusters for end of study (static, dynamic, categorical), survival, competing risks and weights at 40 and 21 clusters |
| post-condition placement | `check_integrity(folds, cluster=prepared.cluster)` right after `self._folds(prepared)`, after the q_bounds/bootstrap refusals, before `_scaler` and any learner. `check_integrity` returns at once for `cluster=None` (`crossfit.py:1043`), so it is result-neutral for every registered unclustered study, including the `_folds` subclass in `ltmle_crossfit_properties.py`. Two mutation tests (draw without `cluster=`, overriding `_folds`) raise `DataError` with 0 learner fits |
| grouped inner learners | `SiteMean.fit(groups=)` records codes; test asserts `groups == codes[rows]` for every recorded fit (mechanism and node paths); `fit_on_rows` mutation yields `None` |
| leakage witness | flip of a same-fold cluster mate leaves row i's stitched initial prediction bit-identical and equal to the unseen-site fallback; nonzero witness on other folds; row-level split + no-op check moves it |
| pooled targeting, cluster-summed curve | score equations PASSED and mean IC < 1e-8; every reported and derived estimate's variance equals `J var(S_c)/n^2` to `rel=1e-12`; rows/means aggregation mutations fail; size-term witness (> 10% gap, > 5% share) with `_finish_regimen_fit` mutation |
| one-cluster `id=` | container `DataError("id identifies a single cluster; cluster-robust variance is undefined")` before any learner, pinned with a counting learner. Deviation from plan 2.5 is correct: the container refuses before `resolve_n_folds` runs |
| bootstrap kind | `cluster_cross_fit` when `folds.n_folds > 1`; not in `LICENSED_BOOTSTRAP_DESIGNS`; one-kind mutation that licenses `end_of_study/cluster` makes the fit print "percentile CI" and fails; replicate partitions see distinct codes per drawn occurrence |
| floor 20 plumbing | `cluster_inference_status(minimum=)` takes `max(minimum, 10)`; `_inference_status(data, folds)` passes it when `folds.n_folds > 1`; the truncation replay reads `result.folds` (`estimator.py:3326`), so a replay keeps the fit's floor. Pins: 20 → t(18), 19 → `few_cluster_plugin` with `ci` raising `CapabilityError`, in-sample 19 → t(17), in-sample 9 → plug-in; mutation forcing the in-sample floor fails. Reason and assessment note name 20, "4 to 19" and F28. `test_longitudinal_cluster_status.py` runs witness/control at 19/20 for five folds |
| `msm=` message | names "docs/roadmap.md X27 tracks this work", no "cluster"; pinned |
| X27 row and section | grid row at priority 1.6 directly after X25 (X25 leaves, X27 keeps the slot); section has refusal, base result (Díaz et al. 2023, Section 5.2 p. 852, Theorem 3 p. 853), steps (fixed-dimension stack, delta method, pooled targeting), objection search, inherited conditions (incl. cluster rules), and an acceptance list (exact-law witness, per-fold mutation control, unpaired registered study). Links from `longitudinal-tmle.md`, `msm-projections.md` (x3), `scope-and-refusals.md`, verdict row (f) |
| Study A design | primary 1,600 at J = 100 × 40 with `lmtp`+`ife` on the realized grouped folds; runner checks fold retention, id retention and `ife` SE == cluster-sum SE of `lmtp` EIF to 1e-10 on every plan fit (correct algebra at equal m: `var(S_c/m)/J = J var(S_c)/n^2`); four pairs at R = 6,000 (power table pinned, 0.9708 at coverage 0.935); band cell R = 2,400 with p0 0.859 and control power 1.0 from a design-labelled stream; seeds distinct from X24 (tested); `declared_cells()` equality tested by a 2-replicate run of every cell |
| Study B design | scaled latent `u = s v`, failure-only probe 3/8 failures at J = 10 → cells dropped; grid {20, 30} × {equal40, unequal40}; 4,000 per cell; reporting, F28; `min(CLUSTER_COUNTS) == MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS` pinned |
| shared verdict refactor | `few_cluster_reference_verdicts` is the deleted `few_cluster_verdicts` verbatim: X24's `FAMILY == "few_cluster_reference" == FEW_CLUSTER_FAMILY`, so the SE-ratio bootstrap seed `stream_seed(record, family, cell)` is unchanged, ceiling 0.80 unchanged, same role rules. X24's study has not run. Result-neutral |
| law exactness | `_outcome_probability` and `_hazard_two` are called with the generator's argument order (`datasets/longitudinal.py:394, 649`); every non-`Y` column equals the generator's at the same seed (tested); survival redraw only where `Y1 == 0` and `Y2` observed |
| exact float pins | none. All identities use `rel=1e-12`/`1e-10`; the only `==` comparisons are same-process before/after values |

## Findings

### 1. MEDIUM (fix before the run): Study A's primary pair publishes the point-treatment description

**Evidence.** `CLUSTERED_PAIRS` names the static pair `("cluster_robust", "iid_control")`
(`clustered_crossfit_ltmle.py:82`). `descriptions.cell()` resolves `CELLS[family, base]` by
`(property, cell)` alone (`descriptions.py:1733-1735`). The existing entries are
`("clustered_inference", "cluster_robust")`: "five-fold point-treatment TMLE with cluster-robust
ATE inference", and `iid_control`: "the identical rows, point estimates, and influence curves
treated as independent" (`descriptions.py:795-802`). X25 added descriptions for the dynamic,
unequal and survival cells only. So the generated `clustered-cross-fitted-longitudinal-tmle.md`
page will call the LTMLE static contrast "point-treatment TMLE".

**Required fix.** Before the run, rename the pair (for example `cluster_robust_static` /
`iid_control_static`) in `CLUSTERED_PAIRS`, `PAIRS` and `PROPERTY_CELLS`, add the two
`CELLS` entries ("cross-fitted clustered LTMLE, `ate_regimen[always vs never]`, equal sizes"),
and update the design test if it names cells. Cell names are artifact keys, so this cannot wait
for the run. Fold it into a declaration-amendment commit (result-neutral: no seed reads the cell
name of a `clustered_inference` row; `_seed` reads the draw kind).

### 2. MINOR: the docs claim an `incidence_total()` identity the tests do not check

**Evidence.** `longitudinal-tmle.md` limits table: "The fast tier pins the exact clustered identity
for every incidence and for `incidence_total()`". The witness table also lists
"competing risks with `incidence_total()`". `TestEveryTargetKind` only asserts
`"std_err" in total.columns`. A mutation that drops `cluster=` from
`influence_covariance(..., cluster=self.data.cluster)` in `incidence_total`
(`estimator.py:1527`) passes the X25 tests on the cross-fitted path.

**Required fix.** In the competing case, assert that each `incidence_total()` `std_err` equals
`sqrt(cluster_variance(sum of the cause curves at that horizon))` to `rel=1e-12`, with a mutation
(patch `cluster=None` there) that fails. Otherwise reword the two doc sentences.

### 3. MINOR: Study B's failure-only probe covered half of each declared stream set

**Evidence.** `FAILURE_PROBE_DRAWS = 2_000`; property cells run 4,000 replications, and the
1,000 primary draws (`draw_replicate` stream) were not probed. `generate_property_rows` writes
`failed_replicates` and the framework then refuses the cell, so one failure in draws 2,000-3,999
aborts the run after the compute. The risk is small: 0/2,000 per cell in the declared probe and
0/600 per cell in this review's off-declared probe.

**Required fix.** Declare the route now, before the run. Preferred: extend the failure-only probe
to all 4,000 property streams per cell and the 1,000 primary streams (about 17,000 failure-only
fits, under 0.5 CPU-hour), and record it in `FAILURE_PROBE`. If a failure is found there, the
already-declared rule drops the cell. Or state in the study module that a failure in the run
drops that cell to F28 and the run repeats without it, with no other change.

### 4. MINOR: Study B's control design power was not recorded; the red-risk note overstates it

**Evidence.** Review finding 1 asked the declaration to "record the control's design power, as
RM36's rule does". The design test has no Study B control-power record. Progress notes
`iid_t_control` read 0.74-0.79 in a 20-replicate smoke. That is noise. This review's probe (600
off-declared draws per cell, scaled latent, single process):

| cell | cluster SE / SD | IID SE / SD | failures |
| --- | ---: | ---: | ---: |
| equal40, J = 20 | 0.982 | 0.642 | 0 |
| equal40, J = 30 | 0.987 | 0.640 | 0 |
| unequal40, J = 20 | 0.973 | 0.618 | 0 |
| unequal40, J = 30 | 0.972 | 0.611 | 0 |

At R = 4,000 the 99% SE-ratio half-width is about 0.02 x ratio, so the upper bound sits near
0.66 and the control's pass probability is about 1. The positive arms read cluster SE/SD 0.97-0.99.

**Required fix.** Commit a design-power record for the Study B control (the measured ratio from a
design-labelled stream and its upper bound against 0.80), as RM36's rule does. Correct the
progress note; no design change.

### 5. MINOR: F28 grid row and the scope-and-refusals row omit the cross-fitted floor

**Evidence.** `roadmap.md:130` (F28 grid row): "An interval at 4 to 9 clusters ...
`few_cluster_plugin` below 10 positive-mass clusters". `scope-and-refusals.md:65`: the request
column says "fewer than 10", and the owner text says "F28 owns 4 to 9 clusters". The F28 section
(`roadmap.md:1513-1519`) and `inference.md:274-276` already say 20 and 4 to 19.

**Required fix.** Add "and 4 to 19 for a cross-fitted `LTMLE` fit, whose floor is 20" to both.

### 6. MINOR: the truncation-replay test misses the planned folds assertion

**Evidence.** Plan 3.1 `TestTheTruncationReplayKeepsTheClusters`: "`replay.folds` equals the fit's
grouped folds". The test checks the fitted-bound psi and the clustered variance only. A replay that
redraws its split would still pass, since the clustered identity holds on any split.

**Required fix.** Add `np.array_equal(replay.folds.assignment, unequal.folds.assignment)`.

### 7. MINOR: the positive-mass count is not witnessed on the cross-fitted floor

**Evidence.** `test_another_reference_fails["label count"]` patches `_inference_status` and
`cluster_reference_df` together. At 21 labels and 20 positive-mass clusters the status is
`influence_curve` both ways, so only the df patch kills it. No cross-fitted fit has 20 labels and
19 positive-mass clusters. The shared `_inference_status` is witnessed in sample
(`test_zero_mass_clusters_do_not_count`), so the gap is small.

**Required fix.** Add one cross-fitted weighted fit with 20 labels, one zero-mass, and assert
`few_cluster_plugin`. Then a status-only label-count mutation fails on the cross-fitted path.

### 8. MINOR: Study A's dynamic iid control was not probed before the declaration

**Evidence.** Plan 3.3 lists probes for `ey_regimen[always]`, the static contrast, unequal sizes and
survival. The `iid_control_dynamic` cell has a 0.80 ceiling and was gated without a probe. This
review's probe (300 off-declared draws, J = 100, equal40, Rademacher): dynamic contrast cluster SE/SD 1.019, IID SE/SD 0.566, 0 failures; the static contrast reads 1.021 and 0.553.

**Required fix.** None if the probe reads well below 0.80 (it does, see the numbers). Record it in
the design notes.

### 9. REQUIRED BEFORE MERGE (tracked in progress step 2): the roadmap still lists X25

**Evidence.** `roadmap.md:73` grid row, the `### X25` section at `:318` (which still names the
deleted `LTMLE._refuse_cross_fitted_design` at `:320`), the F22 grid row "the longitudinal row to
X25" at `:125`, and the F22 paragraph at `:1406`. Delivered rows leave the roadmap.

**Required fix.** As progress step 2 states. Also note for X24: the F22 grid row at `:125` still says
"fewer than 40 positive-mass clusters ... takes `few_cluster_plugin`", which X24's floor of 10
contradicts. X24 owns that sentence. Whichever PR lands last should fix it.

### 10. NIT: re-run two source mutation proofs after e94ff058

**Evidence.** `_x25_mutations.json` predates e94ff058. The "df J-1" kill was recorded on
`TestEveryTargetKind[...-12]`, a parameter that no longer exists (now 21).

**Required fix.** Re-run "df J-1" and "label count" against the current tests before listing them
in the PR body.

### 11. NIT: the shared `few_cluster_plugin` reason now prints the LTMLE sentence on every fit

**Evidence.** `NON_INFERENTIAL["few_cluster_plugin"].reason` is one record. A point-treatment
`TMLE` fit at 6 clusters now prints "A cross-fitted clustered LTMLE fit needs 20 such clusters".
It is true but not about that fit.

**Required fix.** Optional. Accept it, or move the sentence to an LTMLE-only note.

### 12. NIT: the X27 basis cell has no link

**Evidence.** Every other "published support" row links its basis to the verdict page. X27's basis
reads "published support; fixed-dimension stack" without a link. The verdict page has no X27 row.

**Required fix.** Optional. Link the basis to the (f) row of `natural-extension-verdicts.md`, which
names X27, or add an X27 verdict row.

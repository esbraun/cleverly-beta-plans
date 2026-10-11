# X20 post-run review (commits after 2b6a7578)

Scope: d1400712 (merge of RM36), b25fa617 (registration), 032481b8 (run evidence). Worktree
`cleverly-tmle-beta-x20`, branch `agent/beta-x20`, clean. No edits were made to the worktree.
Probe scripts and outputs are in this directory: `_x20_postrun_probe.py`,
`_x20_postrun_analyze.py`, `_x20_postrun_{current,grouped}_*.jsonl`.

## Verdict

The routing is correct and was declared before the run. There is one substantive defect: the
**causal reading** of the cross-fit red in the `X20-bootstrap` owner row and on the evidence page
is wrong. A probe falsifies it. The over-coverage is **not** a fixable construction defect in the
shipped bootstrap. Keep the owner and fix the reading text (cost: about 30 minutes of docs work,
no regeneration). Everything else passes or is a nit.

## 1. Red-cell routing against the pre-declared rules: PASS

- Git order: `RED_CELL_POLICY` rules 1, 2, 4 and 5 were committed in ebfb8b63 (2026-10-02 12:46).
  The per-kind rule 3 text was committed in 2b6a7578 (16:01). Registration b25fa617 is at 19:57.
  The run's manifest records `cleverly_commit` b25fa617, and the evidence commit is at 01:22 on
  10-03. The manifest `configuration.red_cell_policy` matches `RED_CELL_POLICY` (pinned by
  `test_the_red_cell_policy_is_declared_before_the_run`).
- b25fa617 changes only `rate_labels=()` in `summarize_properties`. That affects the rate
  summary, not any cell verdict, it matches seven other ladder-free studies, and it ran before the
  run. It is legitimate.
- Rule 3 per kind: `end_of_study/in_sample` (boot_ey/ate_end_of_study green) and
  `survival/in_sample` (risk2, risk4 and rmst green) are licensed. `end_of_study/cross_fit` (both
  red) and `end_of_study/cluster` (ate red, ey green; "every cell of that kind green" fails) are
  not licensed. Rule 4: the point cell is green, so `POINT_BOOTSTRAP_INFERENTIAL` stays True.
  Rule 2 did not fire (all ratio/RMST green). Rule 5: all five controls fall below the band.
- No budget, margin, law or learner moved after the verdict (diff 2b6a7578..HEAD over the study
  modules is the `rate_labels` line only).

## 2. `LICENSED_BOOTSTRAP_DESIGNS` against green cells: PASS

`frozenset({"end_of_study/in_sample", "survival/in_sample"})` is exactly the set of kinds whose
every bootstrap cell is green in `properties.csv`. `bootstrap_design_kind` maps a clustered fit
to `cluster` regardless of folds. Cross-fitted clustered LTMLE is refused (F22), so `cluster`
means in-sample clustered, which is what the cell measured. `test_the_licensed_kinds_are_the_green_ones`
pins the set. The unlicensed-diagnostic test now monkeypatches the set to empty, and the
inheritance test flips to `inferential is True` for an in-sample survival `rmst`. Both are correct.

## 3. The `X20-bootstrap` owner row

| question | finding |
| --- | --- |
| survives X20's deletion | yes. The id lives in the "Red-cell owners" table (`docs/roadmap.md:237`). Every link targets `roadmap.md#red-cell-owners`, which exists. No `#x20-...` anchor remains in `docs/`. The ledger test passes |
| ledger test | `tests/unit/test_red_cell_ledger.py`, `test_method_evidence.py`, `test_study_provenance.py`, `test_ltmle_bootstrap.py`, `test_declared_run.py`, `test_documentation_links.py`: 2447 passed, 195 skipped (-n 4) |
| blocks beta | no. It is not a Remediation row (the queue says "The queue has no open row"). Gap: the prose at `roadmap.md:221-223` says the `RM18-`, `strata-boundary-mean` and `band-finite-sample` owners "do not gate the beta release". `X20-bootstrap` is not named there. Add one sentence so its beta status is explicit (see R2) |
| reading | **wrong for the cross-fit cells** (section 4) |
| closing condition | "a re-declared resampling scheme for each kind passes a registered cell". This is too narrow. Section 4 shows the cross-fit failure is not a resampling-scheme failure, so a new scheme alone may never close it. Use the form the sibling owners use: a re-declared cell (law, size, nuisance bounds or resampling scheme declared before its run) passes a registered cell for that kind |

The owner id keeps the `X20-` prefix after X20 leaves the roadmap. That is acceptable: code
comments already name delivered rows by id, and the ledger only needs the owner-table id.

## 4. Is the cross-fit over-coverage a fixable construction defect? No

The owner row says the SE ratio near 1.25 is "the direction the bootstrap contract predicts when
two copies of one unit fall in different folds". The evidence page "Result" says "the replicates
then spread wider than the estimator". Nothing tested this.

Probe (`_x20_postrun_probe.py`). It reruns the study's own `boot_crossfit` group (same seeds,
B = 200, n = 1000, 5 folds) for replicates 0 to 149 in two modes:

- `current`: the shipped code. It reproduces the committed `property-replicates.csv.gz` rows
  bit for bit (max |psi diff| and max |SE diff| are 0), so the harness is the study.
- `grouped`: each replicate's outer split groups rows by original unit (`random_partition(...,
  cluster=original index codes)`), so no unit's copies are split across folds.

| mode | mean bootstrap SE, always mean | SE / artifact empirical SD (0.1351) | mean bootstrap SE, contrast | SE / artifact empirical SD (0.1457) | coverage ey / ate |
| --- | --- | --- | --- | --- | --- |
| current | 0.1693 | 1.253 | 0.1843 | 1.265 | 0.980 / 0.993 |
| grouped | 0.2217 | 1.641 | 0.2435 | 1.671 | 0.993 / 1.000 |

Paired: the grouped SE is larger in 98.7% (ey) and 100% (ate) of replicates (median log ratio
0.29). So keeping copies together makes the over-coverage **worse**. Copies split across folds
partly fill the training folds and *shrink* the replicate spread. The duplicate-split mechanism
does not explain the red cells, and the obvious "fix" moves the cells the wrong way.

What does explain it: the cross-fitted estimator on this law is heavy-tailed. Over the 4,000
committed cross-fit fits, excess kurtosis is 6.7 (in-sample: 0.1). 202 of 4,000 estimates of a
mean of 0.625 lie below 0.05 or above 0.95, with 0.5% and 99.5% quantiles of 0.001 and 0.999.
The robust SD (MAD) is 0.088 against an SD of 0.135. The in-sample estimator has SD 0.0735 and
MAD 0.0718. The study runs `G_BOUNDS = (1e-8, 1.0)` with saturated `CellMeans`. Under five-fold
cross-fitting at n = 1000, sparse cells give near-zero training propensities (and `CellMeans`
falls back to the training mean for unseen rows), so some fits blow up to the boundary. A
bootstrap resample holds about 63% unique units, so its cells are sparser and more replicates
hit the boundary. That inflates the replicate SD. Grouping removes the filling effect of copies,
so it inflates the SD further.

This is a property of the declared cell (law, n, learner, `g_bounds`) in a near-positivity-failure
regime, not of `run_bootstrap` or `_bootstrap_estimates`. Per policy, the cell cannot be
re-declared after its verdict. The policy for "fix study-moving defects, do not defer" does not
apply, because no shipped defect is identified. Recommendation: **own it, do not fix it in this
PR.** A fix-in-PR would need a re-declared cell (for example, bounded `g_bounds` or a larger n).
That is a post-verdict re-declaration, which rule 1 refuses. It costs another ~1.5 h run, and it
cannot be counted toward this run's verdict.

The cluster contrast (0.924, 99% interval 0.912 to 0.934; SE ratio 0.977, interval contains 1)
is a coverage shortfall with a calibrated SE. The fit is in sample (folds = 1), so the fold
mechanism is irrelevant. 60 clusters is above `FEW_CLUSTER_THRESHOLD = 40`. The cluster mean
passes, and the in-sample iid contrast also sits low (0.936). The likely cause is a finite-sample
shortfall of the percentile interval at 60 clusters. Nothing points to a construction defect.
Owning it is correct.

## 5. Provenance, artifacts, merge, docs

- Artifacts: `git ls-files --eol` shows `i/lf w/lf` for every text artifact, and the `.gz`
  files are `-text`. The manifest hash checks in `test_method_evidence.py` pass.
  `cleverly_worktree_clean: false` matches 41 of 45 committed manifests (the run writes into the
  tree), so it is not a finding.
- provenance-revisions row for `tests/studies/fractional_glm.py`: the judgement is true.
  `canonical_ltmle.py:27` imports `QuasiBinomialGLM`, and the study imports only `G_BOUNDS` and
  `declared_regimens` from it. No study fit constructs `QuasiBinomialGLM`. The table's text frames
  rows as gaps a later refactor opens, while this gap existed at run time. The row's own text says
  "The module list omitted it", so it is honest. Accept. Nit: `STUDY.modules`
  (`canonical_full_refit_bootstrap.py:205-217`) still omits `fractional_glm.py`. The next
  regeneration must add it or the gate fails once the row is removed. Add it now if the
  configuration-equality tests allow, or leave a note.
- Merge d1400712: the roadmap keeps RM36's changes. It removes the X20 grid row (1.1) and the X20
  section, and it keeps every RM36 owner row. Nit: a double blank line remains before
  `### X18` (`roadmap.md:242-243`). Evidence index: 43 grid rows, 44 study pages. Both match the
  index text ("forty-three", "forty-four"). Red-cell ledger total 45 / 13 studies is generated.
- Docs claims against verdicts:
  - grid row "20/23 cells pass ...; the two cross-fitted bootstrap cells over-cover and the
    cluster contrast under-covers": correct.
  - The six declared limits match the six Limits rows.
  - The primary rr/or numbers match `properties.csv` and the accuracy table.
  - `longitudinal-tmle.md` licensing row, `inference.md:307-310` and `LICENSED_BOOTSTRAP_DESIGNS`
    agree.
  - User guide `longitudinal.md:157-160` is still true for its own example. The default is
    `n_folds=10`, a `cross_fit` kind, so it prints the diagnostic. The guide does not name the two
    licensed kinds. Optional.
  - **Wrong**: the evidence page "Result" sentence "Two copies of one unit can fall in different
    folds of a replicate, which the bootstrap contract states, and the replicates then spread
    wider than the estimator." It reads as the cause. The owner-row reading makes the same claim.
    Section 4 falsifies it.

## Required changes (before push)

| # | change | cost |
| --- | --- | --- |
| R1 | Rewrite the `X20-bootstrap` reading (`roadmap.md:237`) and the evidence-page "Result" paragraph. State that the cross-fitted estimator on this cell is heavy-tailed (excess kurtosis 6.7; about 5% of fits at the probability boundary under `g_bounds=(1e-8, 1)` with saturated cell means). State that the bootstrap replicates, on resamples with about 63% unique units, inflate that tail. State that a probe that keeps a unit's copies in one fold raised the SE ratio to about 1.65, so the duplicate split is not the cause. Do not cite the probe as a registered result. Call it a diagnostic reading, or add a small `tests/unit` witness if you want a test to back it (optional, about 1 h) | 30 min docs |
| R2 | Closing condition: "closes when a re-declared cell for the kind, with its law, size, nuisance bounds or resampling scheme declared before its run, passes a registered cell". Add `X20-bootstrap` to the "do not gate the beta release" sentence at `roadmap.md:221-223`, or say it explicitly in its row | 10 min |
| R3 | Rerun `python -m tests.prose`, `--update`, judge findings, and `nox -s docs`. These are prose edits only, so there is no regeneration and no provenance row | 20 min |

Nits: the double blank line at `roadmap.md:242-243`, `fractional_glm.py` missing from
`STUDY.modules`, and the user guide could name the licensed kinds.

Not recommended: changing the replicate fold assignment. It is not a fix (section 4). It would
also move the committed cross-fit cells, which would force a regeneration (about 1.5 to 2 h on
16 cores for the `boot_crossfit` group alone, 5 h for the whole study) for a worse result.

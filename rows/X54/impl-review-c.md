Verdict: fix then open.

# X54 PR C: implementation and registration review

Branch `claude/x54-part-c` at `797ccb1b` (worktree `/home/user/x54-c`). Run artifacts at
`de658a44`, declaration `76d8b965`, post-run reading `postrun-c.md` (`6120a7b`). Rules:
`CLAUDE.md`, `docs/development/method-benchmarking.md`, plan rev 3.5 sections 3.3 and 5.8.

Severity counts: 1 blocker, 2 major, 3 minor.

Scratch scripts are in `/tmp/claude-0/-home-user/e8737d77-e897-565f-886f-50c220be171d/scratchpad/`:
`floorsweep.py` (capability rows and plots on a fit the new trigger labels), `reach.py` (the
trigger at the shipped floor through weights), and `docregen/` (the generated pages rebuilt on a
copy of the tree).

## Tests run (at most `-n 2`)

- `test_method_evidence.py -k few_cluster_fold_variance`: 59 passed, 12 skipped. Each skip states
  its reason: no comparator, no interval-calibration cell, already on the grid.
- `test_few_cluster_fold_variance_design.py`, `test_fold_training_floor.py`,
  `test_red_cell_ledger.py`, `test_documentation_prose.py`, `test_study_provenance.py`: pass.
- `test_failure_accounting.py::TestPrimaryBound`: **fails** (B1).
- `python -m tests.studies.evidence.document --slug few-cluster-fold-variance`, run on a copy of
  the tree: "0 value(s) updated", and the ledger has 0 blocks to update. The measured table and
  the red-cell ledger match the committed artifacts.

## Verified, no finding

- **The floor follows the declared rule exactly.** `test_the_shipped_floors_are_the_declared_route_of_the_committed_run`
  reads the committed `properties.csv` through `declared_route` and asserts that
  `MINIMUM_FOLD_TRAINING_CLUSTERS == {"estimated": 4, "known": 4}`. Both licences hold, with every
  deflated and IID control doing its job. The three reds are at 2 training clusters, each with a
  passing variance-ratio lower end, so the owner holds them under `training-floor limit`.
  `non_monotone` is empty. The miss against the known prediction (floor 6) is reported as a
  prediction, and nothing moved.
- **The trigger is correct.** `smallest_training_clusters` counts the distinct labels among rows
  with positive weight outside each validation fold. With non-negative weights, a cluster has
  positive mass exactly when some row has positive weight, so this matches the whole-fit
  positive-mass count. The check runs only when the whole-fit status is `influence_curve` (10 or
  more positive-mass clusters), only under `cv_evaluation`, and only with `id=`. It keys on
  `nuisance.treatment_mechanism`, which is `known` under `treatment_probabilities=` (the witness
  is in the design test).
  - **Reachability.** At the shipped value the trigger fires only through weights. Generated
    folds are near-equal, so with 10 or more clusters each complement holds at least 5. A
    supplied `split_plan` must reproduce `random_partition`'s labels, so it is near-equal too.
    `reach.py` builds 14 clusters with zero weight on 4 clusters of one fold. That fold's
    complement then holds 3 positive-mass clusters, and the fit reads `few_cluster_plugin`.
    Unweighted, the same fit reads `influence_curve`.
- **Witness and mutation tests** (`test_fold_training_floor.py`): positive-mass counting with
  weights is checked. Raising one mechanism's floor labels the fit, and the same raise on the
  other mechanism leaves it unlabelled (the key mutation). The stacked report is unaffected.
- **Capability sweep and plots for the new trigger (point 2).** I agree with the implementer:
  no new kind is required. The trigger yields an existing status (`few_cluster_plugin`) on an
  existing fit kind (fold-evaluated, clustered). A fold-evaluated clustered fit below 10 clusters
  already took that status before this PR. With the floor raised so that it fires
  (`floorsweep.py`, estimated and known), `problems()` is empty and every row runs except
  `marginal_bounds`, which refuses by status as it does for any `few_cluster_plugin` fit. Every
  plot draws or refuses by name. m1 asks for a reachable witness, and that witness doubles as a
  sweep kind.
- **The hashed-module edits (point 4).** Adding `cast(Sequence[EstimandName], ...)` and the
  `Cell.truth()` accessor is result-neutral. Python module hashes are recorded, not gated, and no
  new module joins the list, so these edits need no `provenance-revisions.md` entry. The bound
  change of B1 does need one.
- **No committed study row moves.** The trigger needs a complement below 4 at 10 or more
  positive-mass clusters, and every registered fold-evaluated clustered study is unweighted with
  near-equal folds.
- **Registration** is complete apart from B1: the registry entry, `measured()`, 5 of 5 clause
  bindings, the interval-audit row `declared` (a clustered mean keeps the identity interval), the
  evidence page, the index, the validation-grid row, the red-cell ledger (three keys under
  `X54-training-floor`), roadmap-delivered, and the roadmap tier and X54 rows. The prose
  ledger test passes.

## Findings

### B1 (blocker). The primary failure bound is 0.05; every registered study must declare 0.01

`TestPrimaryBound::test_every_registered_study_declares_each_side_s_bound` fails on
`few-cluster-fold-variance` (`failure_bound={"cleverly": 0.05}`,
`tests/studies/few_cluster_fold_variance.py:330`). On this branch it also fails on
`boundary-node-ltmle`, which `origin/main` already fixed in `b1456b52`. The manifest's
`configuration.failure_bound` says 0.05, and `bound_consistent` requires a stated key to equal the
record.

Fix, following `b1456b52`:
- set the record to `{"cleverly": 0.01}`, and the manifest's `configuration.failure_bound` to
  0.01;
- add a `provenance-revisions.md` section stating that the run lost no primary replicate. Per
  `postrun-c.md`, the run log shows no failed replicate, and `replicates.parquet` holds 3,000
  complete rows. So no bound decided a verdict, and the property bound
  (`property_failure_bound` 0.05) is a separate, unchanged key;
- rerun the document generator. The `margin:subject_failure_bound` and
  `subject_failures_allowed` rows will change from 0.05/50 to 0.01/10;
- merge `origin/main` first (M1).

### M1 (major). Merge `origin/main` before opening

The branch is behind `origin/main`, which carries the `boundary-node-ltmle` bound fix and later
work. The PR must show the fast suite green on the merged tree. Merge, then rerun the fast suite
(`pytest -q -n 2 --dist loadgroup`) and `nox -s docs`.

### M2 (major). The docs say "calibrated" without stating what a passing count certifies

`inference.md` and `cv-tmle.md` say "the fold-evaluated variance is calibrated from 4 training
clusters". Plan 5.8 requires every docs change that states a floor to say exactly what a pass
certifies. Here a pass means three things: the exact 99% interval of shown coverage lies inside
[0.92, 0.98], the exact 99% lower end of all-draw coverage is at least 0.90, and the variance
ratio's 99% lower end is at least 0.8649. The conditions should travel with it: equal cluster
sizes, equal folds, parametric learners, two laws, V = 2 and 5. The same pages also leave a
reader to infer something important: the passing cells below 10 clusters (J = 8 at 4 training
clusters) keep `few_cluster_plugin` through the whole-fit floor. This PR does not lift that
label, and S-a owns that question.

Fix: replace "calibrated" with the certified statement in both pages, as the evidence page's
clause table already words it. Add one sentence saying the whole-fit floor of 10 still labels
fits below 10 clusters. Then run the prose procedure.

### m1 (minor). Add a witness at the shipped floor through its real path

Every test reaches the trigger by monkeypatching the floor to 7. Add an unpatched test on
`reach.py`'s construction: 14 clusters, zero weight on 4 clusters of one generated fold. Assert
`smallest_training_clusters == 3`, `few_cluster_plugin`, and `influence_curve` for the same fit
unweighted. This is the nonzero witness of the shipped value, and it pins the claim in
`inference.md` that the floor binds only through weights. The same fit is a cheap sweep kind
(`cv_evaluation+training_floor`) if the owner wants Eric's rule met literally.

### m2 (minor). Report the margin of the known floor's deciding pass

The known floor of 4 rests on `equal10__v2_j8__known_propensity`. Its shown-coverage lower end
is 0.9211, against 0.92. The evidence page gives its shown and all-draw coverage but not that
lower end. Under the declared rule a pass is a pass, and no re-reading is due. But the reported
readings should carry the number, so a reader can see that the known configuration's evidence at
4 training clusters sits at the band's edge. Fix: one sentence in "Reported readings" or after
the route table: the lower end 0.9211 and the predicted pass probability of 0.23. Add no
qualifier to the shipped floor.

### m3 (minor). The interval-audit reason should name the law

The `declared` row's reason (a clustered mean keeps the identity interval) is correct. The screen
flags six `cluster_covariate` rows, and naming that law and the six rows in the reason would let
the next audit check it without rereading the post-run note.

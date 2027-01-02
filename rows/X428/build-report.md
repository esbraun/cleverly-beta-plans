# X428 clustered attributable intervals

## Open checks before release

- Google only after independent implementation and declaration review. See
  `runner-brief-x428.md`. No registered study was run. Require 120,000 readings,
  all gates in `tests/studies/x428.md`, and the mixed-cell reports on the evidence page.
  A red or incomplete run blocks release. Review misses on at least 3,000 fresh disjoint
  draws under a separate declaration. The correction has no registered coverage result yet.
- X413 integration still needs actual per-fit caution and inheritance replay. Check
  poor_overlap before this allowance, on each split, using the unaugmented variance.
  Missing metadata is unknown. Escalate silent thin coverage below .90. Empty sets
  are inconclusive. In the review screen all 349 both-outcome groups had poor overlap.
- No change of label, withholding rule, threshold, law or seed. No new refusal.
  Groups showing both outcomes can still miss.

## Refresh and decisions

- BASE 6773ab0c4033af661fb6f0f34569ded9004494f3, plans 94ed7947b.
  See evidence/build/anchors.txt. X424 supplied the two surfaces and signed fold
  movements with blocks and carry. X426 supplied distinct-unit cuts and signed credit.
  PR 1401 changed endpoint and pooled accounting. X374 changed a projection walk
  outside these calls. Retained all of them.
- Reused X426's units keyword and extended-precision grouped reduction unchanged.
  Extended X424's _ratio_reach with a noise keyword and observed_variance with a
  grouped payload. Its _risk_moves, _moved_means and _ratio_inputs are unchanged.
  The solve passes IDs and either the two normalized curves or no curves for PAR.
  The two fitted means must agree with the substitution averages within 1e−12.
- Preserved the off-zero call in sensitivity/_tilt_targeting.py:817. The first
  zero-shift replay lost .0024447851 of PAR variance. Extended X426's restore_zero
  at :945 to restore the grouped record for that split. PAR and PAF now agree at zero.
- Shared test_policy_ratio_interval.py:875 assumed no grouped record. Both clustered
  cases passed on BASE and failed here only at that obsolete assertion. Require the
  record and its correct grouping, retaining all skew, bootstrap, reload and replay checks.
- The final review supersedes the original mixed gate. Updated plan sections 4 and 5
  and the brief. Smoke includes design as in X424. No separate design mode.
  The review's 1,011 of 1,360 selected implies about 2,974 of 4,000. The exact cutoff
  there is 2,774. The number selected in each cell determines its own cutoff.

## Implementation

Paths in the next four bullets are relative to src/cleverly.

- estimators/tmle.py:12509,13516 picks original units, preferring supplied replicate
  groups, and passes local curves before embedding. Unique IDs alone retain X424.
- inference/results.py:1137 dispatches native grouped attributable estimates.
  inference/_hidden.py:372–445 caches the Gram matrix, evaluates both empty endpoints
  and keeps signed fold movements. :852–989 counts responding units, credits all
  within-arm signed loads and applies the gross control hook.
- inference/influence.py:2404 concatenates fold records, keeps local net allowances
  for independent mixtures and maps by slope squared. :3092,3171 applies the bound
  once on replacement only for inference-supplying statuses. No reference reset.
- Existing stratum embedding, restamping, replicate updates, covariance and repeat
  arithmetic consume the record. Repeated fits keep the existing leverage adjustment
  to the base variance only. The first direct median check omitted this factor and
  differed by 4.70e−8. The check using the existing split base agrees.

## Checks and mutations

New tests in tests/unit/test_cluster_attributable.py. Evidence files below are in evidence/build.

| Check | Mutation or witness | Result |
|---|---|---|
| empty_noise | drop E, extrapolation draw 1 | failed, restored. Gross PAF .293465 to .415911, width 2.133 to 2.538. PAR unchanged |
| replacement, both targets | D=.04, node=.01, repeat replacement and below-node control | .03 once, then zero |
| fold_noise | remove Gram, unequal folds, cancellation and relabel | failed, restored |
| agreement, both endpoints | count rows, four copies, contrary zero-weight and mixed outcomes | failed, restored |
| signed_credit | row squares | 14 fails, signed 10 passes |
| empty_cases | same noise, zero moved noise, eight and nine ulps | passed |
| signed_candidates | opposing .4 and −.2, untouched and invalid folds | .1, .2/3 and zero |
| readers | zero gross mutation on fitted witness, covariance, inversion, export, mapping, status and df | mutation failed, restored |
| exact_law | binary enumeration, separate and joint nuisance changes, cluster mass derivatives and fraction remainder | passed |
| zero_shift_and_blocking | one cut per block and zero tilt | passed |
| weighted_strata, stratum_credit | two and three arms, nondefault reference, zero weights, reversal, rescaling, second node charge | passed |
| delayed_t | singleton IDs, both delayed t stamps and repeated replacement | passed |
| test_x428_design.py | both sides of both exact boundaries by target, opposing excluded outcomes | four passed |

Four red cases on BASE. Tests caught and corrected an off-by-one in the no-carry
prefix sums. See red.txt, mutations.py and mutations.txt. Reproduction uses
pytest on the named files. The smoke and synthetic merge have their own outputs.

## Comparisons

- Run pair.sh parity and pair.sh continuous from the library. cmp passed on both.
  The first identical output has SHA-256 c68922d8cf5a63bdbcf114c7b963513b9ad367a39a2f2c3ef7e9ac9e023c7911.
  Compared hex scalars, curve bytes by digest, support text, statuses, scales and warnings.
  Covered independent complete and MAR, weights, strata, folds, pooled and repeated fits,
  unique IDs, adaptive diagnostics, other clustered targets, a generic function,
  clustered omission, nonzero tilt exports, continuous PAR and the continuous PAF refusal.
- routes.py and jk.py cover copies, unequal sizes, shrinkage, reference draw 25,
  extrapolation draw 3, zero and nonuniform weights, strata, complete fold evaluation,
  repeats, bootstrap, saved results, retargeting and both JK1 routes. Direct PAF
  comparisons use the plan's amend.bounds. JK1 linearized sparse PAF added 2.448606
  at df 39. The admitted GLM refit example added zero. See routes.txt and jk.txt.
- pair.sh bench, 100,000 rows, 169 events, one numerical thread. BASE took 3.007 CPU s,
  3.011 wall s, peak 307.15 MiB. Build took 4.804 CPU s, 4.811 wall s, peak 334.51 MiB.
  One process per measurement including imports in peak RSS. Identical points and limits.
- tests/studies/x428.py and x428.md declare 15 cells. Smoke used only root 42881917,
  60 fits in 13.122 CPU s, about 3.65 CPU hours projected. Conditional joint bound
  .995064 at the example sizes. Synthetic merge checked 600 blocks without draws.
  No registration results were fabricated. Run and merge require a clean declaration.

## Registered cells and integration

- count.py read named summaries through registry paths. It found 32 readings in
  eight studies. Only binary_mar_attributable_clustered in tmle_mar_attributable
  explicitly uses clusters. Its 800 draws gave PAR .95375, PAF .955. The shared
  W and table learners make the orders constant within W and arm, so both
  responder values in each group exclude every whole-tie cut. The probability
  bound is 7.27147e−6 per draw and .00581718 over 800. Individual movement
  cannot be counted without the omitted replicates and original cuts.
  Keep the result under method-benchmarking.md:680. No targeted red or
  invalidated verdict identified. Tilt aliases, independent and continuous
  routes have no new allowance. No rerun requested.
- docs/technical-reference/inference.md:193,230 describes the calculation.
  policy-ratio-interval.md:34, evidence.md:97 and
  method-evidence/missing-outcome-attributable-effects-tmle.md:21 distinguish
  the screens from registered evidence. Updated tests/canonical/recorded-before.md,
  tests/docs_map.py:351 and tests/tiers.py:139. The once tier remains within
  the 1,500-second group budget. Release text awaits the merged change link.
- Fetched both branches. Against their respective merge bases, X385
  ce2f794c4 and X413 37bf3f394 both edit TMLE._estimates_for and
  _with_arm_components. Reconcile the arguments and ordering of record
  creation, constant-level eligibility and caution propagation. X385 also
  edits ParameterEstimate._apply_bound. Preserve the net mixture bypass
  and single node credit alongside its endpoint rule. Both branches edit
  __post_init__ near the moved _legacy_interval logic and covariance readers.
  Check those semantics at the join, plus map and tier entries. See overlap.txt
  for each side's functions on common paths. No merge attempted.

## Commands and limits

- git clone --filter=blob:none --no-checkout, sparse checkout, detached worktree.
  Both library heads 6773ab0c4, plans 94ed7947b. Imports resolved separately.
  uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project
  completed with wcwidth==0.9.4. Network used GitHub for the requested repositories
  and branch tips, Python package index and its package files for the locked sync.
- python -m tests.studies.x428 smoke ended CPU 13.121540935. python synthetic.py
  ended Synthetic merge passed. python count.py ended union 7.2714682886070735e−06
  and 0.005817174630885658. bash pair.sh parity and continuous returned equal digests.
- python -m pytest -q on the mandatory files initially gave 183 passed, 3 failed.
  Two were the changed clustered assertion above. The X424 committed-results test
  lacks rows.parquet in the lean tree. Kept its checks intact.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit excluding the paired
  registered draws gave 12,438 passed, 1 skipped, 4 deselected and two ledger
  failures from absent continuous_time_longitudinal/longitudinal-rows.csv.gz.
- python -m pytest -q on selected.txt gave 553 passed, 24 deselected. This includes
  point and C-TMLE memory checks. Excluded the real worker-pool case, six functions
  using the registered tilt key, and the omitted X424 artifact case. checks.sh
  records selectors. Static includes reviewed builder and cluster sites.
  The search found 617 candidate files. candidates.txt names the wider set,
  selected.txt and staticfiles.txt identify the subsets. No whole-suite claim.
- git fetch origin codex/x385-ratios-pairs codex/x413-part3 yielded both tips.
  test_constant_level.py is absent at BASE. Used the X385 file outside the tree,
  with -k 'not whole_family and not level_pair_reader'. 26 passed, 163 failed,
  2 deselected. All 163 failed again on BASE by identical node ID. See constant.txt.
- The static and 553-case runs preceded the final singleton stamp amendment.
  A unique-ID fit keeps the independent bound until a t stamp selects the stored
  grouped bound. Repeated the paired comparison with identical output. The 16
  focused tests including delayed_t passed. solves.py verified fitted sums through
  clustered DR-TMLE, strata, stacked, repeated and fold evaluation. The two C-TMLE
  designs kept their existing cluster refusals.
- ruff check . ended All checks passed. ruff format --check . found 4,157 files
  already formatted. mypy passed 418 source files. python -m tests.docs_impact
  --worktree with BASE and docs-waivers.md ended PASS. Ran tests.prose on the four
  edited pages. No hosted CI, full Sphinx build, integrated branch replay, registered
  fit or push. The release note and runner brief remain in the row.
- Final pytest rerun of the mandatory BASE modules and X428 after the stamp amendment gave 201 passed, 1 omitted artifact test deselected in 142.74 seconds.

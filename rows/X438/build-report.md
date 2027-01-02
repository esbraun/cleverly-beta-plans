# X438 | Intervals for signed risk differences

## Open questions and limits
**Google check outstanding** — runner-brief-tests.md covers the full 48-file
selection on the final patch. The local run reached 72% before its CPU limit.


- Should numerical slopes alone permit scaling? Two shared tests say no.
  test_constant_level.py:1958 requires withholding a 100× difference on
  a loaded fit and test_level_bound.py:407 withholds 2× for AdaptiveIPTW.
  Preserving both means the new callback case needs an explicit gradient.
  To admit numerical scales too would require a rule identifying a genuine
  linear functional from a callback and changing those assertions.
  See callback.sh. Explicit adaptive weights work in both directions.
- Bootstrap provenance when several equivalent pairs are supplied is implicit.
  The first validated pair supplies the original orientation. A reordered custom
  mapping can change which matching bootstrap is available. A rule independent
  of insertion order would need to identify the original fit's bootstrap.
  See order.py and order.txt. The interval itself was identical.
- The offline docs build lacks myst_nb in the specified dev environment.
  No full site build or full test suite verdict.

## Plan and departures

The plan was written on 4c56fd8fd264ff713767343037b3dac3031421d0.
No intervening merges. X385 introduced this matcher and changed it through
3b1640ed6. Its ancestry includes merges of X338, X408 and X404.
The initial shell ended during history inspection. I recreated the same
lean checkouts, environment and plan in the surviving shell.
The history query lazily fetched older versions of results.py from the
library remote. I disabled subsequent lazy fetching.

For D = a − b, membership in [L,U] is equivalent to membership of dD
in the ordered image of those endpoints for any fixed nonzero d.
The sides exchange for negative d. Equivariance transfers X385's choice
of skew t at unit spacing. It cannot choose the unit method by itself.
Unequal magnitudes, zero and offsets have no such implication.
No screen, changed thresholds, labels, floors, gates or study draws.

I limited the callback repair to bounded direct pairs with a prior level
decision and declared opposite slopes. The first build also inferred a
scale numerically. It failed test_level_pair_saved, which passed on BASE.
The repair removed that inference. All 80 focused cases then passed.
The arithmetic uses the same subtraction as an explicit linear functional.
An arbitrary function can agree locally in value and derivative without
being a global subtraction. The implementation uses the local identities.

## Changes

- src/cleverly/inference/results.py:1352 recognizes scaled subtraction.
  Lines 1511–1666 share the private calculation, read signed components,
  ignore a usable ordinary sibling as a veto and check all restored records
  before reusing one. Raw exact variance remains diagnostic on disagreement.
  The one level_difference went from 161 lines and 22 AST if/for nodes
  (1491–1651) to 156 and 20. See count.py.
- tests/unit/test_level_bound.py:245 replaces the negative gain refusal
  with exact swapped endpoints. This is the sole changed existing assertion.
  Lines 701, 780 and 862–end strengthen disagreement and adaptive tests and
  add signed, sibling, hazard and restricted time comparisons.
- docs/technical-reference/inference.md:434 and
  docs/user-guide/results-assessment.md:48 document the scaling and sign.
  Release text in release-note.md. No new module, map or tier entry.
  The existing every tier has a 1500 second budget.

## Tests and controls

Eight BASE failures on the added assertions, recorded in red.txt.

| Check | Control or mutation | Result |
| --- | --- | --- |
| level_pair_event | BASE negative weights | refused on BASE |
| signed_level_difference | replace signed components with original inputs | 4 failures |
| older_risks | remove score offset comparison | 1 failure |
| signed_level_difference | double hidden addition | 4 failures |
| signed_level_difference | set addition to zero | 4 failures |
| stored_pairs_that_disagree | request an exact stored spacing | BASE incorrectly shows it |
| valid_unrestored_sibling | add usable ordinary pair | BASE veto |
| hazard_difference_scale | compare two calls | BASE uses symmetric limits |
| survival_and_time_lost_are_mirrors | both orders at 0.5, 1, 2, 7 | 4 passed |
| adaptive and signed subset | negative weights and saved records | 25 passed |

mutate.py applied and undid each edit in turn. See mutations.txt.
paths.py exercised weighted, missing, clustered, stratified and repeated fits,
save/load, single-split retarget, panel and hazard replay, bootstrap, exclusion
from bands and a further contrast. Cluster, stratum-specific and repeated
reports stayed withheld in both orders. The retarget of one split can qualify.
The repeated fit is a different report. See paths.txt.

## Comparison with BASE

compare.sh and compare.py produced 196 records per tree. 189 matched,
including all 12 warning digests. Recorded point, variance, curve digest,
allowances, status, support label and digest, interval, SE, p-value and
available bootstrap draw digest for the ordinary comparison rows.
The RMST witness at visit 2 changed from withheld to [0.1029047665,
0.2004643778], with added variance 0.00005964224214 and unchanged label.
The weighted hazard witness gave these limits, rounded here only.

| d | BASE | Build |
| --- | --- | --- |
| 0.5 | −.015744499, −.007932327 | −.015803002, −.007923468 |
| 2 | −.062977995, −.031729306 | −.063212008, −.031693871 |
| 7 | −.220422983, −.111052571 | −.221242029, −.110928549 |
| −0.5 | .007932327, .015744499 | .007923468, .015803002 |
| −2 | .031729306, .062977995 | .031693871, .063212008 |
| −7 | .111052571, .220422983 | .110928549, .221242029 |

No measured interval narrowed. This witness gives a 0.37% lower-end
change at 2. It does not reproduce the reported 3% magnitude.
Full precision in changes.txt. This is a finite comparison, not a proof
over every possible input.

## Registered cells

Zero identified. studies.py scanned 882 committed study modules, yielding
13 contrast and 3 RMST calls. The discrete comparisons use horizon 5
(four contributing visits), the other RMST call is a level. Relevant
callbacks subtract in forward unit order. Explicit restricted horizons
belong to continuous time. This source audit cannot detect arbitrary runtime
dispatch. No registered key drawn. No study or runner brief required.

## Commands and last lines

- Both filtered clones, sparse checkouts and linked worktree succeeded at
  4c56fd8fd and 026104105. uv sync --project tmle --python 3.13 --locked
  --extra dev --no-install-project ended with wcwidth==0.9.4.
  Each cleverly import resolved to the appropriate source checkout.
- python -m pytest -q tests/unit/test_level_bound.py with the red selection
  gave 8 failed, 63 deselected. The final run with test_level_pair_saved
  added gave 80 passed in 20.00 seconds. BASE alone passed that saved test.
- python mutate.py gave 4, 1, 4 and 4 failures. python paths.py ended
  with hazard replay influence_curve influence_curve True. Repeating
  compare.py after the repair gave byte-identical output to the first build.
- python studies.py found 882 modules, 13 contrast and 3 RMST calls.
- python -m tests.prose --path on each changed page reported no problem
  in the new text. python -m tests.docs_impact --worktree --base HEAD
  passed against pinned HEAD. The default remote comparison needs absent
  objects. Offline Sphinx stopped on missing myst_nb.
- ruff check and ruff format --check excluding tests/canonical gave
  All checks passed and 3484 files already formatted. The four edited
  files still passed after repair. mypy passed 418 files twice.
- CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit gave 12458 passed,
  1 skipped and 2 failed. BASE gave the same two failures, test_red_cell_ledger
  missing continuous_time_longitudinal/longitudinal-rows.csv.gz. No fetch.
  The static run preceded the explicit-gradient repair.
- select.sh found 636 files. near.txt names 48 selected after the 150-file
  cutoff. remaining.txt names the 588 outside this selection. Some run
  separately in the static tier. See checks.txt for last lines.
- python -m pytest -q --disable-warnings --tb=short on run-order.txt
  stopped at 19m35s CPU with 2324 passed, 1 skipped (torch unavailable)
  and 1 failed in 1164.64 seconds of pytest time. This process had imported
  the first build. Its sole failure was test_level_pair_saved, fixed and
  rerun above. The rest of this run is unverified on the final patch.
  runner.sh splits the full selection into eight jobs for Google.

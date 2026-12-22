# X220

## Current state

- State: Library #1253 merged at 9da9cde1316. The reviewed and merged trees match. Post-merge probe passed.
- Branches: Library `audit/x220` @ 51b9faddf9a (merged), plans `audit/x220-archive` based on 752e19914c70.
- Open PRs: none for the library row.
- Running jobs: [main CI](https://github.com/esbraun/cleverly-tmle/actions/runs/51044813705).
- Open decisions: none.
- Next step: Check the main run and close X220 through the archival PR.

## Reproduction on 2026-12-22

Run in the library environment at 67e12827d41.

```python
from tests.studies import point_survival_properties as s

r = s.fit_label("survival_t5", s.draw("survival_t5", 2000, 191214), simultaneous=True)
for h, v in [(5, "arm0"), (4, "arm0"), (5, None)]:
    e = r.rmst("arm1", h, versus=v)
    print(e.psi, e.ci, e.support.label, e.support.row)
    node, spacings = r._restriction(h, "RMST")
    print(r._restricted_weights(("arm1", v, None, node, "rmst"), spacings))
```

The visit-5 difference (0.26118778067042325) and visit-4 difference (0.15170574834465894) both
reported supported under G14.survival. The visit-5 single arm (4.037766836693386) was experimental.
Only the first contrast matches tests/studies/point_survival_properties.py:125–134. It subtracts
arm1 risks from arm0 risks at visits 1 through 4. The second stops at visit 3. The single arm
subtracts arm1 risks at visits 1 through 4 from 5. The estimates matched these sums within
1.2e-16. The defect concerns the evidence label. This probe used one fit and no study rerun.

## Implementation and checks on 2026-12-22

Plans #1990 checkpointed the first failing witness. Library 508e3cd0c9e checks each interval
against its actual signed weights and static arms. Replay uses the individual fit's support.
The study inputs, estimates, draws and verdicts remain unchanged. No rerun applies.

- The 83 restricted mean tests passed. A design-length substitution in memory made the visit-4 test fail.
- Another 1,379 checks across the ten modules for contrasts, repeats, support, percentile intervals,
  study designs, truncation and bounds passed across runs after restoring the tracked C09 folds.
- The links module passed 7,676 checks across runs after restoring 123 tracked paths.
- Sweep and plot matrix ran 1,653 tests. The first invocation failed 83 plot cases, which passed
  under MPLBACKEND=Agg. The original sweep plus the first failing case passed together on the
  default backend. The exact original command then passed all 1,653 tests in 402.72 seconds. The initial cause is unconfirmed.
- Ruff lint and format, mypy, prose, docs impact with the draft body, nox docs and the
  incremental rebuild after learner guidance passed. The additional notebooks contain no
  restricted mean claims. Scope and refusals describes unchanged input checks. Reading output
  explains the necessary distinction between level and contrast.
- The claim review found no statistical issue. The implementation and docs reviews found one
  shared major. The repeat review cleared all six learner guidance edits at 508e3cd0c9e.

## Sync and PR on 2026-12-22

Main repair #1249 merged at 88b48c4a05f. The merge into audit/x220 left all nine reviewed
files unchanged. Ruff, mypy, docs impact on the submitted body and 1,645 targeted tests
passed across runs. Two C09 checks needed the tracked folds included again after the merge.
The restored file matched the Git blob. No failing tests remain locally.

## Mixed-node review

| Finding | Decision | Evidence |
| --- | --- | --- |
| CI job 157504357044 flagged an unreviewed level reader | Fixed in 51b9faddf9a | Static Regimen check precedes level access. Mixed nodes require JointPolicy. Four mixed policies directly exercise the early return. The two-sided inventory rejects a stale entry. See [review](ci-review.md). |

The failing inventory test and three neighboring controls passed after the change. No production
code, threshold, theory or study changed. PR #1253 names both shared test changes. The original
run was superseded. Gate the merge on the replacement head only.

## Post-merge verification

The 1,807 mixed-node, restricted mean, sweep and plot checks passed together after the CI repair.
CI, verification and docs impact passed on 51b9faddf9a. The merge tree and reviewed tree both
have hash 9a2fbdc7c593c6e283a3f20939f122bfed775e83. No PR test jobs remained.

The independent check repeated the reproduction with custom estimate names on the merge tree.
The coordinator compared the original probe output to the post-merge values. Each estimate
and interval below was identical. A separate baseline extraction was unavailable.

| Request | Estimate | Interval | Merged support |
| --- | --- | --- | --- |
| Visit 5 difference | 0.26118778067042325 | (0.12754105387255896, 0.3948345074682875) | G14.survival |
| Visit 4 difference | 0.15170574834465894 | (0.055150862213146454, 0.24826063447617142) | experimental |
| Visit 5 arm 1 | 4.037766836693386 | (3.943129333563644, 4.132404339823128) | experimental |

Visit 4 arm 1 was also experimental. No experimental read cited a row or evidence. All 15
parent risks and simultaneous bands retained their values and G14.survival support.

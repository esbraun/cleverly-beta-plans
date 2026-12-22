# X228 progress

## Current state

- **State:** the fix is X151's I11, already on its library branch. X228 adds no second copy. The
  row waits on X151's PR and closes when it merges.
- **Branches:** cleverly-tmle `claude/x151-f18-pr` @ `6afacaed` (owned by the X151 thread).
- **Open PRs:** none for this row.
- **Running jobs:** none.
- **Open decisions:** none.
- **Next step:** after X151's PR merges, run [accept.py](accept.py) on main (`PYTHONPATH=src
  .venv/bin/python <path>/accept.py`; every check but the leverage factors must read as in the
  branch column), then close.

## Acceptance check, 2026-12-22

Point fits of the audit's clustered law (60 clusters of 40) and of its first 150 rows without
clusters, 10,000 Mammen draws, identity scale, normal and t references. `main` is `4b1b2f40`.

| check | main | `claude/x151-f18-pr` |
| --- | --- | --- |
| two copies of a family give the single band's critical value and endpoints exactly | fails | passes |
| removing the leverage factor m leaves the critical value unchanged | fails: 0.083 clustered, 0.061 unclustered | difference 0 |
| squared width ratio, corrected over uncorrected, equals m for each estimate | fails: 0.92 to 0.95 of m | equals m within 1e-14 |
| two different fits keep their own critical values, and the band takes their median | fails | passes |

The replicate path already read the curve's own standard error (`multiplier.py:1671`) and the
cluster-code guard runs before the changed line, so neither changes. The branch's regression test is
`tests/unit/test_arm_leverage_derived.py::test_median_bands_read_each_curves_own_standard_error`,
with a mutation control and a switched-variance member. None of this says anything about coverage.

## Rerun classification

The changed line moves a number only when a per-draw estimate carries a leverage factor or a
switched variance. No fitted path does. Leverage is applied only by the point
TMLE and the missingness sensitivity route (`with_arm_leverage`, `apply_leverage`), and a repeated
point fit builds no band. A repeated projection's draws carried neither record in a direct fit on
both commits. Switched variances come only from the survival engine, which builds no
`median_bands`. Every registered study is therefore *unaffected* by this line, including
`band_t_reference`, `band_t_reference_held_out`, `default_simultaneous_bands` and
`longitudinal_repeated_crossfit`. No runner brief and no `recorded-before.md` row is needed. X151
classifies the rest of its branch.

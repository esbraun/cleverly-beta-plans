Needs another review. 1 blocker, 1 major, 0 minors, 0 nits.

# X314 public refusal and refit review

Reviewed cleverly-tmle `codex/x314-treatment` at `939ede429e8`, changes
`b962710aaf1`, `16d9da655f9`, `60680f004fd`, `9b157fbc6f0`, `dde059bc02e`,
`56c052c3d24`, `92c494658c6`, `68729f6e5d7` and `50999a0514a`. Criteria
come from [routing notes](routing-notes.md) and [the failure contract](targeting-repair.md).
Static review under the hold. No launches or tests here. The row reports 14 public,
three bootstrap and three mocked refit checks passed. The confounding grid remains unrun.

## Verified, no finding

- Main and bootstrap nuisance and targeting calls carry the draw index and seed.
  A rejected required draw exits before aggregation. Direct retarget has no draw
  identity of its own. The error carries the component-specific refusal and the
  pickle round trip preserves its diagnostic record.
- Mixed and all-unsafe bootstrap results retain indexed failures and expose no
  draws or standard errors. Attach leaves the original point and ordinary inference
  intact. Derived ratios have no bootstrap distribution. Intervals, bands and plots
  reject direct use. The mixed-failure fixture checks saved results and both summaries.
- The design-refit helper keeps the original point, withholds affected variance and
  retains indexed records even on already-withheld estimates. Public DR-TMLE still
  refuses both design refit and cluster jackknife at `estimators/tmle.py:2341–2360`
  given `estimators/drtmle.py:792`. The helper test supplies no evidence of public
  availability. Preserve these restrictions.
- A simulated-confounding cell keeps its rejection and no displacement. The assessment
  withholds the grid maximum. Empirical refutation propagates the indexed error before
  checkpointing it, including preparation failures. Placebo labels preserve the record.
- The shared `test_inference_status_registry.py` edits pin the new withheld status
  in precedence and name the sample-specific refusal as having no reopening route.
  Both changes are needed. No floor, threshold, accepted red cell or unrelated exemption changed.

## Findings

1. **Blocker.** `src/cleverly/validation/_learner_assessment.py:703–717,1544–1551,1570–1595,2007–2055`.
   On a guarded DR-TMLE fit, let one swap seed reject targeting and the rest succeed.
   The shared refit helper converts the safety error into a message-only replication
   failure. Swaps skips that seed and reports a spread, shift and SE ratio over
   survivors with status ran. Training-share drift similarly skips the rejection
   and can collect more draws and report an interval. The overfit gap and drift
   baseline also lose the record through that helper. Catch the safety subtype
   first and propagate the intact error with the outer replicate and seed in
   its detail, keeping the inner draw and seed. Pin a mixed swap and drift with
   mocked refits and require no aggregate. Keep ordinary fitting failures unchanged.
2. **Major.** `src/cleverly/estimators/tmle.py:9091` and all three repeat-aware
   retarget callers in `sensitivity/positivity.py:1798`, `sensitivity/_derived.py:55`
   and `sensitivity/omitted_variable.py:1532`. When a second held draw fails, the
   caller stops correctly but the error has null draw and seed despite the stored
   repeat being known. A truncation sweep also loses which trial failed, including
   the distinction between automatic and identical numeric bounds. Wrap these calls
   in a shared repeat-aware helper that enriches the translated error with the index
   and stored seed, plus the trial pair and automatic flag for the sweep. Keep
   standalone retarget metadata unset. Pin a mocked later rejection in each loop
   and assert no median or partial sensitivity output.

## Response

| Finding | Adoption |
| --- | --- |
| 1 | f9261d876a1 propagates indexed learner failures before any survivor aggregation. Mixed swap and drift and ordinary failure controls. The mocked confounding grid fixture uses an identified parent at f56c5deb370. |
| 2 | 214b9ff4d7b retains repeat and trial context in all three sensitivity readers. Test later failures including both automatic and matching numeric rules. |

All seven fixed refit checks passed across f9261d876a1 and f56c5deb370. Ten replay and 36 curve checks passed through 066b8519f64. Reference warnings expected in the 16 estimated cases. No simulations or dispatch.

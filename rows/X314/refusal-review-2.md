Merge after fixes within this scope. 0 blockers, 0 majors, 0 minors, 0 nits.

# X314 refusal and refit repeat

Static repeat of [the two findings and responses](refusal-review.md) at plans
`af3ba5c75bc3`. Reviewed only `f9261d876a1`, `f56c5deb370` and `214b9ff4d7b`
on cleverly-tmle `codex/x314-treatment` against the prior review at `939ede429e8`.
The row reports seven fixed refit and ten replay checks passed. No tests or
studies run here. This review leaves the independent hold in place.

## Verified, no finding

1. **Blocker resolved.** The common learner refit catches the safety error before
   ordinary failures and re-raises it with outer replicate and refit seed, preserving
   the inner draw, seed and last safe step. This covers the gap and drift baseline
   too. After one success, the second unsafe swap or drift refit stops the loop
   before a survivor summary. Fixtures check the learner set or share and share
   seed, plus a separate ordinary failure control. The grid fixture now starts from
   an identified fit and exercises the non-anchor cell with a fixed latent vector.
2. **Major resolved.** The shared retarget helper indexes the held nuisance and
   seed from the same repeat. A second rejection escapes the derived ratio,
   omitted-variable bound and truncation curve before any partial result returns.
   The four replay cases pin draw 1 and seed 83, and distinguish automatic and
   numeric trials at the same pair. Only the sweep adds trial details. Standalone
   retarget remains unchanged.

## Findings

None. No further remediation for these two findings.

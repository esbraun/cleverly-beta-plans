# X190

## Current state

- State. Claim #2203 and plan #2209 merged. The implementation review found one minor and one nit, both fixed. Repeat design review cleared the benchmark after the restart guard fix. Twenty focused cases passed across small checks, then three warm cases passed after strengthening the eviction assertion. Docs impact passed before the wording fix. GCP operator started the reviewed run procedure after a slot opened.
- Branches. Library `codex/x190-redraw` @ 854900158a17539bb84bbca8910a3e4f5932b497, base 6a08da3dad963ac066f1ece5abcb7a0e8b53be9c. Frozen driver on `codex/x190-benchmark` @ e02e4b8d4ab0ba492c9652e57a4c81eb0d9f3c72. Reviews and [runner brief](runner.md) landed in #2222.
- Open PRs. No library PR. Wait until evidence, final review and checks pass.
- Running jobs. One two-hour GCP Spot allocation started about 18:35 UTC on 2026-12-23. The run-only operator follows [the brief](runner.md) for design check, smoke and full. Check `codex/x190-results-ckpt` for snapshots and `codex/x190-results` for the verified final set in rows/X190/evidence/. Do not duplicate the job.
- Scratch: x190ops (private operator helpers), x190-impl-cloudpickle (temporary dependency, local deletion refused).
- Open decisions. None for Eric.
- Next step. Check operator status and the latest verified checkpoint. Run focused integration, plot matrix, sweep and static checks on GCP separately from timings. Publish measurements and residuals in the guide, review evidence and final docs, verify the draft PR body, then open the library PR.

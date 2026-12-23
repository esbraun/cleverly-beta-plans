# X190

## Current state

- State. Claim #2203 and plan #2209 merged. The implementation review found one minor and one nit, both fixed. Repeat design review cleared the benchmark after the restart guard fix. Twenty focused cases passed across small checks, then three warm cases passed after strengthening the eviction assertion. Docs impact passed before the wording fix. No measurements yet.
- Branches. Library `codex/x190-redraw` @ 854900158a17539bb84bbca8910a3e4f5932b497, base 6a08da3dad963ac066f1ece5abcb7a0e8b53be9c. Frozen driver on `codex/x190-benchmark` @ e02e4b8d4ab0ba492c9652e57a4c81eb0d9f3c72. Plans `codex/x190-brief` holds the reviews and operator instructions.
- Open PRs. No library PR. Wait until evidence, final review and checks pass.
- Running jobs. None. GCP only for all benchmarks, studies and expensive checks by assignment. Budget preview passed, three active machines occupied the fleet. Recheck before launch.
- Scratch: x190ops (private operator helpers), x190-impl-cloudpickle (temporary dependency, local deletion refused).
- Open decisions. None for Eric.
- Next step. Use the reviewed declaration and runner instructions when a GCP slot opens. Run focused integration, plot matrix, sweep and static checks on GCP separately from timings. Publish measurements and residuals in the guide, review evidence and final docs, verify the draft PR body, then open the library PR.

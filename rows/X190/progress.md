# X190

## Current state

- State. Plans #2203, #2209, #2222 and #2242 merged. Implementation, design and evidence review findings resolved. The [measurements](results.md) show that the default still costs more than fitting and that deferral is explicit and reversible. No rerun indicated.
- Branches. Library `codex/x190-redraw` @ 037f05ec0b0 with only guide changes beyond measured 854900158a1. Plans `codex/x190-evidence` @ 2ceef89aba47 contains `codex/x190-results` @ b3a681313d8b. Frozen driver `codex/x190-benchmark` @ e02e4b8d4ab0. Checkpoints `codex/x190-results-ckpt` @ bccde40fc53b.
- Open PRs. No library PR yet.
- Running jobs. Measurements done, 29 verified finals, no partials. The same GCP allocation is running separate targeted checks. No local queue.
- Scratch: x190ops, x190-impl-cloudpickle (temporary dependency, local deletion refused).
- Open decisions. None.
- Next step. Check targeted tests and final documentation, fix any failures and delete the VM and disk after preserving results. Validate the PR body and open the library PR. Merge on green, check main and archive.

# Show the static outcomes and the lean-checkout ledger controls, without any draws.
grep -E '^(SKIPPED|FAILED|[0-9]+ failed|E   FileNotFoundError)' static.log | sed "s|$PWD/tmle/||g"
grep -E '^(FAILED|[0-9]+ failed|E   FileNotFoundError)' static-base.log | sed "s|$PWD/base/||g"

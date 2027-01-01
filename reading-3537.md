VERDICT: not clear — 0 blockers, 1 major, 2 minors  
Start `date -u` — Fri Jan 1 18:38:09 UTC 2027

1. **Spot unchanged.** Captured create commands matched all 15 tokens. Two VMs × 3 hours at $0.13 cost $0.78 in both revisions, with identical ledger entries and $49.22 left.
2. **No writes or creates, but cloud reads occurred.** All 26 single-field probes stopped. Missing, empty and null values triggered one lock read. Whitespace, wrong IDs and the other template’s name reached describe. Truthy non-string names hit TypeError in the stub’s argument check. Non-string IDs failed comparison or the empty-value guard.
3. **Complete pairs can cross.** Duplicating or swapping valid name/ID pairs sent both wrong create requests. Spot booked $0.39 for three hours on the regular template. Timing booked $1.26 against Spot before the expected provider rejection.
   With correct settings, abbreviated switches, reserved labels, duplicate reservations and partial timing waves failed. Partial Spot waves and cross-mode label reuse priced correctly. Next-month reuse worked. Crossing the Pacific cutoff at the final check left a reservation without creation in both modes.
4. **8 of 15 mutations caught.** `test_cli_fails_closed` caught missing-guard removal, fallback, either wrong source and both price swaps. `test_timing_cannot_use_spot_price` also caught both prices. `test_explicit_switches_only` caught abbreviations and `test_no_duplicate_or_unbounded_launch` caught reuse.
   None caught an extra command token, skipped ID check, missing ID accepted alone, extra cloud read, wrong Spot selection with both pairs present, partial timing wave or disabled month cutoff.
5. **No private values found.** Scanned and reviewed all 23 added lines. Matches were field names and synthetic fixtures.

**Findings**
- **Major** — `study_vm.py` lines 190–195, 204, 220. A matching ID proves identity only. The swapped-pair probe underbooked by $0.87. Check the selected template’s scheduling and preemptibility alongside its ID before reserving.
- **Minor** — `study_vm.py` lines 187–194. The lock read precedes validation. Require nonblank string names and decimal string IDs before the first read. A plausible but incorrect ID still requires a lookup.
- **Minor** — `test_study_vm.py` lines 173–241. Seven mutations survived. Add both-pair fixtures, isolated invalid fields, exact command and call assertions, partial waves and a controlled clock.

**Commands and last lines**
- `python -m unittest discover -s tools -p test_study_vm.py` — 13 tests, `OK`
- `python probe.py` — `checks passed` · `python mutate.py` — `extra-read 13 []` (launcher module on import path)
- `git diff $(git merge-base origin/main HEAD) HEAD` plus Python scan — 23 additions, 0 address or long-ID hits, 3 field-related hits.

Only stubs ran. Provider acceptance, actual billing and private configuration remain unverified.  
End `date -u` — Fri Jan 1 18:40:36 UTC 2027
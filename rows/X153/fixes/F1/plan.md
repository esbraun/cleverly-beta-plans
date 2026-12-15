# X153-F1 fix plan: keep only the cache entries the greedy search reads again

Finding: [X153-F1](../../../../external-review/library-audit-2026-12-06/findings/X153-F1.md).
Branch: cleverly-tmle `claude/x153-f1-cache`.

## Change (`estimators/ctmle.py`, `_Selector._forward_path`)

1. When a step is accepted, pop the cache entries of the step's rejected trials,
   `(tag, current + (name,))` for each name tried other than the accepted one. Every later
   set extends the accepted set, so these keys are never looked up again. The step's
   re-search after a further fluctuation (`stepped`) happens before acceptance, so its cache
   hits are untouched.
2. Score a step's trials one at a time and keep only the best so far (strict `<`, which keeps
   the first of tied risks exactly as `min` did), instead of a list of every trial's
   `_Candidate`. Each candidate holds about 11 n-vectors (propensity, submodel, targeted fit),
   so the list held p of them at once.

3. `cross_validate` reads each selection fold's path through `iter_path` and scores each
   candidate as it arrives, instead of building the whole fold path first; the same
   candidates are fitted in the same order (a fold path is never longer than the analysis
   path for these strategies), so one fold candidate is alive at a time.

The analysis path itself still holds every candidate's arrays (about 3 GB at R0); that is
X153-F8, a separate, non-mechanical change.

Exactness: the same candidates are fitted in the same order with the same keys; only entries
that are never read again are freed. Fit counts, `planned_fits`, the selection record and the
estimate are unchanged.

## Tests

`tests/unit/test_ctmle_cache_retention.py`:
- each branch's cache holds at most p + 1 entries after a greedy or ordered fit;
- with a cache that ignores `pop`, the estimate and every field of the selection record
  (including the work counts) are bitwise equal;
- reading the fold paths whole (the old `build_path`) gives the bitwise same record, for
  greedy, ordered and lasso;
- deliberate mutation: popping the rejected trials before the `stepped` re-search instead of
  after acceptance raises the mechanism fits, and the equality test fails (checked by hand).

## Scale check

Rerun `R0-greedy-default` (30 min budget) and `R0-ordered` from the X153 specs after the fix:
memory should stay flat at O(p n) per branch instead of growing with the fits. Ordered's peak
is attributed with the instrumented route (`R0-ordered-instrumented`) before deciding whether
its 38 designs need a further change.

Study moved: none (no result changes).

# X173-F1 fix plan (stub, plan phase)

Finding: [X173-F1](../../../../external-review/library-audit-2026-12-06/findings/X173-F1.md).
Pinned cleverly-tmle `828bb2c7`. Status: stub written in the X173 plan phase; the implementation
phase writes the full plan and puts it through an Opus-medium plan review before any code.

## Problem

`refute()` licenses rung `L2` (a pass or fail) for `simulated_outcome`, `dummy_outcome` and
`plasmode` whenever the draw count reaches the caller's `EquivalenceBands.minimum_draws`
(`refute.py:4745-4766`). The registry rows those tests resolve against carry no replicate or band
scope, so a user's `minimum_draws=10` or loose bands produce a verdict the docs say is not given.
`reassignment` already scopes its row by 400 draws and the default bands
(`_reassignment_test.py:361-390`), which is the pattern to follow.

## Candidate fix (to be settled in the full plan; findings review 1 item 2)

Option A (recommended): fix the verdict threshold at `DEFAULT_BAND_REPLICATES` (400) whatever
`minimum_draws` says. `minimum_draws` may only raise it (refuse values below 400), or the field is
removed. User bands stay allowed, with the report printing them and the docs saying the
roughly-one-in-fifteen false-fail rate holds only for the default bands (bias 0.20, se_ratio
(0.85, 1.15), coverage (0.88, 0.99)). A rule of "no looser than the defaults" does not work: it
still allows stricter bands, which at 400 draws give certain fails (bias 0.05 against a bias
interval half-width of about 0.098).

Option B: refuse any non-default bands for the generated tests, as `_refuse_generated_rule`'s
docstring already claims (`refute.py:2105-2111`); this changes UG refutation.md l. 215-216.

Either option fixes the guard so that its docstring and its check agree. X173-F2 (no validation
of band fields) folds into the same PR.

## Witnesses

- The p06 cases (`min10-*`, `wide-min10-sim`, `min2-10-sim`) give no verdict.
- A 400-draw default-band run still gives one (existing tests).
- Stricter-band witness: under option A, the report states the bands used and the docs line on
  the false-fail rate names the default bands; under option B, stricter bands are refused.
- Mutation control: removing the replicate scope makes the p06 witnesses fail.
- No study rerun: the change withholds verdicts and moves no registered number.

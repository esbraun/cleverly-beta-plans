# X310 progress

## Current state

- State: plan rev 6 written from the full pilot; its Opus design review comes next. No runner is
  running and nothing is open for Eric.
- Pilot: complete (3,000 records), read into `pilot/results/`. Raw records are on plans branch
  `claude/x310-pilot-ckpt` (`ckpt/x310-pilot/shard-<i>/`); keep it until the gated study's design
  test has read them.
- To reread: `PYTHONPATH=src:.` at cleverly-tmle `fbfcb136`, `pilot/x310_read.py --inputs
  <shard dirs> --output <dir>`, then `x310_excess.py`, `x310_split_noise.py` and `x310_allocate.py`
  on its `rows.csv.gz`; `x310_bias.py <ckpt/x310-pilot>` reads the records directly.
- Settled: G-v on `excess`; all ten cells decide; finite law S; three looks; row values from
  `fold-counts.md`.
- cleverly-tmle branch: none yet; the declaration branch will be `claude/x310-two-fold`.
- Next step: design review of rev 6, remediate until clean; diagnose the `blip:cs` A1 coverage
  (0.883 at k10); then the declaration, design test and key axis.

## Log

One dated entry per step, newest last.

- 2026-12-21: row opened.
- 2026-12-21: plan rev 1.
- 2026-12-21: plan review 1 (revise); plan rev 2.
- 2026-12-21: plan review 2 (revise); plan rev 3.
- 2026-12-21: plan review 3 (revise); plan rev 4.
- 2026-12-21: plan review 4 (revise); plan rev 5.
- 2026-12-21: plan review 5 clean (implement); minors folded.
- 2026-12-21: pilot driver and reader written and smoked; runner brief (3 shards); checkpoint branch `claude/x310-pilot-ckpt`.
- 2026-12-22: partial pilot read (three adaptive cells); plan rev 6 drafted.
- 2026-12-22: full pilot read (ten cells); results committed; rev 6 draft updated.
- 2026-12-22: bias read without refits (`x310_bias.py`), finite law S chosen blind, allocation, fold counts of 224 rows; plan rev 6 written, draft deleted.

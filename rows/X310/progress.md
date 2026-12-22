# X310 progress

## Current state

- State: planning phase done. Plan rev 8 is ready to implement (reviews 6 and 7 and a confirmation
  review folded in). No runner is running and nothing is open for Eric.
- Pilot: complete (3,000 records), read into `pilot/results/`. Raw records are on plans branch
  `claude/x310-pilot-ckpt` (`ckpt/x310-pilot/shard-<i>/`); keep it until the gated study's design
  test has read them.
- To reread: `PYTHONPATH=src:.` at cleverly-tmle `fbfcb136`, `pilot/x310_read.py --inputs
  <shard dirs> --output <dir>`, then `x310_excess.py`, `x310_split_noise.py` and `x310_allocate.py`
  on its `rows.csv.gz`; `x310_bias.py <ckpt/x310-pilot>` reads the records directly.
- Settled: G-v on Var(z) (`pilot/x310_zvar.py`); all ten cells decide; finite law S; two looks; row values from
  `fold-counts.md`.
- cleverly-tmle branch: none yet; the declaration branch will be `claude/x310-two-fold`.
- Next step (implementation thread, fresh context), plan section 8 item 5: on `claude/x310-two-fold`
  from cleverly-tmle main, (a) state why the `blip:ad` SE runs 8% above the exact curve's SD; (b) the study
  declaration for section 5.2, law S as a study law (tables in `pilot/x310_law_screen.py`), the arms from
  `pilot/x310_pilot.py`, the oracle curves from `pilot/x310_bias.py`; (c) the design test, with the state
  enumeration and the two-look simulation; (d) the `single_split_folds` key axis with each row's count
  from `fold-counts.md`; (e) design review of the declaration, then the runner brief. `cs` cells run first.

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
- 2026-12-22: design review 6 (revise); plan rev 7; `blip:cs` A1 coverage diagnosed (fades with n, no K effect).
- 2026-12-22: design review 7 (revise, no blocker); plan rev 8; confirmation review (one clause, fixed); planning phase closed.

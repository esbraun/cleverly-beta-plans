# X417: independent review of the build

cleverly-tmle `codex/x417` at `5a454fbb`, on `3433b5da`. Plan: [rule.md](rule.md). Report: [build-report-2.md](build-report-2.md).

**Verdict: clear. 0 blockers, 0 majors, 0 minors. No study run is due.** Merge after X385 (PR 1392).

## The departure from the rule is right

The rule said that only `_row_support` changes, and claimed that no hidden interval is ever shown again. That claim was false in one corner. The level check takes its rounding tolerance from the largest outcome in the part, so a smaller part could get a smaller tolerance. The build takes the tolerance once, from all rows that the coefficient reads in that regimen and horizon. I prefer this to checking two sets of parts: it is one rule, and the proof is short.

- The parts are finer, and the tolerance is never smaller than that of an old part. So every old hit stays a hit.
- **One very large cost elsewhere.** The tolerance is 1.8e-15 of the largest outcome. With a cost of $2 million it is $0.000000004. A group is then called constant only when its costs differ by less than that, which no real cost does. `test_part_scale` holds a one-cent spread beside such a cost, and the interval stays shown.
- The two calls that pass no scale keep their old one.

## What I checked

| check | result |
|---|---|
| `test_constant_level.py` at the build | 236 pass |
| my four scripts of [two-cutoffs](review-probes/two-cutoffs/) | same as with the prototype: both failures repaired, none lost, 12 of 1,200 added with log SD 4 |
| code | loadings, refusals and the solve are unchanged; `groups` is read only by the level check |
| tests | each new test fails without its part of the change (the report's mutations; I read them and did not repeat them) |
| docs | they match the code and name the limit for rounded products |

## The 60 registered cells need no run

The build left them open because the stored tables lack the modifier values. Two things could move a decision:

1. **The parts.** They depend on the design alone. I drew each of the 14 fit sets with the studies' own laws and fits, 80 fresh samples each ([registered_cells.py](review-probes/registered_cells.py)). The parts are the same at today's cutoff, at 1e-6 and even at 1e-3, in all 1,120 checks. So no link comes near the cutoffs, with a margin of 1,000.
2. **The tolerance.** An event is 0 or 1, so it cannot matter there. In the two studies with a continuous outcome, two different draws would have to agree to about 15 digits.

By [when a study reruns](https://github.com/esbraun/cleverly-tmle/blob/main/docs/development/method-benchmarking.md#when-a-study-reruns) a change that can only move numbers is no reason, and here none is expected to move. Classify all three studies as *unaffected* in the pull request. [runner-brief-rounding.md](runner-brief-rounding.md) is not to be launched.

## Before the merge

PR 1392 has moved on to `d7144018`. After it lands, merge main into the branch, rerun `test_constant_level.py` and the static tier, and open the pull request. If the merge touches the level check, ask for a short reading of that part.

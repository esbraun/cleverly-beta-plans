# X106 G1 acceptance packet

Owner: thread "Bound refuter memory and add refit preview". Plan: `comparison-plan.md` rev 2 with
amendments 2.1 and 2.2. Baseline: cleverly-tmle `1e784e971` (main after X104). Candidate:
`40d276caa` (implementation plus the [review fixes](implementation-review.md)); PR #735's head
`7adff4c89` adds only a merge of main and a test-file format. Threads pinned to 1 on 4-core
containers. Harness and records: `evidence/2026-11-20/` (`runner/` from the run-only runner
thread, `owner/` from this thread).

Every pair of every cell printed bitwise-identical refutation values on both arms.

## Memory acceptance (runner)

Incremental refute-stage peak RSS, baseline minus candidate; acceptance reads the lower 95% bound
of the mean paired reduction against the floor (80% of the allocation bound).

| cell | test, n, R | pilot (5 pairs) | count rule | pairs | mean reduction | lower 95% | floor | result |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| M1 | `subset`, point iid, 1m, 20 | 102.6 MB | 8 | 8 | 102.6 MB | **100.1 MB** | 90 MB | **PASS** |
| M2 | `subset`, point iid, 1m, 100 | 560.8 MB | 7 | 7 | 555.7 MB | **549.2 MB** | 450 MB | **PASS** |
| M3 | banded `placebo`, scalar dose, 300k, 100 | 237.6 MB | 7 | 7 | 237.6 MB | **237.6 MB** | 192 MB | **PASS** |

## Wall time (amendment 2.2, blocked pairs)

Candidate over baseline refute-stage time; each pair is a block of six fresh processes alternating
the arms, each arm reduced to its median. Limit: upper 95% bound at most 1.05.

| cell | where | pilot ratio (upper) | count rule | blocks | ratio | upper 95% | result |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| T1 `subset`, structural, 100k, R=20 | owner (`owner/T1-block-*.jsonl`) | 0.989 (1.051) | 28 | 28 | 0.997 | **1.011** | **PASS** |
| T2 banded `placebo`, 100k, R=20 | runner (`runner/T2-block-*.jsonl`) | 0.998 (1.047) | 25 | 25 | 0.988 | **1.007** | **PASS** |

The one-process T1 pilots (`owner/pilot-T1.jsonl` 1.027; `runner/T1-pilot.jsonl` 1.058, upper
1.174, REVISE) do not count. Their refute times switched between about 3.8 s and 4.8 s on both
arms, which is why amendment 2.2 moved the wall-time cells to blocks before any counted pair.
The runner's T2 count (25) exceeded its brief's cap of 18, which stood for a 6-hour budget at an
estimated 190 s per process; processes took about 70 s, so the owner raised the cap to 25 before
the counted blocks.

## Nonregression and descriptive

- N1 (`owner/pilot-N1.jsonl`, 10k, `subset` + `placebo`, 5 pairs): wall ratio 1.010 (limit 1.10),
  incremental RSS ratio 0.709 (limit 1.05): **PASS**.
- M4 (`owner/M4-desc.jsonl`, `subset`, continuous survival, 5,000 rows, R=20, one pair):
  refute stage 262 s baseline, 265 s candidate; incremental RSS 126.5 MB baseline, 0.5 MB
  candidate; values bitwise.
- M5 (`owner/M5-desc.jsonl`, banded `placebo`, panel `T = 4`, 100k, R=20, one pair): both arms
  hit the 900 s budget and are recorded as censored. The cell is descriptive and moves no rule.

## Witnesses

`tests/unit/test_refuter_draw_replay.py` (draw replay through `cleverly.utils.random.generator_state`
and `replay`) passed on the candidate, with the review fixes; CI on PR #735 is green.

# X106 G3 acceptance packet

Owner: thread "Bound refuter memory and add refit preview". Plan: `comparison-plan.md` rev 4.
Candidate: cleverly-tmle `claude/x106-part-g3` at `27ddaf49b` (implementation `314621883` plus
the review fixes). Container: 4 cores, threads pinned to 1. Harness and records:
`evidence/2026-11-20/`.

## Overhead bound (mode E, bound 1.05)

10k in-sample point TMLE (linear outcome, logistic treatment), `dummy_outcome` with
`n_replicates=50`, `random_state=7`; arm "checkpoint" passes a fresh `RefutationCheckpoint` and a
no-op `progress`, arm "plain" neither. Both arms run the candidate tree.

| cell | pairs | plain (s) | checkpoint (s) | ratio | 95% interval | rule | result |
| --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| pilot, one process per arm (`pilot-separate.jsonl`, at `314621883`) | 12 | 0.87 to 1.19 | 0.90 to 1.18 | 1.077 | 0.989 to 1.173 | — | — |
| pilot, both arms in one process (`pilot-inprocess.jsonl`) | 5 | 0.78 to 1.02 | 0.83 to 1.06 | 1.077 | 0.941 to 1.233 | — | — |
| **counted, both arms in one process** (`main-inprocess.jsonl`, ids 100–249) | 150 | 0.74 to 1.15 | 0.76 to 1.24 | **1.024** | 1.004 to **1.043** | upper bound ≤ 1.05 | **PASS** |

Every pair printed bitwise-identical refutation values on both arms, and every checkpoint arm
wrote 51 files (50 draws and `request.json`). The count, 150, came from the plan 2.2 formula
applied to the 17 pooled pilot pairs (pooled SD of the log ratio 0.124, 80% upper
confidence SD, a true ratio of 1 and half the margin to log 1.05), which gave 145. A profile of
the checkpoint arm (`cProfile`, one call) put every checkpoint function at 0.026 s of 1.58 s,
mostly the 50 file writes. The order of the arms within a pair did not matter (mean log ratio
0.025 with the plain arm first, 0.022 second).

## Interrupt and resume at 100k (descriptive)

The same fixture at 100k, 400 draws (`resume-100k.jsonl`): uninterrupted 50.3 s; a call stopped by
its progress callback after draw 200, 25.5 s; the resume from the checkpoint, 25.9 s. The resumed
report equals the uninterrupted one.

## Witnesses

`tests/unit/test_refute_checkpoint.py`: 59 passed.
- W1: every stored test on a point fit, the generated tests on a Gaussian longitudinal panel and
  a survival panel, and `bootstrap_stability` on a structural fit, each stopped after the first,
  middle and second-to-last draw, equal the uninterrupted call under the bitwise field walk. A
  risk ratio with a draw forced nonpositive (patched before the filter) shows that the stored
  draw is the raw record and the filter runs after the merge. A stop and resume in fresh
  processes, with a learner whose repr holds an address, equals the in-process call.
- W2: a resume refits exactly the missing draws. Its mutation control, a resume that never reads
  the directory, fails.
- W3: seed, draw count, process, bands, estimand, data, declaration (resampling), weights alone
  (data part, with a mutation control that falls through to the estimates part), an unseeded
  call (names the stored seed, then resumes bitwise with it), a lambda inside a learner, an
  address-repr setting (refused by path), an object array (keyed), a tampered library version, a
  tampered draw seed, and a directory with no draw (takes a new request).
- W4: without the keywords, each point test equals a copy of the replaced loop, and nothing is
  written.
- W5: the facade cache ignores the keywords, `run_all` included; a fully loaded resume files a
  pinned answer under a rule that would evict it, and the mutation (no mark) files an evictable
  one.
- W6: progress counts, resumed counts, the file exists when the callback runs, a raise leaves
  only records, progress without a checkpoint, wrong kinds refused first.
- W7: a leftover temporary file is ignored. W8: variable-importance candidates keep their own
  subdirectories and resume bitwise; a name collision refuses. W9: the preview counts only the
  missing draws, writes nothing, ignores `progress`, and refuses with `refute`'s exact message.

Related suites pass: planned refits, documentation API, links and prose, summary contract,
assessment cache budget and keys, generated-outcome and plasmode refutation, refutation gate and
reference, longitudinal, structural, learned-rule, adaptive IPTW and continuous survival
refutation (9,384 and 533). `ruff`, `mypy`, `python -m tests.prose` (ledger unchanged) and `nox -s
docs` pass.

## Deviations

1. The counted cell runs both arms in one fresh process per pair, after a warm-up call, in a
   seeded order. The pilot with one process per arm showed process-to-process noise near 12%,
   which would have needed several hundred pairs; the pairing and the bound are as planned.
2. W1's "first" position stops after one finished draw. The empty directory is covered by the W3
   case of a call stopped before its first draw.
3. A changed `resampling` on unclustered data resolves to the same resampling, so the refusal
   names the declaration (which holds it) rather than the resolved resampling.
4. Review finding 6: one call per directory at a time is documented; no lock file is taken.

Implementation review: `implementation-review.md` (READY AFTER FIXES; resolution appended).

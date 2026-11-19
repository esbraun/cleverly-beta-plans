# Fix-9 C2: declaration text for `mtp-density-tails` (draft, not committed)

This draft prepares the text of the declaration commit C2 on cleverly-tmle `claude/project-thread-3rxpsh`
(design review 3, N4 and N5). The interval paragraph (B1) is already committed in regenerate.py at
the B1 head. The design test's sizing check
`test_the_whole_study_passes_with_at_least_090` asserts the regenerate.py text, so C2 changes that
assertion together with the text.

## regenerate.py, the runner paragraph

Replace "each at most 55 CPU-h at the smoke's per-fit times" with:

> each at most 55 CPU-h at the pilot's median per-fit seconds (486.1 CPU-h in all; the largest,
> P5 and P6, 51.9 CPU-h or 13.0 h on 4 cores). Every part runs at the declaration commit, and the
> assembly run checks each part's reported commit against it before it copies that part's
> checkpoints.

## regenerate.py, the extension rule

Append to the extension-rule paragraph:

> The rule is read block by block: the first 400 draws, then each further block of 400, stopping at
> the first block that decides. Every draw beyond the stop is ignored, so blocks run ahead of the
> reading change nothing. Each replicate's seed depends only on its index.

## regenerate.py, pass probabilities

Replace the sentence that starts "The whole-study designed pass, the product of every gated clause,
is **0.954** predictive" up to "The design test computes it from the pilot." with:

> At sizing, before any pilot, the whole-study designed pass was 0.954 predictive at no tail
> exceedance. The design test computes it from the committed pilot. Every gated arm stops at
> target: density G and C at 1,200 draws; density T, DR T, classifier G and `LTMLE` at 800; DR G,
> classifier T and `SDR` at 400; no departure. Each arm at target enters as its SE-ratio clause
> (0.9975) times its coverage clause at the pilot's shipped coverage, which is 0.990 on density C
> (coverage 0.963) and at least 0.997 elsewhere. The whole study passes with **0.926** predictive:
> 0.970 (calibration) x 0.955 (`ic_gap`) x 1.0 (clusters).

Design-test change in C2: `test_the_whole_study_passes_with_at_least_090` keeps the 0.954 sizing
arithmetic and asserts `"**0.926** predictive"` in the text instead of `"**0.954** predictive"`.

## regenerate.py, the `ic_gap` tail reading (N5)

Add after the pass-probability paragraph:

> C's 20,000 tail clause reads two counts. The grid fix (the thin-stretch count stops at the next
> wide run) was diagnosed on the tail pilot's own draws. Those draws read 1 exceedance in 3,000
> after the fix (8 before it), and 3,000 fresh draws also read 1 (6 before it). The clause uses the
> in-sample count, 0.985 at 1 of 3,000, and pooled with the fresh draws it reads 0.988 at 2 of
> 6,000. The factor-3 stop was set after the pilot draws were seen, so a red C 20,000 row stays a
> defect suspect under the red route above.

| C 20,000 tail | before the grid fix | after it | Jeffreys clause |
| --- | --- | --- | --- |
| pilot draws (in-sample for the fix), 3,000 | 8 | 1 | 0.985 |
| fresh draws, 3,000 | 6 | 1 | 0.985 |
| pooled, 6,000 | | 2 | 0.988 |

## properties module comments

- `RUNNER_PARTS`: "planned at `PART_HOURS` or less at the smoke's per-fit times" becomes "at the
  pilot's median per-fit seconds (the design test rebudgets each part from the pilot)".
- `PART_HOURS`: "13.6 h on 4 cores at the smoke's times, which leaves room inside a 20 h runner for
  the smoke's timing to be low" becomes "13.75 h on 4 cores; at the pilot's seconds the largest
  part is 51.9 CPU-h (13.0 h)".

## The rest of C2

C2 also does the following:
- states the designed pass of 0.926 at the shipped interval;
- includes the block reading and the interval paragraph.

Correction (2026-11-19, after C2 landed as 58538bfa): C2 does not register `mtp-density-tails` or
add its row to `tests/canonical/asymmetric-audit-screen.csv`. Both come at landing, after the
assembly run commits the artifacts (`runner-brief-assembly.md`, `runner-brief-regenerations.md`
bookkeeping section).

No cell, margin, law, count, ceiling or threshold changes.

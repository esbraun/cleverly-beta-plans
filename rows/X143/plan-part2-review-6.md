REVISE

# Review 6 of `rows/X143/plan-part2.md` rev 6 (X181-F4, balance over time at 100k)

Read: the plan at plans `52b0cce4` (branch `claude/x143-plan-rev2`), reviews 1-5 and the review 5
remediation table, `implementation-review-part2-1.md`, `evidence/part2/` (README, `gate100*.out`,
`gate100.sh`). Code: worktree `p2` at `958323b8` (clean), diffed against `c2677cb7` and
`4e57880a`. `tests/unit/test_balance_time_scale.py` passes (99 tests, `-n 2`, 7 s). No 100k run
was made.

## Verdict in one paragraph

The design keeps the outputs bitwise, and the frozen oracle with its controls is a sound way to
show it. The gate result has a problem. Read by the plan's own rule, the gate **misses**. The plot
cell is X181-F4's own cell, and it took 24.79 s against a 24.56 s limit. The plan does not say what
happens after a miss. The evidence README cites a section 0 provision that does not exist. The
`covariate_balance` pass, 0.87 s under the limit, also lies inside the run-to-run noise that the
README reports. Finally, the run that produced the verdict overlapped development work in the
same session, and it measured a worktree that was being edited. The plan does not mention the two
commits that arrived after review 5.

## Findings

### B1. blocker: sections 0 and 4. The gate missed, and the plan has no rule for a miss

- **Under section 4's rule the result is a miss, not a near pass.** The rule is "the larger of the head's
  two times is under `30 s x f`" for each cell. The plot (`balance(result)` in the `long` block)
  measured 24.35 s and 24.79 s against a limit of 24.56 s. The audit's
  evidence (`audit-evidence-X181.md` at `46326dd6`) files **the plot row** as finding X181-F4:
  "`balance(result)` 162.2 s, 3,401 MB, finding X181-F4", read against the plot thresholds of 30 s
  and 1 GB. `covariate_balance` alone is a note on that row. So the cell that misses is the
  finding's own cell, not a side cell. Estimated on the audit's machine, it takes 24.79 / 0.819 = 30.3 s.
- **The plan says nothing about a miss.** Section 0 is titled "Base, profile, budget". It contains
  no budget and no procedure for a miss, and neither does any other section. The README nonetheless says
  "Per plan section 0, the numbers go to the X181 thread". That provision is not in the plan.
- **A looser rule is being prepared after the result was seen.** `p2proto/gate5.sh` (mtime
  15:58:25, after `gate100c.out` finished at 15:56:57) runs five repeats "judged on medians". A
  median of five is a better estimator than the worse of two. Adopted after a miss, though, it
  loosens the gate after the data are in: the worse-of-two becomes a median. If it is then run
  until it passes, the result has no evidential value.

Wanted:
- Record gate 3 (`gate100c.out`) as a **miss** under the rev 6 rule, in the README and in
  `progress.md`. Do not relabel it as noise.
- Add the missing section, before any further run. It should give the closing rule (cells,
  aggregation, margin) and say what happens after a miss: optimise further, or escalate to the
  X181 owner with the numbers, but not rerun under a new rule. A plan review should approve it
  before the next gate runs. If the five-repeat median rule is adopted, adopt it in that revision
  and report gate 3 under the old rule beside it.
- Name the target that leaves margin. Section 0 lists about 2 s of `TimeBalanceRow` construction,
  2.4 s of `_sources` and 1.4 s of matrix copies. A head of 22 s or less would pass both cells
  outside the observed noise.

### M1. major: section 4. The rule decides inside the noise and treats the audit's single 141 s as exact

- The README puts this machine's run-to-run noise at about ±2.5 s:
  - at gate 2, the head's `covariate_balance` took 25.17 s and 20.22 s;
  - the plan's own section 0 measured 21.3 s at `09de6309`, an earlier and slower commit, against 23.5 to
    23.7 s at gate 3.

  Both verdicts in gate 3 are within 1 s of the line: the pass by 0.87 s and the miss by 0.23 s.
  The rule's outcome is therefore close to a coin toss.
- `f` divides by a single audit run. The audit itself says its runs are "single runs, not the
  harness's warm medians ... read against the plot thresholds where the margins are wide". Its own
  plot cell is 19 s (about 13 %) above its parts, which shows noise of that size on the audit
  machine. The limit of 24.56 s therefore carries an uncertainty of about ±2 to 3 s that the rule
  ignores.
- The factor is measured on the old code, which spends its time on masks and memory traffic
  (3.4 GB). It is applied to the new code, which spends its time on gathers and GEMV. Machines
  can differ unevenly on those two kinds of work. The plan should at least name this
  assumption.

Wanted: a rule with a stated margin or an "inconclusive" band. For example: pass if the median
of five head repeats is at most `30 f - 2 s`. Miss if it is above `30 f + 2 s`. Between the two,
the result is inconclusive and goes to the X181 owner, or is measured on the audit's machine.
Fix the rule before any run.

### M2. major: section 4, evidence. The verdict run overlapped work in the session and measured a live worktree

The plan says: "Nothing else runs in the session meanwhile ... A run that another job overlapped
is discarded and rerun." The README reports gate 3 as clean. The file times say otherwise:
- `gate100c.out` was written from about 15:32 to 15:56:57.
- `p2proto/bb_before_xcopy.py` was written at 15:35:44, a backup of `_balance_bands.py`.
- **`p2/src/cleverly/sensitivity/_balance_bands.py`, the file under measurement, was rewritten
  at 15:36:16.**
- `p2proto/threadbench.py` was written in the same second. It is a 100k x 405 `null_form`
  benchmark on up to 4 threads.
- The plan rule commit `7628598c` was made at 15:39:53, also during the run.

Rep 1 fits took 43.2 to 45.2 s and rep 2 fits took 38.5 to 40.6 s, so rep 1 ran about 10 % slower
in both arms. That fits an overlap. The worse `covariate_balance` repeat of the head, 23.69 s, and
one of the two audit repeats behind `f` are both in rep 1.

The file is now byte-identical to `HEAD` (`cmp` against `bb_before_xcopy.py` and
`git show HEAD:`). The head processes started after about 15:38 and import at start, so the head
was probably measured on `958323b8`'s bytes. The plan's own rule still discards rep 1.

Wanted:
- Run the gate from a detached, read-only checkout at the head commit, not from the
  development worktree.
- Log `git rev-parse HEAD`, `git status --porcelain` and the sha256 of the three modules before
  and after each process.
- Do no other work in the session during the run.
- Amend the README to say that gate 3's rep 1 overlapped this work.

### M3. major: closing line and section 4. The bitwise closure claim has no evidence at 100k

The closing line promises that all 37,145 rows are bitwise unchanged at the acceptance cell. The
proof is the frozen oracle on 600- and 900-row panels. That is a sound argument, but it is
indirect: block widths (`2^18 // rows`), chunk splits and `_blocks` partitions at 100k are not the
shrunk ones the oracle runs, and the cell has five nodes, so multi-column history codes are
involved (see m1).

The gate already runs both code versions at 100k. A sha256 of the table's float bytes, plus the
band fields (`draws`, `seed`, `family_size`, `min_expected_count`, `dropped`) of every row, costs
nothing extra.

I checked the baseline. Between `4e57880a` and `c2677cb7`, `null_form`, `layout`,
`_influence_at` and `_centre` are byte-identical, and `_moments` differs only in a reformatted
signature of `_arm_weight`. On the normal path that this cell takes, the audit's commit and
#1046 therefore give the same values. Comparing the head against `4e57880a` at 100k is thus a valid end-to-end check.

Wanted: emit the digest in the probe at both commits and record it in the README. State in the
closing line that `c2677cb7` is the baseline for the bitwise claim.

### m1. minor: section 1 (missing). The mixed-radix stratum codes (`7c7b1b15`) are not in the plan

`_stratum_codes` now builds one int64 key per row (first column most significant) and takes
`np.unique` of it. It falls back to `np.unique(axis=0)` when the product of the spans reaches 2^62.

**This is a result-determining change.** The codes feed `_frequency`, which forms the stabilized
numerators, so they reach the weights, every stratum and the row order.

**The equivalence holds.** Each column is offset to `[0, span)`, so key order equals
lexicographic row order, which is the order `np.unique(axis=0)` uses on integer rows. The keys
stay below 2^62. Empty `rows` returns early. History codes are non-negative integers.

The coverage is weaker than for the rest of the change:
- `test_stratum_codes_are_the_unique_rows_codes` tests both branches. The key path runs at
  scales 1 and 1000; the fallback runs at `(1e6, 4)` and `(2^40, 3)`.
- The frozen fitted-table test (`make_longitudinal`, 2 nodes) only ever builds a one-column history.
- The witness panel builds its exposures once, with the **new** `bt.longitudinal_exposures`, and
  passes the same exposures to both copies. So exposure construction is never compared frozen
  against new on a multi-column history.

Wanted:
- Describe the change in section 1, or in a new subsection.
- Add an oracle test that compares `bt.longitudinal_exposures` with
  `frozen_bt.longitudinal_exposures` on the three-node panel (two-column history, three-level
  node). Compare the strata, group, rows, law, denominators and labels bitwise.
- List the new tests in section 3.

### m2. minor: section 2.1. The sampled constant-column check (`958323b8`) is described as the old full `np.ptp` pass

The code now reads up to 64 evenly spaced rows first (`_constant_columns`). Only the columns that
are equal on that sample are read in full with `np.ptp`.

**The check is sound.** The columns are finite on the layer's rows, because pattern grouping
guarantees it and `chosen` has at least two rows. Under IEEE gradual underflow, `x != y`
implies `max - min != 0`, and `-0.0 == 0.0` matches `ptp == 0`. So the flags are `ptp == 0`
exactly.

`test_constant_columns_are_the_zero_range_columns` catches a check that decides on the sample
alone. The plan text, however, still says "flags constant columns from `np.ptp` over each
layer's rows, read in F-ordered blocks of at most 2^18 elements".

Wanted: describe the sample step, and list its test in section 3. The "at most 2^18 elements"
wording should match section 1, item 4 (see n3).

### m3. minor: review 5, remediation row 8 is not done

Row 8 and section 2.3 say that keyless rows in the family are "recorded for X132 in
`progress.md`". `rows/X143/progress.md` contains no X132 or keyless entry. The log ends at
"2026-12-07: implementation pushed; plan review 1 REVISE; ...".

Wanted: add the entry, or change the plan text.

The other review 5 rows are done in the plan as stated:
- rows 1-7 and 9 are done;
- row 10 is done except that section 2.1 keeps the "at most 2^18 elements" wording (n3);
- in row 1, the request to "name the probe change" is moot, because `X143_ONLY` is unset in
  `gate100.sh`, but see n2.

### n1. nit: section 2.3. The crash fix is stated and justified, and two points would strengthen it

**What the plan already does.** The behaviour change is stated in three places: the closing
line, the section 2.3 "Crash fix" bullet, and section 6, where the PR body says so. The fix is a
correctness fix:
- A reachable input raised `ZeroDivisionError`.
- The NaN rows are those whose null form is undefined, because an arm has a zero weighted total.
- Those rows have no table key, so no printed value is replaced.
- The guard is exactly the old raise condition, given `check_weights`. Impl review 1 and
  review 5 both re-derived this, and I agree.

**Points to add:**
- At 100k the acceptance cell takes `normal_large`. So every call above the work cap, on data
  with a covariate missing in one arm of a stratum, used to crash. The fix matters most at the
  sizes this row targets.
- The fix aligns the normal form with #1046's redraw pass, which already gives the empty arm NaN.
- Counting keyless rows in `family_size` makes the bands wider. That is conservative, so the
  call does not return a narrower answer to a different question.

### n2. nit: section 4. The gate ran a modified probe

`gate100.sh` runs `p2proto/p03_scale.py`, which adds the `X143_ONLY` filter (3 lines). It does
not run plans `46326dd6`'s probe. The filter is inert while the variable is unset, but section 4
names the commit, so either run the original probe (`p03_orig.py` is in `p2proto`) or name the
diff.

### n3. nit: section 2.1. "at most 2^18 elements" repeats the wording fixed in section 1, item 4

The full read takes `max(1, elements // rows)` columns. A layer of more than 2^18 rows therefore
reads one column, which is more than 2^18 elements.

### n4. nit: section 0 and the header. Stale profile and no pinned head

- The "time goes now" table (`09de6309`, 21.3 s) predates four commits and contradicts gate 3
  (23.5 to 23.7 s at `958323b8`).
- Pin the head the plan describes (`958323b8`, or the next one) in the header.

### n5. nit: section 4. The point cell ran once per arm, against "two repeats each"

The point cell ran once per arm. The README also labels it "(reading)" although the rule ("not
slower than `4e57880a`") is met: 5.84 s against 10.89 s.

## How to read gate 3

| cell | limit `30 f` | head, worse repeat | rev 6 rule | margin against noise (about ±2.5 s) |
| --- | ---: | ---: | --- | --- |
| `covariate_balance(result)` | 24.56 s | 23.69 s (rep 1, overlapped) | pass | within the noise |
| `balance(result)` plot (the F4 cell) | 24.56 s | 24.79 s (rep 2) | **miss** | within the noise |
| memory, both cells | 1 GB | 684 MB | pass | wide |
| point `covariate_balance` | not slower than 10.89 s | 5.84 s | pass | wide |

Read this way:
- **Memory:** X181-F4's memory half is met with a wide margin.
- **Speed:** the speed half is not demonstrated. The change is about 4.9 times faster, and the
  estimate on the audit's machine is 28.9 s for `covariate_balance` and 30.3 s for the plot. That
  is at the threshold, not under it.
- **Status:** the row stays open. It either needs more speed, or an X181-owner decision under a
  rule fixed before the next run (B1, M1), on a clean run (M2).

## What I checked and found sound

- The design of the frozen oracle:
  - the three modules are frozen whole at `c2677cb7`, with only their imports rewritten;
  - `_with_time_bands` is byte-identical apart from its imports;
  - comparisons are bitwise with NaN equal to NaN;
  - chunk sizes are shrunk so that every split runs, with a short last chunk;
  - there are four column layouts, zero scores, and point-style null forms.
- The four mutation controls in section 3 exist and pass, which means they fail the oracle:
  - `_c_order_block_moments`;
  - `_restarted_sum`;
  - `_reassociated`, which moves last bits only;
  - the F-ordered partial layout, caught by the C-order assertion.

  `_null_forms_match` catches only `AssertionError`, so a mutant that raises shows up as an
  error, not as a silent pass.
- The crash-fix guard in `null_form`: it skips contrasts whose `spread` arm has no row with
  `base > 0`, and it leaves every other contrast to the unchanged code.
- `np.errstate(invalid="ignore")` only, in `_cells` (impl review 1, row 2).
- The test module passes at `958323b8`: 99 tests.

## Remediation (rev 7)

Code: cleverly-tmle `claude/x143-part2` at `590cdf76`.

| # | finding | change | where |
| --- | --- | --- | --- |
| B1 | gate missed, no rule for a miss | Gate 3 is recorded as a miss. The escalation went to the X181 owner, whose decision took the place of a plan review approving the rule; it was set and committed (rev 7, `3db90ed1`, 16:08:10Z) before the rerun began (16:08:18Z): five interleaved repeats, medians (factor included), the plot cell decides; a miss goes to X181 to trim the drawing. | section 4; evidence README |
| M1 | rule decides inside the noise | The owner's median-of-five rule (a median, which damps the noise, not a margin band), fixed before the run and not loosened after. | section 4 |
| M2 | gate 3 overlapped edits | The rerun uses pinned detached checkouts, logs commits, dirty counts and module and probe hashes, and nothing else runs. | section 4, `gate5.sh` |
| M3 | no bitwise evidence at 100k | The probe prints a table digest after each `covariate_balance`; head and `4e57880a` must agree. `c2677cb7` is named as the bitwise baseline. | header, section 4 |
| m1 | stratum codes not in the plan; exposures never compared frozen | Section 1 item 7 describes the key; a frozen-vs-new `longitudinal_exposures` test on the three-node panel (fails with the significance reversed); the span guard now in float (implementation review 2). | sections 1, 3 |
| m2 | 2.1 describes the full `ptp` pass | 2.1 describes the sample then full pass; a constant-in-one-stratum witness and a subset unit test (the first-rows mutant now fails). | sections 2.1, 3 |
| m3 | X132 note missing | Added to `progress.md`. | progress.md |
| n1 | crash-fix context | Added to 2.3. | section 2.3 |
| n2 | `X143_ONLY` | The rerun sets no filter; the `long` block runs as the audit ran it. | `gate5.sh` |
| n3 | "2^18 elements" repeated | 2.1 reworded. | section 2.1 |
| n4 | stale profile | Retitled as the `09de6309` profile; section 4 decides timing. | section 0 |
| n5 | point cell once per arm | Recorded as a single run in section 4's table; it passes by 2x. | section 4 |

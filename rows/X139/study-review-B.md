# X139 study design review B (plan 11.6: the PR B equivalence check and cells L1-L5)

Reviewer: study design review (Opus), 2026-12-03. Inputs: plan 11.6, `runner-brief-B.md` (with
the placeholder `CAND`), `evidence/pr-b/perf_b.py`, `evidence/equivalence.py`, and cleverly-tmle
at bafdd454.

Checks run:

- **Base commits.**
  - `git diff --stat ed99e875 564c2de8` touches only `docs/technical-reference/continuous-time-survival.md`
    and `tests/unit/test_cox_blocks.py`.
  - ed99e875 and 564c2de8 are both ancestors of bafdd454.
  - The base file `5.1/candidate-ed99e875/continuous_time_longitudinal.csv.gz` is now on
    `origin/claude/x139-equivalence-run` (head 44ad4e21): 960 rows, written by the same
    `equivalence.py` with `--jobs 2`.
- **Study list.** `continuous_time_longitudinal` is the only registered study that fits
  `ContinuousLongitudinalTMLE`:
  - `_properties` declares no fits;
  - `_readings` reads the primary rows;
  - `_pilot` is not in `SLICES` or the registry.
  - The brief's list is complete.
- **Equivalence compare.** I ran its column classification on the base CSV (details in S1).
- **Harness smoke tests** on bafdd454 (scratchpad):
  - L3 at n 300 with `--trace`: `from_frame` accepts the rounded frame; resident None, traced
    28.1 MB against 30.4 MB predicted.
  - L4 at n 300, p 2, whole: traced 73.0 MB against 76.19 MB predicted.
  - L4 at n 300, p 2, `--force-stream`: resident 0, traced 65.1 MB against `memory.streamed`
    76.26 MB. The JSON's `predicted` reads 76.19 MB, which is the whole walk's figure. The frame
    is byte-identical to the whole run.
- **Guard predictions at full size.** `one <cell> --budget 1` builds the data (so `from_frame`
  accepts the full L3 and L5 frames) and refuses before any learner:

| cell | rows | streamed | whole | kept block | blocks (largest node) |
| --- | --- | --- | --- | --- | --- |
| L1 | 5,753 | 0.076 GiB | 1.49 GiB | 10 MB | 45 |
| L2 | 11,595 | 0.085 GiB | 5.89 GiB | 10.1 MB | 182 |
| L3 | 58,103 | 0.35 GiB | 1.00 GiB | 8 MB | 31 |
| L5 | 290,015 | 1.73 GiB | 5.11 GiB | 9 MB | 152 |

**Verdict: FIX FIRST.** The commands run on a 4 vCPU, 16 GiB runner, and the code-path base is
valid. But four cells do not measure what their acceptance needs:

- L2s barely streams;
- L3's peak is not traced;
- the L2s and L3 time ratios compare traced runs with untraced runs, or include construction;
- the equivalence compare cannot see a changed step count.

Every fix is to the harness or the brief, plus one amendment to plan 11.6 (the L2s budget). None
needs another review round if applied as written.

## Can each acceptance fail, as designed now?

| cell | measures its acceptance? | can fail? |
| --- | --- | --- |
| equivalence | estimates and keys: yes. `steps` and `converged`: no (S1) | on estimates, yes; on a step change alone, no |
| L1 | yes, if the runs are not disturbed by other load (S6) | yes |
| L2 | yes (`status`, `rss_kb` against 13 GiB; base `status` and `wall_s`) | yes |
| L2s | bitwise and peak: yes. Streaming cost: no, because 175 of 182 blocks are kept (S3), and the wall time is traced (S5) | the 4x bound almost cannot fail |
| L3 | rate: only with construction separated (S4). Peak: no traced peak (S4) | the peak criterion cannot be evaluated |
| L4 | yes, if the evaluator uses `memory.streamed` for the streamed cells and the whole cells really run whole (S7) | yes |
| L5 | completes, and phases are recorded | yes |

## Findings

### Major

**S1. major: `compare_frames` never compares integer count columns. A changed `steps` or
`converged` cannot flip the check.** `equivalence.py`, `compare_frames`.

- Count-kind columns that are not floats are excluded from `keys` (`_kind(c) == "value"` only),
  and they are not in `floats`.
- The final loop `for c in keys: if _kind(c) == "count"` is dead code.
- On the base CSV, `steps` (int64) and `converged` (int64) are compared by nothing.
- Plan 5.1's rule makes a changed count a flip, and steps and halvings are the field PR B's
  exactness claims are about.
- A step change will usually also move psi by more than 1e-8 x max(|psi|, SE). But the rule as
  declared is not implemented.
- The same code produced PR A's `compare-ed99e875.json`, so its integer `steps` columns were not
  compared either.
- Fix:
  - compare every count-kind column exactly, whatever its dtype (`not base[c].equals(cand[c])` →
    flip);
  - re-run `compare` (only the compare, on the CSVs already on the results branch) for PR A's 5.1
    output too, and note the result in its report.

**S2. major: the equivalence base comes from another machine session, so a regenerate verdict
would not be attributable to PR B.**

- The code-path argument holds: ed99e875 → 564c2de8 is docs and one unit test.
- The environment is the gap:
  - the base CSV was made on PR A's runner;
  - versions float (CLAUDE.md), and a reinstalled venv may differ;
  - OpenBLAS picks its kernels by CPU model. A last-bit difference can flip an accept/reject in
    the walk and move psi past 1e-8.
- Fix: record `lscpu | head -20`, `$PY -m pip freeze` and `numpy.show_config()` into the run
  directory. Compare against the stored base first.
  - If `regenerate` is false, the verdict stands. A pass across machines is, if anything, stronger.
  - If it is true, run the base arm (`564c2de8`,
    `--only continuous_time_longitudinal --jobs 2`) on the same runner. Compare the candidate
    with that fresh base (primary), and the fresh base with the stored ed99e875 output (the
    environment control). Report both.
  - Write this into the brief. As it stands, "do not run the base yourself" forbids it.

**S3. major: L2s at 2 GiB does not really stream.**

- With the guard's L2 numbers (streamed 91.5 MB, kept block 10.1 MB, 182 blocks, margin 1.15),
  `resident` = min((2 GiB / 1.15 − 91.5 MB) // 10.1 MB, 182) = **175 of 182**, predicted 1.74
  GiB.
- So every node with at most 175 blocks is wholly kept, which is every node but the first one
  or two. Only about 7 blocks per pass are rebuilt and replayed.
- The bitwise comparison then exercises the streamed loop's ladders, but hardly any rebuilds. The
  4x wall bound measures almost no streaming cost.
- The plan chose 2 GiB before B1-1 made all-kept a streaming choice.
- Fix (amend plan 11.6's L2s row before the run):
  - set the L2s budget to **0.25 GiB**: 14 blocks kept, predicted 0.217 GiB, above the 91.5 MB
    refusal floor;
  - or run L2s with `--force-stream` (resident 0), and judge its peak against `memory.streamed`;
  - optionally keep the 2 GiB run as "L2s-2G", reported only.

**S4. major: L3's two criteria are not measured as declared.**
`runner-brief-B.md` Part 2; `perf_b.py` `walks`.

1. "Peak at most the prediction" needs a traced peak, and the brief runs L3 without `--trace`.
   Then `traced_peak` is null. `rss_kb` is not the guard's quantity: it includes the
   interpreter, the frame and allocator slack.
2. "Walk time per walked cell within 1.5 x L1's, construction recorded separately (m-c)": the
   harness's `walks.seconds` times `walk_blocks`, and on the dense path that includes `_assemble`
   (block construction: grid hazards, continuation evaluation) and `_soft`. So
   `seconds_per_cell` mixes construction into the rate. Construction differs between L1 (M about
   3.7k, p 20) and L3 (M about 300, p 50).

- The harness already records `phases.walk_node`, the dense walk alone. At n 300, L3 gives
  walk_node 0.95 s and `walks.seconds` 1.05 s.
- Fix:
  - define the rate in the brief as `phases.walk_node / walks.walked_cells`, with
    `walks.seconds - phases.walk_node` reported as construction. Require `resident` null in L3 and
    in the three L1-cand runs, or flag the cell;
  - add a second, traced run `L3t` (`--trace`) for the peak, and keep the untraced L3 for the
    rate. L3 is minutes, not hours.

**S5. major: L2s's wall time is traced and L2's is not.** tracemalloc slows allocation-heavy
NumPy code, which biases "at most 4 x L2" against PR B. Fix: run L2s twice, once untraced (the
wall time, passes and replays) and once with `--trace` (the peak). This combines with S3.

**S6. major: the timing cells can run beside the equivalence run and beside each other. That
breaks the timing ratios and risks running out of memory.**

- The brief says "2 processes at a time beside Part 1", but its Part 2 block is one sequential
  chain, so the instruction is ambiguous.
- L1's 0.8x, L3's 1.5x and L2s's 4x are timing ratios. Paired alternation helps L1 only against
  steady load, and Part 1's load changes as it runs.
- Memory: L2 runs the whole walk (5.9 GiB predicted). L5 with no budget picks the whole walk
  (5.1 GiB) when about 7.8 GiB is free when it starts. Together with the two study processes,
  they approach 16 GiB, and a killed cell cannot be rerun under the brief's rules.
- Fix: two phases.
  - **Beside Part 1**, one at a time: L4 (memory only), L2-base (refuses in about 0.1 s) and L5
    (phase split only; give it `--budget $((8<<30))` so it walks whole at 5.1 GiB
    deterministically).
  - **After Part 1 has finished**, nothing else running, one at a time: L1 pair, L2, L2s
    (untraced, then traced), L3, L3t.

### Minor

**S7. minor: the L4 predictions.**

- (a) The "-whole" cells leave the walk to the free memory, so under load the guard may stream,
  and the cell is then not all-kept. Fix: pass `--budget $((12<<30))` to the whole cells, and
  require `resident` null in their JSON. Do the same for L1 (inside `pair`), L3 and L2 for
  determinism.
- (b) With `--force-stream`, `predicted` is the guard's own choice (the whole walk), while the run
  is resident 0. The criterion must use `memory.streamed`. The brief's report list does not say
  so. Fix: in `perf_b.py`, record
  `predicted_run = memory.streamed + resident * memory.kept_block` when `resident` is an int, and
  `memory.whole` when it is None. Judge every cell on `predicted_run`.
- (c) At n 300, each node is a single block (`blocks` 1), so the streamed cell there is
  degenerate: one block rebuilt per pass. It is still a valid bound check, but only n 2,000
  (about 45 blocks) tests streaming. Say so in `results.md`.

**S8. minor: `round_times` puts some times off the grid, which splits ties.**
`perf_b.py`, `round_times`.

- The end-row bump `stop = previous + grid` is not `ceil(...) * grid`. At L3 (n 20,000) the
  rounded frame has 319 distinct times on 302 grid points: 17 near-duplicates up to 3.6e-15
  apart.
- They split ties that the declared procedure keeps, and inflate M slightly.
- The rest of the procedure is right:
  - intervals stay contiguous;
  - a zero-length middle row is dropped, so the earlier visit's covariates go and the later
    visit's row carries on from that grid point (the merge rule);
  - an end that rounds onto the last visit moves one step later, so the visit stays a visit;
  - rounding up keeps events at or before 20 at or before 20, since 20 is on the grid.
- `from_frame` accepts the output at n 300, 20,000 and 100,000.
- Fix: work in integer grid indices, `k = ceil(stop / grid - 1e-9)`, bump to `k_prev + 1`, and
  write `stop = k * grid`.

**S9. minor: the status classification.** `"memory" in type(exc).__name__.lower()` also matches
NumPy's `MemoryError` ("Unable to allocate"), so a real out-of-memory reads as "refused". That
would make the L2-base criterion pass vacuously, though base refuses in about 0.03 s. Fix: test
`type(exc).__name__ == "ContinuousSurvivalMemoryError"`, and keep `error` in the JSON, as it is
now.

**S10. minor: "record bitwise equal" (L2s against L2) checks `to_frame()` only.** Fix: also
write `result.record.steps`, `converged`, `bounded_share`, `jump_bound_share` and
`visit_bound_share` into the JSON (`default=str`). Compare them exactly beside `frame_sha256`.

**S11. minor: relaunching and killed cells.**

- A JSON is written only at the end. The `[ -f json ] ||` guard reruns a cell killed by running
  out of memory, which contradicts "do not rerun", because it cannot tell a machine restart from
  an OOM kill.
- Asking the runner to put the block into `nohup bash -c '...'` also needs `PLANS`, `PY`, `P`,
  `C` and `B` defined inside it.
- Fix: commit a `run-b.sh` beside `perf_b.py` that:
  - defines the variables;
  - writes `<name>.started` before each cell, and records the exit status (137 or 9 means killed)
    in `<name>.exit`;
  - skips a cell with a JSON or a non-zero `.exit`.
- A cell with `.started`, no JSON and no `.exit` was cut by a restart, and is rerun.

### Nits

- **Keepalive.** Claude Code refuses a foreground `sleep` ("use Monitor with an until-loop"), as
  this session saw. Say: poll with Monitor and an `until` loop, or a background command's exit
  notification. Never end the turn mid-run.
- **Setup.**
  - The plans checkout line is a comment. Spell it out: `git -C $PLANS fetch origin
    claude/project-thread-fq426a && git -C $PLANS checkout claude/project-thread-fq426a &&
    git -C $PLANS pull --ff-only`.
  - `CAND` must be the PR B head after review B2 (bafdd454 or later). A later commit that changes
    only tests or docs does not move results.
- **L5 projection.** If L5 streams, `walked_cells` (rows x M x passes) undercounts its ladder
  passes, which evaluate up to four rungs each. With S6's 8 GiB budget it walks whole and the
  projection is consistent with L1 and L3.
- **Brief order.** The brief lists L4 first. Keep it, but under S6 it belongs to the "beside
  Part 1" phase.

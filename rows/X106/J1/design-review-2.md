# X106 part J1 design review, round 2

Stage: **plan review, second round** (procedure "Review the plan before implementation").
Reviewed: `rows/X106/J1/comparison-plan.md` rev 2 as it stood at 2026-11-18 00:33 UTC
(md5 `c6a27d9d`, candidate named as `7b51ee42`). The file changed during this review, from a
version naming `b2f092b1` to this one, which adopts implementation review major 1. Round 1:
`design-review.md` (REVISE, findings 1 to 17). Binding context: `rows/X106/plan.md` rev 3
sections 2 and 3.10, `external-review/scaling-assessment-2026-11-14/review-procedure.md`.
Harness: `evidence/2026-11-15/` (`child.py`, `drive.py`, `stats.py`, `witnesses.py`,
`replay.py`, `sentinels.py`, the `*-b2f092b1.log` and `*-7b51ee42.log` files) and
`runner-brief.md`. Code: cleverly-tmle `claude/project-thread-csqt70` at `b2f092b1` and
`7b51ee42` against main `5d34744c`. The implementation is reviewed separately
(`implementation-review.md`); this review covers the plan. Reviewer: independent design review.

A plan-review READY permits the acceptance runs under the reviewed plan. It accepts no
optimization claim.

## Verdict

| component | verdict | gating findings |
| --- | --- | --- |
| J1 SurvivalCTMLE candidate retention (E, bitwise) | REVISE | 1 |

Rev 2 resolves all 17 round-1 findings. The new design is described correctly, with one
exception: the live-position bound grows with the number of horizons (finding 2). The cells,
witnesses, harness and routing are sound apart from the wide cell's limit. That limit scales the
candidate's own 10k peak linearly in n, so it cannot detect growth in p. Growth in p is exactly
what the "No guard" section relies on not happening (finding 1). The fixes are edits to the plan
text and the harness. A rev 3 that adopts finding 1 as written, plus the minors, can go to the
runner once the owner checks the diff. It does not need a third full review.

Counts: **blocker 0, major 1, minor 5, nit 4.**

## How the checks were made

These were small runs on this container, which has 1 core and 15 GiB. That is not the
assessment's machine class, so none of them counts toward a pilot. Thread variables were at 1,
and the arms were selected by `PYTHONPATH` with `/home/user/wt-base` and `/home/user/wt-cand`.
The harness was copied to a scratch directory, with its own `sentinels.json` and
`results.jsonl`, so nothing in the evidence directory was written. The scratch directory was
deleted afterwards.

| check | result |
| --- | --- |
| peak live `_Position` objects over a whole fit (weakref on every `position()` return), candidate `b2f092b1` / baseline | timing law n = 3,000: 6 / 50 (bound 4 + 3 = 7). Instrument law: 7 / 115 (bound 7). W4 heavy censoring, 3 horizons: 9 / 126 (bound 4 + 5 = 9). W7, 3 regimens on 2 arms: 7 / 84 (bound 7). S1 law n = 2,000, T = 4, horizons 1..4: 11 / 233 (bound 4 + 7 = 11). The bound is tight, and it grows with horizons (finding 2) |
| 10k timing law, 3 pairs through `drive.py` (`b2f092b1`) | all bitwise, isolation true. Fit wall, candidate over baseline: 1.070, 1.013, 1.030 (geomean 1.037). Whole-process peak 273 vs 439 MiB. Import ends at 212 MiB and the fixture at 240 MiB in both arms |
| incremental fit RSS against p, S1 law at n = 5,000, T = 4, horizons 1..4 | candidate: 47 MiB at p = 2, 49 MiB at p = 6. Baseline: 233 MiB at p = 2, 2,020 MiB at p = 6. Fit wall rises about 5× with p in both arms, from the O(p²) search |
| distinct row-mask bytes in the fit caches after a fit, S1 law n = 1,500, 3 selection folds | `b2f092b1`: 72 bytes per subject at p = 2 (48 entries), 835 at p = 6 (559 entries), one mask set per entry. `7b51ee42`: 6 bytes per subject at p = 6. This confirms implementation review major 1 and its fix |
| W4, W7, W8, W9 at `7b51ee42` (the worktree moved under a run, see below) | bitwise to baseline. W7 warning hash `199e36f4` equal at both arms. The sentinel check refused isolation, correctly, because `path` changed between the commits |
| fast suite at `7b51ee42`, collection only | 14 retention tests and 68 existing tests (82), as the plan says |

While this review was running, `/home/user/wt-cand` moved from `b2f092b1` to `7b51ee42`, because
other work shares the scratch worktrees. `drive.py` refused only because `path()`'s code hash
changed. A commit that left `path()` alone would have passed (finding 4).

## Round-1 findings

| # | round-1 finding | resolution in rev 2 |
| --- | --- | --- |
| 1 | W3's duplicate column is dropped | **Resolved.** W3 is replaced by natural ties on W1 and W2. The fast suite asserts several moves tied at one pass's minimum and a restart. Mutation (a) runs on the instrument law and is checked against the unmutated source. W3c (coarsened risk) stays descriptive |
| 2 | W7 vacuous on the instrument law | **Resolved** in the fast suite (`0 < c2 < c3` on the separation law), and W7 now runs on W9's law. The harness half of the claim is not implemented (finding 5) |
| 3 | "No guard" ignored p and T | **Resolved for p** at `7b51ee42`. Positions are bounded independently of p, and the fit caches share each branch's masks (6 bytes per subject at p = 6, against 835 at `b2f092b1`). The T part is misstated (finding 2), and the cell meant to test the claim cannot (finding 1) |
| 4 | W4 has no all-censored node | **Resolved.** The claim is dropped. A crafted training mask in the reference-mechanism test is asserted to reach `ALL_CENSORED`, also with `evaluate_at_observed` |
| 5 | bound derivation, loop-variable leak | **Resolved.** The leak is gone with `visit`. The bound is written as a sum and measured tight (7, 9, 11 above) |
| 6 | no rule mutant drives a rebuild | **Resolved.** A last-minimum `greedy_rule` mutant, `rebuilt > 0`, one rebuilt key at `n_steps > 0`, and byte equality |
| 7 | digest omits statuses; probe digest | **Resolved.** `child.py` hashes statuses, `identified_effect`, `fitted_method`, both summaries without the new row, `mechanism` and the caught warnings, with no depth cutoff, and refuses unknown objects |
| 8 | summary row undeclared | **Resolved.** The row is declared in the plan and the option table, and tested (`facts["Solves"]`) |
| 9 | runtime and routing | **Resolved.** About 2 h goes to a run-only runner thread under `runner-brief.md`. The 100k cells share their pilot and pairs |
| 10 | kernel high-water | **Resolved.** `ru_maxrss` is recorded at the fit end marker |
| 11 | lenient counts | **Resolved.** A missing count raises a `RuntimeError` naming the key, and the length is asserted |
| 12 | replay misses boundary keys | **Resolved.** glower, binarized and s2 keys are added. Equal at both arms at `b2f092b1`, and the `7b51ee42` candidate lines equal the baseline lines |
| 13 | uncovered dimensions | **Resolved**, with the horizon caveat of finding 2 |
| 14 | unscored key built silently | **Resolved** as a `RuntimeError`, which survives `python -O` |
| 15 | planning ids in source | **Resolved** in source |
| 16 | naming, typing | **Resolved.** `_PathCounts`, and a typed `_selection_record` |
| 17 | tie source unnamed | **Resolved** in change item 2 and the `path` docstring |

## New findings

### 1. Major. The wide cell's limit cannot detect growth in p, so it does not test "No guard"

The rule is "peak RSS at most 2 × its 10k S1 peak × 5". The reference is the candidate's own
10k peak at the same p = 6 and T = 4. Any retention that grows with p is therefore already inside
the reference, and it scales with it. The limit can fail only if memory grows faster than
linearly in n. No retention in this code does that. The limit is also loose. It multiplies the
fixed import and fixture cost (240 MiB) by 5. From the 5,000-subject run, the candidate's
expected 50k peak is about 240 + 10 × 49 MiB, roughly 0.75 GiB, against a limit of about
4.3 GiB. The "No guard" REVISE trigger therefore reduces to "memory-guarded above 12 GiB".

A pair over p, at the same n and T, does discriminate. On the S1 law at n = 5,000, the
candidate's incremental fit RSS is 47 MiB at p = 2 and 49 MiB at p = 6. The baseline's is
233 MiB and 2,020 MiB. The per-entry masks of `b2f092b1` would have stayed under any useful
floor at 10k. The fast-suite mask-identity test catches those, so the cell only needs to catch
gross growth.

Fix, before runs:
- Add a stress pair **S1p2**: S1's law without the four added columns (p = 2, T = 4, horizons
  1..4, 10k), both arms, one run each. Rule: the candidate's incremental fit RSS at S1 (p = 6)
  over S1p2 (p = 2) is at most 1.25, with a 20 MiB floor. Record the baseline's ratio beside it.
- Restate the wide limit on incremental fit-stage RSS, so the fixed cost is not scaled: at most
  2 × 5 × the candidate's S1 incremental fit RSS. Alternatively, use the derived retained bytes
  (4 + k) × 9 × n·T·L × 8 with a declared factor.
- Tie the "No guard" REVISE trigger to S1p2 as well as to the 1m and wide cells.
- Add S1p2 to the runner brief (about 2 min per arm at 10k).

### 2. Minor. The position bound grows with horizons, so the peak is not linear in T

The plan says "at most 4 + k, independent of p and T" and calls the peak "linear in n and in
T". But k counts the finished `(arm, horizon)` keys, so it can reach arms × horizons − 1. With
horizons equal to the grid, that is 2T − 1 for two arms. The measured peaks reach the bound
exactly: 7 at two horizons, 9 at three and 11 at four. Each retained position holds about nine
`(n, T, L)` arrays, so the retained bytes are O((4 + arms·H) · n·T·L). That is quadratic in T
when H = T. The baseline is worse, and none of the declared cells is endangered, so this is a
statement error, not a risk.

Two other things belong in "What remains". `run_selection` keeps every key's chosen position,
but `assemble_mechanism` reads only the diagnostic horizon's candidates (`collaborative.py`,
`positions[(plan.label, horizon)].candidate` at `horizons[-1]`), and `_regimen_fit` has already
been computed by then. Keeping only the diagnostic horizon's candidates would make k at most
arms − 1. Separately, `_g2_design` builds a transient design of O(n·p) floats per node and level.
It is the size of the data, but it is not "constant in p".

Fix: restate the bound and the peak with H. Either keep only the diagnostic horizon's positions,
or say why all of them are kept. Add the O(n·p) transient design to "What remains".

### 3. Minor. The plan's budget list does not match the brief or `drive.py`'s defaults

The plan gives "120 s at 10k". S1 at 10k took 138.7 s and 142.4 s on the cloud class, so S1
would time out under the plan's own budget. The brief passes `--budget 600` for S1 and S2 and
`--budget 1800` for the `tracemalloc` runs. The plan names neither. `drive.py` defaults 50k to
120 s, so the wide cell depends on the brief's `--budget 3600`. The plan is the document fixed
before runs (plan 2.2), so it must carry the budgets the runner uses.

Fix: list S1, S2 and S1p2 at 600 s, every `--trace` run at 1,800 s and the wide cell at 3,600 s
in the plan's Budgets bullet. Optionally, make `drive.py` read case-specific defaults, so that
running without a flag cannot censor a cell.

### 4. Minor. The harness checks a sentinel but not the commit

`drive.py` refuses a run whose `_HazardSelector.path` code hash differs from `sentinels.json`.
`child.py` records `git rev-parse HEAD`, but nothing compares that with the declared
`BASE_SHA`/`CAND_SHA`. A final-head commit that touches only `_Mechanisms`, for example the mask
sharing of `7b51ee42` without its `RuntimeError` edits, would pass the sentinel with a stale
worktree. This review saw the shared scratch worktree move mid-run.

Fix: have `sentinels.py` also write each arm's expected HEAD, and have `drive.py` refuse a record
whose `head` differs. A runner machine with dedicated worktrees, as the brief sets up, is then
covered by the check and not only by the instruction that nothing else runs.

### 5. Minor. The harness does not record W7's count, as the plan says it does

Semantics says the harness "records the count beside W9's two-regimen count, which must be
smaller". `child.py` stores only a SHA-256 of the sorted warning texts (`parts["warnings"]`), so
neither count appears in `results.jsonl`, and nothing compares them. The fast-suite double-count
test does assert `0 < c2 < c3`.

Fix: either emit the aggregate `ConvergenceWarning` text, or its leading count, in the child's
result line and have the brief report W7 against W9, or change the sentence to point to the
fast-suite test.

### 6. Minor. `stats.py` mislabels the ratio when it is inverted

With `--candidate-over-baseline`, the geometric mean is still printed under
`ratio_base_over_cand_geomean`, though it is candidate over baseline. In the 10k check it printed
1.037 under that key. A runner that copies keys into its report can state the time ratio upside
down.

Fix: name the key after the direction, for example `ratio_geomean` plus a `direction` field.

### 7. Nit. Records of regimens that share an arm repeat that arm's counts

`replace(record, arm=plan.label)` gives a reused regimen's record the counts of the search it
shares. Summed over `result.selection`, `target_solves` counts that work twice. The docs sentence
says the record "counts the search's work". Say that regimens on one arm report the same search.

### 8. Nit. The time limit covers p = 2 only

Every candidate build now re-predicts g1 and g2, at a cost proportional to p
(implementation review minor 2). The 1.15 limit is claimed at the probe's p = 2. Report S1's and
the wide cell's time ratios descriptively, and say that the limit covers p = 2.

### 9. Nit. No `environment.json`

The plan says the machine record goes to `environment.json`. The brief only reports `nproc` and
`free`. Have the brief write `environment.json`: package versions, thread variables, core quota,
memory, both SHAs and the sentinels.

### 10. Nit. The replay digest is narrower than the cell digest

`replay.py` hashes `estimates`, `fits`, `selection` and the warnings. `child.py` also hashes
`mechanism`, the statuses and the summaries. That is enough for the study's outputs, but the plan
should say which digest the replay uses.

## Checks with no finding

- **Design description.** These match `b2f092b1` and `7b51ee42`: fits-only caches with the same
  `_predict` and design calls, all-censored nodes set before each split's predictions, and
  disjoint predicted rows across splits; no pair cache; visit-as-accepted retention, with the
  latest accepted, the pass best and the one being built; folds first and only the chosen
  position kept; and the strict counts.
- **Bitwise evidence.** W1 to W9 and W3c are equal at both arms at `b2f092b1`. The `7b51ee42`
  candidate digests equal the baseline's. My W4, W7, W8 and W9 reruns, and three 10k pairs, were
  bitwise. The seven replay keys are equal.
- **Cells and counts.** The primary 100k rule (lower bound at least 1.5, against a prototype
  ratio of about 3.0) and the time rule (at most 1.15, against about 1.06) leave room for the
  2.2 formula at about 7 to 12 pairs, unless the cloud-class noise is high. In that case the plan
  correctly ends in REVISE above 30. The 10k cells, the 300k descriptive pairs and the 1m
  censoring rule are as plan 2.2 requires. The 1m candidate projects to about 5 to 6 GiB, under
  the 12 GiB guard.
- **"No guard" with respect to plan 3.10.** Part-J guards belong to J2, and J1 adds no row-sized
  object that grows with p at `7b51ee42`. Once finding 1 gives it a discriminating cell, the
  section is justified.
- **Routing and resume.** `drive.py --out` resumes per pair and arm, and keeps non-completed runs
  as results. The brief forbids retries, keeps results outside git checkouts, and has the runner
  keep the session active by polling.

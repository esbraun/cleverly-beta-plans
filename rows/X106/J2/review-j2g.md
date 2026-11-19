# X106 J2g review: hazard held cells counted by key (design, implementation, acceptance)

Reviewer: independent Opus review, 2026-11-19. Baseline main `2e52eb6` (`/tmp/claude-0/wt_post`);
candidate `claude/x106-part-j2g` `468e914` (code and tests) plus `11dcbcd` (roadmap), in
`/tmp/claude-0/wt_j2g`. Read: comparison-plan "Rev 9a", plan.md 2.1 to 2.3, the J2e and J2f
precedents in comparison-plan, design-review-j2d finding 2, acceptance-j2g.md, the j2g evidence
directory and the plans repo's git order.

## Verdict: REVISE

Major 2, should 3, minor 3.

The code change is correct: the new `_held_cells` is exactly equal to the dense one for every input
the three callers can pass, it is faster per call in every regime I timed, and the unit tests kill
every plausible wrong implementation I tried. The memory claim holds for the function. The REVISE
is about acceptance: two of the four timing cells were passed under rules that differ from the
declared rule and from plan 2.2, after their data had been seen. Both can be fixed cheaply with
fresh pairs. One formatting fix (CI gate) and a scoped roadmap claim are also needed.

## Findings

1. **major: P3 passed on a rule chosen after its data was seen, and fails even that rule's count.**
   Evidence: `runs.sh` (commit `cca844f5`, before the runs) declares P3 as a ratio with upper95 at
   most 1.05 and "a cell short of pairs follows stats.py pairs_needed once". The 8 pairs give ratio
   upper95 1.159 and `pairs_needed` 789 (recomputed from `accept.jsonl`: geomean 1.020, upper95
   1.1591, need 789). Under the declaration and plan 2.2 (M10: "If n exceeds 30, the verdict is
   REVISE ... never an acceptance"), P3's verdict is REVISE (inconclusive), not pass. The floor
   reading was written into `runs.sh` in commit `41a87537`, the same commit that holds the 8 P3
   results (`accept-n1.log`), so it was declared after the data were seen. It then re-reads the
   same 8 pairs with no new run. The acceptance record says this openly, which is to its credit,
   but openness does not make a re-read valid. Also, the J2e precedent the rev cites does not read
   the floor on whatever pairs exist. J2e-N1 (comparison-plan.md:613-618) and J2f-N1
   (comparison-plan.md:773) size N1 on differences from a fresh 5-pair pilot "with the upper 80% SD
   and the halved gap". On these 8 pairs that rule asks for 12 pairs (mean difference +0.0039 s,
   upper95 +0.0258 s, need 12), so the cell is short even under the rule chosen afterwards.
   Required: record P3 as REVISE under its declared rule in acceptance-j2g.md and the plan, and
   drop "pass on the floor". Declare P3b in `runs.sh` and commit it before any run. P3b should be
   assessment `hazard` at 10k, `--laps 5`, plan 2.2 small-data limits as J2e-N1 used them (wall
   ratio 1.10 or the 0.05 s floor on paired differences). It needs a fresh 5-pair pilot with a new
   seed, the count on differences by the J2e rule (REVISE above 30), and fresh acceptance pairs with
   another new seed. Pilot pairs do not count (R6). This costs about a minute of machine time.

2. **major: P1 was accepted at 51 pairs, beyond the plan's cap of 30 and counting its first pairs.**
   Evidence: P1's declared 5 pairs give upper95 1.079 (above 1.05), and `pairs_needed` is 51. Plan
   2.2 caps the count: "If n exceeds 30, the verdict is REVISE (redesign the measurement or the
   claim), never an acceptance at 30 pairs (M10)", and "Pilot pairs set n and do not count toward
   it (R6)". The row's own precedent applied this: J2f's a2 was REVISE at a count of 56 against
   1.05 (comparison-plan.md:873). J2g ran to 51 in total, the original 5 plus 46 under the same seed
   202 (`accept-path.log`, 51 lines; acceptance table "51 (5 + the 46 ...)"), and accepted at
   upper95 1.001. The declaration "follows pairs_needed once" does not say it lifts the 30 cap, and
   plan 2.2 lets a part loosen a default only "saying why before runs". Adding pairs until a
   nonregression bound passes is the optional stopping that M10 exists to prevent, even though the
   outcome here is not in doubt (finding 5 below and the microbenchmark show the change removes
   work). The underlying cause is the same for P1, P2 and P3: J2g declared fixed counts with no
   pilot, unlike J2e and J2f, and no design review of the cells ran before the acceptance runs (plan
   2.2 asks for one). That review would have caught this, P3's missing floor and M1's fixture.
   Required: record P1 as REVISE at its declared count (5 pairs, upper95 1.079), and label the
   51-pair figure descriptive. Then either (a) declare P1b before runs, with a fresh 5-pair pilot
   (new seed), the count by the 2.2 rule (the 51-pair SD predicts about 17, under 30) and fresh
   acceptance pairs (another new seed), or (b) withdraw P1, stating before any run that 10k
   small-data nonregression rests on P3b and large-n nonregression on P2. For J2d and later parts,
   use the pilot-then-count design of J2e and J2f.

3. **should: the M1 and M1b record needs two corrections. As a post-hoc cell, M1b is acceptable
   only because a traced peak is deterministic.**
   Evidence: M1 failed its declared limit (traced fit peak ratio 0.482 against 0.25, five identical
   per-pair ratios), and both the plan and the acceptance record say so. M1b was declared after M1
   failed, on the fixture the limit came from. It is a fixture swap after a failure, so it cannot be
   an independent test, as the record admits. I accept it as a confirmatory measurement for one
   reason: `tracemalloc` peaks here do not vary between pairs (spread 0 in both cells), so extra
   looks gain nothing statistically. The swap fixes a declaration error, M1's fixture not matching
   its limit's source, and does not search over fixtures. Two statements in the record are wrong or
   unsupported:
   (a) acceptance-j2g.md:22 and :27 say "546 to 45 MiB" "had already been seen". No committed
   evidence I found holds a 45 MiB candidate figure. design-review-j2d.md:44 has only the baseline
   546.3 MiB, and nothing in `evidence/2026-11-19-j2d/` or the j2g directory has a candidate path
   peak near 45 MiB. M1b measured 81.2 MiB for the candidate, not 45. So the figure was a
   projection that did not hold.
   (b) M1b used 3 pairs, under the plan 2.2 minimum of 7, with no reason given.
   Required: replace "546 to 45 MiB ... had already been seen" with what was actually known (the
   baseline 546 MiB measured; the candidate figure a projection, or cite where 45 MiB was measured)
   and note that the measured candidate is 81 MiB. State that 3 pairs suffice because the traced
   peak is deterministic. Keep M1 recorded as failed wherever the cells are summarised.

4. **should: the roadmap claim quotes only the favourable fixture.**
   Evidence: `docs/roadmap.md:608` (candidate) says the change "cut the traced peak of a
   twelve-node fit at 10,000 rows from 560 to 81 MiB". That is M1b's fixture, where treatment varies
   freely and there are many distinct paths. On the declared M1 fixture, where treatment rarely
   switches, the same twelve-node 10k fit went from 162 to 78 MiB. The saving scales with the number
   of distinct observed paths, and the sentence does not give that condition. CLAUDE.md asks that a
   condition a claim needs stays in.
   Required: state the condition, for example "... which cut the traced peak of a twelve-node fit
   at 10,000 rows from 560 to 81 MiB when treatment varies freely between nodes (from 162 to 78 MiB
   when it rarely switches)". Or quote the lower saving.

5. **should: both changed files fail the pinned formatter, which CI gates.**
   Evidence: `ruff format --check` (ruff 0.16.1, the `pyproject.toml:83` pin) reformats
   `src/cleverly/longitudinal/hazard.py` at the `without_event = np.bincount(...)` statement (about
   line 2504). It also reformats `tests/unit/test_hazard_held_cells.py:35-36`, the hand-wrapped
   generator in `_inputs`. `.github/workflows/ci.yml:23` runs `ruff format --check .`. The baseline
   hazard.py is clean. `ruff check` passes. mypy passes on hazard.py, and tests are outside mypy's
   `files`.
   Required: run `ruff format` on the two files.

6. **minor: the plan's memory order omits two terms.**
   Evidence: comparison-plan "What changes" says memory falls to `O(n_followers + TKJ)`. The new
   body also builds several `(n, T)` boolean temporaries for the follower mask, plus
   `events[rows, nodes]` (`n_followers × J` floats), its boolean copy and one float conversion per
   cause in `bincount`. The order is `O(nT + n_followers·J + TKJ)`. This does not change the
   conclusion. The unit witness measures 3.47 MB against its 6.0 MB limit, and the dense body
   measures 120 MB.
   Required: correct the order in the plan text.

7. **minor: the bounded-node test checks `excluded` only for `None` and uses one random draw.**
   Evidence: `tests/unit/test_hazard_held_cells.py:58-74`. `excluded` is derived from `empty` and
   `full` by unchanged code, so equality of those two implies equality of `excluded`, and this does
   not leave the change unwitnessed. Still, of the six mutations I injected (finding list below),
   the bounded test alone catches only two. A cheap strengthening is to compute the dense
   `excluded` with the same three lines and compare it, over a few seeds.
   Required: optional, but recommended because the bounded path is the one place the outputs are
   combined further.

8. **minor: "key sets are the treatment levels" is slightly loose.**
   Evidence: comparison-plan "Not changed" says `soft_held_cells` and `separable._held_cells` key
   on treatment levels. At a mixed modified-treatment-policy node the keys are the codes of the
   observed categorical component combinations (`hazard.py:1866-1872`, read by
   `hazard_backward.py:428`). These are fixed by the design's levels and do not grow with n or T,
   so the conclusion stands. The backward multi-node slots key on the node's levels
   (`hazard_backward.py:476-505`).
   Required: say "treatment levels or categorical component codes, fixed by the design".

## Checked, not findings

- **Exact equivalence.** The filter `at_risk & (w > 0) & (0 <= key < K)` drops exactly the rows the
  dense `keys == arange(K)` comparison never matched, including negative, out-of-range and very
  large (2^40) keys, NaN and zero weights. The index `nodes * K + key` is in `[0, T·K)`, so the
  `bincount` length is exactly `T·K` and the reshape is safe. Presence comes from an unweighted
  count. Event and event-free counts are sums of 0.0 and 1.0, exact below 2^53. The old `einsum`
  on booleans returned booleans (an OR), and the new float counts compared with `== 0` give the
  same masks. Output dtypes (bool) and shapes match. A scratch harness compared old and new on: no
  followers, all-zero weights, n = 0 with 1-D and 2-D keys, K = 0, T = 0, int32 keys,
  non-contiguous 1-D keys (the policy caller passes `slots.keys[:, 0]`), NaN and negative events,
  2^40 keys, and `np.int64` K. All were equal.
- **Two inputs where the new code raises.** J = 0 makes `np.stack` raise on an empty list (the
  dense body returned `(T, K, 0)`), and float keys fail the `bincount` cast. Neither is reachable.
  `event_indicators` always yields J ≥ 1, because `cause_event` is `None` without cause labels
  (`data.py:2077`, `:3045`) and then the event is used as one cause. All three callers pass int64
  keys (`hazard.py:1728`, `:2424` `observed_cells`, `:1859-1874` `MTPSlots.keys`, `:1981-1984`).
- **Callers.** Level keys `(n,)` at `hazard.py:1729`, prefix keys `(n, T)` at `:1767`, and level
  or MTP keys `(n,)` at `:1989`. `n_cells` is a Python int at each. The bounded-node block is byte
  for byte unchanged.
- **Unit tests.** `pytest -q tests/unit/test_hazard_held_cells.py`: 4 passed in 0.13 s, fast tier,
  no `slow` marker. I injected six mutations into the new body: no upper key filter, transposed
  index, `all` for `any` in the event-free count, no weight filter, `events >= 0`, and cause 0
  counted for every cause. The level-key and prefix-key equality tests killed all six. The memory
  witness has a 1.7× margin (3.47 MB measured, 6.0 MB limit), and the dense body exceeds the limit
  20×, which matches the recorded mutation control (120.1 MB).
- **Bitwise evidence.** `bitcompare.out` shows 23 of 23 equal, covering deterministic path fits at
  4, 8 and 12 nodes, a policy path fit with three coins, MTP, competing risks, node bounds, weights
  and the other hazard families. The H17 refusal is the same on both arms.
- **Other `(n, T, K)` arrays on the path.** `path_slots` builds `(n, T, U)` arrays (U slots, not
  K). `HazardInputs.empty_full` on a path state is `(n, T, U, J)`. `_multinode_boundary_cells`
  keeps one `(n,)` mask per held cell a regimen reads, which is at most T per static regimen and
  capped by H17 for policies. `soft_held_cells` (`hazard_backward.py:552`) and
  `separable._held_cells` (`separable.py:1097`) keep dense `(n, S or T, K)` indicators over keys
  fixed by the design. The plan's "not changed" note is right in substance (finding 8 is wording).
  None of these grows with the number of distinct paths.
- **Timing, P2.** At `hazard_t8` 100k, 7 pairs give geomean 1.023 and upper95 1.049 (recomputed
  1.0489). This passes as declared, and "P2 passed as declared (1.049)" states it correctly; it
  claims no speed-up and no absence of a 2% change. A real slowdown is not plausible from the code.
  A single-core microbenchmark of the function alone gave, new against old: 20.3 against 22.6 ms
  (n 100k, T 8, K 2, J 1), 35.3 against 50.9 ms (J 2), 0.77 against 1.36 ms (10k, T 4), and 2.5
  against 465 ms (10k, T 12, K 1,500 prefix keys). The +2.3% point estimate is noise or drift, not
  the change. The record could add this microbenchmark as context, but it should not replace the
  paired cell.
- **Isolation.** The sentinel is the `_held_cells` code hash, which differs between arms. The
  candidate HEAD in `sentinels-J2g.json` is `468e914`, and the branch HEAD `11dcbcd` adds only the
  roadmap line. Every pair records `isolation_ok` true and equal digests.
- **Declaration order.** The bitwise cells (`69464391`) and the acceptance cells (`cca844f5`) were
  committed before their runs. The sentinel commit (`b117bc87`, 07:21:55) to the first-pass
  results (`41a87537`, 07:34:10) is consistent with the run lengths. The M1b and P1-extension
  declarations precede their logs (`bc4541b6`). The rev 9a P3 floor reading does not precede its
  data (finding 1).
- **Scope of the roadmap entry.** "Treatment at several nodes and no covariate after baseline"
  matches `is_multinode` and the multi-node time-varying refusal (`hazard.py:2010-2023`,
  `refuse_multinode_time_varying`). "Identical results" is supported by the bitwise cells and the
  unit equality tests.

## Second pass (2026-11-19, after plans commits `afabe2da` to `20834ce1` and code `f01f9f5`)

### Verdict: READY

Major 0, should 0, minor 2 (both are wording in the acceptance record and do not block).

### How each first-pass finding was resolved

- **Finding 1 (P3) is resolved.** P3 is recorded as REVISE under its first declaration
  (acceptance table: upper95 1.159, `pairs_needed` 789). The floor reading and P1's 51 pairs are
  kept as descriptive records only. P3b was declared in `afabe2da` (08:31): pilot seed 207,
  sized on differences as J2e-N1, fresh acceptance seed 209, limit ratio 1.10 or the 0.05 s floor.
  The pilot ran later (`pilot9b-n1.log` mtime 12:13:03). Its count of 18 was committed in
  `5b3238bb` (12:13:23), and the 18 acceptance pairs finished at 12:15:48 after 2.2 minutes of
  runs, so they started after that commit. Recomputed from `accept9b.jsonl`:
  - pilot mean difference −0.019 s, which sizes 18 pairs;
  - acceptance ratio geomean 1.036, upper95 1.0798 (limit 1.10);
  - acceptance difference mean +0.007 s, upper95 +0.0154 s (floor 0.05 s).

  Both limits hold, the pilot pairs were not counted, and all 36 runs show `isolation_ok`, head
  `2e52eb6` or `f01f9f5`, and equal digests.
- **Finding 2 (P1) is resolved. The P1, P1b, P1c sequence is not optional stopping.**
  - P1 is REVISE as declared.
  - P1b (declared in `afabe2da`) had a pilot geomean of 1.006, upper95 1.0715, sd_log 0.051 and
    a count of 56. That is above 30, so it was recorded as REVISE at the pilot and no acceptance
    pairs ran. This is the plan 2.2 M10 outcome applied as written.
  - P1c then changed the measurement: median of 7 laps instead of 3, with the same fit, arms and
    limit. Plan 2.2 M10 names this option ("redesign the measurement or the claim").
  - P1c was declared in `5b3238bb` with the P1b result, before its own pilot (`pilot9c-path.log`
    mtime 12:25:26, 9.6 minutes of runs, so it started after 12:13). The declaration fixes fresh
    seeds 210 and 211, the same count rule, and a fallback stated in advance: if P1c failed, no
    time claim for path fits, with the merge decided by the reviewer and the X106 lead.
  - The count of 9 was committed in `95c7a32e` (12:25:41). The 9 acceptance pairs ran for 16.4
    minutes and ended at 12:42:06, so they started at about 12:25:42, after that commit.

  The redesign does not depend on the direction of P1b's result. It reduces within-run noise, and
  P1b's point estimate was neutral (1.006). It is one redesign with a stated stop. At most two
  valid looks at the claim (P1b, P1c) bound the false-pass rate near twice one look's one-sided
  2.5%. The result also agrees with the code: the dense `_held_cells` costs about 0.47 s per call
  at this size against 2.5 ms for the new one (first pass, microbenchmark). That matches P1c's
  roughly 4% speed-up on a 6.5 s fit. Recomputed: P1c pilot geomean 0.974, upper95 1.0115, count
  9; acceptance geomean 0.960, upper95 0.9803 (limit 1.05). All 28 runs are isolated with equal
  digests, in random arm order. Condition: no further P1 variant may be added. The record's
  fallback already says so in effect.
- **Finding 3 (M1 and M1b) is resolved.** The record now says the 45 MiB figure was an
  uncommitted probe at R 1, F 1, while M1b runs R 2, F 3 and reads 81 MiB. It calls M1b
  confirmatory, not independent, and gives the 3-pair reason (traced peaks identical to 0.01 MiB).
  See minor A for one sentence left over.
- **Finding 4 (roadmap) is resolved.** `docs/roadmap.md:608` at `f01f9f5` gives both fixtures
  (560 to 81 MiB, and 162 to 78 MiB "where treatment rarely switches") and says the saving grows
  with the number of distinct observed treatment paths. Both figures are traced fit peaks from the
  acceptance table. 162 to 78 comes from M1, which failed only against its 0.25 limit; the
  measurement itself is valid.
- **Finding 5 (ruff) is resolved.** `f01f9f5` changes only formatting and the roadmap line
  (`git diff 468e914 f01f9f5`: hazard.py 3 lines re-wrapped, test file 2 lines re-wrapped).
  `ruff format --check` and `ruff check` pass on both files. The `_held_cells` code hash is the
  same in `sentinels-J2g.json` and `sentinels-J2g-b.json` (`2bd3e93f…`), which confirms the
  function is unchanged. The first-pass M1, M1b, P2 and bitwise evidence on `468e914` therefore
  applies to `f01f9f5`.
- **Findings 6 and 8 are resolved.** comparison-plan.md:1231 now gives
  `O(nT + n_followers·J + TKJ)`, and line 1234 names "treatment levels or the categorical
  component codes of a mixed node".
- **Finding 7 is not done.** It was optional, and its rationale stands: `excluded` is derived by
  unchanged code from `empty` and `full`, which are value-tested.

### Minor (second pass)

A. **acceptance-j2g.md, "What failed and what was added (first pass)", has two stale sentences.**
   (1) The first sentence still says "M1's limit came from the J2d grid fixture (546 to 45 MiB at
   T 12, 10k)", which the corrected sentences below it contradict (45 was a probe at R 1, F 1, not
   a grid figure). (2) The P3 paragraph still ends "Rev 9a reads it on paired differences ...
   Both deviations are for the reviewer to accept or reject", which the review section above
   supersedes. Required: reword the first sentence (for example "the baseline's 546 MiB in the
   design review, and a probe's 45 MiB for the candidate"). Mark the P3 paragraph as superseded:
   the reading was rejected, P3 is REVISE, and P3b replaces it.

B. **The acceptance record's header still names candidate `468e914` and "Rev 9a" only.** The
   outcome line above it names `f01f9f5`. Required: say that the first pass ran on `468e914` and
   rev 9b on `f01f9f5`, with identical `_held_cells` code hashes, so the pull request is opened
   from `f01f9f5` or later.

### Checked in the second pass, not findings

- **Every rev 9b and 9c figure reproduces** from `accept9b.jsonl` with an independent script (same
  formulas as `stats.py`: t interval on paired logs or differences, upper-80% SD, halved gap,
  minimum 7).
- **Labels are separate.** `pilot9b`, `accept9b`, `pilot9c` and `accept9c` keep pilot pairs out
  of the acceptance sets. Arm order is randomised in every set.
- **P2 is unchanged** (7 pairs, upper95 1.049 at the 1.05 limit) and stays a pass as declared.
  The first pass found no plausible slowdown in the code.
- **Machine load.** Rev 9b was declared for a quiet machine, but J2d evidence commits overlap in
  time (`5b3238bb` also carries J2d refit output). Concurrent load adds noise to both arms of a
  randomised paired design, not bias. The cells passed with that noise included.
- **Code at `f01f9f5`:** `pytest -q tests/unit/test_hazard_held_cells.py` passes (first pass, same
  code), and formatting and lint are clean.

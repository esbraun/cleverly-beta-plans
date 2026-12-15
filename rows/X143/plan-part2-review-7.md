APPROVE

# Review 7 of `rows/X143/plan-part2.md` rev 7 (X181-F4, balance over time at 100k)

Read: plans `claude/x143-part2-plan` at `9dac880a` (plan rev 7, review 6 and its remediation,
implementation review part 2-2 and its remediation, `evidence/part2/` README, `gate5.sh`,
`gate5.out`, `p03_scale.py`, `progress.md`), the plans reflog, the draft PR body `pr-part2.md`, and
worktree `p2` at `2680d0d6`. Ran `tests/unit/test_balance_time_scale.py` (101 passed, `-n 2`, 9 s)
and two mutants of my own through a pytest plugin outside the repo. No 100k run was made, and no
repository file was edited.

## Verdict in one paragraph

Gate 5 was run under a rule fixed before it, and the reading follows that rule. The reflog shows
plan rev 7, with section 4's owner rule, committed as `3db90ed1` at 16:08:10Z. The first
process of gate 5 started at 16:08:18Z. `git diff 3db90ed1 9dac880a` leaves `plan-part2.md`,
`gate5.sh` and `p03_scale.py` untouched, so the rule was not loosened after the data came in.

Every median, the factor, the limit, the audit-machine estimates, the RSS maxima and the digest
in the README and the PR body match `gate5.out`. The bitwise claim holds:
- the digest agrees in all ten 100k calls, and it covers the rows and the band fields;
- the oracle runs against frozen copies and passes;
- two new mutants (a reversed key, and a sample read off the wrong rows) are caught.

The modules measured at `590cdf76` hash the same as the head's (`2680d0d6`), and nothing the
merge from main brings in touches the balance path. The findings below are disclosure and
wording points. None of them changes the verdict.

## Arithmetic check against `gate5.out`

| quantity | from gate5.out | README / PR |
| --- | --- | --- |
| audit `covariate_balance` sorted | 107.08, 111.74, **114.44**, 116.19, 121.42 | 114.44 ✓ |
| audit plot sorted | 111.18, 112.73, **114.58**, 117.92, 118.07 | 114.58 ✓ |
| head `covariate_balance` sorted | 19.44, 19.87, **21.62**, 22.81, 24.17 | 21.62 ✓ |
| head plot sorted | 20.48, 21.56, **22.32**, 23.63, 25.62 | 22.32 ✓, range 20.48-25.62 ✓ |
| f = 114.44/141 | 0.8116 | 0.812 ✓; 30 f = 24.35 ✓ |
| head / f | 22.32/0.8116 = 27.50, 21.62/0.8116 = 26.64 | 27.5, 26.6 ✓ |
| RSS worst | audit 3,382 / 3,406; head 659 / 683 | ✓ |
| speed-up and memory | 114.44/21.62 = 5.3x; 659/3382 = 0.195 | "about 5x", "a fifth" ✓ |
| digest | `72ef0026...c46b27fa5`, 10 of 10 calls, 37,145 rows | ✓ |
| commits, cleanliness | 590cdf76 / 4e57880a, dirty=0 before and after | ✓ |
| measured = head | sha256 of the 3 modules at `p2` HEAD = gate log (df7b3e.., 315c7b.., 189409..) | ✓ |

How sensitive the pass is to the choice of factor (all pass):
- with the mean of the audit's five runs, f = 0.8097, the limit is 24.29 s and 22.32 passes;
- review 6's stricter example band (median ≤ 30 f - 2 = 22.35 s) also passes, by 0.03 s;
- see m1 for the one factor under which the cell would miss.

## Findings

### m1. minor: the factor comes from `covariate_balance`, but it is applied to the plot cell; say so

`f` = the median audit-commit `covariate_balance` time / 141 s. The plot cell is the gate cell,
and the audit measured that cell at **162.2 s**. A factor taken from the plot cell would give
114.58 / 162.2 = 0.706, a limit of 21.19 s, and a **miss** of 22.32 s against it.

This is not post-hoc:
- the `covariate_balance` factor has been the rule since rev 6, which was fixed before gate 3;
- the owner's rule kept it, and `3db90ed1` records it before the run.

It is also the better-grounded choice. The audit's plot run should be about `covariate_balance`
plus 1.8 s of drawing, or roughly 143 s. It was a single run 19 s above that, and review 6
already read it as noise. Still, the "about 27.5 s on the audit's machine" figure rests on this
choice.

Wanted: one sentence in the README and the PR body. It should say that `f` comes from
`covariate_balance`, why, and that the audit's single 162.2 s plot run would imply a tighter limit.

### m2. minor: "nothing else ran" is not literally true

At 16:44:37 to 16:44:48 the plans repo did a `git fetch`, a checkout from
`claude/x143-plan-rev2` to `claude/x143-part2-plan` (rewriting about 30 files), and commit
`edabc3db`. That was during rep 5, in the audit arm's `long` block (16:43:10 to about 16:45:58).
Section 4 says "Nothing is edited and nothing else runs ... A run that anything overlaps is
discarded and rerun."

The effect is nil:
- the operations took less than a second of I/O in another repo;
- they hit only the audit arm's plot repeat, which enters neither `f` nor the head medians;
- the audit plot median would be 114.58 or 117.92 whichever way that repeat moved, and neither
  value is used.

Wanted: disclose the overlap in the README's gate 5 paragraph rather than rerun.

### m3. minor: `progress.md` "Current state" is stale

It still says "Running jobs: the part 2 five-repeat gate ... (about 40 min)" and "Next step: read
the gate". The log line is also from before the gate.

Wanted:
- record gate 5's pass (medians 22.32 and 21.62 s against 24.35 s, memory, digest);
- clear the running job;
- set the next step: plan review 7, then the PR.

### m4. minor: review 6, B1's "a plan review approves the rule before the next gate" was replaced, not done

Gate 5 started 8 s after rev 7 was committed, so no plan review saw the rule before the run. The
X181 owner's decision at 15:58Z is the higher authority, and the commit timestamp proves the
rule came first, so I accept it. The review 6 remediation row for B1 should say so: "rule set by
the X181 owner, committed `3db90ed1` before the run; no plan review in between".

Likewise, M1's row calls the median of five "the noise band". It is a less noisy estimator, but
it is not a band with a margin, and the row should not call it one.

### n1. nit: the digest covers less than "every float's bytes in the table"

The probe hashes `rows`, `band_note`, `draws`, `seed`, `family_size`, `min_expected_count` and
`dropped`. It does not hash `bounded_share`, `limits`, `resolution`, `reference`, `threshold` or
`notes`.

`bounded_share` comes from `longitudinal_exposures`, which the new frozen-exposures oracle
compares bitwise. The others are configuration-derived. So the claim holds, but the README
(and the PR body's "every float's bytes in the table") should list what the digest covers.
Alternatively, hash `dataclasses.fields(t)` whole next time.

### n2. nit: the PR body's mutation controls mix committed tests with hand-run mutants

The C-order block sum, the restarted sum, the re-associated influence and the F-ordered partial
layout are committed tests. The "sample read off the wrong rows" and "reversed stratum key"
mutants are not. The oracle catches both:
- my reversed-key mutant fails 4 tests: frozen exposures ×2, the fitted table, and the
  stratum-codes test;
- my first-rows sample mutant fails the layers and bands oracles in every layout.

So the claim is true. Saying "(run by hand; the oracle fails)" for those two would be accurate.

### n3. nit: the PR body puts the point cell next to gate 5 without naming its run

"5.84 s against 10.89 s" comes from gate 3, one run per arm. Say "(gate 3, one run each)", as
section 4's table does.

### n4. nit: stale or loose wording in the plan and the README

- The plan's section 0 says the head "takes 23.5 to 25 s on this machine". Gate 5 shows 19.4 to
  24.2 s.
- Section 4 still names the probe as "plans `46326dd6`". The copy that ran adds the digest,
  which runs after the timed calls, and the inert `X143_ONLY` filter. Name the diff (n2 of
  review 6).
- The README says "16:08-16:5x UTC". The run was 16:08:18 to 16:48:28.
- `gate5.sh` logs the module hashes only before the run, not after it. With dirty=0 after the
  run and pinned detached checkouts, that is sufficient.

## Review 6 remediation: verified row by row

| # | claimed | verified |
| --- | --- | --- |
| B1 | gate 3 recorded as a miss; owner rule before the rerun | ✓ README "Gate 3: a miss", plan §4, progress log; the rule is in `3db90ed1` (16:08:10Z) before gate 5 (16:08:18Z) and unchanged since. See m4 on the plan-review step |
| M1 | median-of-five rule fixed before the run | ✓ fixed and not loosened (diff is empty); "noise band" is loose wording (m4) |
| M2 | pinned checkouts, logs, nothing else | ✓ detached at 590cdf76 / 4e57880a, dirty 0/0, hashes logged; one sub-second git overlap (m2) |
| M3 | 100k digest; `c2677cb7` named as baseline | ✓ header names it; 10/10 digests equal; scope wording n1 |
| m1 | section 1 item 7; frozen exposures test | ✓ plan lines 94-98; `test_the_exposures_are_the_frozen_exposures` (two-column history, three-level node, asserts >3 strata); float span guard in `_stratum_codes`; extreme-int64 witnesses present; reversed key caught |
| m2 | 2.1 sample-then-full; witness; subset test | ✓ plan 2.1; `test_constant_columns_are_the_zero_range_columns` with a spread-out subset; `test_the_witnesses_reach_their_paths` asserts `eligible` False; first-rows mutant caught |
| m3 | X132 note | ✓ progress.md |
| n1 | crash-fix context | ✓ 2.3 (work cap, #1046 redraw parity, wider bands are conservative) |
| n2 | no filter set | ✓ `X143_ONLY` unset; probe diff not named (n4) |
| n3 | 2^18 wording | ✓ `max(1, 2^18 // rows)` |
| n4 | stale profile retitled | ✓ retitled; one stale range remains (n4 here) |
| n5 | point cell single run | ✓ section 4 table |

Implementation review 2 remediation is also verified:
- 1: there is a witness and a subset test, and the first-rows mutant fails.
- 2: the spans are taken in float, and the int64-extreme witnesses are present.
- 3: the docstring is fixed.

## Plan against code

- The header pins `590cdf76`. Its three modules are byte-identical to `2680d0d6`.
- The merge from main changes `inference/delta.py` (argument checks in `wald_ci`,
  `wald_statistic` and `delta_method` only) and the docstrings in `plotting/_weights.py`. It
  changes nothing on the balance-value path, so the gate and the oracle carry over to the head.
- #1046 (`c2677cb7`) is in main, so the "PR opens after #1046 merges" condition is met.
- Section 3's oracle list, witnesses, controls and guards match the test file: 101 tests.
- Section 2.1's sampled constant flags and section 1 item 7's mixed-radix key match the code.

## Verdict

APPROVE. The gate passed under the rule fixed before it, and the numbers are right. Fix m1 to m4
and the nits in the README, the PR body and `progress.md` before opening the PR. No rerun is needed.

## Remediation

| # | change |
| --- | --- |
| m1 | README and PR body state that f is from the `covariate_balance` cell, why, and what a plot-based factor would give. |
| m2 | README records the 16:44 overlap and that it feeds neither f nor the head medians. |
| m3 | progress.md current state updated. |
| m4 | Review 6 rows B1 and M1 reworded. |
| nits | Digest scope stated; hand-run mutants removed from the PR's list; point figure marked as gate 3, one run each; section 0 range, probe changes and end time fixed. |

# X106 part K2 acceptance review

Reviewer: Opus acceptance-review subagent (medium effort), 2026-11-18, independent of the
implementer's context. Reviewed: [acceptance packet](acceptance.md),
[comparison plan rev 2.1](comparison-plan.md), [design review](design-review.md) (reviews 1 and 2),
[implementation review](implementation-review.md) with its remediation, plan `rows/X106/plan.md`
sections 2.2, 2.5 and 3.11, and the procedure
`external-review/scaling-assessment-2026-11-14/review-procedure.md` ("Acceptance packet and reviewer
verdict"). Evidence: `evidence/2026-11-18/` (`results.jsonl`, all logs, `child.py`, `drive.py`,
`stats.py`, the three scripts, `environment.json`, `stage0/`, `k2c-libraries/`). Worktrees
`/tmp/claude-0/wtk2/{base,k2a,k2b}` at `70ccd44`, `075ac8b`, `20afa1a`, all clean. No timing was
run. No repository file was changed; the only file written is this review.

## Verdict

| subpart | verdict | basis |
| --- | --- | --- |
| K2a one-pass observed-arm lookup | **ACCEPT** | A1 lower bound 1.222 against 1.10 over the 8 pairs the pilot asked for; N1 K2a/baseline upper 0.932 against 1.10; N1 RSS paired upper 1.003 against 1.05 (largest difference 0.44 MiB); every timed and untimed digest equal. Findings 1 to 3 are evidence and packet corrections. None needs a timed rerun, and none can move a verdict |
| K2b search work counts | **ACCEPT** | No timing claim. Bitwise against the baseline on 14 of 14 untimed cells and against K2a on the 10k rerun; the witnesses exist and pass; the docs paragraph adds no prose finding. Finding 4 (the comparison plan still names the old field and the old repeats sentence) is a plan edit |

Counts: 0 blocker, 0 major, 5 minor, 6 nit. Close the minors before the PR opens. I do not need to
see them again.

## What was checked and confirmed

- **Every number recomputes.** I ran `stats.py` for each cell and recomputed the orders, medians and
  RSS figures with a separate script over `results.jsonl`. All of these match the packet to the
  printed precision:

  | cell | label, seed | pairs | ratio | 95% bounds | sd log | medians (s) |
  | --- | --- | ---: | ---: | --- | ---: | --- |
  | A1 pilot greedy 100k | pilot 401 | 5 | 1.231 | 1.167 to 1.298 | 0.043 | 11.86 / 9.60 |
  | N1 pilot greedy 10k | pilot 403 | 5 | 1.151 | 1.065 to 1.245 | 0.063 | 1.40 / 1.23 |
  | A1 greedy 100k | accept 411 | 8 | 1.241 | 1.222 to 1.260 | 0.018 | 11.91 / 9.59 |
  | N1 greedy 10k | accept 413 | 7 | 1.127 | 1.073 to 1.184 | 0.053 | 1.37 / 1.22 |
  | D1 greedy 300k | desc 421 | 3 | 1.245 | 1.234 to 1.255 | 0.003 | 36.07 / 29.07 |
  | D2 greedy 1m | desc 422 | 3 | 1.230 | 1.178 to 1.285 | 0.017 | 115.0 / 94.1 |
  | D3 lasso default 100k | desc 423 | 3 | 1.235 | 1.181 to 1.291 | 0.018 | 145.3 / 118.8 |
  | D4 greedy p = 10, 100k | desc 424 | 3 | 1.223 | 1.159 to 1.291 | 0.022 | 55.15 / 45.31 |
  | D5 greedy three arms, 100k | desc 425 | 3 | 1.177 | 1.149 to 1.207 | 0.010 | 19.21 / 16.50 |
  | K2b 10k, K2a / K2b (stale sentinel) | desc 426 | 3 | 1.000 | 0.875 to 1.144 | 0.054 | 1.23 / 1.26 |
  | K2b 10k, K2a / K2b | desc2 427 | 3 | 0.985 | 0.917 to 1.059 | 0.029 | 1.20 / 1.25 |

- **Pair counts follow the 2.2 rule.** From the pilots, the rule asks for 8 pairs for A1 (against
  1.10) and 7 for N1 (against the 1.10 nonregression limit, passed as 1/1.10). The acceptance cells
  used exactly 8 and 7. The pilot pairs carry their own label, and no acceptance figure uses them.
  I checked `stats.py`'s `s_80` (the chi-square 0.20 quantile) and its search for n against the
  2.2 formula.
- **Nonregression.** N1 wall: K2a/baseline upper bound 1/1.073 = 0.932, within 1.10. N1 incremental
  stage RSS: 27.9 to 28.2 MiB on the baseline and 27.8 to 28.0 MiB on K2a, with 53 to 66 samples per
  stage (none under-sampled). The paired K2a/baseline ratio is 0.996, upper bound 1.003, inside 1.05
  before the 20 MiB floor is needed. Whole-process peak is 273 to 274 MiB in both arms (see n3).
  The descriptive cells show no memory change beyond about 1% noise (300k 626 to 633 against 631 to
  639 MiB; 1m 2,072 to 2,092 against 2,081 to 2,096 MiB). That agrees with the plan's "peak is no
  larger" within noise.
- **Thresholds fixed before runs.** Review 1 withdrew rev 1's 1.30 because it rested on profiled
  shares, and recommended 1.10 before any pilot. Review 2 records "A1 at 1.10 fixed before the
  pilot". File times: design review 15:59, plan rev 2.1 16:28, `pilot.sh` 16:42, `pilot.log`
  ending 17:25:48 (so the pilot began about 17:22), `accept.sh` 17:26, `accept.log` 18:05. Rev 2.1
  changed no cell, limit or seed. The threshold came after review 1's four spot pairs (about 1.24),
  but it is the plan 2.2 scale, and the acceptance lower bound of 1.222 would also clear 1.20, so
  the choice cannot have decided the verdict.
- **Orders.** Every cell's recorded arm orders equal the ones its seed generates, for all 39
  cells, including both bitwise runs.
- **Isolation, every run.** Each arm imported from its own worktree and recorded its HEAD
  (`70ccd445`, `075ac8ba`, `ae7de2b4` for the first bitwise run, `20afa1a7` afterwards). The K2a
  sentinel (code hash of `_Selector._fluctuate`) differs in every base/K2a and base/K2b pair:
  `d25ce5f8…` against `90cffad4…` and `f539bf60…`. `isolation_ok` is true in 142 of 148 runs. The
  6 false runs are the `desc` cell, explained below.
- **The stale-sentinel cell is handled honestly.** In `desc` the K2b sentinel read `false` in both
  arms, because the harness looked for the pre-rename field name, so `drive.py` set isolation to
  false. The paths (`.../wtk2/k2a/src`, `.../wtk2/k2b/src`) and the differing K2a code hashes
  (`90cffad4…` against `f539bf60…`) show the arms were in fact isolated. The cell was kept in
  `results.jsonl`, rerun as `desc2` after the fix (sentinel `false` against `true`, isolation
  true), and the packet reports the rerun. Both runs are descriptive and agree (1.000 and 0.985,
  digests equal), so nothing was selected toward a result. See n4 for the reporting.
- **Nothing silently removed.** There are 148 runs. Two failed: the first run's
  `greedy:weights_missing` cell, on both arms, with "no missingness indicator", the harness reason
  the implementation review found. The packet discloses it, and `bitwise2` reran the cell in
  sample with `delta=`. The other 146 completed, with no timeouts or guard kills. Every cell the
  plan declares is present: A1, N1, D1 to D5, 14 untimed cells (the 13 of rev 2 plus `oat_per_arm`
  from rev 2.1), and the K2b 10k rerun.
- **Bitwise.** Within every pair, in every cell (pilots included), the two digests are equal. Each
  cell has one digest across its pairs. `bitwise` had 13 of 13 completed cells equal, and
  `bitwise2` has 14 of 14. The digest's coverage matches the plan: psi, variance, influence curve
  and inference; every `CTMLESelection` field except K2b's three, with `folds.assignment` as bytes;
  the selected propensity and the targeting outcome. Selector cases assert that the record and
  `targeting_outcome` exist on every single result (implementation review findings 1 and 2).
- **Reviewer check, K2a alone against the baseline (untimed).** I ran `child.py` from the K2a
  worktree on all 14 untimed cases at 2k and compared the digests with the recorded `bitwise2`
  baseline digests. All 14 are equal (finding 1 asks for this to be recorded).
- **Witnesses.** On `20afa1a`, `test_ctmle_search_speed.py` and `test_ctmle_search_counts.py` pass
  (25 tests: 15 and 10). `test_ctmle_search_speed.py` also passes on `075ac8b` (15). On `20afa1a`,
  `tests/unit/test_ctmle*.py`, the summary contract and coverage tests, serialization and
  documentation prose pass (4,011 passed, 4 skipped). The tests cover every unit witness the plan
  lists: the work guard on all three sites with its positive control, the mutation controls, the
  per-branch wrappers, the cache-hit control, patience, lasso under patience, the preorder,
  discrete, learners with `PropensityArrays`, repeats, inert counters, and the summary row. I did
  not rerun the fold-reversal mutant.
- **K2b docs.** One paragraph was added to `docs/technical-reference/collaborative-tmle.md`. Its
  content matches the code as the implementation review describes it, including the remediation
  for repeats and the preorder under patience. `python -m tests.prose` gives the same findings on
  base and K2b; only one existing row moves, from line 115 to 128, under an unchanged hash. The
  ledger is unchanged, as the packet says.
- **Study impact: none.** This is correct: both subparts are bitwise on every estimate and selection,
  and K2b only adds fields. Plan 2.4's first bullet applies.
- **Revert path.** K2a is `af93f88` plus a test-only `075ac8b`. K2b is `ae7de2b` and `20afa1a` on
  top of it. Each reverts alone.

## Findings

### Minor

**1. The untimed bitwise cells never compare K2a alone with the baseline.** The plan lists these
cells under K2a. Both runs (`bitwise`, `bitwise2`) are baseline against K2b. K2a's own evidence is
therefore the greedy timed cells only (10k to 1m, lasso default, p = 10, three arms). Patience,
ordered, discrete, the lasso pair, learners, derivative, outcome adaptive, weights with missing
outcomes and no penalty reach K2a only through K2b. K2b is a superset of K2a, so this matters if
the subparts merge separately ("each subpart is one PR", plan 3.11). My check above closes the
question: all 14 K2a digests equal the baseline. Fix: run `bitwise.sh` with `--arms base,k2a` under
a new label (for example `bitwise3`), seed 431, about two minutes of untimed work. Alternatively,
state in the packet that the cells were compared base against K2b and cite this review's 14-digest
check.

**2. The kernel measurement the plan says is "repeated in the pilot" is not in the evidence.** The
comparison plan cites 0.247 us per row (24.7 ms against 1.1 ms per 100k-row call) as "review 1's
kernel measurement, repeated in the pilot". Review 2's finding-1 row says the pilot evidence must
repeat it. No kernel record exists in `results.jsonl`, the logs or `stage0/`. The public-call
ratio is measured directly and is the acceptance quantity, so no verdict depends on this. But the
procedure's "public-call effect versus kernel effect" line, and the plan's sizing of the saving
(rows × 0.247 us, about 2.2 s at 100k, against an observed 2.3 s median difference), cite a number
the directory cannot reproduce. Fix: add the kernel script and its output (the comprehension
against `columns_for` at 100k, both arms), or strike "repeated in the pilot" and cite review 1
alone.

**3. The packet does not use the procedure template.** The procedure's template fields Claim, Mode,
Scope, Library/native decision and Rollback / follow-up owner are missing. The K6 packet shows the
expected form. The facts exist elsewhere: mode E bitwise, NumPy only, K2c decided separately, a
revert per subpart. But the packet should carry them. The "After merge" rerun also has no owner.
Fix: add the template block. Name the owner of the post-merge A1 rerun (the implementing thread),
its trigger (merge to main) and the checkpoint. Note that main has moved to `543c874` (#713,
survival only) since `70ccd44`, so the post-merge `base` arm should be pinned to the merge's
parent.

**4. The comparison plan still describes the K2b design that review replaced.** After the
implementation review, the field was renamed `candidate_fits`, and the repeats behaviour became
"the record describes the first draw". The remediation note says "docstring, technical reference
and plan say" so. But `comparison-plan.md` rev 2.1 still names the field `candidates` (in the
change list, the summary example and the counter text) and still says "Under `repeats`, each draw's
record carries its own counts". The implementation review asked for exactly this correction. Fix:
a rev 2.2 note recording the rename and the first-draw statement, or edit the K2b section in place
with a history line.

**5. The handoff checks on the final heads are not recorded.** CLAUDE.md makes the fast suite
(`pytest -q -n auto --dist loadgroup`) the handoff gate and requires `nox -s docs` because K2b
changes a docs page. The implementation review's test runs were on `ae7de2b`, before the
remediation commit `20afa1a`, which changes `ctmle.py`, `_method_summary.py` and the docs page. The
packet states neither check for `075ac8b` or `20afa1a`. My targeted run on `20afa1a` passes (above),
but it is not the fast suite, and I did not run `nox -s docs`. Fix: run both on each head and add
one line to the packet.

### Nits

**n1. D2's RSS figure is mislabelled.** "incremental RSS 2.08 GiB both" does not fit the records:
2,072 to 2,092 MiB (baseline) and 2,081 to 2,096 MiB (K2a) are 2.02 to 2.05 GiB. Write "about
2,085 MiB (2.04 GiB) in both arms".

**n2. The A1 medians sit in the pilot paragraph but are the acceptance medians.** The acceptance
medians are 11.91 and 9.59 s; the pilot's are 11.86 and 9.60 s. The peak of 470 MiB holds for
both. Move the sentence to the A1 row or label it.

**n3. The N1 RSS row reports a level, not the 2.2 ratio, and omits whole-process peak.** Plan 2.2
judges a ratio and wants whole-process peak beside it. Report "paired K2a/baseline 0.996, upper
1.003; whole-process peak 273 to 274 MiB both".

**n4. The K2b descriptive reporting leaves out the first run's numbers and its seeds were never
declared.** Give `desc`'s figures (1.000, 0.875 to 1.144) beside `desc2`'s so the reader sees that
the rerun changed nothing. Seeds 426 and 427 are not in the plan's seed list. The `desc2` command
is in no script (`accept.sh` holds only the seed-426 line). Add it to a script with a comment, and
list both seeds in the packet.

**n5. `bitwise2` also ran with the stale K2b sentinel.** The K2b-arm records read
`"K2b": false` at `20afa1a`. Isolation there rests correctly on the K2a code hash (component K2a),
so the flag is right. But the packet presents the stale sentinel as a `desc`-only event. One clause
fixes it. Relatedly, `child.py` was edited between labels (the K2b field tuple before `bitwise2`,
the sentinel at 18:06), and no record carries a harness hash. A `child.py` sha256 in the identity
line would make this checkable in later parts.

**n6. `environment.json` is stale and short.** It names K2b as `ae7de2b`, but `bitwise2` and
`desc2` ran on `20afa1a`. It lacks the cgroup CPU quota, `MemAvailable` and any concurrency
record, as K6's m5 found. The K2c library benchmarks in the same container wrote files until
17:22, just before the pilot began. The pilot's larger spread (sd 0.043 against 0.018 in
acceptance) may reflect that. A noisier pilot only raises n (8 instead of 7), so this works
against acceptance, not for it. Update the head, add the quota and memory, and state that no
other work ran during the acceptance window, as the operator's statement.

## Before-merge confirmations (procedure)

- **Raw evidence reproducible:** yes for every timed cell. The scripts, seeds and orders were
  verified, and the current `child.py` differs from the earlier runs only in the sentinel line.
  The kernel figure is the exception (finding 2), and `desc2` has no script (n4).
- **No failures silently removed:** confirmed. 148 runs: 146 completed, plus the 2 disclosed
  harness failures, which were rerun.
- **Thresholds stayed declared:** yes. A1 1.10, N1 1.10 with the 0.05 s floor, and RSS 1.05 with
  the 20 MiB floor were all fixed in rev 2 before the pilot. Rev 2.1 changed none of them.
- **Every exception has an owner:** findings 1 to 5 and the nits belong to the implementing thread
  ("Speed up C-TMLE candidate search"). Trigger: packet and plan edits, plus one untimed
  `bitwise3` run. Checkpoint: before the K2 PR opens. Finding 3 adds an owner for the post-merge
  rerun.
- **Isolated revert path:** yes, one revert per subpart.

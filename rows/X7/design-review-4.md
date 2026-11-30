# X7 studies S1 and S2: design review 4 (narrow, before the case-cohort re-pilot)

Counts: 0 blockers, 1 major, 2 minors, 4 nits.

**Verdict: run.** The case-cohort re-pilot may run at 0bbdd182 as briefed. Review 3's M1 is fixed:
the cap is sound, the witness fails at the old cap, and the shift family cannot move. No finding
below moves a re-pilot number. M1 here (the booster's nuisance error is not reported) must land
before the declared runs, not before the re-pilot. The X7 thread checks it when it names the run
commit, and it needs no further design review. m1 and m2 are small text fixes. m2 is in the
re-pilot brief, so fix it before handing that brief over.

Reviewed: cleverly-tmle `claude/project-thread-w0dhq8` at 0bbdd182, commits 001b5fff and 0bbdd182
only. I read design review 3 with its Remediation table, `runner-brief-cc-repilot.md`,
`runner-brief-runs.md` and `pilot-reading.md` (all uncommitted), plus `guide/studies.md`
("Runner briefs", "Nuisances in estimator studies") and `guide/decisions.md`. The worktree used
the venv with `PYTHONPATH=<wt>/src:<wt>`.

The policy text is on plans `origin/main`. The decisions row is dated 2026-11-30 and says
"Decided 2026-11-29". The local plans tree is on `claude/project-thread-w0dhq8` at 39d60b1e, which
predates the policy. Merge main into it before committing these files.

**Tests run (targeted).**

- 1,456 passed:
  - `test_two_phase_tmle_design.py` (39) and `test_case_control_known_prevalence_design.py` (28);
  - `test_two_phase.py`, `test_support_rows.py`, `test_study_provenance.py` and
    `test_harness_failures.py`.
- 687 passed: `test_support_key.py`, `test_case_control.py` and `test_capability_row_predicates.py`.
- The design-test counts match both briefs: 39 and 28.

## 1. M1 of review 3 (0bbdd182): fixed

### Is 200 a sound cap? Yes

I refit draw 743 (case-cohort, booster, at the pilot's seeds) through `law.fit` with the cap
patched:

| cap | result |
| --- | --- |
| 25 | `DataError`, 1.79 times tolerance |
| 40 | solved, 0.80 |
| 50 | solved, 0.45 |
| 100 | solved, 0.022 |
| 200 | solved, 5.0e-5 |

- **The iteration converges linearly**, at about 0.944 per step. It is solved by about step 35.
- **It never settles before the cap.** The settle test needs a step to move every score by at
  most 1e-6 of tolerance. At this rate that takes about 218 steps, so slow draws run to the cap.
  That is the 2.5% to 5% of draws that use every step.
- **The margin is at least 4 times.** No draw in the 2,000 pilot draws or the 400 small-record
  draws needs more than 100 steps. 200 is four times what the worst observed draw needs to solve.
- **The cost is bounded.** A fit costs at most 8 times the old cap's steps. 0bbdd182 measured
  the cost per fit as unchanged over 40 pilot draws.
- `DataError` stays for a true non-solve, and it is recordable.

### Does the message claim anything false? Yes, in one case (m1)

The docstring and the code comment are accurate. The message's last sentence is not always true.
See m1.

### Does the witness fail at 25? Yes

- With `MAX_TILT_STEPS` set to 25 in the source,
  `test_the_pilots_unsolved_tilt_solves_at_the_cap[None]` fails.
- With it set to 30 and the `== 200` assert removed, the same test still fails: it raises at
  1.38 times tolerance. So the witness reads the solve itself, not only the constant.
- The `[25]` branch passes the message match ("in 25 steps ... 1.79 times its tolerance").
- `test_an_unsolved_tilt_costs_its_replicate_and_the_run_goes_on` holds the tilt at the old cap
  and keeps its `CapabilityError` mutation, so it still reaches the raise.

### Does the shift family stay bit-identical? Yes, by construction

Across all 2,000 shift pilot draws (raw lines on `claude/x7-pilots-A` to `D`), the largest
`tilt_steps` is:

| arm | largest `tilt_steps` |
| --- | --- |
| booster | 17 |
| declared | 8 |
| parametric | 7 |

Every shift fit breaks out of the loop before step 18, so any cap of 18 or more gives the same
iterates. This needs no refit. 0bbdd182's refit of draws 0 to 3 agrees.

On the case-cohort pilot, 745 booster fits, 614 declared fits and 633 parametric fits sat at 25,
and only those can move.

### Is the case-cohort re-pilot the only rerun? Yes

- **S2.** `sampling_tilt` is called only in the two-phase preparation. A case-control fit sets
  `data.case_control`, not `data.two_phase`.
- **The small record** has no pilot, and its new docstring states the measured rates.
- **S1's constants.**
  - No S1 reading or constant reads `MAX_TILT_STEPS`.
  - The only reader is the pilot's `step_cap_share`. After the re-pilot it is measured at 200, not 25 (N3).
  - `BOOSTER_BIAS_GATED` reads the reweighted arms. They have no tilt, so that rule cannot move.
- **What can move is c.** The S1 spread constant c = 1.077655 comes from
  `augmented_booster_case_cohort`, so c, and through it R, can move slightly. That is why the
  X7 thread re-reads them.
- **Draw 743's SEs move too (N4).** On the declared arm the SE moves by +0.11%, and on the
  parametric arm by +0.09%. That is beside the estimate shifts that 0bbdd182's message reports.

## 2. 001b5fff conforms to the nuisance-learner policy and breaks no key or row

### Does `point_key` keep the declared and fitted routes apart? Yes

- `options["sampling"]` comes from `TwoPhaseRecord.route`, which is `"declared"` exactly when a
  probability is declared.
- The options axis compares by equality (`SupportKey.differing_axes`), so a row of one route
  never covers the other.
- The design test swaps the option and moves the fit to the other route's row. Each augmented
  arm matches its own route's row alone. The reweighted and complete-case arms match none.

### Does any other registered row change? No

- `_support_rows.py` has no `two_phase` row.
- The option is added only when `data.two_phase` is set.
- The `learners` mapping for every other fit is unchanged. Only the two-phase `sampling` and
  `phase_one` entries are gone.
- No committed artifact holds a two-phase key.
- The support-key, capability-predicate and case-control tests pass.

### Does it conform to the policy? In key and rows, yes

- No row names a learner, which the test asserts.
- The fitted row's limits name both learners as information.
- The reading, the limits and the README carry the line that the booster "certifies no learner
  class or settings".
- The default library is not required, and S1 runs none. That is allowed.

One clause of "Nuisances in estimator studies" is not met: see M1.

## 3. The runner briefs

### Smoke of the run command

- I ran `python -m tests.canonical.case_control_known_prevalence_small.regenerate --replicates 2
  --output <scratch> --jobs 2`. It exited 0 in 4 s and wrote 6 artefacts and a manifest.
- I also ran `two_phase_tmle_small`, the record the cap affects. It exited 0 in 12 s and wrote
  7 artefacts and a manifest.
- `git status -s` stayed empty after both. M2 and m1 of review 3 are fixed.

### Smoke of the re-pilot command

I ran the brief's pilot command on draws 742 and 743 into scratch. This is not the re-pilot.

- The cap check prints 200.
- `--count` prints 2.
- Draw 742 matches its pilot raw line on every arm, apart from timing.
- On draw 743:
  - the booster now solves, at 200 steps;
  - the declared and parametric arms take 70 and 64 steps and move at tolerance scale.
- The tree stays clean.

### The re-pilot brief

These parts are right:

- the commit, with the clean-tree check;
- `nproc --all`, the five thread variables and the cap check;
- the design count of 39;
- the stopping rules: a crash, more than 1 CPU-h, or more than 30 minutes;
- the keepalive rule;
- no `--summarize` from the runner;
- the plans push target, `claude/x7-cc-repilot`, with the `push_files` fallback and no PR;
- the rule not to touch cleverly-tmle.

Gaps: m2, and nit N1.

### The runs brief

It meets "Runner briefs":

- the commit is named by the X7 thread, after the re-pilot;
- the `python -m` command;
- logs and outputs named by `k`;
- the relaunch trap;
- the budget stops with their wall-clock equivalents;
- the `reset --soft @{u}` fallback;
- "Expected failures" restated at the 200-step cap.

Gap: nit N2.

## Findings

### M1 (major, before the declared runs): the booster arm's nuisance error is not reported

`guide/studies.md`, "Nuisances in estimator studies", says an adaptive arm must "report its
nuisance error there (as R1 does), so a learner miss can be told apart from an estimator defect".

- S1's booster arm is the adaptive arm. Its augmented cells gate, and c comes from one of them.
- `law.HARNESS` reads only the tilt and `pi_min`. Nothing compares the booster's fitted π with
  the law's π.
- The law has that π in the frame (column `pi`). The reweighted arms fit theirs with the same
  learner and seed (`law.sampling_fit`), so the reading is cheap and exact.

If a booster cell reads red, the declared reading cannot say whether the learner missed or the
estimator failed. On the shift family this matters: the reweighted booster is already a gated
bias control at 0.96 SD.

**Fix.** Add a reported, ungated harness reading on the fitted-route arms (parametric and
booster):

- the sampling fit's error against `pi` on the free rows, for example the RMS error and the
  largest ratio `pi_n / pi`;
- report it per arm in `harness.csv` and state it in the reading as information;
- extend the design test's harness check.

No gate, law, seed or count moves, and the re-pilot does not need it. Land it before the commit
the runs brief names.

### m1 (minor): the message states a cause that may be absent

The new message always ends with "Rows clipped at the lower sampling bound slow it."

The T-A2 witness (`test_an_unsolved_tilt_is_a_recordable_data_error`) raises this message on a
fit where `bound_share` is 0.0: none of its rows are clipped. Its law has a lower bound of
0.0147 against a smallest π of 0.229. So the message names a cause the sample does not have.

**Fix.** Compute `at_lower` before the raise and report it, for example "k of m rows not
certain are at the lower sampling bound, which slows the iteration". Say it only when k > 0. Or
drop the causal sentence.

The fix is text only. A failed line in the re-pilot would record the old text, and at most one
such line is expected.

### m2 (minor): the re-pilot brief does not say what to do when the count stops short

`run()` appends to one file per range. After a machine restart, a line cut short is followed on
the same physical line by the next record. `read_raw` then skips that combined line, so the
completed run can end with `--count` at 1,999. The brief has no step for that.

Its check "that `wc -l $P/*.jsonl` shows each draw once" is not mechanical either. After a
restart, `wc -l` exceeds the draw count by the number of cut lines.

**Fix.** Replace step 1 with this: "When the process has exited, if `--count` is below 2000,
rerun the same command once (it fits only the missing draws). Report both `--count` and
`wc -l`."

### Nits

- **N1.** The re-pilot brief does not name the base of the plans branch `claude/x7-cc-repilot`.
  Name `origin/main`, as for the pilots.
- **N2.** The runs brief's "Expected failures" says "Expect a few such failures", and its first
  item then says "Expect none, or very few". Keep the second.
- **N3.** After the re-pilot, `step_cap_share` reads against 200. Relabel the "draws at the
  25-step cap" column in `pilot-reading.md`, so that the old and new case-cohort shares are not
  compared as if they were the same quantity.
  - Summarize from a raw directory that holds the runner A to D shift lines and only the
    re-pilot's case-cohort file.
  - `read_raw` lets a later-sorted file overwrite a key, so an old case-cohort file left there
    would silently replace re-pilot lines.
- **N4.** The cap also moves the SEs of the capped case-cohort fits (draw 743: +0.11% declared,
  +0.09% parametric), not only the estimates. The re-read of c covers this. Record it in the
  pilot reading. Do not edit the commit message.

## Not re-reviewed

These were outside this review:

- everything outside 001b5fff and 0bbdd182 and the four inputs;
- S2's design, which is unchanged;
- the re-pilot itself, which I did not run.

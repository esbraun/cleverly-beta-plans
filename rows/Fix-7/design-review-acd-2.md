# Fix-7 parts A, C and D: repeat design review

2026-11-29, Opus, medium effort. Plan rev 6. A `claude/fix7-a @ d54dd2e` (diff from `ca65d6d`),
C `claude/fix7-c @ e99d749` (from `cbe302d`), D `claude/fix7-d @ 8090f1b` (from `cfcd13a`).
Briefs: `runner-brief-ab.md` and `runner-brief-d.md`. Settled design is not raised again.

- **A: queue**
- **C: queue.** C-new1 is a test-only edit. It can land before the run or in the registration PR.
- **D: queue**

Counts: 0 blockers, 1 should-fix (C), 4 nits (A 1, C 1, D 1, briefs 1).

## Checks run

- A: `test_stochastic_categorical_ltmle_design.py`, 18 passed. `SEED_SUFFIX` is `"n10000"`, as
  the docstring says. 0.5575 is in the committed `properties.csv` (`power/mix__alternative`), and
  `cef2aa6`/`6016304` are the manifest's baseline commits.
- C: `test_weighted_ltmle_crossfit_convention.py`, `test_rm18_boundary_diagnostic.py` and
  `test_rm18_fixed_weights_diagnostic.py`, 79 passed. In the `test_method_evidence.py` selection
  `crossfit or provenance or ledger or revision`, only the expected pre-run failure fails
  (`run_study.R` no longer hashes to the recorded value), and 636 pass.
- C1 witness on the committed artifacts: `paired_rows` returns native SE and `covered` that match
  the committed `lmtp` rows exactly (largest difference 0, 0 mismatches). With the primary `lmtp`
  rows swapped to Hájek, as after the run, it returns an identical frame. So step 1 is no longer
  vacuous, and the Hájek tests still see 2,400 `lmtp` rows where Hájek differs from native.
- D: `test_refuter_sanity_sizing.py`, 19 passed. Recomputed I2-F interval: 0.957871 to 1.081722,
  with seed 2803228674. Readings on today's 200-draw artifacts: five rows `under-resolved`, and the
  sampled row `consistent`. D's diff from `305c37c` touches no artifact, so `trials.csv` is the
  `305c37c` file.

## Previous findings

| id | finding | status |
| --- | --- | --- |
| A1 | publication policy before the run | fixed: the plan and the docstring say `reporting` for this run, then "reporting without red", and `gated` waits for a later regeneration (see A-n1) |
| A2 | scratch `--output` for the plain driver | fixed: the brief uses `--skip-reference --output $HOME/fix7-a-run-1`, a clean pushed checkout and the thread variables at 1, then copies the files in. Relaunch is safe: the resume key leaves out the output path (`regenerate.py:340-341`), and the scratch is under `~/.cache/cleverly/runs` |
| A3 | failure-probe record | fixed: `a-failure-probe.txt` records 0 of 200, and the design-test comment and the plan cite it |
| A4 | docstring still declares the old route | fixed: new paragraph "Fix-7 re-declaration" |
| A5 | witness cites a number the rerun overwrites | fixed: it now cites the run the manifest baseline records (the plan names `cef2aa6`/`6016304`) |
| A6 | module hashes of `longitudinal-sdr` and `band-t-reference` move | not addressed: neither the plan nor a brief notes it for the PR body. It is still a nit and needs no change before the run |
| A7 | no symlinked `.venv` | fixed in both briefs and in the plan |
| C1 | BD `native` becomes Hájek after the run | fixed: native SE comes from `reference-inference.csv.gz`, and `covered` is recomputed (witness above) |
| C2 | orphaned ledger rows | fixed: the `smoke_weighted.R` and `run_study.R` rows are deleted |
| C3 | ATE paired and `lmtp` truth-row readings | fixed: both rows are in section 5, with the review's numbers |
| C4 | hook does not check the interval | fixed in the hook (CI to atol 1e-12, and `covered`), but the mutation test cannot see the `covered` leg (C-new1) |
| D1 | reading applied by eye | fixed: `se_ratio_reading` with the bounds (1, 0.93, 1.07), a table test of 12 cases, `readings()` over the six rows, and the I2-F interval recomputed in code |
| D2 | evidence row narrower than the plan | fixed: "any interval ... (read first)", and the other bullets say "no independent evidence" |
| D3 | diagnosis named for one suspect | fixed: one sentence covers all three suspects |
| D4 | monotone 800 check | fixed: dropped |
| D5 | SE screen left out | fixed: one sentence (but see D-n1) |
| D6 | which `trials.csv` | fixed: `305c37c`'s file, and `test_the_sampled_row_evidence_is_the_declared_interval` rechecks the regenerated file against the constant to 5e-5 |

## New findings

### C-new1 (should-fix): the `covered` leg of the new hook check has no mutation

`_rows` sets `truth = estimate` and `covered = 1`, so every interval covers. The new
`native_interval` case fails on the CI conjunct only. If the `covered` conjunct were deleted or
wrong, no test would fail. That is the leg C4 asked for, because `covered` is what the coverage
leg reads.

Smallest fix: add a `native_covered` case. It keeps the Hájek `std_error` and CIs, moves one
row's truth between the two half-widths (for example `truth[0] = 0.40 + Z * 0.028`, inside the
native half-width of 0.031 and outside the Hájek one of 0.025), and keeps `covered = 1`. The hook
must refuse it with `match="intervals"`. The run does not change.

### C-n2 (nit): the hook's `covered` recomputation reads round-tripped values

The hook rebuilds `low` and `high` from the CSV's 15-digit `estimate` and SE, while R computed
`covered` at full precision. A truth within about 1e-15 of a bound could flip and refuse. The
probability is negligible. To make the check exact, compare `covered` with
`ci_lower <= truth <= ci_upper` on the rows' own CIs, after the CI check. The hook also defines
`z` twice. Change neither before the run.

### A-n1 (nit): the docstring's first policy sentence is stale

`canonical_stochastic_categorical_ltmle.py:32` still says "Publication policy is ``gated``."
Two paragraphs later the docstring says the study is `reporting`. Smallest fix: "The study was
declared ``gated``." The module hash is not gated, so the edit is free.

### D-n1 (nit): the D5 sentence overstates the overlap

The docstring says the SE screen "binds only at a true ratio of about 1.12 or more, which the
reading below calls a defect suspect anyway". At 1,000 draws the half-width is about 0.065.

- The screen (the whole interval inside [0.80, 1.20]) fails from a point ratio of about 1.135.
- The reading turns `disjoint` from I2-F (lower end above 1.0817) only from about 1.147.

So in a narrow window the truth gate reads red while the reading says `consistent`. Routing is
unaffected, because a red truth row keeps the owner and is diagnosed. Smallest fix: "... binds only
at a true ratio of about 1.12 or more, where the row reads red or the reading flags it."

### Briefs-n1 (nit): the status line counts the wrong directory, and the briefs name no cells

Against guide/studies.md "Runner briefs":

- Both briefs have the runner count the files in `$O`. Under both drivers, `$O` fills only at the
  end. The progress is in the scratch `checkpoints/` directory (`~/.cache/cleverly/runs/<key>/`,
  printed in the log). The guide asks for "done out of total". Smallest fix: count the files in
  `<scratch>/checkpoints`.
- Neither brief names the re-declared cells. A names none. D names the studies but not the six
  rows. The guide's list asks for "the cells". One line each closes this.
- In A, `test ! -e $O && mkdir -p $O` does not stop the next line when `$O` exists. Use
  `test ! -e $O || exit 1` or `mkdir $O`.

Everything else the guide requires is present: the branch and exact commit, the clean-tree and
upstream check, `nproc --all`, the five thread variables at 1, the "PRIORITY: fix study" header,
the keepalive, the relaunch trap and the push fallback.

## Side note (outside Fix-7)

Main tracks four `.pyc` files, under
`tests/canonical/ctmle_oat_per_arm_parametric_{crossfit,extensions}/__pycache__/` (added in
#770). Any import of those packages in a fresh clone rewrites them and dirties the tree. The A and
D drivers do not import them, so these runs are not affected. They should be untracked in a
separate cleanup.

I deleted these files by accident while clearing caches and restored them with `git checkout`.
All three worktrees are back to `?? .venv` only.

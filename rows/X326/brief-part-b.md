# X326 Part B brief: the `ovb-limit-plain` study and the registry rows

For the thread that takes Part B, and through it for the three runner threads. The design is [plan.md](plan.md) rev 7, sections 1, 3 (items 5 to 10), 4 and 5; this page gives the order, the split
and what Part A left. **No run can start yet:** the study module, its design test and its pilot do not exist. Steps 1 to 4 below come first, in one row thread.

## Start state

- Part A is merged: cleverly-tmle PR 1310, merge commit `86918701`. The study must run on a commit that holds it.
- Scripts to start from: [evidence/pilot.py](evidence/pilot.py) (laws, learners, truths), [evidence/size.py](evidence/size.py) (predicted coverage and pass probability), and in cleverly-tmle
  `tests/studies/ovb_limit_default_level*.py` (harness, families, gates, shard merge), `ovb_limit_coverage.end_interval` and `sensitivity/_limits.py::moved_mean_half_width`.
- Rule change since the pilot: plan rev 7, section 2, replaces the root that `pilot.py` calls `repaired`. On common outcomes the two agree in coverage (see `375` in `evidence/rules/cmp-a.csv`), so the pilot's numbers stand for planning. Step 2 reads the shipped rule.
- With nearly all outcomes in one arm, the limit of the fuller arm's mean covers about .87 to .95 at .95. The event floor of plan section 1 counts the *smallest* arm, so it keeps such fits out of every row. Keep it that way.
- The `moved_logit_control` needs the *old* rule, which no longer ships: rebuild it in the study from `bound_limits` at the moved end.
- Overlap: X325 changes the variance operator of fold-evaluated ends. No fit of this study is fold-evaluated, but merge main before the declaration.

## Order

1. **Study module and design test** (row thread, Opus 5.6 medium). Fits, strengths, families and gates exactly as in plan section 5. Fresh seeds, disjoint from `pilot.py`, the pilot of step 2 and every registered study.
2. **Pre-declaration pilot:** 4,000 draws a fit, on seeds of its own, about 15 CPU-hours (about 4 hours on one 4-core cloud session). It also gives the nuisance errors of the adaptive arm at n = 2,000 and 8,000.
   It replaces the predictions of `size.py`. Joint pass probability of all gates must be at least .90; a fit that holds it down gets more draws first, up to 100,000, and only then the declared cuts.
3. **Design review** (fresh context, Opus 5.6 medium, `guide/step-prompts.md` section 7), repeated until clean. Then the declaration commit, pushed.
4. **Smoke** two replicates a cell on the declared commit, and put the measured rate into the runner table below.
5. **Runs,** three run-only threads.
6. **Registration, registry rows and docs** in one PR (plan section 8, step 4), with the plug-in row.

## Runner split

Sonnet 5.6 medium, one 4-core cloud session each, about 90 CPU-hours for the families and 15 for the primary phase. Draw counts are those of the plan; step 2 may raise them.

| runner | fits | draws | CPU-hours at the pilot's rate |
| --- | --- | ---: | ---: |
| 1 | the four cross-fitted fits at n = 2,000 (5 and 10 folds, both outcomes) and the in-sample binary fit | 4 x 24,000 and 20,000 | 16 |
| 2 | the three large fits at n = 8,000, and the whole primary phase | 3 x 20,000 | 22 + 15 |
| 3 | the two adaptive fits | 2 x 24,000 | 49 |

At four processes that is about 4, 9 and 12 hours of wall time. Balance it again from the smoke: the adaptive fits can be split by replicate range.

## What each runner brief must fill in

The list in [studies.md](../../guide/studies.md#runner-briefs) applies in full. For this study:

- branch and exact declared commit; `git sparse-checkout add 'tests/canonical/ovb_limit_plain/**'`;
- the shard command for its fits, `nproc --all` jobs, the five thread variables at 1, an `--output` folder that is new and empty, logs beside it;
- `tools/wait_run.py` with `--max-minutes 50`, and the checkpoint branch `<run branch>-ckpt`, pushed at least hourly from a second worktree;
- at the end: parts pushed, one message to the row thread, the `Scratch:` folders deleted. The runner merges nothing: the row thread merges the shards and reads the gates.

## Red cells

Declared in plan section 5. A runner reads none of them.

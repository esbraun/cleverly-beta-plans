# X131 follow-up: rerun the kept bootstrap fits the screen flagged

Rev 1, 2026-12-03. Owner: X131 thread. Follows the bounded-change step of #986: the bootstrap
screen (`brief-bootstrap-screen.md`, 10 shards, merged at cleverly-tmle
`claude/x131-bootstrap-screen` 8a592f579d) named every bootstrap fit whose refits the old
underflow refusal moved.

## What the screen found

4,200 fits at fc869eb7d, one set of versions, every fit covered once. 120 underflow refits in 52
fits: 33 in `continuous-survival-bootstrap` (b1) and 19 in
`continuous-survival-bootstrap-cross-fitted` (b2). The withheld fits are exactly the four known
ones, and the validation rows read b1:27 0/9, b1:2894 34/0, b2:171 0/6, b2:543 7/0.

#986 already replaced b1:2894 and b2:543 (`BOOTSTRAP_KEYS`). b1:27 and b2:171 lost only
no-cause-2 refusals, so the change does not move them and they stay withheld. That leaves
**50 kept fits (32 b1, 18 b2)** whose committed rows came from a bootstrap that dropped 1 to 7
refits the current engine fits. Their committed intervals and standard errors are not what the
current code computes, and `REASONS` for B1 and B2 says that record is complete "for withheld fits
only". This follow-up closes that gap. It is not optional: a record has to match its code for
every fit the change can move.

## Change (one cleverly-tmle PR, branch `claude/x131-bootstrap-rerun` off main)

1. **Commit the screen.** `tests/studies/continuous_survival_bootstrap_screen.py` (from fc869eb7d)
   and its merged results (`fits.csv`, `flagged-refits.csv`, `merge.json`, `merged.stdout.log`)
   under `tests/studies/continuous_survival_bootstrap_screen_results/`. The per-shard per-fit
   JSONs stay on `claude/x131-bootstrap-screen-ckpt` (named in progress.md as an idle results
   branch). Add the module to its tier list and to `tests/docs_map.py`'s area. Its docstring gains
   one paragraph naming the run (head, shards, counts) and the results directory.
2. **Keys from the screen.** `BOOTSTRAP_KEYS` becomes the screen's set: every fit in `fits.csv`
   with `underflow_refits > 0` and not withheld, plus the two withheld fits #986 replaced. It is
   read from the committed `fits.csv` by a function, and a fast test pins it: 52 keys, 33 b1,
   19 b2, containing b1:2894 and b2:543, and none of b1:27 or b2:171.
3. **Bootstrap fit leg as a subcommand.** `fit-bootstrap --write DIR --jobs N [--shard i/k]`
   refits each key not already in the record through `continuous_survival_bootstrap.fit_replicate`
   (the study's own draw, seed and `N_BOOTSTRAP = 500`), writing `boot_{which}_{replicate}.csv` per
   key as it finishes (resume: skip a key whose file exists and parses), plus witnesses. A shard
   refuses a dirty tree, a different HEAD than its directory's `run.json`, or OMP/MKL threads
   other than 1. `merge-bootstrap DIR...` checks every key is present once at one HEAD and one set
   of versions, then folds the rows into the record's `bootstrap` section.
4. **Witnesses.** For each study, two unflagged neighbours: the fit after the first key and the
   fit after the last key that the screen read as 0/0 (b1 and b2: 4 witnesses). Their rows must
   reproduce the committed rows within `REPLAY_TOLERANCE` (1e-9, unchanged) on every gated column.
   This shows the leg reproduces the study's fits on this machine.
5. **Per-key controls, declared before any fit.**
   - *Refit accounting.* Each replacement's `failed_refits` equals the screen's `other_refusals`
     for that fit: every underflow refit now fits, and no other refusal appears or vanishes. Any
     miss stops the install.
   - *Index identity.* The screen recorded each flagged refit's seed and row-index sha256. The leg
     re-derives them for each flagged refit and requires equality. This shows the replacement used
     the same resamples the screen judged.
   - *Movement.* Each replacement's gated rows are recorded beside the committed rows (estimate
     identical to 1e-9, since the point fit does not depend on refits; std_error, ci and covered
     may move). A point estimate that moves stops the install: the original-sample fit has no deep
     pair or the screen would have withheld it.
6. **Analysis and install.** `analyse` and `install` already loop over `BOOTSTRAP_KEYS`, so they
   take the new keys. Rebuild `tests/canonical/underflow-rerun-plan.json` with `install-plan`, run
   `install-check` (nothing added reproduces committed bytes), then `install`. B1 and B2 summaries,
   performance tests and failure accounting are recomputed. `CARRIED_TABLES` (calibration,
   early-time, paired) keep the baseline bytes as now, since the other fits' interval readings are
   not committed; the manifest's attribution says so, now for 52 fits. `REASONS` for B1 and B2
   drops the "has not yet identified" clause and states that the selection is every fit the
   screen found with an underflow refit.
7. **Docs.** Update the bootstrap studies' prose wherever it says the accounting covers withheld
   fits only (`docs_impact` lists the pages), and `tests/canonical/provenance-revisions.md` if a
   recorded hash changes without a result change (not expected).

## Cost and where it runs

From the #986 record: b1 fit ~500 s and b2 fit ~1,400 s single-threaded. 32 x 500 + 18 x 1,400
+ witnesses (2 x 500 + 2 x 1,400) ~ 45,000 s ~ 12.5 CPU-h. Cloud, one Sonnet-medium runner on a
16-core machine (`--jobs 15`), about one hour wall, with checkpoints pushed to
`claude/x131-bootstrap-rerun-ckpt` every few keys. Local is not needed: no R.

## Gates

The study's own gates (B1's gated coverage and ship rule, B2's) recompute from the composite; the
verdict may not move, and if it does the PR reports it and the row interprets before merging. The
per-key controls in step 5 are pass or fail. No threshold, seed or tolerance changes.

## Order

After #991 merges (independent files, but one merge at a time keeps CI clean). The plans PR for
X131's branch merges once this PR's runner has finished reading its brief.

Verdict: merge after fixes. No further review round is needed. The study may be queued once finding 1 is fixed in the runner brief.
Blocker 0, major 1 (runner brief only), minor 6, nit 3. The library, test and doc changes have no blocker and no major.

Reviewed: 83ef0f87..e87ef053, the study fixes of design review 2, and rows/X238/runner-brief.md.

# 1. Implementation

## The 11 findings of review 2

| finding | state |
| --- | --- |
| 1 broken fast test | fixed. test_support_surfaces passes |
| 2 empty experimental reason | fixed in the assessment, forest, curves, bands and ranking. One sibling is left: finding 2 below |
| 3 false reason for no gate | fixed in inference.md. The same false sentence is left in the study module: finding 3 below |
| 4 user guide, "no check can reveal it" | fixed. None and one or two are now apart, and the advice follows |
| 5 untested paths | fixed. Mutations below |
| 6 order of the limit sentence | fixed, with a test |
| 7 table of counts | fixed, except working-model coefficients: finding 4 below |
| 8 replicate weights | fixed on all three pages |
| 9 waivers | fixed. The changed reason is true, and three pages were edited instead of waived |
| 10 roadmap kind | fixed. Both kinds are in the roadmap's own list |
| 11 "clinics that followed" | fixed |

## Verified, no finding

- Library mutations in a scratch copy. Each one fails a test:
  a continuous treatment, a score assessment and a continuous-node policy that count clusters with no observed outcome;
  the cluster text left in the experimental reason; band and ranking repeats; the truncation curve and the relabel without
  the condition; the two-phase rebuild without the count; the limit sentence last; outcome text stripped from the reason;
  a forest note with no reason.
- progress.md says the continuous-policy path has no mutation that changes the count. One that ignores censoring there does,
  and its test fails.
- Live fits, continuous outcome with no bounds: the assessment and forest notes give the reason, unclustered and clustered,
  and state the cluster condition once.
- Passed in the checkout: test_roadmap_layout, _sweep_coverage, _plotting_core, _plotting_curves, _plotting_result_matrix,
  _support_label, _outcome_tail, _outcome_tail_grid. Passed in the scratch copy: test_support_surfaces, _cluster_population.
- `ruff check`, `ruff format --check` and mypy are clean. docs_impact passes at base 4940e26b.
- Plan conformance, refusals, exemptions (none added), map changes (none) and learner reads (none): no finding.
- Numbers in the changed docs (10.9%, 4.9%, 1.5%, 1 in 20) are right.

Not checked: the docs site build (`nox -s docs`), Python 3.11 and 3.12.

# 2. Study design fix (S1, N1 to N4)

All five are done. Mutations in the scratch copy, against test_clustered_site_composition_design.py:

| mutation | result |
| --- | --- |
| the interval uses the normal, `reference_df` kept | 13 tests fail |
| the rule returns `None` | 20 fail |
| the rule returns J - 2 | 11 fail, all on unequal sizes. Equal sizes give J - 2 anyway |
| the leverage factor is lost from the variance | 16 fail |
| the leverage factor is lost and the record says so | 5 fail |
| the new interval check is removed | its mutation test fails |
| the `se_corrected` clause is forced true | test_a_dropped_leverage_factor_fails_the_reading fails |

The run checks the leverage cap against the package's own `leverage.df`, which no test works out by hand. That is harmless
here: on 3 draws of each of the 24 designs the cap is above 500 degrees of freedom and never cuts a t reference.

One failure in the scratch copy, test_the_seeds_are_no_other_registered_study_s, came from data files I left out of the copy.
The parent's log has the module passing in the checkout (65 passed).

# 3. Runner brief

Right as written: 272,000 fits (270,000 and the 2,000 primary), the empty-output rule, the thread variables, the clean tree and
upstream guard, the resume key (it reads the commit and versions, not the output path), and `copied N files`.

# Findings

### 1. major. The checkpoint script fails whenever the run is live
rows/X238/runner-brief.md, `x238-ckpt.sh`, the `cp -a` line.
The driver writes one file per fit, and a `.started` and a `.tmp` file that vanish within milliseconds. `cp -a` lists them, finds
them gone and exits 1, and `set -e` stops the script before the commit. I ran the script verbatim (paths changed) against a local
bare remote with a writer at about 75 files a second: 6 of 6 calls failed with `cp: cannot stat ... .started`. It passes only on a
quiet folder. So no checkpoint is pushed until the run ends, and a lost machine loses everything.

Three more faults in the same script and its recovery text:
- If the worktree is lost but the clone is kept, `checkout --orphan` stops: "a branch named 'x238-ckpt' already exists".
- On a new machine the new orphan history cannot be pushed: "rejected (non-fast-forward)".
- "restore it from the `-ckpt` branch first" has no command. guide/studies.md asks the brief to say how.

Fix, tested: 6 of 6 live calls pass in 1 to 2 s, and so does a call after the worktree is lost.

```bash
git -C $REPO worktree prune
[ -d $W ] || git -C $REPO branch -q -D x238-ckpt 2>/dev/null || true
# ... the `if` block as it is, then in place of the cp line:
mkdir -p $W/runs; cd ~/.cache/cleverly/runs
find . -type f ! -name '*.started' ! -name '*.tmp' -print0 | tar --null -T - -cf - | tar -xf - -C $W/runs
# ... and push with -f
```

Restore, not run, to be done before the relaunch and before any checkpoint, because the push is forced:
`git -C $REPO fetch -q --no-tags origin $BRANCH-ckpt && mkdir -p ~/.cache/cleverly && git -C $REPO archive FETCH_HEAD runs | tar -x -C ~/.cache/cleverly`

Do not pack the checkpoints into one archive: one tar of 117,000 files was 180 MB, above GitHub's 100 MB file limit.
A push has 240 s inside `--max-minutes 50` but only 48 s inside `--max-minutes 9` (wait_run.py). My copy, commit and local push of
117,000 files took 22 s. GitHub will be slower, so with the 9-minute fallback run the script by hand.

### 2. minor. One plot still prints "experimental." with no reason
src/cleverly/plotting/_diagnostics.py:1370 (and :1367). A bootstrap fit with a continuous outcome and no declared bounds, no
clusters, gives the replicate plot the notes `ate: experimental.` and, apart from it, `ate: No outcome bounds were declared...`.
This predates the branch, and review 2 finding 2 named it. progress.md calls that finding fixed.
Fix: use `stated_support` there as the forest does. Or say in progress.md that this one stays.

### 3. minor. The study module keeps the claim that review 2 finding 3 removed from the docs
tests/studies/clustered_site_composition.py:6: "two designs of the same sizes where the failure cannot occur". Under the common law
it is very unlikely, not impossible. Fix before the run, because the module is part of the declaration: "beside two designs of the
same sizes where half or all of the sites respond".

### 4. minor. The table of counts still omits working-model coefficients
docs/technical-reference/inference.md, the J table. `_codes_read` gives `msm[...]`, `cate_projection[...]` and
`log_crr_projection[...]` of a categorical treatment the smallest count over all arms. A projection on three or more arms has no
count. No row says so. Fix: add "or a marginal structural model coefficient" to the contrast row, and the two-arm projections with it.

### 5. minor. The brief tells the runner to expect an error that this study cannot raise
runner-brief.md, Rules ("a failed verdict at the end of the run is an expected end") and Finish step 1 ("A final error that names
failed gates is expected"). The policy is `reporting`, so tests/canonical/regenerate.py:2824-2840 prints "reporting policy: published
scientific failures:" and exits 0. An error at the end is then a real fault, and the runner would pass it as normal.
Fix: "Red gates are printed under `reporting policy: published scientific failures`, and the run exits 0. A traceback at the end is a STOP."

### 6. minor. The proof of a resumed run is in another file
runner-brief.md: "A resumed run must say in `run.log` that it reused checkpoints". `run.log` notes only the reused primary phase
(2,000 of 272,000 fits). The property fits print `reusing N checkpointed replicates` to stdout, so to `/home/user/x238-run.log`.
A runner could accept a run that refits everything.
Fix: name that line and that file, and compare N with the files restored. Relaunch with `>>`, so the first log is kept.

### 7. minor. Two cases of the brief have no instruction
- `finished` with no `copied N files` line: a kill between the manifest and the copy. Say: treat it as `stopped` and relaunch.
- guide/studies.md asks for a rate check at the first checkpoint, with a message to the row thread when the run will end over 50%
  late. The brief forbids any message before the end. Add the exception, or say that it does not apply to a 2.5-hour run.

### 8. nit. "at least 0.89"
tests/studies/clustered_site_composition_properties.py, module docstring. The clause sums of design review 2 give .888
(1 - .0549 - .057). Say "about 0.89".

### 9. nit. A policy on a categorical node
docs/technical-reference/inference.md, the J table: "a stochastic plan" has no count. A policy over a categorical node has none
either (`_arms_read`). Say "a stochastic plan or a policy over categorical nodes".

### 10. nit. Attribution of the checkpoint commits
runner-brief.md asks for attribution lines on each commit message, and the checkpoint script writes none. Exempt the checkpoint
commits, or add the lines to the script.

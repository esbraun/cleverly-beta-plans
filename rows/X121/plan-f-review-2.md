# X121 (f) plan review 2: `trial-with-external-data`, plan rev 2

**Verdict: amend then implement.** Blocker 0, major 0, minor 4, nit 2.

Reviewed against cleverly-tmle `e671bb7c` with the uncommitted C1/C2 diff
(`src/cleverly/_summary/vocabulary.py`, `src/cleverly/estimators/atmle_result.py`,
`src/cleverly/estimators/_atmle_summary.py`, `tests/unit/test_atmle_workflow.py`). During the review
`docs/examples/trial-with-external-data.ipynb` also became modified in the worktree (implementation
under way: `records_shift = 3`, new `protocol`, `options`, `binary-outcome`, `flexible` cells, not
re-executed). That notebook is not reviewed here; it was used only to re-run seed 11. Mutation
scripts: `/tmp/claude-0/-home-user/944f13d8-216b-5ca2-a989-8980b96e5fcb/scratchpad/review2/mut/`.

## Check 1: the generator change

- **Sound.** Under the constant offset the oracle bias selection is the constant, which is the
  condition of the technical entry's exact-law gain on `a0` (`docs/technical-reference/adaptive-tmle.md:143-148`,
  0.48 of the trial-only SD) and of the study's gated contrast (`tests/studies/adaptive_tmle_trial.py:154-162`).
  The old law (`3 + 2u`) was an `a1`-type law where the study reports no gain (1.022, 1.056 at
  `adaptive-tmle.md:519`). So the change moves the page from a law where its headline was a
  lowest-5% draw to the method's design case. Probe numbers reproduce: `summ.py sweep_*.out` gives
  B quartiles 0.545, 0.663, 0.771, share below 0.8 0.85, coverage 0.93 (56/60, Monte Carlo SE
  0.03), mean error -0.010 (MC SE 0.059); `summ_opts.py` reproduces every options figure in the
  plan (forced arm min 0.996, controls-only min 0.991, default below both 0.97, binary 59/60).
- **Seed 11 kept, no seed search.** Re-run of the worktree notebook's `setup` to `estimate`
  cells: pilot alone 6.68 (se 0.67), pilot with records 6.26 (se 0.36, 5.55 to 6.97), every fold's
  bias columns `('1',)`. Ratio 0.54 sits at the sweep's lower quartile (0.545), as the plan says.
- **Reader-visible caveat kept**, in `estimate-reading` and in ETD-P1 (c). Its wording: finding 1.
- Framing of the choice: finding 2.

## Check 2: findings 1 to 12 of review 1

| finding | status |
| --- | --- |
| 1 blocker, lucky draw | resolved (option b, with a 60-draw committed sweep; "about a third" dropped; `index.md` row rewritten) |
| 2 death strategy | resolved (item 3, `intercurrent_event_handling[2]`) |
| 3 method-evidence rows | resolved (item 8) |
| 4 grid-row reason | resolved (ETD-P1 (f)) |
| 5 C1 labels | corrections label resolved; nuisance label: the code departs from the plan (finding 3) |
| 6 C2 wording | resolved in the plan; the docstring drops dose-response (nit 5) |
| 7 `plan` cause | resolved (item 1) |
| 8 missing-outcome condition | resolved (item 10) |
| 9 callback assertions | resolved in the rev 2 paragraph, but the older callback paragraph still states the superseded assertions (finding 4) |
| 10 word budget | resolved (measured per cell, with the cut and the Go-deeper fallback) |
| 11 `n_jobs` | resolved (page kept consistent) |
| 12 routing | resolved (cites `guide/science.md`) |

## Check 3: the C1/C2 diff

- Correctness: `check_label` is read by `item_check_name` (`src/cleverly/_assessment_summary.py:90`)
  for both the checks table and "Rows in full". Rendered battery of the test fixture prints
  "the three prediction models" and "targeting updates"; the learner roles are always outcome,
  treatment, trial membership, plus missingness when declared (`atmle_result.py:880-887`), so three
  and four are right for both forms. `_protocol_section` appended under `detail == "full"` matches the
  point, dose-response and longitudinal summaries. No finding on correctness.
- Tests can fail: three monkeypatched mutations (delete `AdaptiveTMLECorrections.check_label`; the
  nuisance property ignores missingness; `_protocol_section` always given `None`) each fail the
  intended test (`mutplug.py`). The short-summary assertion (`"Population:" not in`) guards against
  the section leaking into `detail="short"`. The two new tests pass;
  `test_summary_contract.py`, `test_summary_coverage.py`, `test_setup_summaries.py` (`-k "atmle or
  trial or protocol or study"`, 202 tests) pass. No finding.
- Label wording: finding 3.

## Findings

### 1. minor: "the gain mostly vanished" understates the study's result

Evidence: plan rev 2 has the estimate reading say "on the study's laws where the difference changes
with the covariates the gain mostly vanished". The study reports RMSE ratios 1.022 (`a1a`) and
1.056 (`a1b`), above one (`adaptive-tmle.md:519`): no gain at all, a slight loss.

Remediation: write that on those laws the borrowed fit was no more precise than the trial alone
(link the efficiency contrast, no numbers), and keep the clause that says why (the fit must leave
out every column that shifts an external arm).

### 2. minor: give the theoretical reason for the law, not only the sweep

Evidence: the plan picks B among A/B/C by the sweep, the variant with the largest gain, and justifies
it as "a law where it does what its theory says typically". Picking the law that maximizes the gain
reads as law search unless the reason is stated independently of the result. The independent reason
exists: a constant offset makes the oracle bias selection the constant, the `a0` condition of the
exact-law 0.48 result (`adaptive-tmle.md:143-148`).

Remediation: state in the plan and the PR body that the law was set to the method's design case
(bias in the span of the constant), citing the exact-law result, with the sweep as confirmation;
and keep the page's caveat (finding 1) as the counterweight. Note also that `prior_utilization` is
now pure noise (no role in outcome, offer or membership); the `assessment-reading` may say the fit
correctly left it out, which is the lesson the old fold-4 point used to carry.

### 3. minor: the nuisance label departs from the plan and from the labels around it

Evidence: the plan (C1, rev 2) says the label is "outcome, treatment and trial-membership models"
plus "and missingness"; the code prints "the three prediction models" / "the four prediction
models" (`vocabulary.py:2150-2151`). The neighbouring labels name the models and carry no article
("outcome and treatment models", "hazard, censoring and treatment models", `vocabulary.py:2145`),
and "prediction models" is a term the battery uses nowhere else. A reader of the checks table cannot
tell which three. The vocabulary comment gives the reason (column width): the plan's label with missingness (about 60 characters) would
squeeze the finding column.

Remediation: either name the models within the width, such as "outcome, treatment, membership
models" (37 characters) and "outcome, treatment, membership, missingness models" if the table
tolerates it, or keep the count label and amend the plan to say so, with the notebook's
`assessment-reading` naming the three models where the battery prints. Either way the plan and the
code must agree before the notebook is executed, since the page prints the label.

### 4. minor: the callback section states superseded assertions

Evidence: the rev 2 paragraph replaces the fold-0 count, the `missingness` design check and "truth in
(0, 1)", but the following "Callback `tests/unit/tutorial_semantics/...`" paragraph still lists
"every fold's bias columns hold a `prior_utilization` term", "the missing-outcome fit's design carries
`missingness`" and "`_check_binary` (truth in (0, 1) ...)". Item 6 likewise still reads "every fold
kept a `prior_utilization` term ... fold 4 also kept arm terms", with the rev 2 correction only in a
parenthesis. Under the new law the `prior_utilization` assertion fails (every fold is `('1',)`).

Remediation: merge the two callback paragraphs into one current list and rewrite item 6's reading
for the constant-only folds; drop the arm-terms sentence.

### 5. nit: C2 docstring omits dose-response

`_atmle_summary.atmle_summary` now says "as the point-treatment and longitudinal TMLE summaries
print it"; the plan (finding 6) names point-treatment, dose-response and longitudinal. Add
dose-response or drop the comparison.

### 6. nit: seed-11 figures under the new law have no committed probe output

The plan quotes 6.26 (5.55 to 6.97), ratio 0.54 and the constant-only folds; none of
`probes/f/*.out` holds seed 11 (`summ_opts.py` prints "seed 11: []"). This review reproduced them.
Add a seed-11 line to the probe outputs or point to the re-executed notebook as the source.

## New in rev 2, no finding

- Truths unchanged (pilot 6.05 from `5 + 2 E[r | S=1]`; all patients 5.0): the offset touches
  neither. The overlap figure 0.014 is unchanged (S, A, W draws do not depend on the offset).
- ETD-S2 reading still holds under a constant offset (it adds to both record arms; offer shares
  close).
- The binary lesson's "threshold" sentence still holds: a constant shift on the score is a
  covariate-dependent shift on the probability scale.

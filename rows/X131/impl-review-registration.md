# X131 Part A: registration and docs review

Reviewed: cleverly-tmle `claude/project-thread-p97afc`, commits `41daf54bb0..45f3b059e4`
(9501b93d70, 6bd2809681, 272b55654f, a9d2c82409, f82e1b47bf, a9a613bc97, 45f3b059e4), against
`rows/X131/plan.md` section 5, `rows/X131/pr-body.md` and the committed artifacts in
`tests/canonical/survival_calibration_continuous/` (gates.csv, properties.csv,
property-replicates.parquet, manifest.json). Review only; nothing was changed in the code repo.

## Verdict

**Fix first.** The fixes are docs only, need no rerun and no artifact change. One major: two
pages say the omitted-interaction cells reject "no more than" or "no more often than" a correct
curve, which gates.csv contradicts. The registration is otherwise sound. The scope is as narrow as
the study, the property-differential fix is correct and result-neutral, and the provenance entry
is accurate. The remaining findings are minors and nits.

Tests run (targeted, all passing):
- `tests/unit/test_survival_calibration_continuous_registry.py` plus the new design test
  `test_the_summary_reads_the_rows_and_reproduces_the_gates`: 26 passed, 21 s.
- `tests/canonical/property_differential.py -k survival-calibration-continuous`: 74 passed, 3.5 min at `-n 4`.
- `tests/unit/test_method_evidence.py -k survival-calibration-continuous`: 58 passed, 15 skipped, 40 s at `-n 4`.
- `tests/unit/test_documentation_links.py -k "survival or roadmap or plots or nuisance or index or validation-grid"`: 3,085 passed.
- `tests/unit/test_documentation_prose.py`: 25 passed.

Independent checks:
- Recomputed `summarize_properties` on the committed rows and compared every shared column with
  `properties.csv`: no difference, the same 39 cells.
- Manifest `study_module_sha256` equals the bytes at `3e63b5b1` for the driver and the property
  module. The current files differ, as the provenance entry declares.
- Per-cell observed-share ranges, from `property-replicates.parquet`, are listed under m1.

## Blockers

None.

## Majors

**M1. The blind-spot rate is stated as no higher than a correct curve's, and it is higher.**
- `docs/technical-reference/method-evidence/survival-calibration-continuous.md:125`: "INT in 0.032 of fits and INTc in 0.010, no more than on a correct curve".
- `docs/technical-reference/continuous-time-survival.md:621-622`: "in 0.010 to 0.032 of fits, no more often than a correct one".

The like-for-like comparison is the fitted, correctly specified curves, read with the same
main-terms Cox fit. Those cells reject in 0.0073 to 0.0153 on the survival run. D2 (INT) rejects
32 of 1,000, Wilson 95% interval 0.023 to 0.045. F1 rejects 43 of 3,000, interval 0.011 to 0.019,
and F3's interval is 0.012 to 0.020. The intervals do not overlap, so D2 rejects about twice as
often as a correct fitted curve, though still below the nominal 5% and far below a useful power.
Only D5 (0.010) sits with F2 (0.0073).

Suggested wording: "below the nominal 5%, and far below the 0.88 to 0.97 at which the test
detects the wrong laws it can see". The VERDICT_EVIDENCE sentence
(`src/cleverly/validation/_interpretation.py:1641-1643`, "in only 1% to 3% of fits: this global
test does not see that error") is accurate and needs no change.

## Minors

**m1. The observed-share range is the hull of three disjoint laws, and no page says so.**
`src/cleverly/validation/_interpretation.py:1633` and `:1645` declare the hull. The per-fit shares
of the size cells are:
- Survival run: F3 0.1725 to 0.233, F1 0.4055 to 0.4825, F2 0.4935 to 0.5705. No size fit lies in
  0.233 to 0.4055.
- Censoring run: F2 0.236 to 0.305, F1 0.322 to 0.398, F3 0.560 to 0.6375. No size fit lies in
  0.398 to 0.560.

The share is also not crossed with the cause count. Competing-risks size fits were measured only
at survival-run shares of 0.49 to 0.57 and censoring-run shares of 0.24 to 0.31, so a two-cause
fit under heavy censoring is licensed on single-cause evidence (F3). This is what plan section 5
declared, and `check_scope_containment` and `event_share_range` follow the same convention, so it
is not a scope breach. But the reader is told only "inside the size cells' range". Add a
limitations row to the method-evidence page (`:214`, "The measured censoring burden"): the range
interpolates between three laws, and the heavy-censoring law has one cause.

**m2. "Two readings at 5% can warn on up to about 10% of correctly specified fits" understates
the true-curve rate.** `docs/technical-reference/continuous-time-survival.md:506`. On the true
curves, P(either run rejects) is 0.104 (O3), 0.111 (O2) and 0.116 (O1) in gates.csv. Say "about
10% to 12% on the true curves (O cells); 0.020 to 0.026 on correctly specified fitted curves".

**m3. "Bound the test's own size" is the wrong verb.**
`docs/technical-reference/continuous-time-survival.md:619` reads "0.048 to 0.064 on the true
curves, which bound the test's own size". The method-evidence page (`:210`) reads "The oracle cells
bound the test's own size at about 0.05 to 0.064". These are point estimates from 3,000 draws, not
bounds. The binding statement is the gate: Wilson upper at most 0.075. Say "estimate", and
optionally cite the pooled pilot reading of about 0.054 on law C.

**m4. The covariate bound is a ratio, but a limitation heading says "three covariates".**
`docs/technical-reference/method-evidence/survival-calibration-continuous.md:212`. The heading
"One size, one fold count, three covariates" suggests a cap of three covariates. The scope is
`covariates_per_row_max=0.0015` with `n_max=None`, so a fit of 20,000 rows with 30 covariates is
licensed, although the study ran three covariates only. State that the bound scales with $n$ and
that only three covariates at $n = 2000$ were measured. The user-guide wording, "at most three
covariates per 2,000 people", is correct.

**m5. The user-guide conditions read as complete, but they omit the censoring burden and the
cause count.**
- `docs/user-guide/plots.md:50-52` and `docs/user-guide/survival-exact-times.md:171-172` say the
  test gives a pass or fail "only on fits like those its simulation study checked: ten folds, at
  least 2,000 people and at most three covariates per 2,000 people".
- A reader with such a fit and heavy censoring, or with three causes, gets no verdict and no
  explanation from the page.
- The writing guide's rule on borrowed facts asks for the case the page needs plus a link to the
  owning page, not a partial list. The owning page for a study's findings is the method-evidence
  page, and both paragraphs link only the technical-reference section.
- Suggest naming "a share of events and of censorings like the study's laws" and linking the study
  page. `plots.md` also now says the test can "pass" but never says that a pass does not certify
  the curves; `survival-exact-times.md` does say so.

**m6. The interval-audit screen reads the p-value rows as interval cells.**
`tests/canonical/interval-audit-screen.csv:199` records 18 candidate groups, 18 moved, a coverage
change of 0.97, and ten "crossings". These rows carry `estimate` = p-value, `truth` = 0.05 and a
placeholder `std_error` = 1.0, so the screen recomputes a logit "interval" that means nothing
here. The disposition is `neutral` only because the summary reads `rejected`, not `covered`. The
overflow guard (`tests/studies/evidence/interval_audit.py:845-847`) is correct and result-neutral:
`np.errstate` changes warnings only, so no other study's reading moves. But it treats the symptom.
Either exclude the `censored_pit` family from the screen (for example by publishing no finite
`std_error`, as rows without an interval do, in the next result-moving run, or by a family
exclusion in the screen), or put the reason in the row's `reason` column. As committed, the row reads like a large
audited movement. The PR body (`pr-body.md`, "Shared tests edited") says only that "the screen's
readings are unchanged".

**m7. A licensed reading never prints its row's sentence.** `src/cleverly/survival/diagnostics.py:676-680`.
- On a covered fit, `passed` is set and `reason` stays `None`. The VerdictEvidence sentence, with
  the measured sizes, the power and the blind-spot rate, therefore reaches no output: not the
  reading, not `assess()` (`src/cleverly/assessment.py:4887-4893`), not the plot subtitle.
- The blind spot itself is still printed with every reading through `PIT_CAVEATS`
  (`diagnostics.py:212-228`), so the plan's requirement that the blind spot print wherever a
  verdict prints is met in substance.
- But the field documented as "the only interpretation text the test may print when the row covers
  the fit" is dead for this instrument. Either surface it (an `evidence` field, or `reason` on a
  licensed reading) or say in the docs that the evidence lives on the study page.
- Also, the `assess()` row prints "(not rejected)" with no pointer to the caveats. That is
  acceptable wording, but worth a look.

**m8. The descriptive reason's "Covered:" clause omits the axes that most often exclude a fit.**
`CalibrationScope.describe()` (`src/cleverly/validation/_interpretation.py:957-982`) lists
methods, families, folds and $n$. It does not list the covariate ratio, the causes or the
observed-share range. A fit outside the range reads "This fit differs on observed share 0.9" but
is never told the covered range (checked by `resolve` on a modified F1 configuration). This
predates the branch, since `event_share_range` behaves the same. It now matters for a user-facing
reading: it is the main reason a large, ten-fold fit gets no verdict. A follow-up is fine.

## Nits

1. "Before the grid's end" against "at or before". The code counts `grid_end >= T`
   (`_interpretation.py:694`), and the technical reference says "at or before $u_M$" (`:613`). The
   method-evidence page (`:132`) and both sentences (`_interpretation.py:1638`, `:1650`) say "before
   the grid's end". Align them.
2. `docs/technical-reference/method-evidence/survival-calibration-continuous.md:42`: "a large-sample
   noncentrality of about 20 ... an approximate power of 0.90". The design required a median
   λ ≥ 20, and the declared sizes read 23.4 to 24.2. Say "at least 20 ... at least 0.90".
3. `docs/examples/exact-event-times.ipynb:702`: "its simulation study checked fits of at least
   2,000 patients". The study checked fits of exactly 2,000; "at least" is the licensed scope. Say
   "checked fits of 2,000 patients and gives a verdict only from that size up". The reason itself
   is right: the notebook fit has 1,000 rows, one covariate and the default ten folds, so $n$ is
   the only axis it fails.
4. Line wraps over 100 characters in
   `docs/technical-reference/method-evidence/survival-calibration-continuous.md:135` and
   `docs/user-guide/survival-exact-times.md:172`.
5. The provenance heading `tests/canonical/provenance-revisions.md:1355` keeps "(X131, 2026-12-02)",
   but the entry now also declares the 2026-12-03 registration edits. Consider a dated sub-heading
   or a second entry for the `summarize_properties` edit, so the void-run history and the current
   declaration are separate.
6. Commit history: f82e1b47bf changed the S3 clauses and a9a613bc97 bound them, then 45f3b059e4
   reverts that approach. a9a613bc97's message also names witnesses (an F1 floor and a D1 scaling)
   that 45f3b059e4 replaces with `se_low` and `rejection/0.1`. Since the PR lands as a merge
   commit, consider squashing the three into one before opening.
7. `tests/unit/test_survival_calibration_continuous_registry.py:78` builds `covariates_per_row` from
   `len(laws.COVARIATES)`, not from a real fit's `data.baseline`. The refit test (`:264-277`) only
   asserts that the real fit is licensed, which holds for any ratio up to 0.0015. Asserting
   `censored_pit_configuration(result, curve).covariates_per_row == 3 / 2000` in the refit test
   would tie the two.
8. The hand-written numbers on the method-evidence page (`:113-133`) and in the technical
   reference (`:613-621`) are tied to gates.csv by no test. The registry test ties only the
   VERDICT_EVIDENCE sentences (`test_the_rows_state_the_measured_rates_and_the_blind_spot`). All
   the numbers are correct today: every rate, range and count was checked against gates.csv and the
   parquet.

## Findings by question

**(1) Scope.** The rows (`_interpretation.py:1630-1682`) license exactly what was measured:
- `cross_fitting={"folds=10"}`.
- `n_min=2000`, `n_max=None`.
- `covariates_per_row_max=0.0015` (3 / 2000; the real fit is licensed by the refit test).
- `causes={1, 2}`, `outcome_families={"survival", "competing_risks"}`. The containment product is
  covered by F1/F3 against F2 for size, and by D1 against D4 and D3 against D6 for power.
- Observed-share ranges equal to the size cells' per-fit min and max (survival 0.1725 to 0.5705,
  censoring 0.236 to 0.6375).
- `in_sample_adaptive=False`. "off" is outside `cross_fitting`, and the reading withholds the test
  in sample before `resolve`.
- `replicates={None}`, `variances={None}`.
- Learners are not pinned, which matches the X129 PR 4 precedent (`_interpretation.py:147`,
  `:725`, `:2802`). The method-evidence limitations state it (`:213`).

O1 to O3, M1, D2, D5 and the D-cell size readings stay out of the `study` tuples. The registry
test checks containment, red-cell withdrawal for size and power, nine wider-scope controls and
eight neighbour configurations, and the controls are real. The only scope caveat is the
interpolation in m1. The blind spot is stated in the survival sentence and in `PIT_CAVEATS`,
which prints with every reading; see m7 for the sentence itself.

**(2) Property-differential fix.**
- Correct, not gaming. Before the fix, `summarize_properties` read `record_*_p` side columns, which
  no perturbation moves. Its verdicts were therefore constant, while the rule read the summary's
  `rejection_rate`, which `apply_shared_verdicts` computes from the rows' `rejected`. The two
  disagreed under any rejection-moving perturbation.
- Counting `rejected` makes the summary a function of the replication columns, as the refuter
  studies' summaries already are (`refuter_calibration_continuous_survival_properties.py:378`).
- Result-neutral, verified. `_fit_key` sets `rejected = rejects(p, role)` and `either` from
  `either_rejects`, the same functions `gate_verdicts` applies to the record. Recomputing the
  summary on the committed rows reproduces every column of `properties.csv`. `PROPERTY_RULES` is
  byte-for-byte the one that ran: the clause code is unchanged since `3e63b5b1`.
- `gates.csv` is still produced from the record (`generate_property_artifacts`). The new design
  test ties the two paths on the committed rows and carries a flipped-`rejected` mutation control.
- Clause bindings (`tests/canonical/clause-bindings.csv:1845-1846`) are sound. `se_low` recomputes
  `rejected` with SE 0.7 against a p-value estimate, which zeroes every rejection and turns the
  power cells red. `rejection/0.1` lifts the size cells over 0.075. The differential (74 tests)
  passes and binds both clauses.
- The D-cell defect-suspect reading has no clause. That is by design (diagnostic rows), and
  `test_method_evidence`'s new block would still fail on a published diagnostic `passed=False`.

**(3) Registry test module.**
- `ONCE` placement is right: the subject is the committed run, and it replays a declared key on
  the locked versions (`tests/tiers.py` docstring).
- 21 s per module, and the `test_method_evidence` per-study selection takes 40 s at `-n 4`. Both
  are far under `unit_seconds` 1500.
- The mutation controls are real; see (1). Nit 7 notes the one gap.

**(4) CalibrationScope widening.** `replicates: frozenset[int | None]` and
`variances: frozenset[str | None]` match `FitConfiguration` (which already allows `None`). The
containment product sorts with `key=str`, so `None` is safe. The docstrings are updated in numpydoc
form. Correct.

**(5) Overflow guard.** Result-neutral and correct, but see m6 on why the screen reads these rows
at all.

**(6) Provenance entry.**
- `tests/canonical/provenance-revisions.md:1355-1389` is accurate. The void run is kept as history,
  and `412be1d2d` and `3e63b5b1` are both ancestors of HEAD.
- The rerun's manifest hashes the modules that ran (checked).
- The second paragraph declares the `summarize_properties` and `reading_verdict` edits as
  result-neutral rather than rewriting a hash, as CLAUDE.md asks. See nit 5 on structure.

**(7) Docs.**
- Every number on the method-evidence page, the technical reference, the validation-grid row, the
  roadmap and the PR body matches gates.csv, properties.csv and the parquet. That covers the F and
  O rates, the D power, D2 and D5, the D-cell size range (0.006 to 0.020), the either-run rates
  (0.020 to 0.026), the share ranges, the law shares (44%, 20%, 60%, 36%), the switch sizes (NPH
  0.9, NPHc 1.6, CW and CWc 1.3), and the primary (bias -0.00095, coverage 0.947, SE ratio 0.987).
- The exceptions are M1, m2, m3 and nit 2.
- Links resolve, and the prose ledger passes.
- The roadmap X131 summary row and section are accurate and follow the X130 convention.
- The notebook markdown correctly explains why the n = 1,000 fit prints no verdict (nit 3).
- Reader rules: the user-guide sentences are plain and short; see m5 on completeness and the
  owning-page link.

**(8) PR body.**
- Accurate in its numbers, including 73,392 = 73,500 - 108, and the 18 gated readings.
- The `tests/tiers.py` waiver ("lists two new study test modules in ONCE") is **correct** against
  the PR's base (`origin/main`, merge-base 628f4134). Both
  `survival_calibration_continuous_design` and `survival_calibration_continuous_registry` join
  `ONCE` in this PR. Only the reviewed range adds one, so do not change the waiver.
- Minor: the "Shared tests edited" paragraph says `tests/tiers.py` "lists the new registry test",
  which reads as if only one module joined. Say both.
- The test list's "the per-study selection ... passed earlier in the branch" is now superseded.
  `test_method_evidence.py -k survival-calibration-continuous` passes at HEAD (58 passed,
  15 skipped), so the body can say so.
- Add m6's caveat to the interval-audit sentence.

## Remediation

Remediated on cleverly-tmle `claude/project-thread-p97afc` in `e14634799b`, `3509a5df43`,
`4d6ec67734` and `2a25b2b95c`, and in `rows/X131/pr-body.md`.

| finding | disposition | where |
| --- | --- | --- |
| M1 blind-spot wording | adopted: both pages now say INT's 0.032 (Wilson 0.023 to 0.045) is about twice a correctly specified fit's 0.0073 to 0.0153, below the nominal 5% and far below the 0.88 to 0.97 power; the limitation row says the same | `2a25b2b95c` |
| m1 share hull | adopted: new limitations row "The share range joins three laws" with each law's per-fit range, the gaps, and the cause-count gap (two-cause size fits only at F2's shares) | `2a25b2b95c` |
| m2 either-run rate | adopted: "about 10% to 12% of fits read on the true curves (O cells) and 0.020 to 0.026 of correctly specified fitted curves" | `2a25b2b95c` |
| m3 "bound" | adopted: "estimate", with the gate's Wilson upper limit of 0.075 named, on both pages | `2a25b2b95c` |
| m4 covariate heading | adopted: heading "one covariate ratio"; the row says the bound scales with $n$ (30 covariates at 20,000 covered) and that only three at 2,000 were measured | `2a25b2b95c` |
| m5 user-guide conditions | adopted: both guides name ten folds, at least 2,000 people, at most three covariates per 2,000, one or two kinds of event and shares like the study's, and link the method-evidence page; `plots.md` says a pass does not certify the curves | `2a25b2b95c` |
| m6 interval-audit screen | adopted: `NOT_INTERVALS` in `interval_audit.py` names `(survival-calibration-continuous, censored_pit)`; the screen skips those rows and the neutral row states why (0 candidate groups); overflow guard kept, comment generalized; a test checks each entry and, as a mutation control, that dropping it brings the candidates back | `e14634799b` |
| m7 licensed sentence | adopted: `CensoredPIT.scope_sentence` carries the covering row's sentence on a licensed reading, matching `RefutationTest.scope_sentence`; the plot notes print it; the `assess()` row of a licensed non-rejection points to the evidence and caveats. Tests: the replay refit asserts the sentence equals the row's; the stand-in fixture asserts it on a covered fit and `None` off scope; a new test covers the assess hint and plot note | `3509a5df43` |
| m8 "Covered:" axes | adopted: `describe()` adds covariates per row, causes, event share and observed share ranges; the one committed printed sentence (point-treatment notebook, `msm_bound_limit`) updated; 1,344 targeted tests of sentence readers pass | `4d6ec67734` |
| nit 1 at or before | adopted: page and both sentences say "at or before the grid's end" | `4d6ec67734`, `2a25b2b95c` |
| nit 2 noncentrality | adopted: "at least 20 ... at least 0.90" | `2a25b2b95c` |
| nit 3 notebook | adopted: "checked fits of 2,000 patients and gives a verdict only from that size up" | `2a25b2b95c` |
| nit 4 line wraps | adopted: both lines rewrapped | `2a25b2b95c` |
| nit 5 provenance heading | adopted: the registration edit has its own dated entry | `2a25b2b95c` |
| nit 6 squash | deferred to the PR opener: squashing needs a force push of a branch other agents read; the three commits are left as they are and the body describes the final state | none |
| nit 7 covariate ratio | adopted: the replay refit asserts `covariates_per_row == 3 / 2000` and equals the cells' ratio | `3509a5df43` |
| nit 8 hand-written numbers | adopted: `test_the_pages_state_the_committed_rates` ties the size, oracle, power and blind-spot rates on both pages to gates.csv | `3509a5df43` |
| PR body (tiers, test list, m6) | adopted: both `ONCE` modules named; `-k survival-calibration-continuous` result at HEAD; the interval-audit sentence describes the skip; new changes listed; `docs_impact` PASS | `pr-body.md` |

Checks after remediation: ruff format and check, mypy clean; prose 25 passed; documentation tests
7,297 passed; `sphinx-build -W --keep-going` succeeded; censored PIT and registry 86 passed;
sentence readers 1,344 passed; targeted audit tests 6 passed.

## Re-review

This re-review covers cleverly-tmle `e14634799b`, `3509a5df43`, `4d6ec67734` and `2a25b2b95c`,
checked at `2a25b2b95c` against the Remediation table above (plans `3db146d7`).

### Verdict

**Fix first.** Every finding of the first review is resolved, and the new code is sound. Two
documentation-runtime tests in the fast suite fail at HEAD, though, and either one fails the
`tests` check on the PR. Both are mechanical fixes, and neither needs a rerun.

### New blockers

**B1. The point-treatment notebook's execution stamp is broken.**
`docs/examples/point-treatment-tmle.ipynb:1470`. `4d6ec67734` edited a stored output (the
`msm_bound_limit` descriptive sentence) by hand, so
`test_every_notebook_has_an_internally_consistent_execution_artifact[docs/examples/point-treatment-tmle.ipynb]`
fails: the stored `execution_payload_sha256` is `79a8efe6...` and the computed one is
`c96dc2bf...`.

The edited text itself is right: it equals `describe()` for that row at HEAD (checked). Re-execute
the notebook with `python scripts/execute_notebook.py docs/examples/point-treatment-tmle.ipynb`
rather than restamping by hand. Then run
`pytest -q tests/unit/test_documentation_runtime.py -k point-treatment-tmle -m slow`, as CLAUDE.md
asks after a notebook change.

**B2. The exact-event-times tutorial is over its main-path word budget.**
`test_every_notebook_passes_the_gated_reader_measures[docs/examples/exact-event-times.ipynb]`
fails with 2,023 main-path words against a budget of 2,000. The count over the branch's history:

| commit | main-path words | test |
| --- | --- | --- |
| main (628f4134) | 2,000 or fewer | passes |
| `41daf54bb0` (earlier Part A commits) | 2,006 | fails |
| `45f3b059e4` | 2,016 | fails |
| `2a25b2b95c` (nit 3's longer sentence) | 2,023 | fails |

My first review missed this, because I ran the documentation links and prose tests but not this
one. Trim the assessment paragraph at `:698-702`. For example: "`cleverly.plotting.calibration(result)`
draws that check; with 1,000 patients, below the 2,000 its study checked, its test prints a
p-value with no pass or fail."

### First-review findings: all resolved

- **M1.** Both pages now give the 32 of 1,000 (Wilson 0.023 to 0.045) against 0.0073 to 0.0153,
  below 5% and far below the power. That is accurate.
  `test_the_pages_state_the_committed_rates` ties the hand-written rates on both pages to
  gates.csv; it passes, and it reads real substrings.
- **m1.** The new limitations row gives each law's per-fit range, the gaps and the cause-count
  gap. All the numbers match the parquet.
- **m2.** Resolved, but see N2 on the wording "warn together".
- **m3.** Resolved: "estimate", with the gate named.
- **m4.** Resolved: 30 covariates at $n = 20000$ is 0.0015.
- **m5.** Both guides now list the five conditions, link the study page, and `plots.md` says a
  pass does not certify the curves.
- **m6.** See (a) below. The committed screen row is now 0 candidates, `neutral`, with the reason,
  and `test_interval_audit.py -k survival-calibration-continuous` recomputes it.
- **m7.** See (b) below.
- **m8.** See (c) below.
- **Nits 1 to 5, 7 and 8:** resolved. Nit 6 (squashing) is waived: PRs land as merge commits.
- **PR body:** the tiers, test-list and m6 edits are in `rows/X131/pr-body.md`. Its test list
  needs the two runtime tests above once fixed.

### The three points asked

**(a) The `NOT_INTERVALS` skip.**
- The skip is correct: it skips property groups only, keyed by study and family, so the primary's
  truth rows are still screened.
- The mutation control (`tests/unit/test_interval_audit.py:342-355`) is real. With
  `NOT_INTERVALS` emptied, `screen_row` returns more candidates than the committed 0. It also
  checks that the family exists in the record and that the screen row carries the reason. It
  passes.
- The overflow guard's generalized comment is accurate.
- Nit N4: the reason is written only on the `neutral` path (`interval_audit.py:913`). If the study
  later gains an audited or declared disposition, the skip goes unstated. That is harmless today.

**(b) `CensoredPIT.scope_sentence` and the `assess()` hint.**
- The field is right. It is `None` off scope, with `reason` saying why, and it is the row's
  sentence on a licensed reading. The stand-in fixture and the replay refit test both pin it, and
  the plot notes print it.
- Nit N3: the docstring says the field works "as `RefutationTest.scope_sentence` carries it"
  (`src/cleverly/survival/diagnostics.py:293-294`). The refutation field is a non-optional `str`
  that also holds the descriptive line. Here the descriptive line goes to `reason`. Say "like",
  or state the difference.
- **N1 (minor), the `assess()` hint.** `src/cleverly/assessment.py:4902-4912` returns `completed`
  with a next step for a licensed non-rejection. `completed` is right: a non-rejection certifies
  nothing, so `passed` would overstate it, and the row covers several readings. But no other
  instrument puts a next step on a clean row:
  - `_refute_item` gives a licensed pass `PASSED` with no step.
  - Its descriptive case puts "read their statistics and scope sentences" in the **detail**
    (`assessment.py:5497-5503`).
  - `learners`, `support` and `nuisance_models`' own findings add steps only on a `warning` or
    `failed` row.

  `next_steps()` feeds the summary's "next steps" note (`_assessment_summary.py:229-231`). So
  every healthy licensed fit now prints an action item, which readers take as something to fix.
  Move the pointer into the detail, for example "(not rejected; see its scope_sentence and
  caveats)", and drop the next step. Update `test_a_licensed_non_rejection_points_to_its_evidence`
  to match. This is not a blocker.

**(c) `describe()`'s "Covered:" clause.**
- The new parts are accurate for every instrument: the covariate ratio, the causes, and the event
  and observed share ranges. They print the scope's own bounds, so they cannot misstate another
  row.
- The clause still leaves out arms, replicates, nodes, variances, the event-count and cluster
  floors and the rule learners. It is now more complete but still partial, which was already
  accepted.
- Stale text: across `docs/`, `README.md`, `src/` and `tests/` (excluding `docs/_build`), the only
  stored copy of the sentence is the point-treatment notebook output (B1). No committed artifact
  stores the descriptive sentence. The method-evidence pages' "covered configuration" tables list
  scopes and do not quote `describe()`.
- The sentence-reader tests pass: 338 tests over `test_censored_pit`, `test_continuous_survival_refute`,
  `test_evalue_part_g`, `test_marginal_sensitivity`, `test_omitted_variable_part_g` and
  `test_check_summaries`.

### Other new nits

- **N2.** `docs/technical-reference/continuous-time-survival.md:506`: "Two readings at 5% warn
  together on about 10% to 12% of fits read on the true curves". "Together" reads as "both
  warn", and the O cells are not fits that warn. Say "Either of the two readings rejects in about
  10% to 12% of draws on the true curves (O cells) and 0.020 to 0.026 of correctly specified fitted
  curves".
- **N5.** `docs/technical-reference/continuous-time-survival.md:623` is one 190-character line.
  It joins the new clause to the paragraph's next two sentences and needs a rewrap. The same
  paragraph also stacks qualifiers ("below ..., and far below ..., though ..."); one plain
  sentence per comparison would read better.
- **N6.** `docs/technical-reference/method-evidence/survival-calibration-continuous.md:127`:
  "..., but below the nominal 5%" has no verb. Say "but still below".

### Tests run at `2a25b2b95c`

Targeted only.

| tests | result |
| --- | --- |
| `test_survival_calibration_continuous_registry.py`, `test_censored_pit.py`, `test_interval_audit.py::test_each_non_interval_family_is_skipped_and_named` and `::test_every_flip_is_audited_or_explained` | 89 passed |
| `test_interval_audit.py` and `test_asymmetric_audit.py`, `-k survival-calibration-continuous` | 1 passed |
| the sentence-reader set in (c) | 338 passed |
| documentation prose, links and runtime (not slow), restricted to the touched pages and notebooks | 6,918 passed, **2 failed** (B1, B2) |

Pre-change checks were run in a throwaway worktree at `628f4134`, `41daf54bb0` and `45f3b059e4`,
with the import pinned to that tree.

## Re-review remediation

On cleverly-tmle `be5cacc564` and `68eece33a9`.

| finding | disposition | where |
| --- | --- | --- |
| B1 point-treatment stamp | adopted: re-executed with `scripts/execute_notebook.py`; outputs unchanged but the stamp; stamp test and `-k point-treatment-tmle -m slow` pass | `68eece33a9` |
| B2 exact-event-times budget | adopted: the assessment paragraph shortened (the calibration sentence and the `nuisance_models` aside); the reader-measure test passes; the stamp test passes without re-execution (markdown only) | `68eece33a9` |
| N1 assess hint | adopted: the pointer is in the detail ("not rejected; see its scope_sentence and caveats"); no next step; the test asserts `next_steps == ()` | `be5cacc564` |
| N2 either-run wording | adopted: "Either of the two readings rejects in about 10% to 12% of draws on the true curves (O cells) and in 0.020 to 0.026 of correctly specified fitted curves" | `be5cacc564` |
| N3 scope_sentence docstring | adopted: "like ... except that it is None when no verdict is licensed, and reason then carries the descriptive line" | `be5cacc564` |
| N4 reason only on neutral | left: harmless today, as the re-review says | none |
| N5 rewrap and qualifiers | adopted: one sentence per comparison; the paragraph split for the prose limit | `be5cacc564` |
| N6 "but still below" | adopted | `be5cacc564` |
| PR body | test list adds the runtime tests; the assess bullet updated; `docs_impact` PASS | `pr-body.md` |

Checks: ruff, mypy clean; prose 25 passed; `test_documentation_runtime.py` (not slow) 322 passed;
point-treatment slow test 1 passed; censored PIT and registry 87 passed; `sphinx-build -W` succeeded.

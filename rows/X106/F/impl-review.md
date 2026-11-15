# X106 part F implementation review

Reviewer: Opus medium subagent, 2026-11-14. Subject: cleverly-tmle `ace81996..35b5d196` (branch
`claude/project-thread-8kbo7d`, six commits) against [comparison-plan.md](comparison-plan.md) rev 2
and [design-review.md](design-review.md). All checks ran in a throwaway worktree
(`/tmp/claude-0/x106f-impl` at `35b5d196`, removed afterwards) with
`PYTHONPATH=/tmp/claude-0/x106f-impl/src`, one process at a time, no `-n`, because a timing
benchmark was running on the machine.

## Verdict

**Approve after fixes.** 0 blockers, 1 major, 8 minor, 7 nits.

The three E components are bitwise on every input the fast suite and the probes below reach, apart
from one floating-point extreme (m1). The four D options follow rev 2's selection rules,
validation and default behaviour. The major finding is a vacuous witness: the test meant to pin
"flagged covariates first" on a page passes with that rule removed. Most minor findings are rev 2
witnesses that are missing or too weak, plus two display-contract leaks (zipper key,
over-time note).

## Checks run

| command (cwd = worktree, `PYTHONPATH` pinned) | result |
| --- | --- |
| `pytest -q -p no:randomly tests/unit/test_plotting_x106.py` | `189 passed in 28.55s` |
| `pytest -q ... tests/unit/test_plotting_result_matrix.py -k display_limit` | `75 passed, 379 deselected in 29.30s` |
| `pytest -q ... tests/unit/test_plotting_result_matrix.py -k "overlap or influence or balance or curve"` | `184 passed, 270 deselected in 34.34s` |
| `pytest -q ... test_plotting_balance_time.py` / `_zipper` / `_weights` / `_curves` / `_diagnostics` / `_core` / `_x100` | 36 / 26 / 77 / 117 / 71 / 85 / 28 passed |
| `pytest -q ... tests/unit/test_documentation_api.py` | `280 passed, 12 warnings` |
| `pytest -q ... tests/unit/test_documentation_prose.py` | `25 passed in 3.02s` |
| `python -m tests.prose` | rc 0. The only `docs/api/plotting.md` line is the sentence-length summary `7 longest 88w at line 15`; line 15 lies outside the new section (lines 76 to 97), so there is no new finding and no ledger change |
| `pytest -q ... tests/unit/test_refusal_codes.py` | `1 failed, 70 passed`. The failure lists only the known X103 hits: `_balance_time.py:175`, `sensitivity/balance_time.py:372` and `:450`. Neither file's hit comes from this branch |
| `ruff check src tests/unit/test_plotting_x106.py tests/unit/test_plotting_result_matrix.py` | `All checks passed!` |
| `ruff format --check .` | `2454 files already formatted` |
| `mypy` on the 8 touched source modules | `Success: no issues found in 8 source files` |

`nox -s docs` was not run because it exceeds the 3-minute limit; run it before the PR.

## Check 1: E components bitwise

- **F4c (overlap refusals, histogram reuse): no finding.** `_refuse_unreportable` is the old
  refusal block moved verbatim, and `positivity_report` calls it first. A probe called
  `positivity_report` and `_refuse_unreportable` on every matrix family and compared the
  (type, message, reason, alternative) tuples: `families: 25 report warns: [] outcome differs: []`.
  Recording warnings from `positivity_report` on every capability-sweep kind gave
  `kinds: 114 kinds whose positivity_report warns: 0`, so skipping the report drops no warning.
  The histogram reuse passes the same arrays in the same order (mutation M5 below shows the bar
  test catches a swap).
- **F4e (balance one-pass ranking): no finding.** `_largest_differences` keeps the first
  maximum (strict `>`), defaults to `0.0`, filters with the same `np.isfinite`, and keys in
  first-appearance order. That is `max(..., default=0.0)` over the same rows. `position` replaces
  `covariates.index` with the same integers. The parametrized comparison against the kept
  baseline copy passes on ties, NaN/inf, levels, panels, all and none flagged, and a fitted
  multi-arm summary.
- **F1c (Kish from unit values): minor m1.** It is bitwise wherever `influence_row` itself
  returns. At extreme scales the baseline crashed and the candidate now draws a false count.

## Findings

### Major

**M1. W-F4f-flag is vacuous: "flagged first" on a page can be removed without a test failing.**
Evidence: I replaced the ranking in `_paged_covariates` (`_weights.py:649-650`) with one sort of
every covariate by `-max(before, after)`, so flagged covariates are no longer put first, and ran
`pytest -q tests/unit/test_plotting_x106.py -k "balance_pages or page"`: `7 passed, 182 deselected`.
In the `wide_balance` fixture the flagged covariates (the confounders `W0`, `W1`) also have the
largest differences before weighting, so both rankings agree. No other test covers the rule; the
matrix `LIMITED` row checks only the count and the note.
Remediation: test `_paged_covariates` on a hand-built `_Summary`, as the F4e tests do. Use one
covariate with a large difference before weighting that is balanced after (unflagged, largest
`max(before, after)`), and one just above the threshold after weighting with a small difference
before. Assert the flagged one is on page 1 at `max_covariates=1`. Then add the deliberate
mutation as a control that fails.

### Minor

**m1. F1c is not bitwise at extreme influence scales: a baseline crash becomes a figure with
an `inf` or `nan` Kish count.** Probe: `influence(make_estimate("ate", 0.2, c, n=200, ...))`
with `c = normal(size=200) * scale`, compared with `influence_row("ate", c).kish`:

```text
1e-75  candidate 'Kish effective count: 56 of 200 rows.'   baseline 56.46...
1e-82  candidate 'Kish effective count: inf of 200 rows.'  baseline ZeroDivisionError float division by zero
1e+78  candidate 'Kish effective count: nan of 200 rows.'  baseline OverflowError (34, 'Numerical result out of range')
```

At these scales `influence_row` divides by `second**2`, which underflows to 0 or overflows,
before it reaches `kish_count`. The plot no longer calls the moments, so it reaches
`kish_count`, whose `squares**2` underflows or overflows and gives `inf` or `nan`. The scales
(|IF| below about 1e-81 or above about 1e77) are not realistic, but the candidate now prints a
false number where the baseline raised.
Remediation: in `influence`, raise a `ValueError` (same text family as `_concentration`'s
guards) when `kish` is not finite, or compute it on `unit_values / max|unit_values|`, which
leaves the count unchanged in exact arithmetic but changes bits, so only as the fallback.
Record the domain in `acceptance.md` either way.

**m2. A thinned zipper can lose its "Misses the true value" key entry.** The key is built from
the labelled artists, and the missed `hlines` is drawn only when a drawn interval misses. Probe:
a 60-replication `rd` panel whose 3 misses have middle-ranked centres, `max_intervals=5`:

```text
plain key:   ['Covers the true value', 'Misses the true value', 'True value']
limited key: ['Covers the true value', 'True value']
note: '... rd: 0 of the 5 drawn intervals miss, 3 of 60 in the study.'
```

Rev 2's display contract requires identical annotation text. `_same_but_one_note` reads
`fig.texts`, axis texts and labels, but not the legend, so the test cannot see this.
Remediation: build the key from the whole panel (a proxy handle when the drawn subset has no
miss), and add the key's texts to `_texts`.

**m3. On the over-time route a page changes the "strata differ ... opposite" note.** `opposite`
is summed over the drawn members only (`_balance_time.py` drawing loop). Probe on
`balance_time.survival()`, `diagnostic="confounding"`, `max_covariates=1`: unpaged
`['1 strata differ after weighting in the direction opposite to ...']`, `page=1` the same,
`page=2` `[]`. Rev 2's W-F4f-note requires every note other than the page note to equal the
unpaged call's. That witness exists only on the point route.
Remediation: either count over every ranked covariate of the panel, or declare the note
page-scoped in the plan (it describes drawn whiskers). Add the over-time W-F4f-note.

**m4. W-F4f-empty and the over-time W-F4f-cover are not asserted.** Mutation M4 (drop
`empty.append(panel)`, so no panel is named in the note) leaves
`pytest -k over_time` at `1 passed`. The behaviour works: a probe on `balance_time.longitudinal()`,
`max_covariates=1`, `page=3` draws the `cleverly-balance-empty-page` text on panel `A1 = 1 vs A1 = 0`,
and the note ends `"; A1: A1 = 1 vs A1 = 0 have none on this page."`. But the test only checks
at most one row per panel and the `Page 1 of` prefix.
Remediation: in `test_balance_over_time_pages_each_panel`, assert the empty-page text and the
panel's name in the note on the last page, and that concatenating each panel's pages gives its
covariates once.

**m5. The declared default-output change (the rug note above 20,000 rows) is not tested at
figure level.** Mutation M6 (keep the rug note only when `rug_limit is not None`) leaves
`pytest -k rug` at `10 passed`. `test_the_rug_notes_say_what_was_drawn` pins `_rug_note`'s text
but not its wiring for the default call.
Remediation: monkeypatch `_curves._RUG_CAP` to a value below the effect-curve fixture's panel
size and assert the note on `curve(effect_curve)` with `max_rug_points` omitted, and its absence
at the real cap.

**m6. Section 0's display contract is only partly tested.** No D-option test checks identical
warnings, unchanged `assessment_cache` keys, or unchanged estimate point/SE/interval across the
plain and limited calls, all of which rev 2 lists. `_same_but_one_note` covers texts and notes.
The curve test compares `axes[0].lines` but not the band's collections.
Remediation: extend `_same_but_one_note` with a `catch_warnings(record=True)` comparison and a
before/after snapshot of `result.assessment_cache.keys()` and the estimates, for each option on
one fitted source.

**m7. The "Large data" section opens with an unsupported claim and miscounts `balance`.** "A
plot draws from the numbers a fit holds, so drawing is quick even at a million rows" has no
evidence. The plan's own diagnosis has cold `calibration` at 2.591 s at 1m, and `balance`
recomputes `covariate_balance` from the data. "Four figures can still draw one mark per row or
per replication" is wrong for `balance`, which draws one row per covariate. "Kish count" is
used without a plain definition (R3 if the page is read as a data-scientist page; see n6). "The
estimates, intervals, shares and counts ... are computed from every row either way" does not
hold for the over-time `opposite` count (m3).
Remediation: drop the opener or state the condition. Say "per row, per replication or per
covariate". Define the Kish count in a few words or link the reference.

**m8. The commit layout does not support rev 2's per-component rollback.** `_core.display_limit`
lands in the influence commit `7feb01e2`, and `a4c86efd` (curve), `0fb93881` (zipper) and
`7a9bf740` (balance) call it. All tests are in `35b5d196`, which imports `_line_points`,
`_rug_values`, `_paged_covariates` and the rest. Reverting one component commit therefore breaks
other components or the test module. Deviation (a) is acceptable only if this is fixed or the
plan's rollback text is changed.
Remediation: put `display_limit` in its own first commit, and when the branch is reshaped move
each component's tests into its commit. Otherwise, amend the plan's "Rollback" line.

### Nits

- **n1. Three "mutation controls" assert properties of hand-built arrays and never exercise
  the code.** `test_a_first_ranks_selection_is_caught` compares `np.arange(1, 8)` with a
  linspace. `test_the_drawn_miss_share_tracks_the_study` re-implements the selection and never
  calls `zipper`. `test_the_kish_count_of_the_raw_rows_is_caught_on_clusters` checks only an
  input property. The main witnesses do catch the real mutations: M3 (zipper draws the first
  `m` ranks) gives `1 failed`, M2 (no `top` in the join) `6 failed`, M1 (clip removed) `3 failed`,
  M5 (histogram groups swapped) `1 failed`. So the controls are redundant rather than harmful.
  Make each one monkeypatch the code and assert that the witness fails, or delete it. W-F3-share
  should read the drawn misses from the figure.
- **n2.** `test_balance_without_a_page_draws_the_old_selection` compares sorted names, so the
  drawing order of W-F4f-default is not pinned. Compare the y tick labels in order.
- **n3.** The over-time page note says "{panel} have none on this page" for a single panel
  (seen above). Use "has" for one panel.
- **n4.** The zipper note reads "Drawn: at most {m} intervals per panel, evenly spaced in the
  sorted order (both ends kept); the coverage and the counts above use every replication.
  {alias}: {k} of the {K} drawn intervals miss, {x} of {B} in the study." Rev 2 had
  "{m} of {B} ... by sorted centre". It is fine, but record the final text in the plan.
- **n5.** The `balance` docstring says `max_covariates` is "the exact number of covariates on
  each page", but the last page can hold fewer. Write "at most", or "every page but the last".
- **n6.** By `writing-for-readers.md`'s table, `docs/api/` falls under "the other pages under
  `docs/`" (contributors). This review applied the data-scientist rules as asked. If
  `docs/api/plotting.md` is meant for data scientists, the reader table should name it.
- **n7.** `test_overlap_raises_the_support_reports_refusal` compares type and message only, and
  covers two of rev 2's four W-F4c-refuse cases. The sweep covers continuous survival, and the
  matrix pins the augmented trial (no sweep kind builds one). The probe above confirms reason and
  alternative are equal on all 25 families. Add `reason` and `alternative` to the comparison.

## Check 2: D components against rev 2

- **F1a `max_points`: no finding beyond the tests above.** The selection is
  `minimum(searchsorted(fraction + share, linspace(0, 2, limit - 3), "left"), count)` joined with
  `{0, top, count}`, as specified, and the clip is present (B1). Validation goes through
  `display_limit(value, "max_points", 16)`, which refuses a bool, a non-integer or a value below
  16 with a `ValueError` naming the argument. The note text matches rev 2. With `None`, or a
  limit of at least `count + 1`, every point is drawn. The gap bound in the docstring is correct
  for a concave curve: between kept points the arc-length rise is below `2 / (limit - 4)`, and
  the vertical gap is at most that rise.
- **F2 `max_rug_points`: no finding beyond m5.** `np.sort(values)[rint(linspace(0, size - 1, m))]`;
  `0` draws no rug and notes "No rug is drawn."; `1` draws the minimum. A bool, a negative value
  or a non-integer raises a `ValueError`. With `None` the old stride is drawn unchanged, and the
  extra note appears only when the largest panel exceeds 20,000 rows. Validation runs on every
  `curve` route, and only the conditional-effect route draws a rug.
- **F3 `max_intervals`: no finding beyond m2.** It keeps `unique(rint(linspace(0, B - 1, m)))`;
  for `B > m` the spacing is above 1, so `rint` gives `m` distinct ranks. The intervals keep their
  heights, `set_ylim` still uses `len(order)`, the line width uses the drawn count, and the
  subtitle and below/above counts read `place` (every replication). Values below 2 or of the
  wrong type are refused.
- **F4f `page`: M1, m3, m4.** The point route ranks flagged covariates first (by after
  weighting), then the rest by `max(before, after)`, with ties in covariate order. A page holds a
  hard count of `max_covariates`, and a page past the last raises
  `ValueError("page must be at most {pages}, the number of pages; ...")`. The page note replaces
  the soft-cap note (B2). The over-time route pages each panel's `above + rest`, with pages taken
  from the largest panel, and labels and names empty panels. Deviation (b) is accepted. The point
  route has only the summary view (`check_point_keywords` refuses `view=` there), so rev 2's
  "both views" applied only over time, where `view='panels'` draws every covariate.
  `CapabilityError(INVALID_DECLARATION)` with an alternative is a sound refusal and is a
  `ValueError` subclass, as the test's `pytest.raises(ValueError, match="view='panels'")` shows.
  Deviation (c) is accepted: `max_covariates=1, page=1` forces a reduction on every family that
  draws, and the note check catches an ignored `page`. The balance row never takes the
  "nothing else" branch; the point-route test in `test_plotting_x106.py` covers that.

## Check 3: witnesses

Covered by M1, m4, m5, m6, n1, n2 and n7. The rest bite. Each of the following mutations made
at least one targeted test fail: no clip (M1 mutation, `3 failed`), no `top` (`6 failed`),
first-`m` zipper ranks (`1 failed`), swapped histogram groups (`1 failed, 117 passed`). The
matrix `LIMITED` test passes (75) and would fail on an ignored limit (missing note) or on a
limit that changes a figure it should leave alone (array and note comparison).

## Check 4: docs and docstrings

m7, n5 and n6. The four new parameter entries use `name : type, default=...` with one entry
each. `draw(..., page=)` and `_refuse_unreportable` have numpydoc sections. The `Notes`
paragraphs name the new notes. `test_documentation_api.py` passes (280). The "Large data"
section is a comparison table across the same columns, which is a legitimate use. Its
paragraphs are short and there are no em dashes.

## Check 5: shared tests, allow-lists, refusal scan

**No finding.** No allow-list or ledger is touched (`BUILTIN_ALLOWED` and
`tests/prose-report.md` are unchanged in the diff). The new built-in raises are
`display_limit`'s "must be None or an integer of at least {minimum}; got ..." and "must be at
least ...", and the two "page must be at most {pages}, the number of pages; got ...". None of
them matches `REFUSAL_VOCABULARY`. The scan's failure lists only the pre-existing X103 hits. The
new over-time refusal is a coded `CapabilityError`. Coordination note: PR #679 rewrites the
`ValueError` at `_balance_time.py:175`, directly above this branch's new `page` refusal, so
expect a textual merge conflict there.

## Check 6: rev 2 items not implemented

- The W-F4f-empty and over-time W-F4f-cover assertions (m4), the over-time W-F4f-note (m3),
  and a meaningful W-F4f-flag (M1).
- Section 0's display contract: warnings, `assessment_cache` keys and estimates (m6).
- W-F3-share against the drawn figure (n1). W-F4c-refuse's reason and alternative and the
  augmented-trial case in the directed test (n7).
- Figure-level test of the default rug note (m5).
- Acceptance runs, F1b measurement and F4b post-A measurement: out of this review's scope
  (they come after implementation review, plan section 5).

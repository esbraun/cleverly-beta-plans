# X131 Part A plan review 4 (rev 4)

**Verdict: implement.**

Read: plans commit `eb14136` (`rows/X131/plan.md` rev 4), code at cleverly-tmle `86ae852d`. This is
a narrow repeat review (guide/process.md, "Repeating a review"). It covers review 3's findings N1-N8,
its remediation table, and `git diff 64c1071 eb14136 -- rows/X131/plan.md`. It checks only the fixes
and what they touched. It does not raise again what reviews 1-3 settled: TMLE-only scope, no
cause-specific PIT, and D2/D5 as readings (pending Eric's card).
Reviewer: adversarial statistician and code review, 2026-12-02.

Counts: **0 blocker, 0 major, 3 minor, 2 nit.**

None of the findings changes a gate, a cell or the storage design. Each can be fixed in the plan
text or during implementation. Under the process rule, a review with only minors and nits ends the
loop once they are fixed.

Scratch: `/tmp/claude-0/x131-review4/containment.py` extends review 3's script to the rev-4 design. It
monkeypatches the planned code changes onto the shipped classes:

- `Fit(FitConfiguration)` adds `observed_share`.
- `Scope(CalibrationScope)` adds `observed_share_range`, with a `mismatches` entry.
- `Cell(CalibrationCell)` adds `observed_shares: tuple[float, float]`.
- A replacement `_share_axis_problems` requires `observed_share_range`, contained against the size
  cells only with `EVENT_SHARE_STEP`, when `estimand_kinds == {"continuous:censored_pit"}`. It
  otherwise delegates to the shipped function.

The stand-in cells use `min_event_count=None`, `replicates=None` and the rough shares of each law
(events: C 0.45, Cc 0.43, Ch 0.20; censorings: C 0.35, Ch 0.60). The script was run with
`/home/user/cleverly-tmle/.venv/bin/python`.

## Previous findings

| finding | resolved | note |
| --- | --- | --- |
| N1 literal fails containment | **resolved** | With `replicates={None}`, `event_share_range=None`, `observed_share_range` and the planned `_share_axis_problems` switch, both literals pass `check_scope_containment`: survival over F1-F3 size and D1, D4 power, censoring over F1-F3 size and D3, D6 power. Each widening fails: `observed_share_range` low or high by 0.01, `observed_share_range=None`, `causes={1,2,3}`, a third family, `replicates=None`, `n_min=1999`, a larger covariate ratio, `variances=None`, `cross_fitting` plus `"off"`. A row with a non-PIT estimand kind still fails on `event_share_range` unrestricted, so the X101 test keeps failing as it should. Section 4 item 4 adds the tests. Cell ids are P1. |
| N2 event-count axis | **resolved** | `min_event_count=None` with `min_event_count_min=None` skips all three uses: `mismatches` `:814-817`, `plain_mismatches` `:2479-2482`, and containment `:2633-2643` (the `events` list is empty). Nothing else in `src/` reads `FitConfiguration.min_event_count`: the only other hits are constructors in `refute.py:6893` and `_structural_refute.py:292`. `describe` and `plain_scope` never print an event count. No registry-wide test requires `min_event_count_min` (`test_refutation_gate.py:257`, `:518`; `test_in_sample_donsker_gate.py:476` filters `nodes` without `None`). A power cell with a share far outside the range (D1 at 0.05-0.08) still passes, so the share check reads the size cells alone, as declared. No finding. |
| N3 λ-to-power | **resolved**, with P3 | 0.90 at λ = 20 (0.903) and 0.95 at λ ≈ 23.6 (23.59) are correct (`scipy.stats.ncx2`, df 9). The family-wise wording is consistent. NPHc and CWc are now measured. The convergence cap is coherent for `b`, but it names `b` only (P3). |
| N4 red-cell rule, `study` tuples | **resolved**, with P1 and P2 | Tuples listed. Red D4 → survival/{1}, red D6 → survival/{1}, red D1 → competing_risks/{2} and red D3 → competing_risks/{2} all pass containment. Both red cells fail with "no passing power cell", so that rule stays descriptive, as declared. |
| N5 "no missing or censored data" | resolved | Plan item 6 and test item 4. Today `plain_scope` and `describe` print the clause for the literal (the script shows it). The skip also changes the X101 rows' printed scope, which is correct for them too. No test or doc pins their text: the clause appears only in `docs/examples/point-treatment-tmle.ipynb:1470`, for a TMLE row. |
| N6 `horizon=` refusal test | resolved | |
| N7 oracle path name | resolved | |
| N8 `inference censored_pit` | resolved | The script confirms the current fall-through prints "inference censored_pit". Item 6 adds the phrase. |

## Findings

### P1 (minor). The `study` tuples reuse one id per cell, but each cell holds two readings with different verdicts, and D1/D3 hold different kinds

Evidence. `check_scope_containment` takes one `cells` mapping and reads `table[cell_id]` for each id
in `row.study[1:]` (`:2565`). It sees one `kind`, one `passed` and one share range per id. The
plan writes both tuples with the bare ids F1, F2 and F3 (`plan.md:515-517`). Each F cell has a
survival verdict and a censoring verdict, and each one's observed share is a different quantity
(events against censorings). D1 is a power cell for the survival rule and a size reading for the
censoring rule. One shared mapping cannot serve both rows. The script's last case lets the survival
row read F1's censoring verdict, and containment then judges the survival row against the wrong
cells. Item 6 also describes `CalibrationCell.observed_shares` as "the per-fit values its cell
recorded". Containment needs the `(min, max)` pair of one run, as `event_shares` is
(`:2522-2530`). The X101 module keys its cells by reading (`refuter_size/<cell>__<instrument>`,
`test_refuter_calibration_continuous_survival_registry.py:72-93`).

Remediation. Name reading-qualified ids in the tuples (for example `F1/survival`, `F1/censoring`,
`D1/survival`), or state that the cells mapping is built per rule. Type `observed_shares` as
`tuple[float, float] | None`: the smallest and largest observed share of that rule's run over the
cell's fits.

### P2 (minor). A red D1 (or D3) narrows the rule to competing risks but keeps a share range that only the survival-only F3 cell measured

Evidence. The containment check on `observed_share_range` reads every passing size cell in the
tuple, whatever its family (`_share_axis_problems` pattern, `:2679-2687`). After the narrowing to
`outcome_families={"competing_risks"}`, `causes={2}`, the row's range can still reach down to F3's
share, about 0.17-0.23 events. F3 runs law Ch, which has one cause. The script shows that this
passes: "D1 red, competing_risks/{2}, share range still (0.17,0.48): PASS". The only competing-risks
size cell, F2 (Cc), ran shares near 0.40-0.46. The narrowed row would then license heavy-censoring
competing-risks fits that no size cell ran. The full scope pools F3 across families too, but that
was accepted at review 3. This case is new in rev 4, and it is the one where no survival claim is
left to carry F3.

Remediation. In the red-cell paragraph, state that a narrowing also recomputes
`observed_share_range` over the size cells whose family stays in scope (red D1/D3: F2 only). The
narrowing to survival keeps F1 and F3, and F2's range lies inside theirs, so it needs no change.

### P3 (minor). The convergence cap names `b` only, while the 0.90 target now binds NPH, NPHc and CWc too

Evidence. `plan.md:438-446` sets "the `NPH`, `CW`, `NPHc` and `CWc` switch sizes" for λ ≥ 20.
The cap then speaks only of `b` (CW's strength): "caps `b` at the largest value whose four limit
fits converge". NPH's strength is the `L1` switch (+0.9 to −0.5, `:421-422`), and NPHc and CWc are
measured for the first time. The plan gives no rule for NPHc's median falling below 20. It also
does not say how the strength is stepped above 1.1 (review 2 saw a `ConvergenceWarning` at 1.2).
For CW the rule is sound: if the median at 1.1 is below 20 and 1.2 warns, the law is redesigned
before the declaration.

Remediation. Write the cap for "the law's switch size" (CW and CWc `b`, NPH and NPHc the
post-switch `L1` coefficient). Give the step (for example 0.05). Keep the same redesign rule if
the capped median is below 20.

### P4 (nit). Q4 and the F3 contingency still use the pre-rev-4 axis name

`plan.md:594-596` (Q4) says "the verdict scope's `event_share_range` covers only the gated cells",
but rev 4 sets `event_share_range=None` and puts the burden on `observed_share_range`. The tuples at
`:515-517` name F3 unconditionally, although Q4 and the cell table (`:463`) may make F3 a declared
reading. Write `observed_share_range` in Q4, and add "F3 leaves both tuples if P0 makes it a
reading" to the Registration paragraph.

### P5 (nit). The file table and one mutation sentence lag the item-6 changes

The `_interpretation.py` row of the file table (`:332`) does not list `CalibrationCell.observed_shares`,
the `_share_axis_problems` switch, `_plain_inference`, or the `describe`/`plain_scope` skip. Review
3's N1 remediation asked for them there. Test item 4 (`:383`) also has a mutation that is ambiguous.
"Reading `event_share` instead lets it through" is false if it means the mismatch reads
`fit.event_share`: that value is `None` on every censored-PIT fit, so `_within` returns `False` and
the fit is still excluded. It holds only if it means `censored_pit_configuration` fills
`observed_share` with the event-share formula (events at or before t over events, which is near 1).
Name the second form.

## Checks

1. **Rev-4 literal against containment** (main check). Both rows pass with the planned code
   changes, and every widening fails (table, N1). The narrowings pass (N4 row), and P2 covers the
   case that should not. No other finding.
2. **`min_event_count=None` across `_interpretation.py`.** Covered (table, N2). No finding.
3. **`resolve`.** An in-range survival fit (share 0.30) and an in-range competing-risks fit (0.25)
   are licensed. A fit at share 0.10, or with `observed_share=None`, is descriptive, and its
   plain text names the nearest scope. For a plain phrase on that fit, the planned
   `plain_mismatches` entry is needed (item 6 lists it). No finding.
4. **N3 numbers.** Verified (table). No finding beyond P3.

## Remediation (plan rev 5)

| finding | adopted / rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| P1 | | | |
| P2 | | | |
| P3 | | | |
| P4 | | | |
| P5 | | | |

## Remediation (plan rev 5)

| finding | adopted / rejected | section changed | reason for rejection |
| --- | --- | --- | --- |
| P1 | adopted | 5 registration (reading-named cell ids; `observed_shares` per run as a (min, max) pair) | - |
| P2 | adopted | 5 registration (range recomputed on a narrowed rule) | - |
| P3 | adopted | 5 laws (cap and 0.1 step for every switch size) | - |
| P4 | adopted | 9 Q4; 5 (F3 leaves the tuples if a reading) | - |
| P5 | adopted | 3 `_interpretation.py` row; 4 item 4 mutation wording | - |

Review 4 had no blocker or major, so the review loop ends here (guide/process.md, "Repeating a review").

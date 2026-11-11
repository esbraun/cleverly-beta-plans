# X4-finite-sample implementation review

Reviewer: Opus, medium effort, independent. Branch `claude/project-thread-8qp0iz` at `fec0dc7a`.
Scope: the X4 declaration (`git diff 81351d91 ca0d98fd`), the combined regeneration `699802be` as
it bears on X4, and the post-run registration (`git diff 699802be fec0dc7a`). The band
re-declaration is out of scope except where it touches X4 text or tests.

## Verdict

Merge after fixes. No BLOCKER. The code, the verdict rules and the artifacts are sound: no
committed verdict rule changed, no threshold moved, no cell was dropped or relabelled, and every
committed non-band row of `properties.csv` is byte-identical between the declaration commit and
the regeneration. Every number in the X4 doc and support text matches the artifacts. Two MAJOR
findings are statistical wording on the SDR page and in the support row; the rest are minor.

## What I checked

- Verdict code. `sequential_double_robustness_verdicts` still requires `bias_equivalent`, the
  SE screen and `coverage_ci_lower >= floor` at every size of an exact-ratio pattern, including
  n = 2,000. `BELOW_TAIL_SIZE` changes only the ledger reading, never the verdict, so
  `both_correct__n_2000` stays red and `P_C__n_2000` and the weighted 2,000 positive stay green.
  The two-size rule now reads `SDR_TWO_SIZES` explicitly, which is unchanged in effect.
- `git diff ca0d98fd 699802be -- tests/canonical/longitudinal_sdr/properties.csv`: only the five
  declared new X4 rows and the band rows change. The committed n = 2,000 and 8,000 cells are
  unchanged to the last digit, so the "no committed cell moves" claim holds even though
  `src/cleverly/longitudinal/estimator.py` changed in the band merge before the run.
- Red-cell ledger. `REPORTING_ROWS` replaces `REPORTING_TRUTH_ROWS`; the property branch of
  `red_rows` uses it only when no override applies, and the long-horizon test now asserts the
  truth subset is non-empty before looping (good: the old loop could pass vacuously).
- Guard test and witnesses (`test_longitudinal_sdr_design.py`). The partition check, the
  twin check, the exact kappa values (146.36, 99.25, 73.39), and the four mutation witnesses
  (own-curve-only tail size, regating the 2,000 cell, dropping or shrinking the weighted twin, an
  undeclared Wald cell) each fail under the change they name. Check 3 has its own negative witness
  (`both_correct__n_8000` named reporting fails both halves).
- Sizing. `gated_pass` computes the Jeffreys-averaged Clopper-Pearson floor and band pass from
  the pilot counts, the weighted SE clause with the probe's own sampling SD (design-review MINOR
  6), and both controls; the rule test checks R and R - 400 on both counts. This resolves
  design-review MAJOR 1.
- `failure_probe(fit_sets=...)`: filters by `family/label`, refuses an unknown name, and the
  zero-draw call returns the right keys. Correct.
- Diagnostic strata. `stratum` and `strata` are correct, the witness covers all five branches,
  and the split redraws from the seeds. `CellMeans` does fall back to the training mean for an
  unseen design row, so the page's mechanism sentence is true of the shipped learner.
- Recomputed from the exact law: always-path cell probability 0.0014648 (2.93 rows at n = 2,000),
  27.0% of the EIF variance. From `strata.csv`: 50 + 149 + 17 + 312 = 528 draws covering
  441/528 = 0.835; mixed 462/472 = 0.979; total 903/1,000 = `reading.csv`. From
  `properties.csv`: both_correct 4,800 at 0.929375 (0.91125 to 0.944885), SE ratio 0.9884;
  weighted 2,400 SE ratio 0.9614 to 1.0113, coverage 0.9278 to 0.9447; 2,000 / 2,318 = 0.863;
  2 x 2,326 = 4,652; 61 of 62 verdicted cells pass, 6 diagnostics. All match the docs.
- Stale `X4-finite-sample`: the only hit in `src/`, `tests/`, `docs/` is the declared red route
  at `tests/studies/canonical_longitudinal_sdr.py:100`. No stale `test_sdr_shortfall_reading`,
  `REPORTING_TRUTH_ROWS` or `SDR_SIZES` reference remains. `test_documentation_prose.py` passes,
  so the prose ledger is current.

## Findings

### MAJOR 1. The SDR page implies the shortfall is gone at twice the tail size, but the 4,800 twin still undercovers

`sequentially-doubly-robust-estimation.md`, the paragraph after the strata table: "A defect in the
`SDR` curve would not be shared with `LTMLE`, and would not disappear at twice the tail size."
The sentence reads as "the shortfall disappears at twice the tail size". It does not: the gated
twin at n = 4,800 covers 0.929 with a 99% interval of 0.911 to 0.945, whose upper end is below
0.95, and its pilot on independent streams read 0.942 (1,884 of 2,000). Pooled, coverage at 4,800
is about 0.935 and below nominal. It clears the 0.90 floor, which is all the gate claims, and the
SE ratio is 0.988, so the residual shortfall is not a scale error of the SE. Only the n = 8,000
cell reaches 0.950. The old text ("would not disappear as $n$ grows") was accurate. A
statistician reading "gated claim" next to "would not disappear at twice the tail size" will take
the 4,800 cell as nominal.

Fix: restore the growth reading and state the 4,800 position plainly, for example: "A defect in
the `SDR` curve would not be shared with `LTMLE`, and would not shrink as $n$ grows. Coverage is
0.911 at n = 2,000, 0.929 at 4,800 and 0.950 at 8,000. At 4,800 the interval clears the floor of
0.90, but its upper end, 0.945, is below 0.95, so the shortfall narrows and is not yet gone." The
roadmap X39 row says "passes at 0.9294 (99% interval 0.9113 to 0.9449)"; add "against a floor of
0.90" there so the reader sees what "passes" means.

### MAJOR 2. The support row states the wrong threshold

`src/cleverly/_support_rows.py` (`MEASURED_LIMITS["G23.in_sample"]`) and its mirror in
`tests/studies/evidence/support_dispositions.py` say "the Wald interval is not validated below the
tail size of a quantity". The declared rule, in both studies, is below **twice** the tail size
($n < 2 n_\kappa$). As written, the row implies validation for $n_\kappa \le n < 2 n_\kappa$, which
no cell supports. The row also uses `n_kappa` in text a user may read.

Fix: "X39-below-tail-size: the Wald interval is validated only at n of at least twice the
exact-law tail size of the quantity. At n = 2,000, below the tail size 2,326 of
ate_regimen[always vs never], coverage is 0.911; bias 0.000011 to 0.0112, SE ratio 0.9459." Keep
the two copies identical.

### MINOR 1. The band paragraph on the SDR page is stale and now carries the X4 test pointer

The "**The band.**" paragraph still says the package band covers 0.925 and that the shortfall
comes from the pointwise intervals, while the table above reports the band passing at 0.9366 to
0.9470 and the "One property cell fails" paragraph no longer mentions it. That paragraph is the
band thread's to rewrite, but the X4 post-run edit left the sentence
"`tests/unit/test_sdr_below_tail_size_reading.py` rebuilds the coverage reading from the committed
rows" inside it. When the band thread rewrites or deletes the paragraph, the pointer goes with it.
Fix: move that sentence to the end of the `both_correct` section (after the strata paragraph),
and tell the band thread the paragraph is stale.

### MINOR 2. The weighted 2,000 positive's required text does not say its Wald clauses report

The exact-ratio 2,000 cells' required text now ends "a reporting clause because n is below twice
the tail size of the contrast" (`_SDR_BELOW_TAIL_SIZE` in `descriptions.py`).
`weighted_calibration/selection_weighted__correctly_specified` is in `BELOW_TAIL_SIZE` too, but its
row still reads "SE ratio and coverage intervals both inside their calibration bands", with no
mark that both clauses report. The prose paragraph says so, the table does not. Fix: give that
cell the same suffix in `descriptions.py`, then re-run the document step for `longitudinal-sdr`.

### MINOR 3. The roadmap owner paragraph overstates the long-horizon side

`docs/roadmap.md` line 523: "The gated claim for its quantity is a row or cell at an $n$ of at
least twice the tail size." For the SDR cell that claim exists (the 4,800 twin). For the
long-horizon row it does not: the row's own text says no gated list holds a Wald row of
`ey_regimen[switch]`, and its close condition is a future re-declared scenario. Fix: "A gated
claim for its quantity can only be a row or cell at an $n$ of at least twice the tail size; the
SDR cell has one, and the long-horizon row closes when one passes." Similarly, the row's
"where $n_\kappa$ is the exact-law tail size of the quantity" should say "the larger of the tail
sizes of the quantity's EIF and of the fit's own exact-law curve", which is what both studies
compute (`tests/long_horizon_design.py` uses the same maximum).

### MINOR 4. The long-horizon `GATED_ROWS` reference lost its link

The rewritten X39 row says "`GATED_ROWS` lists no row of it" without the link to
`tests/long_horizon_design.py` that the old row had. A reader cannot tell which module holds
it. Fix: restore the link.

### MINOR 5. Formatting of the split SDR family paragraph

`fec0dc7a` left "The patterns `P_A`, `P_B` and `P_D` gate the absolute bias at n = 2,000 and
n = 8,000, and report their coverage only." on one line of about 120 characters, and the first
paragraph now ends on a two-sentence stub. Neither breaks a rule; rewrap to the page's width.

### MINOR 6. The strata are a post-hoc split; say so

The five strata were defined after the first run read red, and the page presents them as the
mechanism. The split is reasonable and the counts rebuild, but a statistician should be told it
is an explanatory split of a diagnostic, not a declared test. Also, "a cell of equal outcomes is
fitted exactly" holds only when another row of the cell lies in the training folds of each
held-out row; a two-row cell with both rows in one fold falls back to the training mean like a
one-row cell. Fix: one clause, for example "The split was chosen after the first run and is
descriptive", and "is fitted exactly whenever its training folds hold another of its rows".

## Tests run

- `test_longitudinal_sdr_design.py`, `test_sdr_below_tail_size_reading.py`,
  `test_red_cell_ledger.py`, `test_study_provenance.py`, `test_support_dispositions.py`,
  `test_support_rows.py`: 739 passed, 4 failed. All four are band-only, from
  `simultaneous_coverage/six_regimens__simultaneous_band` turning green while it is still owned:
  - `test_sdr_below_tail_size_reading.py::test_the_owned_cells_are_the_red_ones` (`OWNED` still
    lists the band cell; the known one);
  - `test_red_cell_ledger.py::test_every_owner_entry_is_still_red` and
    `::test_the_ledger_has_no_findings` (`CLAIMS["band-finite-sample"]` still names the cell);
  - `test_support_dispositions.py::TestCommittedDecisions::test_the_committed_table_has_no_problem`
    ("is no positive red row" for the band cell).
  The last three were not in the expected list, but each names only the band cell, so they are
  the same band cause, not X4. The band thread must remove the cell from `CLAIMS`, from the
  dispositions table and from `OWNED`.
- `test_documentation_prose.py`: 25 passed.
- `test_method_evidence.py -k sdr`: 199 passed, 11 skipped, 3 failed. All three are the known
  band-only failures: the four band cells `six_regimens__identity_scale_control`,
  `__rademacher_band_reporting`, `__refused_band` and `__shipped_band_reporting` have no entry in
  `descriptions.py`, so the rendered table has 64 rows against 68 and the verdict and description
  checks fail. No X4 cell is named.
- `test_long_horizon_design.py -k reporting`: 1 passed.

Net: 7 failures across the targeted files, all from the band cell turning green or the four new
band cells being undescribed. Nothing X4 fails.

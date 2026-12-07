# X180 promises (C1)

Pinned cleverly-tmle commit: main `4e57880a`. Sources: `cleverly.plotting` module docstring, the
docstrings of `forest`, `curve`, `sensitivity`, `confounding`, `zipper`, `notes` and `style`,
`docs/user-guide/plots.md`, `docs/api/plotting.md`, `docs/development/contributing.md` (plot result
matrix), `_core.PALETTE` and `palette-validation.txt`, and the `plots` tutorial notebook. Each line
names the check that tests it (probe in `probes/`, or the existing test that already pins it).

| # | promise | source | check |
| --- | --- | --- | --- |
| P1 | Each plot draws numbers the object already holds, never refits | module doc, api/plotting.md | p01 (learner fit counter, 295 calls, 100 families), p07 |
| P2 | Never draws an interval or band the fit did not compute | module doc, plots.md | p13 (forest points and intervals equal `to_frame`), p14 (curve values and bands equal `to_frame` and `simultaneous.to_frame`) |
| P3 | A result whose inference is withheld draws points only, hollow, value column "(no interval)", and `notes` gives the reason | forest, curve docstrings | matrix `test_the_interval_families_carry_their_intervals`, test_plotting_core `_assert_no_interval_with_reason`; p13 (withheld families draw no interval) |
| P4 | Each plot returns a matplotlib `Figure` | api/plotting.md, every docstring | p01 |
| P5 | Every plot on every matrix family draws or refuses with a reason, never crashes | contributing.md (plot result matrix) | matrix test; p01; p02 (empty results: X180-F1) |
| P6 | `notes(fig)` says when the estimate or band is experimental; the figure does not | module doc, plots.md, forest/curve Notes | p12 (161 figures: notes against each estimate's and band's label, and against `summary()`) |
| P7 | `summary()` prints the same support and inference statements as `notes` | `notes` docstring | p12 |
| P8 | Pointwise intervals and simultaneous bands are labelled as such in the key, and the band is drawn only when the fit holds one; `band=` picks it | curve docstring | p03b, p11 keys; matrix band tests |
| P9 | Curves are drawn in increasing x whatever order the fit or the user gave (CDR-006 class) | T13 | p03 (policies, study MTP, dose doses, continuous-time horizons), curve tests on `levels=` order |
| P10 | No-effect line drawn near the intervals, else left off and `notes` says which side | forest docstring | p05 |
| P11 | Estimates on different scales go to separate panels; ratios on a log axis | forest docstring | p10; test_plotting_core |
| P12 | Shared keywords `title`, `subtitle`, `xlabel`, `ylabel`, `legend`, `figsize`, `ax`; `ax=` only for one-scale or one-panel plots | api/plotting.md | p02, p10; test_plotting_core |
| P13 | `truth=` marks known values; non-finite or unmatched truth is refused | forest, curve docstrings | p05 (refusals: X180-F2 for the figure they leave) |
| P14 | Large data: `max_rug_points`, `max_intervals` limit marks only; numbers stay exact; default rug thins above 20,000 rows and notes say so | api/plotting.md "Large data" | p08, p09; matrix `test_a_display_limit_bounds_the_drawing_and_nothing_else` |
| P15 | A plot from a fitted result finishes in 30 s and 1 GB (plan section 4) | audit plan | p01 (max 0.18 s draw), p08 (zipper 10,000 replications 1.0 s, SVG 1.9 s), p09 (effect curve n = 100k: 0.2 s draw, 1.1 s SVG, +35 MB), harness R0 point TMLE plot stage 0.40 s |
| P16 | `style()` changes rcParams only inside the block | `style` docstring | p10 (restored after an exception) |
| P17 | Plots leave global matplotlib state as they found it (rcParams, no stray open figures) | audit C7, T13 | p01 (rcParams unchanged, no extra figures on 295 calls), p02 and p05 (X180-F2), p04 (X180-F3) |
| P18 | Palette: three slots pass colour-vision checks; slot 3 below 3:1 on white always carries a direct label | `_core.PALETTE` comment, palette-validation.txt | p10 (contrast 4.42, 3.20, 2.82), p11 (slot-3 series carry a coloured glyph and an ink name) |
| P19 | `sensitivity` draws truncation curves, marginal sensitivity bounds and missingness tilts, each value at its grid point | sensitivity docstring | p07 (unsorted and single-value gamma grids) |
| P20 | `confounding` draws contours, simulated confounding and E-values; refuses the cases its Raises lists | confounding docstring | p07; test_plotting_confounding, test_plotting_evalue |
| P21 | `zipper` sorts intervals by centre, colours misses, refuses limits that disagree with recorded coverage | zipper docstring | p08; test_plotting_zipper |
| P22 | The `.plot()` shortcuts call the named function (TMLEResult, TMLEResultSet, LongitudinalResult, TruncationCurve, MarginalSensitivityBounds, MissingnessTilt, SensitivityContour, SimulatedConfoundingResult, EValue, StudyResult, ContinuousSurvivalResult, ContinuousLongitudinalResult, EffectCurveResult) | api/plotting.md | p01 (`result.plot` beside `forest` and `curve` per family), p07, p08 |
| P23 | Column, arm and regimen names reach the labels as the user wrote them | plots.md (labels name the user's columns), C7 | p06 (X180-F4) |
| P24 | matplotlib is optional; importing `cleverly.plotting` does not import it | module doc | test_plotting_core import test (existing) |
| P25 | The `plots` tutorial runs and its figures draw | roster tutorials | `pytest tests/unit/test_documentation_runtime.py -k plots -m slow`: 1 passed, 28 s |

# X92 examples plan, review 1 (Opus medium)

Reviewed: `X92-examples-plan.md` rev 1, against main at 2e785686 (#566) and the pending branches.
Method: read each named cell and its stored output, then ran each notebook's non-refit cells up
to the cell (Agg backend) and called the plot. Figures and logs:
`/tmp/claude-0/-home-user/e1580179-2305-5258-b5e9-9408586db126/scratchpad/*.png`.

## Verdict: REVISE

The structure is sound: rules 1 to 8, the stored-output companion, binding to a name, and the
grouping. But four placements refuse or crash on main, rule 5 as written draws the true value in
the same style as the no-effect line, and about ten placements restate a 2 to 4 row table that
the cell already prints. Eric asked for less verbosity, so cut those rather than "verify" them.

## Findings

1. **Blocking: rule 5's overlay style is the "No effect" style and never reaches the key.**
   `_core.reference_line` draws "No effect" as grey `(0,(4,3))` dashes (`_core.py:621-665`). A
   "true value" line "in the same grey-dashed reference style" therefore looks the same. The key is
   a fixed handle list built when the plot is drawn (`_core.legend`, `_core.py:667`), so a later
   `ax.axvline(label=...)` never shows up in it. The reader then sees two identical dashed lines
   and one entry, "No effect". Fix: give the true value its own ink and dash, and label it
   directly at the line's end ("true value, simulated data only") with `ax.annotate`. Better
   still, ask the build thread for a public `truth=` argument on `forest`/`curve`, so the key
   lists it. Never call `ax.legend()` from a notebook, because that replaces the library key.

2. **Blocking: msm-projections V4 refuses.** The cell's object is `arm_result`, not
   `arm_means_result`. Its keys use the axis `arm` (CounterfactualMean), not `regime`, so
   `curve(arm_result, msm=trend_result)` raises TypeError (`_curves.py:325-372`).
   `curve(trend_result, means=arm_result, levels=CONTACTS_30D)` gets past that and then raises
   CapabilityError: "the working model's level 'high' is not a number". `levels=` maps the means
   but not the working model's levels (`_dose`, `_curves.py:1379`). Fix: the build thread
   accepts the `arm` axis and applies `levels=` to `working_model_means(...).levels`. Until then,
   move the placement to the PR that follows that fix.

3. **Blocking: weekly-outcomes V2 crashes with IndexError** (`_curves.py:931`,
   `_series(rows, chosen[0], ...)`). The fit is a `RegimeContrast` with no level rows (six
   `ate_regimen[... @ t]` keys), so `chosen` is empty, and `regimens=` then says "this fit
   reports []". This is a plotting-layer bug: draw the difference panel alone, or refuse in
   words. Report it to the build thread and hold the placement until the fix lands.
   sequential-pricing is also a `RegimeContrast` fit, so give it the same check if a V2 is ever
   added there.

4. **Blocking: collaborative-tmle V15 refuses.** `learners(collaborative)` raises ValueError
   ("no nuisance model here was fitted by a Super Learner"). `strategy="oat"` stores a
   `CTMLEOutcomeAdaptiveFit`, which has no `path`/`cv_risk`, so `_ctmle` is never reached
   (`_diagnostics.py:766-772`). Drop the placement. The page has no candidate sequence to draw.

5. **Should-fix: sequential-offers V2 refuses (expected), and its V1 fallback has a broken
   note.** `curve(result)` raises CapabilityError: one end-of-study outcome. `forest(result)`
   draws four contrasts, but its note reads "The nearest validated kind of fit differs in and
   and and and and and and offer@1 and offer@2 and offer@3", and its subtitle reads "Full_price
   under each plan". Report both to the build thread. Rewrite the row as "V1 forest, after the
   note fix", or cut it (the summary already prints the four rows).

6. **Should-fix (honesty): interventions V1 works against its own section.** "What the staffing
   limit costs" teaches that the paired gap (0.029 to 0.047, from `shift_result.contrast`) is the
   comparison to read. A forest of the separate effects shows the capped and uncapped intervals
   overlapping (0.751-0.803 and 0.792-0.840). That invites exactly the comparison the section
   and `example-notebooks.md` ("Compare two estimates from one fit with `result.contrast`")
   warn against. The +1.0 row (1.75) also squeezes the two rows that matter. There are three
   contrasts, not "four shift policies". Cut it. Keeping it needs the `gap` estimate as a row,
   and that is more material than the section needs.

7. **Should-fix (verbosity): cut these placements. Each restates a 2 to 4 row table the cell
   prints, or refuses.**
   - randomized-pilot V1 (2 rows, `failure-mode`), plus `comparison` (Go deeper).
   - cross-fitting V1 (`failure-mode`: 2 rows with a printed `covers truth` column).
   - survey-nonresponse V1 (`failure-mode`: 2 rows with a printed `covers the ATE`).
   - schedules-and-intensity: every `TILTS` factor is a mapping (`{"medium": 2.0, "high":
     2.0}`), so `_policy_axis` returns None (`_curves.py:1505`) and V5 falls back to a 2-row
     forest. Cut it. V5 then has no home in the examples (interventions' incremental fit has
     two policies), so say it stays with PR-6.
   - treatment-rules V1: two regime means and one contrast, from different fits than the learned
     rule.
   - model-based-over-time V1: `compare` prints point values only, so a forest would draw
     intervals that no output in the cell prints (rule 3). It would also need two panels (levels
     and a difference).
   - population-impact V9: the binding positivity on this page is the joint chance of an option
     and of answering (printed 0.0249). `overlap()` draws only the treatment model, so it shows
     the wrong quantity.
   - point-treatment: six figures on the flagship page is too many. Keep V9 (`assessment`), V13
     (`sensitivity`) and, if wanted, V1 (`failure-mode`, 3 intervals plus the truth). Move the
     homes of V11, V12-odds and V14 to PR-6's `plots.ipynb`, or keep at most one of them. V12
     there also contradicts the table: its subtitle reads "no gamma on this grid reaches no
     effect", while the cell prints "smallest gamma ... whose 95% limits include zero: 4". The
     subtitle speaks of the range and the cell of the limits. A reading would have to untangle
     that, which costs sentences.
   - conditional-effects V8 is optional. It draws the five bins the cell already prints (works:
     "slope 0.94 and intercept 0.01"). Keep it only if the reading drops its sentence-by-sentence
     bin walk.
   - twins V15: see finding 9. Drop it and keep only the mandated V9 replacement.
   - longitudinal-survival V10 ("only if it differs"): drop it now. A placement that is unsure of
     its question fails rule 1.

8. **Should-fix: names collide with plot functions.** conditional-effects binds `curve` (the EP
   fit) and `calibration`. survey-nonresponse `sensitivity`, population-impact `tilt` and twins
   `overlap` all bind `curve` too, and point-treatment, cross-fitting and others bind
   `sensitivity`. `from cleverly.plotting import curve` would shadow the fit, or the fit would
   shadow the function. Say in section 2: use the object's `.plot()` method where one exists
   (`EffectCurveResult.plot`, `LongitudinalResult.plot`, the calibration, sensitivity and
   assessment objects all have one), else `from cleverly import plotting` and
   `plotting.forest(...)`. Then fix the call names in section 4: `arm_result`;
   `curve.plot(modifier="age")`.

9. **Should-fix: the figure's `text/plain` repr enters `stored_output`.** Execution through
   nbclient with the inline backend stores a `display_data` holding `image/png` and
   `text/plain` "<Figure size 800x400 with 1 Axes>" (twins `overlap` already does this).
   `_output_text` joins `text/plain` (`tutorial_semantics/__init__.py:514-530`), so the repr
   becomes the cell's last line. twins' `check_stored` asserts
   `diagnostics.rstrip().splitlines()[-1].startswith("The correction step solved ...")` on
   `assessment` (`twins_causal_inference.py:225-231`), so V15 at the end of that cell breaks it.
   Fix: have `_output_text` skip a `text/plain` payload that is a matplotlib repr when the same
   output carries an image. That belongs to section 3's shared change. Also audit each touched
   callback for last-line or exact-text reads.

10. **Should-fix: section 3 misses the memory-address repr.** A cell that ends in a bare overlay
    call (`ax.axvline(...)`, which rule 5 invites) stores `<matplotlib.lines.Line2D at
    0x7f...>`. That repr is non-deterministic, so `execute_notebook.py --check` reports a moved
    output on every run. The companion test passes it whenever the cell also prints text. Add a
    test that no stored `text/plain` matches `<matplotlib\..* at 0x`. Also add a rule that no
    plot cell ends in an expression (bind it or end the statement with `;`).

11. **Should-fix: rules 4 and 7 conflict on subtitle numbers.** Rule 7 has callbacks assert a
    number "the reading quotes from the figure's subtitle or notes". Those numbers are in the
    image only, so `test_every_narrated_decimal_matches_a_stored_output` fails them (V17's
    "0.000371" against the printed "0.0004", for example). `UNPRINTED_DECIMALS` is reserved
    for repeated-draw sources. Fix: quote only printed numbers. Where the reading needs a figure
    number, print it in the same cell.

12. **Should-fix: CLAUDE.md requires the slow run after any notebook or callback change.**
    Section 6 step 4 runs `-m slow` only "where a refit cell changed". CLAUDE.md: "After a
    notebook or callback change, also run `pytest -q tests/unit/test_documentation_runtime.py
    -k <stem> -m slow`". Make it unconditional for every stem with refit cells. Also put the
    readings' overlap and calibration rule into rule 4 (example-notebooks.md: "An overlap or
    calibration reading names the fitted model that it comes from. It also says what that model
    cannot see"). This matters for V9, V11 and V8.

13. **Minor: discharge-to-readmission V2 draws no difference panel.** The plan says "difference
    panel". The `RegimeMean` fit reports levels only, so the figure has one panel with the
    at-risk table. Its note also says the band is experimental. Pass
    `time_label="Days since discharge"` (the default reads "Follow-up time").

14. **Minor: collaborative V9.** `overlap(tmle)` and `overlap(collaborative)` both work. The
    section compares the two treatment models, so drawing only the standard fit is right for
    length. The reading should point to the collaborative column of the printed table, and the
    subtitle says "In-sample predictions". Name the model (finding 12).

15. **Minor: plt.close in check is redundant.** `_run_notebook` closes every figure in `finally`
    before the callback runs (`test_documentation_runtime.py:671-697`). A closed Figure still
    answers `fig.texts[0].get_text()`. Drop rule 7's close, or keep it as a harmless no-op.
    twins has no `check`, so its figure can only be asserted through stored text.

16. **Minor: the reader install.** A reader running a notebook needs `cleverly[plot]`.
    `pyplot()` raises an ImportError that names the extra, but say it once on each page that
    gains a plot (or in `docs/examples/index.md`).

17. **Minor: section 5.** Once the cuts are made, E1 holds conditional-effects and
    survey-nonresponse (plus msm after finding 2's fix). Fold E1 and E3's A-only pages together,
    or keep E1 small. Add a line that placements blocked by a plotting-layer bug (findings 2, 3
    and 5) wait for the build-thread fix, as section 5 already does for unmerged plots. The
    rationale for not running the full fast suite should name the reason: CI runs it.

## Placements that checked out (keep)

- conditional-effects V6: `curve.plot(modifier="age")` works. Its note says the EP curve has
  no interval and is experimental. The truth overlay is allowed because `estimate` prints the
  true effect.
- survey-nonresponse V12 (`sensitivity(missingness_curve)`) works and answers the section's
  tipping question.
- cross-fitting V17 (`repeats(repeated)`) works, with 3 repeats.
- point-treatment V1 (main fit plus `dr_points`) and V9 work. Its truth is printed.
- discharge-to-readmission V2 and longitudinal-survival V2 (`cause="readmission"`) work.
- B, C and D placements (V10, V11, V13, V14, V7) were not run. V13 needs a `SensitivityContour`
  that no cell builds today, so confirm on #568 that building it is cheap and not a refit
  outside the `sensitivity` refit cell.

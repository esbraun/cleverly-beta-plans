# Review of X112 implementation, parts (a) and (b)

**Verdict: approve with changes.** Nothing is blocking. Four should-fix items: the grid figure
sentence describes the band wrongly, the label table's rows 2 and 4 still leave out conditions that
plan-review finding 6 named, the `eliminate=` dropdown links a table that does not give the reasons
it promises, and the plain-language gloss of `variance_rel_sd` says the estimate leans on a few
people when it is the interval that does. The other items are nits.

Diff: `git diff 045cde7ea..97fb16218 -- docs/` on `claude/x112-b` (HEAD `97fb16218`). Probes ran
on that source in `/tmp/claude-0/x112-impl/` (`p1.py` fits and labels, `p2.py` assess, refute and
planned refits, `p3.py` grid and exact figures, `grid.png`, `exact.png`). `python -m tests.prose`
reports no gated finding on `survival.md` or `longitudinal.md`, and every new link anchor resolves
to a heading.

## What checks out

- Label table, row 1 and row 3, against `continuous_survival_support` (`result.py:293-530`):
  `MEASURED_N = 500`, `MEASURED_EVENT_SHARE = (0.4, 0.85)` as one pooled share without censorings,
  `MEASURED_REL_SD = 0.2458` applied to levels and differences only, `IN_SAMPLE_N = 1,000` with two
  causes and no restricted horizon. Row 4's 1,000 (`FUNCTIONALS_N`), 67% to 85%
  (`RESTRICTED_EVENT_SHARE`) and the ratio clause (`RATIO_REASON` only when no restricted horizon)
  are right. The "anything else you change" sentence matches `default_nuisances` and
  `MEASURED_DEFAULTS`; four or more causes is right (`CAUSES_CAP`).
- Worked reading: share by 0.5 is 20.1% and by 2 is 61.7% (probe). In `exact_risks`,
  `cif_regimen[treated, death @ t=2]` (rel SD 0.388) and `ate_regimen[..., death @ t=2]` (0.300)
  read experimental for the sparsity reason alone; the control death risk (0.094) reads supported.
  The sentence is right in fact (see finding 4 for the wording).
- `rr_regimen` sentence: in `exact_risks` every `rr_regimen` reads experimental with
  `RATIO_REASON`; in `exact_fit` `rr_regimen[..., relapse @ t=2]` reads supported. Odds ratio reads
  experimental in either fit (probe), and the page claims nothing about it.
- Refute paragraph: `planned_refits(estimand="ate_regimen[treated vs control, relapse @ t=2]")`
  returns 60 refits; the owner says 60 (40 on an arm risk). Scope matches
  `_interpretation.py:1360-1380` (`estimand_kinds={"continuous:ate_regimen"}`, `n_min=1000`,
  `replicates={20}`, `causes={2}`, `event_share_range=(0.4336, 0.7946)`), and "about one fit in
  eleven" is the code's own sentence for the subset rule (0.080 to 0.095, `:1345`). The
  two-refit `summary()` prints the shuffled-treatment mean, SD and "no pass or fail", as the page
  says.
- `assess()` paragraph: 16 rows; refute, truncation curve, simulated confounding and E-value are
  `deferred`; omitted-variable (5 rows), marginal bounds, missingness (2 rows) `unavailable` with
  F16 reasons. Matches the text and the owner's Assessment table.
- Exact `curve` paragraph: notes say "multiplier band over every risk and difference the fit
  reports, drawn as brackets at each target time" and "experimental"; the study route defaults
  `simultaneous=True` (`survival/data.py:322`) while `ContinuousSurvivalTMLE` defaults `False`
  (`engine.py:547`); `band="none"` runs and `band="bootstrap"` raises on a fit without a bootstrap
  band. Correct (one nit, finding 11).
- Hazard-library subsection: the default library is three Cox models for each cause and for
  censoring (`_CONTINUOUS_SURVIVAL_LEARNERS`, owner Initial fits); the multi-member rule and its
  reason match `cox.py:647-654`; "may warn" and "catches most such cases, not all" match
  `cox.py:199-205`; the two remedies match the warning text at `cox.py:331-336`;
  `StratifiedNelsonAalen()` defaults to `by=(0,)`, the treatment alone. The fence's label prints
  experimental (owner reason "replaces a default library").
- Longitudinal sentence: `LearnedRegimen` is taught in Declare a dynamic rule, and the anchor
  resolves. The new sentence is true and replaces the contradicted one.

## Plan-review findings: adoption

| finding | adopted? |
| --- | --- |
| 1 (split the "namely" sentence) | yes |
| 2 (C-TMLE and DR-TMLE links) | yes; but see finding 3 below for the remaining link |
| 3 (`grid="continuous"` refuses `eliminate=`) | yes |
| 4 (grid figure, name collision, description) | yes, on `risks`, qualified call; description has a new error (finding 1) |
| 5 (refute cost, printout, scope, false-alarm rate) | yes |
| 6 (table rows) | partly: pooled share, 0.246, plain gloss, catch-all for models and settings, `variance="influence_curve"` named, contrast and band labels all adopted. Row 2 "cross-fitted, no restricted means" and row 4 "the risks still need the share and the floor" not adopted (finding 2) |
| 7 (narrow the table, `support.reason`, link, death clause) | yes |
| 8 (contrast label, rr clause, new calls only, survival remedy, example) | yes; docstring nit is code, outside this diff |
| 9 (restricted-mean figure) | skipped in favour of the grid figure, as the finding allowed |
| 10 (censoring default, Cox-only rule, "may warn", both remedies, link settings) | yes |
| 11 (jargon, reader review) | jargon removed from the new text; whether the section reader review ran is not recorded in the diff |
| 12 (housekeeping, "about ten seconds") | "about ten seconds" (`survival.md:241`) unchanged (finding 10) |

## Findings

### 1. The grid figure's band is a pale ribbon, not brackets (should-fix)

- Evidence: `cleverly.plotting.curve(risks)` notes: "Each estimate holds until the next time
  point. At the last one the interval is drawn as a bar and the band as brackets." The rendered
  figure (`/tmp/claude-0/x112-impl/grid.png`) draws the band as a lighter step ribbon around the
  interval at every grid time, with brackets only at time 4; the legend reads "95% simultaneous
  band". The page says "The brackets mark the simultaneous band". The bottom row is labelled
  "Following the regimen, uncensored", one row per plan, so "counts the people still followed"
  leaves out that each count is of people who received that plan.
- Change (`survival.md:192-196`): "The top panel shows each plan's risk at every grid time with its
  95% interval, held flat until the next grid time, and the rows below count, for each plan, the
  people who received it and are still followed. The paler band around each interval, drawn as
  brackets at the last time, is the simultaneous band, which covers every risk at once; no study
  has measured it yet, so it reads `experimental`."

### 2. Label table rows 2 and 4 still miss conditions a reader acts on (should-fix)

- Row 2 ("one or three kinds of event | the same, from 1,000 people"): with
  `cross_fit=False` the estimate reads experimental (`_in_sample_reasons`, causes != 2), and with
  any restricted horizon it reads experimental (`_causes_reasons`, functionals branch). A reader
  with three causes who adds a cut-off reads row 4 plus row 2 and expects `supported`. The
  catch-all sentence names "anything else you change from the defaults"; adding a cut-off is the
  subject of row 4, so it does not read as covered. Plan-review finding 6 asked for this clause.
- Row 4 ("n is at least 1,000; `rmst` and `rmtl` also need ..."): it drops "the same", so it reads
  as if n were the risks' only condition. The code still applies the 40% to 85% share and the
  0.246 floor to the risks and differences of such a fit (`exact_fit`: the 0.5 rows read
  experimental for the share, `ate_regimen[..., death @ t=2]` for the floor, probe). The ratio
  needs the share but not the floor (`floored` requires `scale in ("level", "difference")`):
  `rr_regimen[treated vs control, death @ t=2]` reads supported at rel SD 0.322 in `exact_fit`.
- Change: row 2 right cell "the same, from 1,000 people, cross-fitted and with no cut-off in
  `restricted_horizons=`". Row 4 right cell "the same, from 1,000 people; `rmst` and `rmtl` need
  67% to 85% of the events by the cut-off instead, and the risk ratio of the two arms reads
  `supported` only in such a fit". The floor exemption of ratios and restricted means can stay with
  the owner page (borrowed-facts rule); "the same" for a ratio is then slightly conservative, which
  is acceptable.

### 3. The `eliminate=` dropdown links a table that does not give the learned-plan or separable reasons (should-fix)

- Evidence: `survival.md:602-604` says "A learned plan and a separable effect refuse it too, and
  [the refusals for eliminated events](../technical-reference/scope-and-refusals.md#eliminated-competing-events)
  give those reasons." That table (`scope-and-refusals.md:811-821`) has rows for the constructor,
  the data, a second elimination, `with_events()`, the E-value, simulated confounding, the
  generated-outcome refutations and SNM, and none for a learned plan or a separable effect. The
  separable refusal is in the next section (`scope-and-refusals.md:837`, under "Separable
  effects", `different_estimand`). The learned plan's is described in `longitudinal-tmle.md:386`
  ("A learned regimen refuses it through its survival refusal") under
  [Learned regimens](../technical-reference/longitudinal-tmle.md#learned-regimens). (Plan-review
  finding 2 suggested keeping the link for the learned plan, which was itself wrong.)
- Change: "A learned plan refuses it, as
  [Learned regimens](../technical-reference/longitudinal-tmle.md#learned-regimens) explains, and so
  does a separable effect, whose
  [refusals](../technical-reference/scope-and-refusals.md#separable-effects) give the reason." If the
  `#eliminated-competing-events` link is kept, attach it to the structural nested means clause in the
  previous sentence, which that table does cover.

### 4. The sparsity gloss says the estimate leans on a few people; it is the interval (should-fix)

- Evidence: `variance_rel_sd` is the relative SD of the variance estimate, and the reason text is
  "The influence curve of this estimate is sparse"; the owner reads it as a floor on the
  standard error (`continuous-time-survival.md`, Evidence: "A risk or risk difference whose
  `variance_rel_sd` lies above 0.246 reads experimental"). The point estimate does not rest on a
  few people; its standard error does. The table cell says "it does not lean on a few people" and
  the paragraph says the death risk and difference "rest on a few people". Keeping a statistical
  claim accurate in plain words is a reader rule.
- Change: table cell "and its interval does not lean on a few people (its `variance_rel_sd` is at
  most 0.246)"; paragraph "read `experimental` too, because their intervals lean on a few people."

### 5. `curve()` frame row is incomplete (nit)

- Evidence: `exact_risks.curve()` returns the risks and the differences (rows with arm
  `treated vs control`) and the band columns `band_lower`, `band_upper` (probe). "One row per arm,
  kind of event and time" says otherwise.
- Change: "a frame of every risk and risk difference with its interval and band, one row per arm
  or difference, kind of event and time".

### 6. "`ratio`, `rmst` and `rmtl` work as in the grid fits above" (nit)

- Evidence: the grid section says a fit with every grid time "computes the RMST of any cut-off from
  its risks without declaring it"; the exact fit refuses an undeclared cut-off, as the paragraph
  just above says.
- Change: "take the same arguments as in the grid fits above".

### 7. The stress test needs a grid as well as an estimate (nit)

- Evidence: the `simulated_confounding` row's detail is "needs explicit grid and estimand
  arguments" (probe `p2.py`; owner Assessment table).
- Change: "the refutation needs you to name the estimate to check, and the stress test the
  estimate and a grid of confounder strengths."

### 8. Separation paragraph wording (nit)

- "a covariate sorts the event times almost perfectly": the monotone likelihood needs a covariate
  that orders the event times (`cox.py:198-199`); near-ordering gives large but finite
  coefficients and no such warning. Write "sorts the event times perfectly".
- "The fit then may warn" reads oddly; "The fit may then warn".
- The second remedy is not actionable without its argument: write "`StratifiedNelsonAalen(by=...)`
  on a discrete column that separates the data" (the `by=` column indices, 0 the treatment).
  "Stratified" is otherwise undefined for this reader.

### 9. Reader-rule tells and wrapping (nit)

- "Each estimate's label follows from those studies." (`survival.md:281`) is an empty
  transition; drop it, the next sentence introduces the table.
- "as the label table says" (`:423`) narrates the page; "as in the label table above" or drop.
- `survival.md:305` is a 239-character unwrapped line (the E-value sentence); rewrap to the
  page's width.

### 10. "about ten seconds at 1,000 people" (nit, plan-review 12 not adopted)

- Evidence: the two default fits took 4.4 s and 2.6 s wall here. Change to "a few seconds to ten at
  1,000 people", since part (b) rewrote this section.

### 11. `band="bootstrap"` on a direct fit (nit)

- Evidence: the plotting error reads "fit it with n_bootstrap= and simultaneous=True"
  (`plotting/_continuous_curve.py:196-199`); on the study route `simultaneous` is already on, on a
  direct `ContinuousSurvivalTMLE` fit it is not. "a fit with `n_bootstrap=`" is true only for a
  study fit. Change to "the bootstrap band of a fit with `n_bootstrap=` (and, on a direct fit,
  `simultaneous=True`)".

### 12. Code question, not a page defect: a ratio of two sparse risks reads supported (nit, route)

- Evidence: in `exact_fit`, `rr_regimen[treated vs control, death @ t=2]` reads supported (rel SD
  0.322), while `cif_regimen[treated, death @ t=2]` (0.380) and the difference (0.293) read
  experimental for sparsity. The functionals study gates the log risk ratio, and `floored` excludes
  ratios by design, so this may be intended; it deserves one line from the code owner (X124 or the
  X6 owner) on whether the switched-variance floor should reach the ratio. No page change.

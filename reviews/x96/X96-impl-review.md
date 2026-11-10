# X96 implementation review

Reviewer: Opus implementation review, 2026-11-09. Change: `cleverly-tmle` branch
`claude/project-thread-8jjtkz`, commit `3ced5b9b` on `origin/main` (14 files, +527 / -1541).
Inputs: `X96-plan.md` rev 2, `reviews/x96/X96-plan-review.md`, `reviews/x96/X96-claim-ledger.md`,
`CLAUDE.md`, `docs/development/example-notebooks.md` (EN), `docs/development/writing-for-readers.md`,
the pre-change dumps in `/tmp/claude-0/nb/`, the notebook JSON at HEAD and at `origin/main`, the
callbacks, and `src/cleverly/sensitivity/{_simulated_confounding_longitudinal,evalue}.py`.

**Verdict: approve after one major and the minors below.** The diff does what rev 2 says on all
seven notebooks and in EN, and nothing else: no unexpected cell removed, no kept output changed.
The callbacks are lint-clean with no orphan helper, and `REFIT_CELLS` match the derived sets. One
kept claim on cross-fitting lost its assertion and now overstates what the bound says (M1). The
rest is wording and rule precision.

Checks run (`.venv`): `pytest tests/unit/test_documentation_runtime.py -k "<7 stems> or
refit_cells"` (44 passed, fast tier), `tests/unit/test_documentation_links.py` and
`test_documentation_examples.py` (4106 passed), `test_documentation_prose.py` (18 passed),
`ruff check` and `ruff format --check` on `docs/examples` and `tests/unit/tutorial_semantics`
(clean). I did not run the slow tier or `nox -s docs`.

---

## 1. Diff against plan rev 2

Cell ids removed, compared with `origin/main`:

| notebook | removed | plan rev 2 | match |
| --- | --- | --- | --- |
| cross-fitting | `sensitivity-benchmarks`, `repeated-bounds`(+reading), `bounded-*` (3), `evalue-*` (3), `surface-heading`, `team-surface`, `surface-reading` | keep `sensitivity` (RV, nu^2), drop benchmarks, repeated bound, bounded, E-value, team surface | yes |
| collaborative-tmle | `evalue-intro`, `evalue`, `evalue-reading` | remove only the E-value, keep the stress surface | yes |
| survey-nonresponse | `skipped-checks` | fold into refutation reading; keep generated outcomes and E-value | yes |
| population-impact | `generated-outcomes-*` (3), `skipped-checks` | remove generated outcomes, fold refused checks, link survey | yes |
| msm-projections | `surface-heading`, `surface`, `surface-reading` | remove the slope surface | yes |
| interventions | `generated-heading`, `generated`, `generated-reading` | remove, move the 400-refit findings to a Details under the refutation reading | yes |
| treatment-rules | `refute-generated`, `refute-generated-reading`; `refute-reading` tail cut, id kept | yes | yes |

Rev 2 items B1, M1 to M5, and m2 to m4, m6 and m7 are all in place. The At a glance names the
point-treatment page (m7). The index is unchanged, which is correct because no number moved.
EN: the Go deeper row, the new "Which checks a page runs" section, the CV-TMLE sequel clause, the
MSM row, the longitudinal row, and the new `eliminate=` and `Separable` rows. The method-family
table is untouched and still true.

## 2. Re-execution (item 5)

Outputs of every kept cell match `origin/main`, character for character, except `setup`
(`cleverly 0.2.0` becomes `0.2.1`). The apparent changes in collaborative `sensitivity`, msm
`sensitivity` and treatment-rules `rule` are only different stream-chunk boundaries; the
concatenated text is identical. **No narrated number changed.**

---

## Major

### M1. cross-fitting `sensitivity-reading`: a kept claim lost its witness and now overstates

Text: "a confounder with both strengths below that cannot erase the effect, though one strong on a
single side still can."

- The old `_check_sensitivity` witnessed the unequal case: `assert tipping < robustness["rva"]`,
  where the tipping strength came from the removed `sensitivity-benchmarks` cell. That assertion
  went with the cell, and the claim stayed. EN ("Keep each assertion that still describes the
  page") and CLAUDE.md's nonzero-witness rule both apply.
- The new wording also says more than the bound does. A confounder strong on one side alone does
  nothing, because the bias is $\sqrt{c_y c_d/(1-c_d)}\,\sqrt{\sigma^2\nu^2}$ and is zero when
  either strength is zero. From the RV of 0.419, $t^2 = 0.419^2/0.581 \approx 0.302$. At
  $c_y = 1$ the point estimate reaches zero only at $c_d \approx 0.232$.

**Fix.** Reword, for example: "...cannot erase the effect. Unequal strengths can: a confounder
that explained all the remaining score variation would erase it with a weight-side strength of
about 0.23." Then add a fast-tier witness to `_check_robustness`. `omitted_confounding` is not a
refit, so the fast tier can run it:
`first.sensitivity.omitted_confounding(cf_y=1.0, cf_d=c).lower` changes sign between
`c = 0.22` and `c = 0.24`, and `0.24 < robustness["rv"]`. Alternatively, drop the clause.

---

## Minor

### m1. EN "Which checks a page runs": the rule is now absolute where the old one said "that the fit supports"

"Every other tutorial runs the refutation checks and the sensitivity analysis that the table above
names for its fit." `conditional-effects` and `dose-response` run neither (no `refute(` and no
sensitivity call), and `twins-causal-inference` runs the E-value, the simulated surface and the
truncation curve, which the rule allows only on point-treatment and plots. Plan 3.2 exempts twins
as the capstone, but the rule does not say so. The next author will read these pages as rule
breakers.

**Fix.** Write "runs the refutation checks and the sensitivity analysis that its fit supports and
the table names". Add: "`twins-causal-inference`, the real-data capstone, shows the full report."

### m2. EN rule: the surface clause reads as overriding table rows that require a surface

"A simulated-confounder surface whose induced treatment association stays near zero ... qualifies
only when it is the only sensitivity output that reads the page's own fit." The regime row requires
`simulated_confounding()`, and so do the continuous-dose and incremental rows, which name it as the
only check. Interventions keeps its screen surface next to the screen bound, and its association is
below 0.1 (`interventions.py` `check_refits`). The rule paragraph is about further checks, but this
sentence does not say so.

**Fix.** Begin the sentence with "As a further check, a simulated-confounder surface ...", or add
"beyond what the table requires".

### m3. EN longitudinal row: the survival branch drops a condition and narrows another

The row reads "or on a censored survival or competing-risk fit whose treatment is one baseline
decision held over every node". The code (`_simulated_confounding_longitudinal.py` module
docstring and `LONGITUDINAL_RULES`) covers held survival or competing-risk fits **censored or not**.
`_refuse_later_covariates` applies to them too, so the no-time-varying-covariate-after-node-1
condition holds on both branches. A declared censoring mechanism is also refused
(`_KNOWN_CENSORING_REFUSAL`). The row also overlaps the new `eliminate=` row: an eliminated fit is
time-to-event, so the longitudinal row tells the author to add the `evalue()` that the next row
says is refused.

**Fix.** "Run `simulated_confounding()` only on a fit with no time-varying covariate after the
first treatment node: an uncensored end-of-study fit, or a survival or competing-risk fit, censored
or not, whose treatment is one baseline decision held over every node and whose censoring
mechanism is not declared." Open the row with "other than the two below".

The eliminated and separable rows match the code. Eliminated: `_ELIMINATED_REFUSAL` (F13), and
`evalue` raises at `evalue.py:540-551` with the prevented-events wording (F16). Separable:
`_SEPARABLE_REFUSAL` (common cause of both events, X91). `evalue` refuses a separable label,
because `_select_time_to_event` builds `plans` from `config.regimens` only, so the label maps to
`None` and fails the static-arm test (F34). No test witnesses the separable E-value refusal or the
total-effect E-value on a separable fit, so consider adding one, or citing the code path in a
comment.

### m4. cross-fitting `repeated-folds-reading`: the new sentence is detached and over-long

"A sensitivity bound on a repeated fit also takes the median over the splits, and no simulation
study yet covers the limits of such a bound, so read them as descriptive."
- The page no longer computes a bound on the repeated fit, so the reader meets a caveat about
  output they never see. "them" has no clear antecedent.
- The line is 122 characters; the rest of the page wraps at 100.

The claim is kept (ledger: simplified), and `tests/unit/test_omitted_variable_repeats.py` covers
the warning (plan review n5).

**Fix.** "If you run the sensitivity analysis on a repeated fit, it also reports the median over
the splits, and no simulation study yet covers that bound's limits, so read them as descriptive."
Wrap at 100.

### m5. interventions `refute-regimes-reading` Details: "the bias band" is no longer defined

The removed `generated-reading` defined the band (-0.2 to 0.2, in units of the refit spread) before
it said "fail the bias band". The moved Details uses the term with no definition. Point-treatment
defines it, and the Details links that page, but a reader opening the dropdown does not get it.

**Fix.** Add half a sentence: "...fail the bias band (from -0.2 to 0.2, in units of the spread of
the refit estimates)". As in plan review m4, `reviews/x86d/` is still a plans-repo path and not a
committed probe. The Details quotes no decimal, so that is acceptable; it was carried over and not
introduced here.

### m6. Claim ledger gaps

Each removed cell's claim has a fate, and the ones I checked landed where the ledger says:
- cross-fitting: RV 0.419/0.398 kept; nu^2 Details kept (4.5363, 4.83, 4.50, 0.409, all still
  asserted); heterogeneous-effect note and -0.03615 moved to the refutation Details (decimals in
  `UNPRINTED_DECIMALS`, log asserted); placebo and negative-control note moved to
  `refutation-reading`.
- interventions: the 400-refit findings and the plasmode and raise limits moved to the Details.
- population-impact and survey: the F12 refusal is in `refutation-reading`, and the callback still
  asserts it with a nonzero witness.
- treatment-rules: "no simulated truth for a learned rule" kept.

Three claims from removed or rewritten cells are missing from the ledger:
- cross-fitting `surface-heading`: "if team practice did sway who got the offer, the team would be a
  confounder, and declaring the team column would not remove that bias". `plan` still says teams
  are assumed not to sway the offer, but not that `cluster=` does nothing for confounding.
- cross-fitting `identify-heading`: "`study.identify(...)` states the question, lists the
  conditions, and shows which methods can answer it". Point-treatment holds it, so the fate is
  linked.
- collaborative `evalue-intro`: the E-value definition. It is dropped with the E-value.

**Fix.** Add the three rows. For the first, either keep one sentence in `team-clusters-heading`
("Declaring teams fixes the interval, not confounding by team practice") or record it as dropped.
It is a correct and useful caveat.

---

## Nits

- **n1.** cross-fitting `plasmode-reading`: "passes at level `L2`, a level that gives a verdict".
  The L1/L2 explanation went with `bounded-reading`. This is enough for the reader, but "L2" is
  library vocabulary. Consider "passes at the 400-refit level that gives a pass or fail".
- **n2.** cross-fitting `fold-check` imports `BernoulliAdjustmentOutcome`, which only
  `team-plasmode` uses. This was true before the change. Moving the import re-executes a refit cell
  (about 28 s), so it is optional.
- **n3.** cross-fitting `interpret`: "weaker than 0.419 on both sides cannot erase the effect" is
  right for the point estimate. Before the change it was about the interval's lower limit (0.398).
  Either is fine; "(0.398 for the interval's lower limit)" would match `sensitivity-reading`.
- **n4.** population-impact and survey `refutation-reading` repeat the same three sentences on the
  F12 refusal. The rule says "one sentence". Population-impact could shorten them to one sentence
  that points to the survey page, in keeping with M3 of the plan review.
- **n5.** The team-level surface was the only tutorial use of `latent_level="cluster"` (plan review
  m3 accepted this). `docs/user-guide/results-assessment.md:1154` still documents it, so the
  parameter keeps a reader-facing home. Mention it in the PR as an accepted coverage loss.
- **n6.** sequential-pricing, which is out of scope, keeps its `skipped-checks` cell under "What
  this analysis cannot check". It sits in the sensitivity slot, so it arguably meets the new "not
  in a section of its own" rule. It needs no change now; it is listed for a later pass.
- **n7.** The discharge-to-readmission and longitudinal-survival pages belong to the parallel
  thread. The new eliminated row asks such a page to state the `simulated_confounding` and
  `evalue` refusals in one sentence each. Tell that thread.

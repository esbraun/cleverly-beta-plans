# Review of X119 part (a) plan: `weekly-outcomes.ipynb`

**Verdict: amend then implement.** Blocker 0, major 4, minor 5, nit 5.

Reviewed against cleverly-tmle `86e18339`. The plan covers all 16 findings in
`reviews/ex-weekly-outcomes.md` (7 marked closed, 8 fixed, 1 declined). Its probe numbers
reproduce. The statistical content of WO-U1, WO-U6 and WO-P2 is right. Four things need fixing in
the plan before implementation:

- the interventions fix breaks the rule on sources for repeated-draw numbers;
- the WO-U6 sentence reuses the page's name for the LTMLE step;
- the sweep's rule for calling a miss chance is not fixed before the sweep runs;
- the callback's list of pins leaves out the tie between the sweep and the page.

**Working tree note.** The cleverly-tmle working tree already holds uncommitted work: an edit to
`docs/examples/interventions.ipynb` and `tests/unit/tutorial_semantics/interventions.py`, which is
the plan's item 8 as written, and an untracked
`reviews/notebook-review/probes/weekly-outcomes/means_sweep.py`. So implementation started before
this verdict. The interventions edit in the tree is the version that finding 1 rejects. (During
this review a probe of mine wrote `refus.log` into the repository root by mistake. I deleted it,
and `git status` shows only the two files above and `means_sweep.py`.)

## How this was checked

All probes ran through the harness on the notebook's own namespace:
`cd /home/user/cleverly-tmle && .venv/bin/python /tmp/claude-0/x119/probe/probe.py <script>`.
The scripts are in `/tmp/claude-0/x119/review/`.

**`means.py`: the RegimeMean fit on the page's `ltmle`.** Output (1.2 s fit):

```
ey_regimen[never @ t=1]      0.5130 [0.5001,0.5258] se 0.0066 truth 0.5046 covers True supported
ey_regimen[never @ t=2]      0.5213 [0.5012,0.5414] se 0.0103 truth 0.5124 covers True supported
ey_regimen[never @ t=3]      0.5520 [0.5202,0.5834] se 0.0162 truth 0.5163 covers False supported
ey_regimen[always @ t=1]     0.6810 [0.6690,0.6929] se 0.0061 truth 0.6830 covers True supported
ey_regimen[always @ t=2]     0.6324 [0.6116,0.6528] se 0.0105 truth 0.6340 covers True supported
ey_regimen[always @ t=3]     0.6281 [0.5946,0.6605] se 0.0168 truth 0.6268 covers True supported
ey_regimen[win_back @ t=1]   0.6105 [0.5996,0.6213] se 0.0055 truth 0.6054 covers True supported
ey_regimen[win_back @ t=2]   0.6063 [0.5927,0.6198] se 0.0069 truth 0.6014 covers True supported
ey_regimen[win_back @ t=3]   0.5978 [0.5807,0.6146] se 0.0086 truth 0.6070 covers True supported
always 3 diff of means 0.076139 contrast 0.076139 gap 0.00e+00      (all six gaps 0.00e+00)
err ey_regimen[never @ t=3] 0.0357   err ey_regimen[always @ t=3] 0.0013   err ey_regimen[win_back @ t=3] -0.0092
NOTES mean: ('The simultaneous band drawn is the multiplier band.', "The simultaneous band is
  experimental. The band covers a subset of the parameters of the fit's own band, and no study
  measures a band over that subset.", 'Each estimate holds until the next time point. At the last
  one the interval is drawn as a bar and the band as brackets.')
```

**`pilot.py`: a 100-draw pilot of the means sweep.** Seeds 3000 to 3099, the page's
configuration, 2 workers, 66 s wall time. The log is at `/tmp/claude-0/x119/review/pilot.log`:

```
first row never t=3 err 0.0357
ey_regimen[never @ t=1]      coverage 0.970 (97/100) bias +0.0002 (MC se 0.0006) SE ratio 1.072
ey_regimen[never @ t=2]      coverage 0.970 (97/100) bias -0.0019 (MC se 0.0009) SE ratio 1.101
ey_regimen[never @ t=3]      coverage 0.980 (98/100) bias +0.0010 (MC se 0.0015) SE ratio 1.078
ey_regimen[always @ t=1]     coverage 1.000 (100/100) bias +0.0001 (MC se 0.0005) SE ratio 1.182
ey_regimen[always @ t=2]     coverage 0.900 (90/100) bias -0.0003 (MC se 0.0012) SE ratio 0.862
ey_regimen[always @ t=3]     coverage 0.970 (97/100) bias +0.0014 (MC se 0.0016) SE ratio 1.080
ey_regimen[win_back @ t=1]   coverage 0.930 (93/100) bias +0.0007 (MC se 0.0005) SE ratio 1.010
ey_regimen[win_back @ t=2]   coverage 0.930 (93/100) bias -0.0003 (MC se 0.0007) SE ratio 0.984
ey_regimen[win_back @ t=3]   coverage 0.960 (96/100) bias +0.0008 (MC se 0.0008) SE ratio 1.035
```

This pilot does not replace the planned 400-draw sweep. It shows no bias, and it shows that one
row (`always @ t=2`, 0.90) can sit 2.3 Monte Carlo SE from 0.95 by chance (finding 3).

**`refusals.py` and `bern.py`: the WO-P2 refusals and the WO-U6 risk-ratio tilt.**

```
dummy_outcome / simulated_outcome / plasmode: CapabilityError :: ... cannot replace an original
  outcome family='binomial' with the registered 'gaussian' process; the first catalog requires
  matching Gaussian outcome configurations. X82 in docs/roadmap.md tracks this. ...
simulated_outcome / plasmode with BernoulliAdjustmentOutcome(): CapabilityError :: ... on a
  longitudinal panel has a held-history truth for the Gaussian processes only;
  BernoulliAdjustmentOutcome has none. X82 ...
negative_control_outcome="order_0", negative_control_kind="pre_treatment": CapabilityError :: a
  pre-treatment control is one value per unit, and a repeated outcome reads one value per node.
  Pass negative_control_kind=None for a control at every node
ate_regimen[rr 1.5 vs natural course @ t=1] 0.0273 [0.0244, 0.0302] experimental | No registered
  study covers this configuration. Nearest row: G27 (longitudinal-repeated-outcome), differing on family.
  t=2 0.0148 experimental; t=3 0.014 experimental
```

**Word budget.**
`.venv/bin/python scripts/render_for_reader_review.py docs/examples/<stem>.ipynb --output ...`
reports `weekly-outcomes.ipynb: PASS; 1976 main-path words of 2000` and
`interventions.ipynb: PASS; 2577 main-path words of 2600`.

### Citations checked (check 1)

| plan cites | what it says on `86e18339` | verdict |
| --- | --- | --- |
| `longitudinal-tmle.md:541` | "The weekly outcomes tutorial fits this curve for a weekly order", where the curve is $E[Y_h^d]$ | correct. It is false today and becomes true with WO-U1 |
| `:1815` | "With a wrong outcome regression, the interval is conservative for a correctly specified parametric censoring model". The context is a declared treatment with estimated censoring | correct |
| `:2986` | the SDR row: ML mechanisms in a correct parametric model, no binding `g_bounds`, an inconsistent regression, so the Wald interval is conservative (the projection argument) | correct |
| `:1808` (Theorem 2 of van der Laan and Gruber) | the sentence is at **line 1810**, under "Known node mechanisms", after "With every treatment and censoring factor known ..." | off by two lines, and the context is the known-mechanism case (finding 6) |
| `docs/api/datasets.md:53` | "Seven names serve the weekly-outcomes tutorial of the same program" | correct. The same "N names serve" form appears in 8 other paragraphs of that page (finding 10) |
| `longitudinal-tmle.md#ipsi-on-a-repeated-outcome`, `:3006-3008` | "`IPSI` implements the one-step estimator of Kennedy (2019) ... It is not a TMLE, and it fits no fluctuation". At `:3017-3018`: "`lmtp::ipsi` is a risk-ratio tilt, which this package fits as `RiskRatioTilt` with `LTMLE` or `SDR`" | correct |
| notebook cells `ltmle-reading`, `ipsi-reading`, `refutation-reading`, `sensitivity-reading` | as the plan describes (checked in `/tmp/claude-0/x119/weekly-outcomes.txt` and the notebook JSON) | correct |

### "Already closed" (check 2)

| finding | status on `86e18339` |
| --- | --- |
| WO-S1 | closed: `setup` prints `cleverly 0.2.8` and the stamp records 0.2.8. The stamp still records `cleverly_worktree_clean: false` (commit `47dc6528`), so re-execute from a clean tree (finding 13) |
| WO-S2 | the prose is closed: the dropdown gives the F13 reason, links F13 and F16, and names the tracking-loss tilt. **The callback part is still open.** The callback checks `"F13"` only in the *exception message* (`weekly_outcomes.py:256`). No check reads the `sensitivity-reading` prose, so a wrong reason still cannot fail a test (finding 8) |
| WO-U2, U3, U4, U9 | closed: the `balance` and `caps` cells print the balance by check, the weights figure with its printed weights, the cap curve in SEs, and `kish`. The optional overlap figure (U3) is not added, which is acceptable |
| WO-P1 | closed: 1976 of 2000 |

## Findings

### 1. Major: the interventions fix (item 8) breaks the rule on sources for repeated-draw numbers

`example-notebooks.md:276` says: "Name the source of each repeated-draw number that a reading
quotes: a committed probe script or a registered study ... In `check`, assert the number against
the committed file that holds it". Line 357 adds that the page's own simulation is "a script under
`reviews/notebook-review/probes/`".

The plan replaces the dead pointer (`reviews/x86d/` in the plans repository) with "when the page
was reviewed". That leaves these repeated-draw claims with no committed source:

- 400 refits;
- the raise passes;
- the zero-effect screen passes;
- the screen and the nudge fail the bias band;
- "about half and a fifth of a standard error";
- the fractional-logit follow-up moved both biases inside the band;
- the nudge's standard errors and coverage pass.

No committed source exists anywhere I could see. `git ls-files | grep -i x86d` is empty,
`reviews/notebook-review/probes/interventions-final/` holds only the binary and dose sweeps, and
the plans repository has no `x86d` path. The plan's own reasons for `UNPRINTED_DECIMALS` become
"probe runs run when the page was reviewed", which names no file. The uncommitted edit in the
working tree is exactly this.

The plan is right on one point: ±0.2 is the band's definition. Its source, though, is the code,
not a probe: `EquivalenceBands.bias = 0.20` (`src/cleverly/validation/_readings.py:290`; the
`refute` signature prints `outcome_bands=EquivalenceBands(bias=0.2, ...)`).

**Fix.** Choose one of the following and write it into the plan:

- **(a)** Re-run the 400-refit generated-outcome probes for the screen, the nudge and the raise,
  and the fractional-logit follow-up. Commit them under
  `reviews/notebook-review/probes/interventions-final/`, name the script in the dropdown, and
  assert the verdicts in `check` against the committed log.
- **(b)**, for this PR: cut the repeated-draw outcomes from the dropdown. Keep the
  method-explaining sentences: the point-treatment page shows the test, the nudge's test must
  redraw the offers (`plasmode`) because its truth reads the true offer chances, and the raise has
  no test because a continuous intensity cannot be redrawn. Record the dropped claims and their
  reason (no committed source) in the PR body. Open (a) as a follow-up only if the page needs the
  claim.

Under either option, change the two `UNPRINTED_DECIMALS` reasons for `-0.2` and `0.2` to cite
`EquivalenceBands().bias`, and assert `EquivalenceBands().bias == 0.2` in `check`. Revert the
uncommitted working-tree edit, or bring it in line with the option chosen.

### 2. Major: the WO-U6 sentence reuses the page's name for the LTMLE step and uses banned vocabulary

The plan's sentence is: "`IPSIMethod` is a one-step estimator, which adds a correction to the
model-based estimate instead of a targeting step". On this page the LTMLE targeting step is
already called "**A correction step** then weights each customer ..." (`ltmle-heading`), and
`sdr-heading` says SDR "replaces the correction step". A reader is then told that IPSI adds "a
correction" *instead of* the step the page calls "the correction step". CLAUDE.md also lists
"targeting" as `cleverly` vocabulary to avoid on data-scientist pages.

**Fix.** Use the page's own terms. For example: "`IPSIMethod` is not a TMLE. It adds a weighted
average of the models' errors to the model-based estimate in one pass (a one-step estimator),
instead of LTMLE's correction step, which adjusts each week's predictions. The TMLE route to a
softer policy is a risk-ratio tilt of the offer (`RiskRatioTilt`, fitted by LTMLE or SDR). It is a
different quantity, so its numbers are not comparable with the doubled odds, and on this fit every
row reads `experimental`." Keep the link to `longitudinal-tmle.md#ipsi-on-a-repeated-outcome`, or
better `#incremental-interventions-over-time`, which holds both sentences (`:3006-3018`). The
numbers 0.0273, 0.0148 and 0.0140 reproduce, so leave them out of the prose. No code cell, as
planned.

### 3. Major: the sweep's decision rule is not fixed before the sweep runs

The plan says the reading uses "chance" "only if every row covers near 0.95". "Near" is not
defined, and the rule applies to all nine rows. At 400 draws the Monte Carlo SE of a coverage is
$\sqrt{0.95 \cdot 0.05/400} = 0.011$. If every row were exactly calibrated and the rows were
independent, the chance that at least one of nine falls outside ±2 MC SE is
$1 - 0.954^9 \approx 0.35$. The pilot already shows one row at 0.90 of 100 draws, 2.3 MC SE low.

As written, a calibrated configuration has about a one-in-three chance of forcing a "name the
bias" reading, and choosing the threshold after seeing the log is a forking path.

**Fix.** Write the rule into the plan before the sweep runs. For example:

- Call the never week-3 miss chance if, for the `ey_regimen[never @ t=3]` row, the mean bias is
  within 2 MC SE of zero and the coverage's 95% Monte Carlo interval contains 0.95.
- Report the other eight rows as a range, as the page does for the contrasts ("373 to 389 of 400").
- Name a row in the reading only if its coverage is below 0.92 (about −2.7 MC SE, a
  Bonferroni-style limit for nine rows) or its bias exceeds 3 MC SE.

Also record in the log how often the never week-3 interval and the win-back week-3 contrast
interval miss on the same draw. The untracked `means_sweep.py` already records it. The reading
links the two, so the plan should list that statistic.

### 4. Major: the callback's list of pins leaves out the tie to the page and several required checks

The plan pins "the nine rounded shares, the one miss, the figure title, and the sweep numbers the
reading quotes (`UNPRINTED_DECIMALS` plus an assertion against `means_sweep.log`)". That leaves
out the following.

- **The first-row tie.** The existing `_check_probe_logs` asserts that `sweep.csv`'s first row
  equals the page's fits to 1e-9. That assertion is what makes the sweep the "shown
  configuration" (`example-notebooks.md:275`). Add the same for `means_sweep.csv` against
  `means_result`, and assert the log header `draws: 400 (seeds 3000 to 3399)` and the seed list.
- **The identity the reading relies on.** "Each effect is the gap between a plan's curve and
  `never`'s" is exact on this fit (gap `0.00e+00` on all six rows, above). Pin
  `means_result[ey(plan,h)].psi - means_result[ey(never,h)].psi == result[ate(plan,h)].psi` to
  1e-12. It is also a nonzero witness that the two fits share the same models.
- **The integer counts.** A count such as "held its true value on X to Y of 400 draws" is an
  integer, so the narration test skips it. Build each phrase from `means_sweep.csv` in
  `_check_prose_phrases`, as the callback already does for `ltmle-reading`. `UNPRINTED_DECIMALS`
  covers only the decimals, such as a bias.
- **Quoting across sections.** The means lesson is its own section (`example-notebooks.md:87-92`).
  If `means-reading` quotes any decimal that `ltmle` prints (0.046, 0.012, 0.080, 0.091), each one
  needs a `NARRATION_SOURCES` entry, and the callback has none today. Better, have the `means` cell
  print the week-3 errors against the truth for the three plans and the two contrasts, so the
  reading quotes only its own cell.
- **The rest.** Every row is `supported`. Exactly one miss, and it is `never @ t=3`. `REFIT_CELLS`
  stays `("refute",)`, because a `RegimeMean` estimate is not a refit call. The figure's notes
  (finding 9).

### 5. Minor: the WO-U1 reading should treat the misses as one error and quantify it

On this draw the never week-3 share is 0.036 too high (2.2 SE). That one error accounts for most
of win-back's week-3 shortfall: the contrast error of −0.045 equals −0.009 for win-back minus
+0.036 for never. The same error is most of `always`'s week-3 shortfall too (0.001 − 0.036 =
−0.034; that interval still covers). So the plan's phrase "the same draw's miss" is right, but the
reading must not count it as another independent miss ("two of fifteen"). It is one error that
shows in three rows.

It is a relation on one draw, so the reading should say "in this sample"
(`example-notebooks.md:274`). The reading should also name `means_sweep.py` as its source (line
357), as `ltmle-reading` names `sweep.py`.

Two smaller points. The page's `against_truth` helper strips the prefix `"ate_regimen["`, so it
does not parse `ey_regimen[...]` keys, and `means` needs its own table. The plan's phrase "reads
next to the estimate" is wrong, since the lesson sits under Go deeper, after `interpret`, far from
`ltmle`. Placing it under Go deeper is still right: the main path has 24 words left, and
`example-notebooks.md:129-132` sends new material after Go deeper.

### 6. Minor: the WO-S3 replacement wording and citation

The sentence the plan keeps ("the estimate stays on target if either the outcome models or the
offer and tracking models are right") is already on the main path in `ltmle-heading`. Repeating it
in the dropdown is a repeated caveat. The conservative-interval claim is very probably true for
this LTMLE: the same projection argument for ML mechanisms in a correct parametric model applies
to a TMLE. So do not replace it with "no guarantee", as `ipsi-reading` does for IPSI, where it is
true. Say what the reference covers.

**Fix.** Write something like: "The [technical reference](...#repeated-outcomes) states this
interval result for SDR, and for LTMLE only when the offer chances are known, so for this fit the
page's simulation checks the interval:", followed by the existing 400-draw sentence. Cite
Theorem 2 at `:1810`, not `:1808`. That passage sits under "Known node mechanisms". For the
general double robustness, the "Repeated outcomes" estimator table (`:585-589`, Bang and Robins
2005; van der Laan and Gruber 2012) together with "the end-of-study product remainder" (`:565`) is
the better anchor. Record the dropped claim and its reason in the PR body
(`example-notebooks.md:140`).

### 7. Minor: WO-U6 should not suggest the risk-ratio tilt shares IPSI's freedom from overlap

`ipsi-heading` says `IPSIMethod` "never asks for a code a customer could not get, so it needs no
overlap for the codes". `RiskRatioTilt(δ>1)` treats each untreated unit with probability
$1 - 1/\delta$ (`src/cleverly/interventions/policy.py:801-808`). Its density ratio on an offered
customer is $1 + \frac{g(0\mid h)}{g(1\mid h)}(1 - 1/\delta)$, which grows without bound as
$g(1\mid h) \to 0$. So it needs overlap for the codes, unlike the odds tilt. Placed right after
the IPSI paragraph, the plan's sentence invites the wrong inference.

**Fix.** Add "which, unlike doubling the odds, needs every customer to have some chance of a code"
to the WO-U6 sentence.

### 8. Minor: WO-S2's callback part is still open

The review's fix included "Add the F13 phrase to the callback match". Today the callback matches
only the exception text. Add a `_prose("sensitivity-reading")` assertion on a stable F13 phrase,
such as "the later orders would also depend on the made-up confounder" together with the F13 and
F16 anchors, so a wrong reason fails. This costs nothing, because the plan already edits the
callback.

### 9. Minor: the new figure has the same last-week drawing as WO-U7

`plotting.notes(means_fig)` says the band is experimental, that the band covers a subset of the
fit's parameters with no study behind it, and that "At the last one the interval is drawn as a bar
and the band as brackets". If `means-reading` describes the shading, it needs the same week-3
sentence as WO-U7 and must call the band experimental. Pin the notes in the callback, or keep the
reading off the band.

### 10. Nit: the WO-S5 wording breaks the datasets page's convention

`docs/api/datasets.md` uses "N names serve the X tutorial" in 9 paragraphs (lines 7, 20, 27, 40,
53, 73, 82, 90, 160). Some of those paragraphs also list names the notebook does not import, such
as `ORDER_TILTS` and `weekly_orders_truth`, which the callback uses. "Seven names hold the
weekly-orders program" is vaguer, and it is the only exception on the page.

**Fix.** Either decline WO-S5 (the names back the tutorial and its callback, and "serve" is the
page's convention), or use the review's wording "the names the tutorial uses and the truths it
reads".

### 11. Nit: the sweep cost is overestimated

The pilot ran 100 draws in 66 s on 2 workers, so 400 draws take about 4.5 minutes on 2 workers,
not "about 10 minutes on 4 cores". Correct the plan's figure so the probe log's wall time does not
look surprising.

### 12. Nit: incoming references

I grepped `docs/` for `weekly-outcomes`. Nothing goes stale. Two claims that are false today become
true with WO-U1, so list both in the `tests.docs_impact` body:

- `user-guide/longitudinal.md:839-841` ("It estimates the weekly share of customers ordering under
  three plans");
- `longitudinal-tmle.md:541`.

`examples/index.md:38, 151, 204`, `user-guide/longitudinal.md:885, 1139`,
`longitudinal-tmle.md:2947, 3188`, `model-based-over-time.ipynb:482, 1309`,
`user-guide/assessment.md:650` and `example-notebooks.md:383-396` all remain accurate.

### 13. Nit: the plan's checks

- Run `test_the_derived_refit_cells_are_the_reviewed_ones` by name. It has no stem in its id, so
  `-k "weekly-outcomes or interventions"` does not select it (`example-notebooks.md:55-57`).
- Re-execute from a clean tree, so the stamp no longer records `cleverly_worktree_clean: false`.
- Say that the probe path `reviews/notebook-review/probes/weekly-outcomes/` is in cleverly-tmle,
  since in this plan `reviews/` otherwise means `rows/X119/reviews/`.
- Add `python -m tests.prose` for `interventions.ipynb` explicitly. The plan lists it for both
  pages only by implication.

### 14. Nit: WO-U5's reason

The decline is sound. The page's question names one nudge, the conclusion does not use a
dose-response, and `example-notebooks.md` ("Which checks a page runs") adds material only when it
changes the conclusion. The reasons "no word room in the main-path `ipsi` cell" and "more tilts
print without truth" are weaker, because a Go deeper lesson has no budget and the truths could be
added to the dataset. Lead with the question and the checks rule.

## Checked and correct (no finding)

- **WO-U1.** The shares, intervals, truths, the single miss and `supported` match the plan.
  `RegimeMean(plans)` on the page's `ltmle` is the right fit: it reproduces every contrast exactly
  and costs 1.2 s. Truth keys `ey_regimen[...]` exist. A separate file `means_sweep.*` is right,
  because `sweep.*` must stay as it ran. 400 draws meets the rule of at least 60 and matches the
  page's other sweep.
- **WO-P2.** "Need a continuous outcome for now (X82)" is accurate. On a longitudinal panel the
  generated-outcome processes are Gaussian only: the default process refuses a binomial original,
  `BernoulliAdjustmentOutcome` refuses (`refute.py:2526-2532`), and both messages name X82. "Needs
  one control value per week, while `order_0` is one value per customer" matches `refute.py:1325`.
  Link the full X82 anchor (`../roadmap.md#x82-refutation-and-sensitivity-checks-for-every-estimator`),
  not the placeholder `#x82-...`. Pin "requires matching Gaussian outcome configurations" or "for
  the Gaussian processes only", and "a pre-treatment control is one value per unit".
- **WO-U6.** IPSI is a one-step estimator and not a TMLE (`longitudinal-tmle.md:3006-3008`).
  `RiskRatioTilt` with LTMLE or SDR is the TMLE route (`:3017-3018`), a different quantity
  (`policy.py:808-810`), and reads `experimental`, with the numbers as stated.
- **WO-U7 and WO-U8** as planned. The main-path trim keeps the page under 2,000.

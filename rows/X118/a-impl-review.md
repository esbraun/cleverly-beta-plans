# Review of the X118 part (a) implementation: `point-treatment-tmle.ipynb`

Reviewed: cleverly-tmle branch `claude/project-thread-pdl4cq`, `git diff origin/main...HEAD`
(commits `a8f91c23`, `3ea1ba56`, `1d130b94`, `1b7e254a`; `b06ec2ca` landed during the review, see
the last section). Checked against `a-plan.md` with Rev 2 and `a-plan-review.md`. Probes are in
`/tmp/claude-0/x118/rev/`.

## Verdict: fix then merge

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 0 |
| minor | 7 |
| nit | 6 |

Every Rev 2 item is implemented, with one deviation that is harmless (nit 2). The refit cells now
total 214.3 s on the stamp run, against the 285 s target. The main path is 1,981 of 2,000 words
(`render_for_reader_review.py`: PASS). The re-run sweep supports the readings: 189 of 200, SE/SD
0.98, the failure-mode table, and the rule-3 verdict "chance" on all four new rows (185 or more
covering draws and |bias|/SE of 0.04 to 0.10). The multiplier is gone because the ratio exceeds 3 on
only 56 of 200 draws, while "more than any recorded characteristic" holds on 194 of 200. The
stamp records clean commit `1d130b94`. `tests.docs_impact --base origin/main` passes. `tests.prose`
reports only advisory long sentences for this page. Ruff is clean on the notebook and the callback.
`reviews/` is excluded from ruff (`pyproject.toml:147`), so the E501 lines in `summarize.py` do
not fail CI. Nothing found would fail CI.

The findings are reading-accuracy and 90%-rule fixes. None needs a re-execution, because all of
them are markdown, the doc page, or the probe's summarizer.

## Minor

**1. `who-gains-reading`: the non-overlap holds on 68.5% of draws but is stated without a
qualifier.** The reading says "The two intervals do not overlap, so the data show a larger effect
among offered patients". `summary.log` says "ATT and ATC intervals do not overlap: 0.685 (… 137 of
200)". That fails the 90% rule (`example-notebooks.md:274`). The inference is valid on this draw,
but a reader takes it as what the method shows. *Fix:* "In this sample the two intervals do not
overlap (they did not on 137 of the 200 probe draws), so …", or keep the sentence for this draw and
rest the general claim on the dropdown's 200 of 200 ordering. Pin the count in
`_assert_committed_numbers` (for example, `< 180`, as the tipping multiplier check does).

**2. `sensitivity-reading`: "the strongest recorded characteristic on that side" holds on 56.5%
of draws, and "its right" now has the wrong antecedent.** `summary.log` says "largest cf_d is
prior_utilization's: 0.565 (113 of 200)". Rev 2 item 2 wrote "the strongest recorded one *in this
sample*", and the qualifier was dropped. The rewrite also moves the antecedent of "its": "against
0.0766 for `prior_utilization` …; the bold line … crosses a little to its right" now reads as the
right of `prior_utilization`. Probe: the bold line (point bound `lower = 0`) crosses at cf_d 0.263
at cf_y = 1, against the limit's 0.239. The sentence is 54 words long, the longest flagged
sentence on the main path. *Fix:* "… against 0.0766 for `prior_utilization`, the strongest recorded
characteristic on that side in this sample. The bold line ignores sampling error, so it crosses the
top edge a little to the right of 0.24."

**3. `who-gains-reading` dropdown: "each average error was at most a tenth of the average standard
error" is slightly false.** In `sweep.csv`, ey1's |mean bias| / mean SE is 0.1022. `summary.log`
prints it as 0.10, and the callback asserts `<= 0.1` on that rounded string, so the check passes
although the claim is false. *Fix:* "about a tenth of the average standard error or less". Also
print the ratio to three decimals in `summarize.py`, or assert `<= 0.105`, so the check matches
the words.

**4. `keep-heading` and `keep-reading` misstate why `marginal_bounds` is deferred.** The heading
says the call "lists the sensitivity checks that run without more input", and the reading says
`run_all()` "lists the ones that do [need more input] (`deferred`)". The `marginal_bounds` row's
`detail` is "not run by default because it refits the models; pass include_refits=True". It needs
no input. *Fix:* "… and lists the ones that need an argument or refit the models (`deferred`), each
with the call that runs it". Adjust the heading sentence the same way.

**5. `docs/development/example-notebooks.md:250`: "span about 25 seconds" does not match the
stamp.** The stored timestamps give 30.0 s for the non-refit cells: 29.97 s summed by cell, and a
244.3 s wall span minus 214.3 s of refit cells. *Fix:* "about 30 seconds".

**6. Probe: the sweep's tipping bisection cannot tell "below the largest benchmark" from "just
above it".** `sweep.py` bisects from `low = max_cf_d`. If the limit is already at or below zero
there, it returns `max_cf_d + ~1e-12`, and `summarize.py` counts that draw as `ratio > 1`. The
committed "194 of 200" is right only because `to_csv(float_format="%.10g")` rounds those six draws
(seeds 6014, 6020, 6021, 6037, 6120 and 6138) to exactly equal. The page cell has the same
structure, but the callback's crossing assertions protect it. *Fix (no re-run needed):* in
`summarize.py`, count `ratio > 1 + 1e-6`. For a future re-run, also record
`omitted_confounding(cf_y=1, cf_d=max_cf_d).ci_lower > 0` in `sweep.py`.

**7. `keep-reading` dropdown: Adaptive IPTW is presented as one of the methods that fit, but it
gives no interval for this fit.** `technical-reference/adaptive-iptw.md` (first table): with the
treatment mechanism estimated, it reports a point estimate only (status
`estimated_mechanism_plugin`). The sentence "Adaptive IPTW weights by the treatment model alone,
adapted to the outcome" leaves out a condition that matters to a reader choosing a method. *Fix:*
add "and, with an estimated treatment model as here, reports no standard error or interval".

## Nits

1. `keep` cell: `import cleverly` repeats the `setup` import. Drop it.
2. Rev 2 item 5 said to print the four methods that fit. The cell names `available_methods()` only
   in a comment, and the callback checks the four. This is acceptable, because `identify` already
   prints them. Record the deviation in the PR body.
3. `docs/user-guide/estimands.md:132`: the sentence has two "and" clauses and runs past the wrap
   width. Use "… runs an `ATE` from start to finish and fits the `ATT`, `ATC`, and both
   counterfactual means under "Go deeper". [Gain over current practice](…) adds …".
4. `who-gains-heading`: "The data cell said" is notebook mechanics. Use "The data section said".
5. `who-gains-reading`: "a fixed choice of `cleverly`" should be "`cleverly`'s default for these two
   effects". The value is the `g_bounds="auto"` rule (`utils/bounds.py:127-129`), and a user can
   override it.
6. `_assert_committed_numbers` checks "95% limits of the bounds exclude zero: 1.000 …" without
   naming its row. `summary.log` now also has a "discharge_risk bounds' 95% limits exclude zero:
   0.985 (197 of 200)" line. Label the first line `medication_burden` in `summarize.py` and anchor
   the check to it (Rev 2 item 7 asked for anchored checks).

## Callback

The new checks assert what the prose says and have witnesses:

- The cap check compares two different values (0.025 against 0.0114).
- The "mostly cancel" check needs both errors negative and a net error under half of one.
- `atc df == 126` and `kish == 62` are checked, along with `>= 200` for the others.
- The refit check reads the cell's own `records`, so no benchmark is refit. The 3× line position
  per benchmark witnesses "far to its left".
- The crossing assertions keep `tipping > max` from passing vacuously.

`_check_keep`'s status-set assertion is partly vacuous, because the cell filters to those two
statuses itself. The `deferred` list and the non-empty `next_steps` assertion carry the claim.

## Outside the plan: commit `b06ec2ca`

`b06ec2ca` appeared on the branch during the review. It rewrites the `kish` gloss on five other
over-time notebooks, `example-notebooks.md:323` and `sequential_pricing.py`. Rev 2 item 4 said to
report the gloss to the coordinator rather than edit it here. The new wording, "`n` over the
kurtosis of the influence curve", matches `inference/sparse.py:13` (`n / κ̂`). I did not review
those five pages further. Either review it separately or move it to its own PR.

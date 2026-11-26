# X118 (h) `plots`: review 1 of plan-h rev 1

Base: cleverly-tmle `main` 3f6dea23. Probes ran every code cell of `docs/examples/plots.ipynb` in
one namespace (Agg backend, skipping `simulated-confounding` and `zipper`), then the plan's calls.
`scripts/render_for_reader_review.py docs/examples/plots.ipynb` today: PASS, 1,850 of 2,000 words.

## Verdict: implement after fixes

The re-check table is accurate, and Go deeper (1.2) and the PL-M3b and PL-M4 choices are sound.
The main-path sensitivity design (1.1) rests on a benchmark that turns out degenerate, and two
readings would overstate or misstate what the bound says. Fix B1 and B2 before implementing. The
other findings can be fixed during implementation.

## Re-check table

| claim | probe on 3f6dea23 | holds? |
| --- | --- | --- |
| PL-S1 to S3 discharged | setup prints 0.2.8; `gamma-reading` quotes 0.088 and "about 0.09 to 2.3"; stored `exact-curve` row reads 0.053 to 0.100 | yes |
| PL-S4 open | the four "the figure calls ..." sentences are present | yes. The colour bar does print "qualitative", so only "neither a bound nor an interval" needs the `plotting.notes` route |
| PL-S5, S8, S9 open | present as described | yes |
| PL-S6/M5 discharged | the `evalue` cell calls `evalue.plot(...)`, with no private import | yes |
| PL-S7 open | `example-notebooks.md` "Which checks a page runs": "`plots` draws them" | yes |
| PL-M1 numbers | rv 0.255, rva 0.222; `discharge_risk` gain_d 1.86 (cf_y 1, gain_y 1.67); `prior_utilization` gain_d 1.24 (cf_y 0.783); both raise the ValueError | yes, but see B1 for `medication_burden` |
| PL-M3b | `cross_fit=True` raises CapabilityError (needs `q_bounds`); `repeats=3` without cross-fitting raises MethodConfigurationError; `n_bootstrap=200` takes 1.3 s and its interval is `experimental`; `cross-fitting.ipynb` draws `plotting.repeats` | yes |
| PL-M4 | `restricted_horizons=(2.0,)` moves the relapse difference at 2 from -0.202 to -0.204 (offered relapse at 1: 0.073 to 0.072); the risks at 2 stay `supported` | yes, and expected: see S6 |

## Blocking

**B1. The `medication_burden` benchmark is degenerate, so the planned figure and reading carry no
benchmark.** Its gain_d is -0.0003 (cf_d clipped to 0), because the true propensity of
`weak_overlap_dgp` reads W1 and W2 only. `omitted_confounding(benchmark=med)` gives the range
[1.093, 1.093] with "Largest shift: 0.000". A cf_d of 0 makes the bias zero at any cf_y. So "only
`medication_burden`, which barely drives the offer, gives a finite range" teaches nothing, and
"barely" is false: in this simulation it does not drive the offer at all. The callback check "the
finite bound's lower limit > 0" is then trivially true. The contour adds no information either. At
the default grid its notes say "Benchmarks beyond the grid: medication_burden (cf_d 0, cf_y
0.239)". The two informative benchmarks are "Not marked, because the multiple ... scales a gain
clipped at 1". Fix: drop the medication bound and its triangle. Draw the contour with the
robustness value only, with `grid_bounds` wide enough to show where the lower bound reaches 0. Print
for each benchmark the gains and the estimate with and without the covariate. The benchmark summary
prints these: dropping `discharge_risk` moves the estimate from 1.093 to 2.658, and dropping
`prior_utilization` moves it to 1.887. Assert in `check_refits` that both gains are at least 1 and
that `|delta_psi|` is greater than psi for `discharge_risk`.

**B2. The weight-side wording drops the outcome side and treats a convention as a fact.** "A
missing confounder as strong as either on the weight side could erase the effect" is wrong as
stated. A confounder with a cf_y of 0 moves nothing, whatever its weight side. Here both benchmarks
are also strong on the outcome side (cf_y 1 and 0.783). The "no finite bound" result comes from
the documented proxy convention (`validation-methods.md`, benchmark table: gain_d enters as the
share, Remark 8, as DoubleML does). Under the share form G/(1+G) the bound is finite but still
crosses zero: at cf_y 1 and cf_d 0.65 it is -3.94 to 6.13. So the conclusion "a confounder like
`discharge_risk` could erase the effect" is robust, while "adds more to the weights than the bound
can absorb" is an artifact of the convention. Rule `example-notebooks.md` (omitted-variable bound
row of the markdown rules) asks for the tipping strength computed by the cell, not "as strong as".
Fix: name both sides. Say that at the benchmark's strengths the bound has no finite value. Quote rv
0.255 as the floor, and quote the printed move from dropping the covariate (1.093 to 2.658). Keep
the plan's "could", not "would".

## Should-fix

**S1.** The sensitivity-table row is for "a law whose true propensity stays away from 0 and 1".
`make_weak_overlap` is documented as "a practical positivity violation", and expit(1.5 W1 + 1.05 W2)
on normal W reaches arbitrarily close to 0 and 1. The plan's theory argument holds, since nu2 is
finite (true nu2 = 2 + 2e^{1.676}, about 12.7; fitted 13.64). But the plan must say why the row
still applies, or record the extension in `example-notebooks.md`. The bound also covers
confounding of the estimator truncated at 0.018, not its truncation bias. The truncation lesson
covers that, so one clause suffices.

**S2.** The main path's only sensitivity cell would be a refit cell, which the fast tier never
executes or compares. Split it. Put `robustness_value()` and the contour (no benchmarks) in a
fast-tier cell named `omitted-variable`, and the benchmarks in a refit cell
`omitted-variable-benchmark`. List both in the right places in `REFIT_CELLS`. No later code cell
may read a name the benchmark cell binds.

**S3.** `interpret` may quote any main-path cell, so the bound needs no `NARRATION_SOURCES` entry
(plan §3). The `title` cell's At a glance holds "the one caveat that matters most, stated with its
finding". If the benchmark finding changes the conclusion, as §1.1 says, update the title too, not
only `interpret`. Recount words afterwards.

**S4.** The PL-P1 exemption changes a rule ("Every tutorial follows this outline"). Put it to the
orchestrator or Eric as an open question beside §9, and do not decide it inside the part. On the
substance the exemption is defensible: no gate requires `plan`, `protocol` or `association`, and
the outline already lets `method-evidence` open Go deeper. Keep `method-evidence` under Go deeper.

**S5.** S9 needs code the plan does not name. `truth` has no propensity. Use the public
`cleverly.datasets.weak_overlap_dgp(strength=1.5).propensity`, not a copied formula. Compute the
SMD with the same definition (denominator) as `covariate_balance`, or the 0.05 tolerance compares
two different statistics. Otherwise commit a probe and list the number in `UNPRINTED_DECIMALS`.

**S6.** PL-M4: the drift is expected and not a bug. The `engine.py` docstring for
`restricted_horizons` says "the extra targets change the walk". `survival/result.py`
(`FUNCTIONALS_N`) says "the horizons move every risk of the fit". The churn is small: re-pin
-0.204 and the relapse rows, and re-check the support labels of the risks. The RMST reads
`experimental` because 59% of events fall before 2, under the 67% floor. The lesson is worth adding
only if the reading says why. Otherwise leave it out and cut a re-pin.

**S7.** The longitudinal row of the checks table describes a two-cell lesson: balance plus weights,
then `truncation_curve` divided by the SE plus `kish`. The plan cites the row but builds only the
first cell. Either add the second cell or state in one sentence why the figure tour shows only the
first.

**S8.** §7 omits the targeted gates. Add `execute_notebook.py --check`, `pytest
tests/unit/test_documentation_runtime.py -k plots` and `-k plots -m slow` (the slow run is required
by CLAUDE.md after a notebook change), `test_the_derived_refit_cells_are_the_reviewed_ones` run by
name, and the link test.

## Nits

- **N1.** Line references to `example-notebooks.md` are one high throughout. The sensitivity row
  is at 301, the rule at 280, the longitudinal row at 323 and the survival row at 409.
- **N2.** Calibration: the notes say an in-sample logistic model has slope 1 by construction, "so
  no slope is shown". Do not print or quote a slope. The influence notes give a Kish count of 30 of
  1,500 rows, a good relation to quote and assert.
- **N3.** The SuperLearner fit with in-sample random forests exists only to draw the learner
  figure. Do not read its estimate, and keep the "leave out `cross_fit=False`" comment.
- **N4.** "No honest bounds exist" is stronger than needed. Write the requirement in the outline's
  form ("a cross-fitted fit of a score needs its known range, `q_bounds`") and link
  `cross-fitting.ipynb`.
- **N5.** #817 is still open (REST: state open, merged false) and does not touch the notebook. The
  plan's order (merge main after #817, then link `../user-guide/plots.md`) is right.
  `examples/index.md` lines 173 and 185 describe the plots page in general terms and stay true.

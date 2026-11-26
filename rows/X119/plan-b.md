# X119 part (b): `sequential-offers` notebook

Plan for part (b) only. Source: `reviews/ex-sequential-offers.md` (SO-*), plus EC-20, EC-46 and EC-47
from `rows/X122/reviews/ex-coverage.md`. Re-checked against cleverly-tmle main `86e18339` (0.2.8) on
2026-11-26 by running every non-refit cell and probe calls. One cleverly-tmle PR on branch
`claude/project-thread-5b04zg`. Docs-only for the library; the page's own probe script is rerun
(below). No registered study runs or changes.

## Where each finding stands at `86e18339`

Main path: 2,598 of 2,600 words (`scripts/render_for_reader_review.py`). Dropdowns and everything after
"Go deeper" do not count. So every main-path edit must be word-neutral or shorter.

| id | state at `86e18339` | action |
| --- | --- | --- |
| SO-S1 version | fixed (0.2.8 stamp) | none |
| SO-S2 "no study covers three offer levels" | `ltmle-reading` already true: the fit's ledger now reads "Nearest row: G46.tmle.categorical_k3 ... differing on qualifiers (known_censoring@1..3)", and the reading says the nearest study was also given the censoring chances. `method-evidence` still says "No study covers three offer levels over three weeks": false | rewrite `method-evidence` (below) |
| SO-S3 "note 3" | stale: the stored output numbers the cap note [4] | "note 4" (word-neutral) |
| SO-S4 probe logs predate the log-odds interval | confirmed: `sweep.csv` seed 1000 has shipping lower 0.0011, the callback pins 0.0008 from the current fit | rerun the probe at the PR's head; refresh the dropdown counts; `_check_probe_logs` also asserts the seed-1000 interval ends equal the page's (4 contrasts, 4 decimals). The reading of note [2] already exists (dropdown "how the intervals are built") |
| SO-S5 `explicit-adjustment` | stale: output prints "adjusting for history" | delete the backticked token (saves 2 words) |
| SO-S6 "if anything slightly wide" | stale claim | main path: drop the clause, keep "the interval rests on the consent model". Dropdown: quote the measured SE-over-SD ratios and the small negative biases (about -0.006 on three contrasts) from the rerun, keep "conservative" as the theory statement with its condition (wrong outcome model, correct parametric consent model) |
| SO-M1 balance over time | fixed by X108 (lesson `balance`) | none |
| SO-M2 figures | weights figure exists (`balance`, EC-20 done). No contrast figure | forest figure in the new estimator lesson (below), with the printed table in the same cell |
| SO-M3 `truncation_curve` | fixed by X108 (lesson `caps`) | none |
| SO-M4 tenure drop-one | a tenure refit is refused: `baseline=[]` raises `DataError` "A longitudinal fit needs at least one baseline covariate ... X63". The replay dropdown gives a reason the code does not give | dropdown after `sensitivity-reading`: one sentence that tenure cannot be dropped because a fit needs a baseline covariate (link roadmap X63); replace the replay reason with the code's: the replay replays censoring only on survival or competing-risk fits, a censored end-of-study unit has no outcome (link F13); the E-value and other bounds: per-period latent law not derived (F16). No main-path words. A constant dummy baseline column is not used: it would teach a workaround to an explicit refusal |
| SO-M5 / EC-46 / EC-47 estimators | IPW and end-of-study SDR not fitted | new lesson (below) |
| SO-P1 evidence cell | missing own-simulation sentence and refutation line | rewrite `method-evidence` (below) |

## Changes

### `method-evidence` (after "Go deeper", free of the budget)

A short table, one row per fit: LTMLE, `known-node-mechanisms-ltmle.md` (known treatment, fitted
censoring, wrong outcome model; other, binary law) and `long-horizon-categorical-longitudinal-tmle.md`
(three-level nodes at three decisions with dynamic plans, but censoring probabilities given, not fitted);
SDR, `long-horizon-sequentially-doubly-robust-estimation.md` (three-level nodes, other law);
g-computation and IPW, `sequential-baselines.md`. The gap sentence: no study fits the consent model
beside declared offer probabilities on a three-level, three-decision law. The refutation line:
`refuter-calibration-longitudinal.md` calibrates LTMLE's verdicts on a time-to-event law only, so the
page's checks print no verdict. The own-simulations sentence: the page's simulation
(`reviews/notebook-review/probes/sequential-offers/sweep.py`) checks readings of the page and is not a
simulation study that validates the method. The technical-entry link stays.

### New lesson after `blind-outcome`: "Two more estimators: weighting only, and SDR"

One code cell `estimators` (not a refit cell) and its reading.

- Fits on `effect`: `IPWMethod(models=ModelSpec(censoring_learner=GLM()))` (intervals need a GLM
  consent model; probe at seed 1000: win-back 0.080, 0.039 to 0.122); `SDRMethod` with the main fit's
  models (win-back 0.075, 0.035 to 0.115); `GComputationMethod` with `GLM()` outcome and pseudo learners
  (win-back 0.074, 0.034 to 0.114). About 5 s together.
- Prints one table: per contrast and estimator, the estimate, standard error, interval and truth, with
  LTMLE from `result`. Draws `plotting.forest(result, sdr, ipw, gcomp, labels=..., truth=...)` beside it.
- Reading, in the comparison rule's five parts: all four estimate the same contrasts. IPW reads only the
  offer probabilities and the consent model, so it needs the consent model right; at seed 1000 it equals
  the blind LTMLE to three decimals, which shows the correction step doing the work of weighting when the
  outcome model is useless. SDR solves the same problem with a transformed outcome at each week instead of a
  fluctuation; here it agrees with LTMLE to three decimals because the offer probabilities are exact. Its
  extra protection (sequential double robustness: consistent if, week by week, either the weights or that
  week's regression is right) matters when different weeks' models fail, which this law does not test;
  link the technical section and `test_sdr_double_robustness.py`'s statement there. The GLM g-computation
  gives intervals but rests on main-terms outcome models that omit the discount-fatigue interaction.
  Repeated-draw numbers (coverage, bias, SE ratio of IPW, SDR, GLM g-computation) come from the rerun probe
  and are quoted only in a dropdown; any single-draw relation is qualified "in this sample" unless it holds
  on at least 90 of 100 draws.
- The `blind-outcome` dropdown sentence "Inverse probability weighting, which this page does not fit"
  becomes a pointer to the new lesson.

### Probe

`sweep.py` gains SDR, IPW (GLM consent) and GLM g-computation columns (psi, se, lo, hi per contrast);
`summarize.py` prints coverage, bias with MC SE, SD, mean SE and ratio for each, and the count of draws on
which |IPW − blind LTMLE| < 0.0005 and |SDR − LTMLE| < 0.0005 for win-back. Same seeds 1000 to 1099,
same n = 20,000, 3 workers, about 15 to 20 min. Rerun at the commit that holds the notebook code. The
probe is the page's own reading check (example-notebooks.md "How we know the method works"), not a
registered study, so it runs in this thread. Every quoted count updates from the new `summary.log`, and
the callback's assertions follow the log.

### Other files

- `where-next`: link `weekly-outcomes.ipynb` for SDR on a repeated outcome.
- `docs/development/example-notebooks.md`, family table: "Sequential g-computation and IPW over time"
  becomes sequential-offers (g-computation and IPW); the SDR row adds sequential-offers (end of study).
- Callback `tests/unit/tutorial_semantics/sequential_offers.py`: assertions for the new cell (estimands
  equal `result`'s, IPW vs blind relation, intervals cover the truth where the reading says so), the
  seed-1000 interval ends in `_check_probe_logs`, refreshed counts, new `UNPRINTED_DECIMALS` entries for
  each quoted sweep decimal.
- Prose ledger, `tests.docs_impact`, `nox -s docs`.

## Checks

`ruff format`/`ruff check` on the notebook; commit; `scripts/execute_notebook.py` from a clean tree;
`--check`; `python -m tests.prose --path`; `pytest tests/unit/test_documentation_runtime.py -k
sequential-offers` (fast and `-m slow`), `test_the_derived_refit_cells_are_the_reviewed_ones`,
`test_documentation_links.py -k sequential-offers`; render script for the budget; `nox -s docs`. No full
suite in the cloud. Reader review is not required (no whole-page rewrite), but the new lesson gets a
plain-language read in the implementation review.

## Not in this part

X108 work already delivered (balance, caps, weights figure). No code change: the tenure refusal is the
documented X63 limit, and no message misstates the code.

## Plan review (Opus, 2026-11-26) and remediation

Verdict: implement after fixes. Each finding and what the implementation does:

1. major, IPW equals blind LTMLE exactly (constant initial fit plus the weighted intercept fluctuation
   is the Hajek IPW). Fixed: the reading states the identity; the new cell fits IPW with a `GLM()` consent
   model (interval) and prints the LTMLE and IPW standard errors side by side; the callback asserts the
   identity with the same consent learner (gap < 1e-10) and that IPW differs from the main LTMLE. The
   probe count becomes "LTMLE SE below IPW SE: k of 100". The GLM reason is given in the code's terms.
2. major, SDR and GLM g-computation are only reference values on this law. Fixed: both dropped. EC-47
   (end-of-study SDR) is not delivered here: on this law SDR only repeats LTMLE. Part (c) decided on
   2026-11-26 not to add SDR to `sequential-pricing` either, so EC-47 goes back to the coordinator with
   the reviewer's suggested home, `discharge-to-readmission` (X120). The family table's SDR row stays. The lesson becomes "Weighting only" and the
   forest figure draws LTMLE and IPW with the truth.
3. major, SO-S6 bias context. Fixed: the dropdown quotes the seed 1000 to 1099 bias beside the committed
   `bias_check_summary.log` (400 separate draws, seeds 2000 to 2399: win-back -0.0016, MC SE 0.0010,
   every contrast within |z| < 2) and says the shift belongs to that seed range.
4. minor, SDR defaults. Moot (SDR dropped).
5. minor, replay reason. Fixed: lead with the F13 censoring refusal; keep three-level nodes as a second
   refusal; do not call the old text wrong.
6. minor, evidence rows. Fixed: LTMLE gap names the learner (penalized sklearn logistic vs the studies'
   GLM); g-computation and IPW say "other law" with fitted treatment mechanism, gap = declared offer
   probabilities; refutation line says the calibrated LTMLE cell is a cross-fitted GLM fit on a
   time-to-event law, so this fit is outside it.
7. nit, run the probe in the background. Done.

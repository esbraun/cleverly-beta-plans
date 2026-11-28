# X121 part (d): `dose-response` notebook

Review: `reviews/ex-dose-response.md` (15 findings, at cleverly-tmle `d30703e`). Re-checked against
cleverly-tmle main `e671bb7c` (0.2.8) on 2026-11-26. One cleverly-tmle PR: the notebook, its
callback, a committed probe directory, and three small contributor/reference edits. No library code
change, no registered study.

Current state: 30 cells, stamp 0.2.8, the page now fits through `CausalStudy` (the review's P2 is
done on main), main path 1,858 of 2,000 words (`scripts/render_for_reader_review.py`).

## The seed sweep (run first, as the scope asks)

Probe directory `reviews/notebook-review/probes/dose-response/` on branch
`claude/project-thread-9kjbo4` (cleverly-tmle). Scripts: `sweep.py` (refits the page's exact fit
through `CausalStudy`, 200 draws, seeds 20000-20199, truth from the structural equations on a
10^6-row draw), `summarize.py`, `cause.py` (one-nuisance swaps), `oracle.py` (efficient-influence SD
under the true density and outcome regression).

| reading | page as it stands (engine jitter SD 0.8) | redrawn engine (jitter SD 1.0) |
| --- | --- | --- |
| pointwise coverage, dose 5, h = 2.5 / 5 | 0.82 / 0.76 (SE ratio 0.69 / 0.60) | 0.960 / 0.895 (SE ratio 0.98 / 0.88) |
| pointwise coverage, doses 10-25 | 0.92-0.97 | 0.93-0.975 |
| band covers all 12 pairs | 0.835 (99% 0.757-0.892) | 0.930 (99% 0.868-0.964) |
| oracle SE vs mean reported SE, dose 5, h = 5 | 0.0615 vs 0.0199 | 0.0264 vs 0.0185 |
| band separates 5% from 20% at h = 5 | 0.945 | 0.990 |
| both 30% pairs below the floor | 0.85 | 0.205 |
| the page's exact flagged set (2.5/30, 5/25, 5/30) | 0.065 | 0.010 |

Cause, from `cause.py` (160 paired draws each) and `oracle.py`: the 5% under-coverage is not the
outcome model (a correctly specified logistic outcome model gives the same 0.82 / 0.76) and not the
density's bin count (24 bins: 0.81 / 0.76). The true efficient SE at dose 5 is 2.5-3 times the
reported one (rev 2 corrects this reading): low-usage, newer subscribers almost never get a small discount, so the true weights
`w / g` have a heavy tail that the fitted binned logistic hazard smooths over. The fitted clever
covariate's Kish size at dose 5 (median 250-330) and the influence-curve Kish size (median 65-77)
are well above the floor (superseded in part by rev 2 below), so neither fitted diagnostic sees it. On the page's own fit,
`validate()`'s overlap line reads only the three tail pairs.

Consequence: the page's headline ("the band separates 5% from 20%, so the larger discount does
raise renewals") rests on an interval that covers about 0.8 and a band that covers 0.835. Two
further page relations hold on few draws (the exact flagged set, 0.065; the wide window wider than
the narrow one at 25%, 0.135).

## Decision: redraw the engine's jitter, keep everything else

Change one number of the inline generator: the engine's random jitter SD from 0.8 to 1.0. Same
confounding coefficients, same outcome law, same seed 2, same declaration, learners and folds.
On the redrawn engine the method's intervals cover near nominal across the reported doses and the
band covers 0.930, so the headline comparison is trustworthy, and the naive comparison still
misleads (raw share 0.540, 0.558, 0.530, 0.397 by band on seed 2 against a true curve that rises).

Alternatives rejected:
- Keep the engine and name the under-coverage at 5%. The page's one question is the rise from 5%
  up; a headline on a 0.8-coverage interval is not an end-to-end example that works
  (example-notebooks.md, "A tutorial notebook is an end-to-end example that works").
- Drop dose 5 and re-declare 10-30. Changes the business question and still covers only 0.925 at
  10% on the old engine.
- Jitter 1.2: halves the confounding visible in the naive table (first band below the second), and
  1.0 already brings the band to nominal.

What the redraw loses: on seed 2 no pair falls below the floor (the narrowest is 30% at h = 5, Kish
68.1), so the low-support flag no longer prints. That flag fires on 20-26% of redrawn draws at 30%,
so the page reads it as a rule (the floor and what a flagged pair means, in one sentence) without
a printed example. The thin-overlap lesson moves to Go deeper (step 7) with the probe's numbers,
which teaches the stronger point: the overlap check reads a fitted model and can miss thin overlap.

## Findings and decisions

| id | re-check at `e671bb7c` | decision |
| --- | --- | --- |
| S1 | holds: `src/cleverly/dose_response.py` default `nodes_per_piece=8`; page passes 8 and says "default 4" | drop the argument and its comment; cut the `declare-reading` sentence to the fact that the fit averages over fixed points across the range (step 2) |
| S2 | partly stale: the page now says three of six npcausal rows passed. Main reads 5/6 pass, one red under `reporting` (`validation-grid.md:91`, `dose-response-npcausal.md` "Results of the declared run") | rewrite without copying verdicts: it checks target recovery against npcausal on a straight-line curve; link its results (step 8) |
| S3, P1 | hold: `refute` is a heading plus one sentence of refusal | delete the cell; one sentence in `interpret` that no refutation or missing-confounder check runs on this curve yet, linking the reference's "Assessing the curve" (it names X82 part K and X66 part (l)) (step 6) |
| S4 | holds on the old draw; moot after the redraw (wide window not wider at 25% on 99.5% of redrawn draws) | the `compare-reading` 25% paragraph is rewritten from the new outputs; no causal claim a Kish count does not size |
| S5, U1 | holds: no `validate()` | new `assessment` cell under the renamed heading "Check the fit": prints `result.validate().summary()`, then the outcome model's out-of-fold AUC and calibration slope from `result.diagnostics.nuisance_models().to_frame()`. Reading: equations solved, overlap line, outcome-model line read out of fold; the discount model has no such check, and every check reads the fitted models (step 4) |
| S6 | stamp already 0.2.8 | re-execute once after all edits |
| U2 | influence-curve Kish does not track the error here: pointwise coverage at doses 15-25 is 0.99 below IC Kish 10 and 0.95 above 100 (old engine, `summary.log`); at dose 5 it misses the thin tail | do not print it on the main path (it would be read as a reliability gauge it is not). The Go deeper lesson (step 7) says the two fitted gauges did not see the 5% problem and links X95 part (a) |
| U3 | holds (`warn_sparse_influence` only at `longitudinal/estimator.py:6681`) | X95 part (a) owns the warning. Add one sentence to the X95 (a) roadmap text recording this page's probe: a dose whose fitted Kish sizes are high but whose true overlap is thin under-covers (step 9) |
| U4 | holds: no `contrast` on `DoseResponseResult` (X95 part (d) open) | `interpret`: the rise in points carries no interval of its own; the band comparison is the supported statement; link X95 part (d) |
| U5 | optional | omit: the page's question is answered, and a strata refit adds ~13 s and main-path words |
| U6 | optional | omit, with U2 |
| P2 | done on main (CausalStudy route) | add the protocol print the guide requires: `print("\n".join(protocol.summary_lines()))` in `study`; callback `assert_protocol_recorded(NOTEBOOK, "study", protocol, result)` |
| P3 | holds: no row for the curve in the sensitivity table | add the row to `docs/development/example-notebooks.md`: "kernel-smoothed dose-response curve: none runs; read `result.validate()`; name the refusal in one sentence" (step 9) |
| A1 | fixed on main | none |
| A2, A3 | other pages, other rows | none |

## Steps

1. Branch `claude/project-thread-9kjbo4` from main `e671bb7c` (done). Commit the probe directory
   (scripts, csv, logs).
2. `data`: jitter `scale=0.8` -> `1.0`; comment unchanged in meaning. `declare`: drop
   `nodes_per_piece=8`. Re-execute and rewrite `title`, `data-reading` (truth unchanged),
   `association-reading` (new naive numbers: the 30-40% band renews least), `declare-reading`.
3. `study`: add the protocol print; one sentence in `study-reading` that the first block is the
   study description stored with the result.
4. Rename `support-heading` to "Check the fit"; insert `assessment` (code) before `support`:
   `validate().summary()` and the outcome model's AUC and calibration slope. Rewrite
   `support-reading` from the new outputs (no flagged pair on this draw; the floor rule in one
   sentence; the label column). Remove the "which is why its interval is wider" sentence.
5. Rewrite `estimate-reading`, `plot-reading`, `compare-reading` from the new outputs. The fit's
   warning loop stays (prints nothing if no warning; the reading then says no warning was raised).
6. Delete `refute`. `interpret`: the rise in points with the band as the supported statement and
   no interval for the difference (X95 (d)); one refusal sentence (S3); keep the one-draw sentence.
7. Go deeper, new lesson after `method-evidence`, heading "When overlap is thinner than the model
   shows": prose only, quoting the probe (old engine: 5% intervals cover 0.82 and 0.76, band 0.835;
   true SE about three times the reported one; fitted Kish sizes high; a correct outcome model or
   more bins did not help; the page's engine was redrawn for this reason, and even so the 5% interval
   at bandwidth 5 covers 0.895). Every decimal in `UNPRINTED_DECIMALS` with its probe source and
   asserted in `check` against `summary.log` / `summary-jitter1.log` / `oracle.log`.
8. `method-evidence`: npcausal sentence per S2; one gap sentence (the study used its own law and
   spline models; this page's boosted outcome model and engine are checked only by the page's own
   probe, which is not a validation study).
9. `docs/development/example-notebooks.md` sensitivity row (P3); `docs/roadmap.md` X95 (a) one
   sentence (U3); `docs/examples/index.md` failure-mode cell for the page (the flag sentence becomes
   the fitted-overlap lesson).
10. Callback `tests/unit/tutorial_semantics/dose_response.py`: new seeded relations (every
    interval and band covers; no pair below the floor; band separates 5% from 20% at both
    bandwidths; wide narrower than narrow at 15% and 25%; labels all `supported`, band
    `supported`; validate statuses; quadrature shift below 0.05; protocol recorded); naive check
    relaxed to "the 30-40% band renews least while the true curve rises"; probe decimals; keep
    `HARDWARE_SENSITIVE_CELLS` for `estimate`, `compare`, `support`, add `assessment`.
11. Word budget, `ruff format`/`check`, execute, `--check`, prose ledger, targeted runtime and link
    tests, `nox -s docs`, `python -m tests.docs_impact`. Reader review (the page is substantially
    rewritten).

## Open questions

1. Redraw the engine (recommended, above) or keep it and name the under-coverage? Recommend redraw.
2. Report the thin-overlap finding beyond the roadmap sentence? Recommend telling the coordinator
   at merge so the X95 owner sees it; no new row (X95 (a) already holds the diagnostic).

## Rev 2 (after the Opus plan review, 2026-11-26)

The review asked for a flexible discount-model arm before deciding. New committed probes:
`cause.py flexible_density` (boosted hazard classifier, depth 3, so the covariate effect can differ
by bin), `summarize_cause.py` -> `cause-summary.log` (all arms on 160 paired seeds), and
`oracle_onestep.py` -> `oracle_onestep.log`, `oracle_onestep-jitter1.log` (the one-step estimate
from the true outcome regression and true density, 2,000 draws, no fitted model).

| arm (dose 5, h = 2.5 / 5) | coverage | SE ratio |
| --- | --- | --- |
| page | 0.819 / 0.762 | 0.69 / 0.60 |
| correct outcome model | 0.819 / 0.762 | 0.67 / 0.60 |
| 24 bins | 0.806 / 0.762 | 0.67 / 0.59 |
| flexible discount model | 0.881 / 0.800 | 0.78 / 0.67 |
| true nuisances, no fit, old engine | 0.934 / 0.932 | 0.81 / 0.81 |
| true nuisances, no fit, redrawn engine | 0.953 / 0.949 | 0.98 / 0.96 |

Reading: with the true nuisances the old engine's 5% intervals still run short (SE ratio 0.81), so
at n = 4,000 the influence curve's heavy tail is pre-asymptotic there; fitting the discount model
then removes more of the rare large weights. A flexible discount model helps a little and does not
restore coverage. Bias at dose 5 is about 0.001 in every arm, so this is variance under-estimation,
not boundary-kernel or quadrature bias, and the interior pair (h = 2.5, window 2.5-7.5) under-covers
too. Criterion for the redraw: with a Gaussian score, the influence curve's second moment at a low
dose behaves like E exp(m(W)^2 / s^2)-type terms, which have a thin margin when Var m(W) = 0.265 is
close to s^2 / 2 (0.32 at s = 0.8) and a comfortable one at s = 1.0 (0.5). The redraw is a
positivity decision, and the old engine's failure stays on the page in the Go deeper lesson.

Changes to the plan:
- Direction: the thin cell is low-usage, newer subscribers at low discounts (the engine gives
  them more off). Fixed above and in the lesson.
- No oracle multiplier on the page. Quote the old engine's coverage (0.82, 0.76) and its SE ratios
  from `summary.log` / `cause-summary.log`, and the true-nuisance check, as the lesson's evidence.
  Drop the "jitter 1.2" number (no committed source).
- Truth: the page's population for the true curve rises from 100,000 to 1,000,000 rows, so the
  truth's Monte Carlo error (about 0.0006) is small against the margins it is read at. On seed 2 the
  20% intervals end at about the true value; the reading quotes the numbers, calls the near-miss
  sampling variation (the redrawn sweep covers 0.94-0.95 at dose 20), and the callback asserts the
  band covers and does not assert pointwise cover at 20%.
- Main path: one sentence where the 5% estimate is read that this interval runs somewhat short in
  the page's repeated draws (0.895 at bandwidth 5), pointing to Go deeper. The `weights` cell adds
  dose 5 (cut at 2, no margin) and its reading links the two lessons.
- Word plan: refute (-34), assessment cell reading (+80), protocol sentence (+20), 5% caveat
  (+30), interpret rise caveat (+25); trims if over 2,000: the second paragraph of `plan` (window
  explanation duplicated in `estimate-heading`), the `estimate-heading` settings list wording.
- `docs/technical-reference/index.md:57` and `scope.md` still say three of six npcausal rows red:
  fix the index line in this PR (a reference page the change touches through the method-evidence
  link); scope.md is the row owner's.
- The callback parses probe logs numerically.

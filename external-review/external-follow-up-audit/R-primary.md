# External follow-up audit findings

- Auditor: Codex, R primary slice
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none
- Machine: source inspection only. GCP environment records pending
- Time spent: first drafting checkpoint, R

## Summary

This is a preparation ledger. No new execution verdicts are implied. Retain R.md and
R-continuation.md as earlier checkpoints. No library changes and no registered reruns.
The two fixed-input scripts print expected and observed values, refusals and warnings.
Run on GCP from this audit directory in the pinned environment with native threads set
to one. Use `python -B probes/R/primary_data.py` and
`python -B probes/R/primary_policy.py quick map shift`. The latter accepts separate
arguments for three independent batches. The 40-bin density fits in map and shift may
be slow. Keep each batch separate for execution limits. See
[the declaration](briefs/R-primary-sampling.md) for a separate proposed MC study,
pending design review before even the pilot. Its original laws use fresh data and seeds.

## Findings

No new result confirmed. Inspect the negative and larger shifts of X156-F8 against
`src/cleverly/_support.py:4283-4338,4449-4466` and
`src/cleverly/_support_rows.py:719-747,3281-3308`. The latter records map kind
and a study at +0.5 and +1.0. Determine whether unsupported magnitudes retain this row.

## Regression of earlier fixes

All entries below are pending execution or drafting. In the table, data refers to
[primary_data.py](probes/R/primary_data.py), policy to
[primary_policy.py](probes/R/primary_policy.py), and MC to
[primary_sampling.py](probes/R/primary_sampling.py). Reconstruction means an original
script was missing in this plans tree and the report specifies its witness. The X147 and
X156 originals are under library-audit-2026-12-06/evidence/X147/probes and
evidence/X182/X156-repros and X156-F6 respectively. The retained X146 g-formula script
is evidence/X166/X146-F9-repro.py. MC references are in the declaration.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X146-F1 | data pipeline, reconstructed named transformer vs indices on plain, weighted and clustered designs | wrapped in grid search | — |
| X146-F2 | data learners, reconstructed labels 1/2 and text, compare loss, weights and probabilities with 0/1 | labels 1/3, swapped-column control | — |
| X146-F3 | data learners, reconstructed single and 1% NaNs vs clean design | infinity | — |
| X146-F8 | data gformula, retained zero-weight third level, also reconstructed two-atom density and public Shift | reverse outcomes, change upper atom, compare both class correlations | — |
| X146-F9 | data gformula, untasked vs explicit classification | positive weights in all three levels | — |
| X147-F1 | data duplicates, p10 twins vs empty | second adjuster retained vs dropped twin | — |
| X147-F2 | data ctmle, p11 RR, OR and EY through plan and fit vs explicit target | single EY0, EY1 and mismatch control | — |
| X147-F3 | data clusters, p20 null shares vs clean | nullable integer and p25 longitudinal and arrays | — |
| X149-F1 | data bands, reconstructed 60×40 fit, no codes vs correct and row-draw mutation | median bands and incorrect cluster counts | — |
| X150-F8 | undrafted, R1 CatBoost four jobs | compare worker counts with process-tree PSS | — |
| X151-F1 | MC giant90 | giant70, equal | — |
| X151-F2 | undrafted, rows/X151/probes/p09_replicate_type_mismatch.py | cross-fitting and changed PSUs | — |
| X151-F4 | MC mix6att | att6 | — |
| X151-F5 | MC mix6 | mix6no and mix30, known open | — |
| X151-F6 | MC ct40 | ct100 | — |
| X151-F11 | preceding R-continuation.md has independent retention checks, exact review-probes/keep.py still pending | retention checks at 16 PSUs already in R-continuation | — |
| X151-F12 | undrafted, rows/X151/review-probes/tpw.py | change splitting, use constant-weight control | — |
| X151-F15 | MC att6 | att15 | — |
| X151-F16 | MC tail10 | tail15 | — |
| X151-F17 | MC rare | rare20 | — |
| X151-F18 | MC scale and scaleno | known true g, known open | — |
| X152-F1 | undrafted, complete natural course zero fitted vs planned | weighted empirical mean | — |
| X152-F2 | R.md earlier complete-outcome recoding, missing-outcome original pending | weighted and wider offsets already in R.md | — |
| X152-F4 | undrafted, empty respondent arm | within stratum and positive-weight rows only | — |
| X153-F1 | undrafted, greedy candidate cache | in sample and cross-fitted | — |
| X153-F2 | undrafted, wide greedy cost warning | supplied learner vs library defaults | — |
| X153-F8 | undrafted, retained path bytes | ordered vs greedy | — |
| X154-F1 | undrafted, adaptive dictionary width at 10k × 100 | numeric-only contrast | — |
| X154-F2 | undrafted, active-set solver | width ladder needed | — |
| X154-F6 | undrafted, integer outcome classifier | pipeline classifier | — |
| X155-F1 | undrafted, longitudinal default Riesz dictionary | regimen contrast vs mean | — |
| X155-F2 | undrafted, declared cosine tensor | vary tensor width | — |
| X155-F4 | undrafted, direct penalty, tuning, declared sieve | compare point and regimen | — |
| X155-F5 | undrafted, categorical levels retained per fold | change binary width | — |
| X156-F1 | policy quick, p02 C01 and C02 vs legitimate pair | single Scale | — |
| X156-F6 | policy quick, bounded vs binary, correct and dead ratio | pipeline classifier | — |
| X156-F8 | policy map and shift, p08, all seven primary maps, +0.5 controls only | three folds at +0.5, −0.5 and +3 | — |

## Coverage

The first packet contains fixed-input checks for twelve IDs and a proposed MC
replay for eight. The other seventeen lack a complete new probe. No full-suite or local
runs. Next fixed-input batch should take X151-F2/F11/F12 and X152, then X154-F6
and X155-F4. Scale cases need budgeted separate commands and pilots.

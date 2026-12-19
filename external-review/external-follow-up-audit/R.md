# External follow-up audit findings

- Auditor: Codex, Astra 6.3 high
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: 0.2.11 in A. All other probes used the pinned 0.2.11 source.
- Machine: Windows 11 build 26300, 10 cores / 16 logical processors, 31.7 GiB RAM. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0, CatBoost 1.2.10, LightGBM 4.7.0, PyArrow 26.0.1, polars 2.2.0, matplotlib 3.11.2. Native BLAS, MKL and OpenMP threads set to 1.
- Time spent: shared session, see consolidated report; workstreams run: R

## Summary

Across the 115 prior blockers and majors, 686 targeted pytest cases passed. The test-to-topic index links them to 85 IDs. The other 30 have no completed test in this index. Each ID is shown below, including the ones without evidence. These counts describe partial regression coverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |


## Confidence scorecard

| family or tool | high-stakes ready? (yes / with stated caveats / no) | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Earlier fixes | no | incomplete regression coverage | see per-ID ledger | no large scale replay | G-002 variant |

## Findings

No additional defect established in this slice.

## Scale-envelope table

No independent timing conclusion. See H1 and H2.

## Support-label scope table

See [workstream D](D.md).

## Journey reports

See B1 through B6.

## Regression of earlier fixes

Across the 115 prior blockers and majors, 686 targeted pytest cases passed. The test-to-topic index links them to 85 IDs. The other 30 have no completed test in this index. Each ID is shown below, including the ones without evidence. These counts describe partial regression coverage.

R uses the original finding ID as the unit of accounting. [First batch](runs/R/witnesses.tsv), [continuation](runs/R/remaining.tsv), [additional cases](runs/R/focused.tsv) and [final selections](runs/R/tail.tsv) list the exact test selectors and outcomes. Each result can concern more than one ID. File-level associations include neighboring cases and measure test activity only. They do not establish that the historical scripts ran or all variants passed.

From the plans root, use `python -B external-review/external-follow-up-audit/probes/R/replay.py ../efa-src`, then `--remaining` for the part after the continuous MSM file, and `python -B external-review/external-follow-up-audit/probes/R/focused.py ../efa-src` for the additional cases. The first batch stopped after the row-constant memory case in the continuous MSM tests. The continuation limits repeated parameter grids to two cases per test, the focused selection to one. The continuation stopped after the observed-law tests, with no result for the following g-formula cases. The command `python -B external-review/external-follow-up-audit/probes/R/tail.py ../efa-src` selects up to four distinct scenarios per later file plus reordering and narrow-bound witnesses. See the TSV records for exactly which cases completed. No registered study was rerun. In particular X151-F5/F18 have a different mechanism from E-001. The separate unused-column finding C-002 extends a prior **minor**, X147-F5, outside this table.

Run `python -B external-review/external-follow-up-audit/probes/R/variants.py` for two independent coding checks. [The signed direct effects](runs/R/variants.txt) were 0.3982 and −0.4072, exactly invariant at offsets 0, 1 and 10. Weighting by a baseline covariate preserved that invariance at 0.3914 and −0.4109. Swapping the held level changes sign in every case. A modifier named for a pair or triple interaction was refused. Changing the separator to a period allowed the noncolliding case. Other variant entries use the cases named in the TSV files.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X146-F1 | Related checks 18 passed, full replay unverified | Unverified | — |
| X146-F2 | Related checks 4 passed, full replay unverified | Unverified | — |
| X146-F3 | Related checks 18 passed, full replay unverified | Unverified | — |
| X146-F8 | Related checks 4 passed, full replay unverified | Unverified | — |
| X146-F9 | Unrun | Unverified | — |
| X147-F1 | Related checks 1 passed, full replay unverified | Unverified | — |
| X147-F2 | Related checks 4 passed, full replay unverified | Unverified | — |
| X147-F3 | Related checks 3 passed, full replay unverified | No in numeric NaN, nullable integer and polars null cases | — |
| X149-F1 | Related checks 7 passed, full replay unverified | Unverified | — |
| X150-F8 | Unrun | Unverified | — |
| X151-F1 | Unrun | Unverified | — |
| X151-F2 | Related checks 2 passed, full replay unverified | No with BRR mismatch and variance-collapse mutation | — |
| X151-F4 | Unrun | Unverified | — |
| X151-F5 | Known open per brief, no independent rerun | Unverified | — |
| X151-F6 | Unrun | Unverified | — |
| X151-F11 | Unrun | Unverified | — |
| X151-F12 | Related checks 2 passed, full replay unverified | Unverified | — |
| X151-F15 | Related checks 1 passed, full replay unverified | Unverified | — |
| X151-F16 | Unrun | Unverified | — |
| X151-F17 | Unrun | Unverified | — |
| X151-F18 | Known open per brief, no independent rerun | Unverified | — |
| X152-F1 | Related checks 24 passed, full replay unverified | Unverified | — |
| X152-F2 | No, signed effects agree under 0/1 and 1/2 codes | No, weighted 1/2 and 10/11 levels | — |
| X152-F4 | Related checks 19 passed, full replay unverified | No in tested in-sample and cross-fitted cases | — |
| X153-F1 | Related checks 7 passed, full replay unverified | Unverified | — |
| X153-F2 | Related checks 7 passed, full replay unverified | Unverified | — |
| X153-F8 | Related checks 6 passed, full replay unverified | Unverified | — |
| X154-F1 | Unrun | Unverified | — |
| X154-F2 | Unrun | Unverified | — |
| X154-F6 | Related checks 1 passed, full replay unverified | Unverified | — |
| X155-F1 | Related checks 1 passed, full replay unverified | Unverified | — |
| X155-F2 | Related checks 2 passed, full replay unverified | No in point and regimen dictionary checks | — |
| X155-F4 | Related checks 2 passed, full replay unverified | Unverified | — |
| X155-F5 | Related checks 1 passed, full replay unverified | Unverified | — |
| X156-F1 | Related checks 4 passed, full replay unverified | Unverified | — |
| X156-F6 | Related checks 11 passed, full replay unverified | Unverified | — |
| X156-F8 | Related checks 19 passed, full replay unverified | Unverified | — |
| X157-F1 | Related checks 4 passed, full replay unverified | Unverified | — |
| X157-F2 | Related checks 4 passed, full replay unverified | No in checked string or boolean labels and missing-label refusal | — |
| X157-F3 | Related checks 21 passed, full replay unverified | Unverified | — |
| X157-F6 | Unrun | Unverified | — |
| X157-F7 | Unrun | Unverified | — |
| X157-F10 | Unrun | Unverified | — |
| X158-F1 | Unrun | Unverified | — |
| X158-F2 | Related checks 26 passed, full replay unverified | Unverified | — |
| X158-F6 | Related checks 18 passed, full replay unverified | Unverified | — |
| X158-F7 | Related checks 2 passed, full replay unverified | Unverified | — |
| X158-F8 | Related checks 2 passed, full replay unverified | Unverified | — |
| X158-F9 | Unrun | Unverified | — |
| X159-F1 | Related checks 1 passed, full replay unverified | Unverified | — |
| X159-F3 | Related checks 7 passed, full replay unverified | Unverified | — |
| X159-F4 | No, pairwise collision refused | No, also refuses a triple interaction collision | — |
| X159-F5 | Related checks 1 passed, full replay unverified | Unverified | — |
| X159-F6 | Related checks 1 passed, full replay unverified | Unverified | — |
| X160-F2 | Related checks 4 passed, full replay unverified | Unverified | — |
| X161-F1 | Related checks 2 passed, full replay unverified | No in two- and three-arm rule design checks | — |
| X161-F5 | Related checks 4 passed, full replay unverified | No in reversed-row replay, original order control succeeds | — |
| X162-F1 | Related checks 2 passed, full replay unverified | Unverified | — |
| X162-F2 | Related checks 12 passed, full replay unverified | Unverified | — |
| X162-F9 | Related checks 4 passed, full replay unverified | Unverified | — |
| X163-F1 | Related checks 24 passed, full replay unverified | Unverified | — |
| X163-F4 | Related checks 37 passed, full replay unverified | Unverified | — |
| X163-F6 | Related checks 37 passed, full replay unverified | Unverified | — |
| X163-F7 | Related checks 9 passed, full replay unverified | Unverified | — |
| X163-F8 | Related checks 8 passed, full replay unverified | No in classifier refusal checks including g-formula | — |
| X163-F9 | Related checks 26 passed, full replay unverified | Unverified | — |
| X163-F10 | Unrun | Unverified | — |
| X164-F1 | Related checks 6 passed, full replay unverified | Unverified | — |
| X164-F3 | Related checks 6 passed, full replay unverified | No in binding step-bound refit check | — |
| X164-F5 | Unrun | Unverified | — |
| X164-F6 | Unrun | Unverified | — |
| X165-F1 | Unrun | Unverified | — |
| X165-F2 | Related checks 2 passed, full replay unverified | Unverified | — |
| X165-F10 | Unrun | Unverified | — |
| X165-F11 | Related checks 12 passed, full replay unverified | Unverified | — |
| X166-F1 | Unrun | Unverified | — |
| X166-F8 | Related checks 1 passed, full replay unverified | Unverified | — |
| X166-F9 | Related checks 1 passed, full replay unverified | Unverified | — |
| X167-F1 | Unrun | Unverified | — |
| X168-F4 | Related checks 37 passed, full replay unverified | Unverified | — |
| X168-F5 | Unrun | Unverified | — |
| X168-F6 | Related checks 2 passed, full replay unverified | Unverified | — |
| X168-F7 | Related checks 1 passed, full replay unverified | Unverified | — |
| X169-F1 | Related checks 1 passed, full replay unverified | Unverified | — |
| X169-F2 | Related checks 1 passed, full replay unverified | Unverified | — |
| X170-F3 | Related checks 2 passed, full replay unverified | No in canonical and no-retention block checks | — |
| X170-F4 | Unrun | Unverified | — |
| X171-F5 | Unrun | Unverified | — |
| X171-F6 | Related checks 1 passed, full replay unverified | Unverified | — |
| X171-F8 | Related checks 1 passed, full replay unverified | Unverified | — |
| X172-F1 | Related checks 8 passed, full replay unverified | Unverified | — |
| X172-F2 | Related checks 6 passed, full replay unverified | Unverified | — |
| X172-F10 | No, the W-only control is refused | Yes, treatment alias produces a contradictory explanation | G-002 |
| X172-F11 | Related checks 5 passed, full replay unverified | Unverified | — |
| X173-F1 | Related checks 2 passed, full replay unverified | No in ten-draw and loose-band cases | — |
| X173-F5 | Related checks 4 passed, full replay unverified | Unverified | — |
| X175-F1 | Unrun | Unverified | — |
| X175-F2 | Related checks 1 passed, full replay unverified | Unverified | — |
| X176-F1 | Related checks 2 passed, full replay unverified | Unverified | — |
| X176-F2 | Related checks 1 passed, full replay unverified | Unverified | — |
| X176-F3 | Related checks 4 passed, full replay unverified | Unverified | — |
| X176-F4 | Related checks 4 passed, full replay unverified | Unverified | — |
| X177-F4 | Related checks 63 passed, full replay unverified | Unverified | — |
| X178-F1 | Related checks 28 passed, full replay unverified | Unverified | — |
| X178-F2 | Related checks 1 passed, full replay unverified | Unverified | — |
| X178-F3 | Related checks 4 passed, full replay unverified | Unverified | — |
| X179-F1 | Related checks 1 passed, full replay unverified | Unverified | — |
| X179-F4 | Unrun | Unverified | — |
| X179-F7 | Unrun | Unverified | — |
| X181-F4 | Related checks 101 passed, full replay unverified | Unverified | — |
| X182-F5 | Related checks 7 passed, full replay unverified | Unverified | — |
| X182-F7 | Related checks 5 passed, full replay unverified | Unverified | — |
| X182-F10 | Related checks 1 passed, full replay unverified | Unverified | — |
| X182-F13 | Related checks 32 passed, full replay unverified | Unverified | — |
| X182-F18 | Related checks 2 passed, full replay unverified | No in unequal-cluster and weight-mass checks | — |

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| R | Two close coding reproductions with positive controls, 686 targeted existing cases | Related tests mapped to 85 prior IDs | No exhaustive independent replay of every original case or variant. Large memory cells and repeated-sampling laws would need separate execution and review. |

## Areas that look sound

Recoding a controlled intermediate preserved the result even with weights. Basis collisions were refused for second- and third-order interactions.

## Open questions

None specific to this slice.

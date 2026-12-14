# Reading of the regenerated few-cluster confirmation (RUN 9029c60e)

The verdict "not confirmed" is the good outcome: the study confirms a defect only when a gating
cell fails, and none does. All 112 gating cells read adequate, against 98 adequate and 14
inconclusive in the original X54 run (`rows/X54/diag/l-confirm`). The lost fits are the same 26 as
in the original run.

`run.log`'s "defect rows 670755 (max sandwich gap 0.775)" is a diagnostic, not a gate:
`verdict()` reads only failing cells. The study's independent cluster sandwich
(`cluster_sandwich_se`) predates F1 and F5, so it no longer equals the package SE, which now
carries the effective-cluster df and, on sparse arms, the F5 leverage multiplier. No rerun.

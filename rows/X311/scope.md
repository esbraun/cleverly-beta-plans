# X311 Label the band of a targeting curve

S3 · found by the plan review of audit batch A (finding 2 of the X204 plan review, archived at 6ff688fa8) · fix

## Evidence

`TargetingCurve` prints `band_lower` and `band_upper` on every row beside a `status` that describes
the row alone (`src/cleverly/targeting_curves.py:1602-1650` at cleverly-tmle 4b1b2f40b). The band is
one sup-t statistic over the whole grid (`:1695-1712`). On the summary fixture's law at n = 1,000,
the share 0.1 reads `experimental` and the shares 0.2 to 0.9 read `supported` with an empty reason,
beside finite limits of that same band. Nothing in the table says what the band's evidence is.

## First step

Read what the targeting-curve study measured for the band, and decide the rule for its label. This
is a new label rule, so the row cannot join a batch.

## Acceptance criteria

- The table, summary and plot state the band's own label and reason, under the column names of
  `band_columns` in `cleverly.inference.multiplier` (prefix `band`).
- A curve with one experimental share gives the band the label its evidence supports.
- No limit changes.

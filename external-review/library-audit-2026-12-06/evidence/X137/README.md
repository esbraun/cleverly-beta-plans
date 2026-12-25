# X137 evidence kept after the row closed

Row X137 (longitudinal history designs, pooled stacks, the sequential baselines, panel ingestion
and the hazard walk) merged in cleverly-tmle #1026, #1097, #1130, #1140, #1143 and #1319. These
files outlive the row because findings X157-F6, X163-F9, X163-F10, X164-F6, X165-F11 and X168-F5
and other rows' evidence still cite them.

- `audit-evidence-<ID>.md`: what each feeding audit row measured on the longitudinal routes, with
  `x157-evidence/` and `X163-scale/` behind two of them.
- `evidence.md`, `evidence-2bc.md`, `f9/`: the audit parts' ladders and guard rechecks.
- `evidence-remaining.md`: the last part (#1319), its acceptance table and study equivalence. The
  script and records are in the row's folder at the commit that the
  [closed-rows archive](../../../../archive) names.

Residuals, none planned. At 100,000 units x 100 columns x 5 nodes, one BLAS thread, sequential
g-computation and IPW still take about 37 s and 40 s. The hazard walk's time still grows with a
power of the number of nodes between 3 and 4.

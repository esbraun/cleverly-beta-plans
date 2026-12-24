# X315 independent design repeat

Queue as is for sizing only subject to final source pins, implementation clearance
and coordinator assignment. Zero blockers or should-fixes on 313156dc4c8..c7f6f61e36b.
Static repeat. No fits, simulations or study keys opened.

- All nine laws retain sample sizes, seeds, paired versions, controls and
  400 draws each. No stochastic pilot gate was added.
- Laws 11–15 retain 20 planned forced checks each. A later discrepancy
  triggers one same-sample diagnostic. Nonfinite fits preserve the original
  failure. Stopped summaries separate prefix, diagnostic and full baseline
  denominators.
- Forecasting rebuilds the pilot summary and rejects stops or mismatches.
  Ambiguous precision screens and bootstrap reversals suppress selection.
  Discordance sensitivity retains the smaller calibration product.

Both library pins in the brief were updated in 0a9ada6b2585. The separate
[implementation repeat](pilot-implementation-repeat2.md) passed.
X313 is pending at b10cc1be853. The sparse and cluster study source files
are unchanged there since fb2d39d7d9ed. Use the active studies and the
reviewed independent clustered reading. Recheck any later integration.
Acceptance remains unauthorized.

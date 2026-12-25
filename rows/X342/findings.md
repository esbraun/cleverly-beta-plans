# X342: scopes wider than their studies

Found by X330 part B at cleverly-tmle `36e56a91`. `tests/unit/test_support_scope_sources.py` pins each pair in `KNOWN`, so a
change to a scope or to a study must update it. The effects were read off fits, except for `T31`, which was read off the code.

| row | scope | the registry states | the study measured | effect on a fitted result |
| --- | --- | --- | --- | --- |
| `G08.in_sample` | `t` band | static and stochastic plans | static plans | a `t` band over stochastic plans reads `supported` |
| `G08.cross_fitted` | `t` band | static and stochastic plans | static plans | none today: the row declares no level of the stochastic plan, so the member check makes the band `experimental` |
| `C11.binary` | derived ratios | families P1, P2 and P4 | P1 and P2 | the risk ratio and the odds ratio of a fit that also holds P4 read `supported` |
| `T31` | bootstrap | P1 to P3 | P1 | none: `cleverly.inference.results` restricts the printed interval (`_ATE_ONLY_PERCENTILE_ROWS`) |
| `T12` | clustered design | 3 columns on 40 clusters | 3 columns on 80 | the difference and the risk ratio read `supported` at 50 to 78 clusters when treatment varies within clusters. With 80 in the registry the difference reads `experimental`. The registry comment argues for the pair |

Not in scope:

- The nine-tilt band of `G33.cross_fitted`, which X157-F3 decided.
- Passing cells that no row licenses: the band cells of `T08`, `D10.outcome`, `D10.outcome_treatment`, `D10.three_arm` and `T15`,
  and the percentile level of `G05.in_sample`. These labels are narrower than their studies, which misleads nobody. A row that
  widens one of them can cite its cell.
- Two separate bands of `T26.binary`, over P1 and P2 and over P1 and P4, together state its families. No band held all three.

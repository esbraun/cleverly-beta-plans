# X315 sizing calculation review

Independent review at library a3fdd2967c6, plans 47abbbcb4804. Queue after
fixes. No blockers and two should-fixes. Static review of Clopper–Pearson
bounds, paired probability decomposition, signed-loss cutoff, finite bootstrap
integration, execution charges and search pruning. No outcomes inspected.

| Finding | Resolution | Evidence |
| --- | --- | --- |
| forecast_search.py:140–142 reports only the ordinary product for discordance. With .97 and .96 calibration products and .93 remaining, the two results straddle .90. | Apply the minimum across ordinary and finite bootstrap products in the same joint calculation as the main search. | 313156dc4c8 and a fixture with different products. |
| forecast.py:191–208 can treat an upper screen just inside the numerical margin as failure and pick a fallback. A bootstrap reversal also left a selection. | Require clear failure below the margin and unambiguous alternative feasibility. Stop unresolved on ambiguity or reversal. | fbbda62f121 and reduced-grid family, switch and extension tests. |

The executor reports 20 deterministic sizing tests passed after fixes. Neither
change alters the design or opens the acceptance stream.

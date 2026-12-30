# X393: is a converged full fit with held refits sound? Declared 2026-12-30

Written after the review of cleverly-tmle PR 1375 showed the case at 150 seeds from 46000, and before the draws of `bound.py`.

- Law D of [declared-small.md](declared-small.md), 12 rows per cluster, 8 or 20 clusters, true risk of the arm .05, .08, .10 or .15, node bound .03. 600 samples per cell, seeds from 60000. Each sample is also fitted without the bound.
- Groups by the bounded fit: *silent* (full fit converged, at least one open refit), *clean* (full fit and all refits converged), *full open*.
- Per group and for all samples: coverage of the bounded and the unbounded interval, median ratio of the two standard errors, largest difference of the two estimates.
- **Reading.** In a silent sample the two full fits give the same estimate, so a shorter interval there comes from the refits alone. The refits are the cause if coverage in the silent group is more than .03 below the unbounded fit's on the same samples while the clean group is within .03.
- **For a rule.** The older draws of capped walks and of the fixed `submodel_alpha` are read the same way: silent samples, standard error over the default's.

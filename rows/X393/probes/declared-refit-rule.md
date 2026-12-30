# X393: the narrow rule, declared 2026-12-30 before its draws

**Rule.** Under `cluster_variance="jackknife"` and `replicate_variance="refit"`, a refit in which a declared node bound excludes the data of a node (`failure="bound_excludes_data"`, or a cell in `HazardFit.bound_excludes_data`) counts as a failed refit for each estimate that reads the node. Nothing else changes, and no full fit gets a new status.

**Known before.** [excluded.py](excluded.py) gave a node with excluded data the withheld status in every fit. Under the jackknife it took 124, 33 and 72 intervals of the arm that cover .782, .242 and .333. With the influence curve and independent rows it took 99 and 31 intervals that cover 1.000. So a full fit keeps its status.

**Laws.** Law D at 8 and 20 clusters, true risk .05, .08, .10, .15, seeds from 90000, 200 samples a cell. A hazard fit with two nodes: hazard .2 at the first, law D's risk at the second, node bound .03 there.

**Reading, for the arm that reads the bounded node.** The rule stands if every group it takes with at least 40 intervals covers at least .03 below .95, or below the unbounded fit on the same samples, and the kept intervals cover at least .92. It takes nothing from the other arm and nothing at risk .15 beyond 5%. The contrast is reported and not judged.

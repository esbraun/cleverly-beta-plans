from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20")


def edit(rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


r = "docs/roadmap.md"
s = (root / r).read_text(encoding="utf-8")
start = s.index("| `X20-bootstrap` |")
stop = s.index("\n", start)
row = (
    "| `X20-bootstrap` | the `interval_calibration` cells `boot_ey_crossfit__correctly_specified`, "
    "`boot_ate_crossfit__correctly_specified` and `boot_ate_clustered__correctly_specified` of "
    "`full-refit-bootstrap-and-derived-contrasts` | the declared rule 3 keeps the "
    "`end_of_study/cross_fit` and `end_of_study/cluster` kinds out of `LICENSED_BOOTSTRAP_DESIGNS`, "
    "so their bootstrap prints as a diagnostic. A diagnostic reading, not a registered result: on "
    "this cell the cross-fitted estimator is heavy-tailed. Its 4,000 committed estimates have "
    "excess kurtosis 6.7, and about 5% of them lie at the probability boundary, because "
    "`g_bounds=(1e-8, 1)` with saturated cell means leaves sparse training cells unbounded. A "
    "bootstrap resample holds about 63% unique units, so more replicates reach the boundary and the "
    "replicate spread exceeds the sampling spread (SE ratios 1.23 and 1.27). A probe that kept each "
    "unit's copies in one fold raised the SE ratio to about 1.65, so the split of copies across "
    "folds is not the cause. The cluster contrast covers 0.924 with a calibrated SE ratio (0.977), "
    "a finite-sample shortfall of the percentile interval at 60 clusters. The owner closes when a "
    "re-declared cell for the kind, with its law, size, nuisance bounds or resampling scheme "
    "declared before its run, passes a registered cell |"
)
s = s[:start] + row + s[stop:]
old = (
    "`tests/unit/test_band_shortfall_reading.py` rebuilds each reading from the committed rows. Like\n"
    "the `RM18-` owners, they are standing records of a reading. They do not gate the beta release.\n"
)
assert s.count(old) == 1
s = s.replace(
    old,
    old
    + "\nThe `X20-bootstrap` owner holds the bootstrap kinds that stay diagnostic. It does not gate the\n"
    "beta release either.\n",
)
s = s.replace("the main grid.\n\n\n### X18.", "the main grid.\n\n### X18.")
(root / r).write_text(s, encoding="utf-8", newline="\n")

page = "docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md"
edit(
    page,
    """Three cells are red, and rule 3 applies to each. The two cross-fitted end-of-study cells
over-cover, with SE ratios near 1.25. Two copies of one unit can fall in different folds of a
replicate, which the bootstrap contract states, and the replicates then spread wider than the
estimator. The cluster contrast covers 0.924, with a 99% interval below the band, while the
cluster mean passes. So `end_of_study/cross_fit` and `end_of_study/cluster` stay diagnostic,
and the roadmap owner `X20-bootstrap` holds the three cells.
""",
    """Three cells are red, and rule 3 applies to each. The two cross-fitted end-of-study cells
over-cover, with SE ratios near 1.25. The cluster contrast covers 0.924, with a 99% interval below
the band, while the cluster mean passes. So `end_of_study/cross_fit` and `end_of_study/cluster`
stay diagnostic, and the roadmap owner `X20-bootstrap` holds the three cells.

A diagnostic reading, which is not a registered result, explains the cross-fitted cells. On this
cell the cross-fitted estimator is heavy-tailed. Its 4,000 committed estimates have excess kurtosis
6.7, against 0.1 in sample. About 5% of them lie at the probability boundary, because
`g_bounds=(1e-8, 1)` with saturated cell means leaves sparse training cells unbounded. A bootstrap
resample holds about 63% unique units, so more replicates reach the boundary, and the replicate
spread exceeds the sampling spread. A probe that kept each unit's copies in one fold raised the SE
ratio to about 1.65, so the split of copies across folds is not the cause. The cluster contrast has
a calibrated SE ratio of 0.977, so its shortfall reads as a finite-sample limit of the percentile
interval at 60 clusters.
""",
)
print("ok")

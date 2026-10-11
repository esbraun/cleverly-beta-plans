from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20")
page = root / "docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md"
s = page.read_text(encoding="utf-8")
src = (root / "docs/technical-reference/method-evidence/omitted-variable-bound-standard-error.md").read_text(encoding="utf-8")
a = src.index("| quantity | value | source |")
b = src.index("| `margin:root_n_slope`")
b = src.index("\n", b) + 1
table = src[a:b]
table = table.replace("bound-end tests against truth", "primary ratio tests against truth")
P = "properties[interval_calibration/{}]:{}"
extra = [
    (P.format("boot_ey_crossfit__correctly_specified", "se_ratio"), "SE ratio, cross-fitted bootstrap of the always mean"),
    (P.format("boot_ate_crossfit__correctly_specified", "se_ratio"), "SE ratio, cross-fitted bootstrap of the contrast"),
    (P.format("boot_ate_crossfit__correctly_specified", "coverage"), "coverage, cross-fitted bootstrap of the contrast"),
    (P.format("boot_ate_clustered__correctly_specified", "coverage"), "coverage, cluster bootstrap of the contrast"),
    (P.format("boot_ate_clustered__correctly_specified", "coverage_ci_lower"), "its 99% lower endpoint"),
    (P.format("boot_risk4_survival__correctly_specified", "bootstrap_failed_fraction"), "mean failed share of bootstrap replicates, survival"),
    (P.format("boot_ate_point_tmle__correctly_specified", "coverage"), "coverage, point-treatment bootstrap of the ATE"),
]
rows = "".join(f"| `{q}` | 0 | {source} |\n" for q, source in extra)
section = (
    "## Result\n\n"
    "Every ratio and RMST cell passed, and every shrunken control fell below the band. The\n"
    "in-sample end-of-study, in-sample survival and point-treatment bootstrap cells passed. So\n"
    "`end_of_study/in_sample` and `survival/in_sample` enter `LICENSED_BOOTSTRAP_DESIGNS`, and\n"
    "`POINT_BOOTSTRAP_INFERENTIAL` stays `True`.\n\n"
    "Three cells are red, and rule 3 applies to each. The two cross-fitted end-of-study cells\n"
    "over-cover, with SE ratios near 1.25. Two copies of one unit can fall in different folds of a\n"
    "replicate, which the bootstrap contract states, and the replicates then spread wider than the\n"
    "estimator. The cluster contrast covers 0.924, with a 99% interval below the band, while the\n"
    "cluster mean passes. So `end_of_study/cross_fit` and `end_of_study/cluster` stay diagnostic,\n"
    "and the roadmap owner `X20-bootstrap` holds the three cells.\n\n"
    "## Measured values\n\n"
    "Names beginning `margin:` are thresholds declared before the run. Everything else is measured\n"
    "from the committed results and checked at the precision printed.\n\n"
    + table
    + rows
    + "\n"
)
assert s.count("## Limits\n") == 1
s = s.replace("## Limits\n", section + "## Limits\n")
page.write_text(s, encoding="utf-8", newline="\n")
print("ok")

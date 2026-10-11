from pathlib import Path

p = Path("docs/technical-reference/natural-extension-verdicts.md")
s = p.read_text(encoding="utf-8")
lines = s.split("\n")
i = next(k for k, line in enumerate(lines) if line.startswith("| (g) clustered intervals"))
lines[i] = (
    "| (g) clustered intervals at unequal cluster sizes, and at fewer than 40 clusters | none; the "
    "`unequal_cluster_plugin` status is deleted, and `few_cluster_plugin` applies below 4 clusters "
    "only | Wang, Park, Small and Li (2024), Assumption 1(b) and Theorem 4(b). Nugent et al. "
    "(2024), Section 2.2, for the $t$ reference with $J-2$ degrees of freedom | a cluster as the "
    "unit, with the cluster size a bounded random cluster attribute, and the delta method for the "
    "ratio of cluster sums. The $t$ reference adds no limit theorem | Wang et al. (2024), Remark 3, "
    "recommend machine learning at about 100 clusters and parsimonious parametric models at about "
    "20. That is a finite-sample warning. The registered few-cluster evidence uses parametric "
    "nuisance learners only | shipped. Two refinements of the contract: a derived estimate takes "
    "the smallest degrees of freedom of its inputs, and `plugin_interval` follows the reference of "
    "`ci` on an inferential fit and stays normal on a `few_cluster_plugin` fit. The fold-evaluated "
    "cluster variance is centered within each fold, and each validation fold needs 2 clusters | "
    "[clusters](inference.md#clusters) |"
)
s = "\n".join(lines)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")

from pathlib import Path

p = Path("docs/roadmap.md")
s = p.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)


lines = s.split("\n")
lines = [line for line in lines if not line.startswith("| 1.5 | Clustered intervals at unequal cluster sizes")]
s = "\n".join(lines)
sub(
    "| 1.6 | Cross-fitted clustered longitudinal TMLE | [published support; cluster-as-unit extension](technical-reference/natural-extension-verdicts.md) | X24 |",
    "| 1.6 | Cross-fitted clustered longitudinal TMLE | [published support; cluster-as-unit extension](technical-reference/natural-extension-verdicts.md) | shipped [clustered intervals](technical-reference/inference.md#clusters) |",
)
sub(
    "whole-cluster outer folds for cross-fitted point-treatment TMLE and DR-TMLE only. A cross-fitted fit at unequal cluster sizes, in rows or in weight mass, overall or within a reported stratum, takes the `unequal_cluster_plugin` status. A fit with fewer than 40 positive-mass clusters, in total or in one reported stratum, takes `few_cluster_plugin`. Neither reports an interval. The point-treatment boundaries moved to [X24](#x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters), and the longitudinal row to [X25](#x25-cross-fitted-clustered-longitudinal-tmle) |",
    "whole-cluster outer folds for cross-fitted point-treatment TMLE and DR-TMLE, at equal or unequal cluster sizes, with the [clustered interval rules](technical-reference/inference.md#clusters). C-TMLE refuses `id=`. The longitudinal row moved to [X25](#x25-cross-fitted-clustered-longitudinal-tmle) |",
)
start = s.index("### X24. Clustered intervals at unequal cluster sizes and at few clusters")
end = s.index("### X25. Cross-fitted clustered longitudinal TMLE")
s = s[:start] + s[end:]
sub(
    "the unequal-size and few-cluster rules of [X24](#x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters) |",
    "the unequal-size, few-cluster and fold-variance rules of [clusters](technical-reference/inference.md#clusters) |",
)
sub(
    "This item inherits the rules of X24, so it cannot ship before X24.\n",
    "This item inherits the unequal-size, few-cluster and fold-variance rules of\n[clusters](technical-reference/inference.md#clusters).\n",
)
sub(
    """natural extensions. [X24](#x24-clustered-intervals-at-unequal-cluster-sizes-and-at-few-clusters)
holds the cross-fitted interval at unequal cluster sizes and the $t$ reference at few clusters.
[X25]""",
    """natural extensions. The cross-fitted interval at unequal cluster sizes and the $t$ reference at
few clusters ship ([clusters](technical-reference/inference.md#clusters)), and
[F28](#f28-finite-sample-limits-of-clustered-intervals) holds their finite-sample limits.
[X25]""",
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")

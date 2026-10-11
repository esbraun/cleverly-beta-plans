from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for o, n in pairs:
        assert s.count(o) == 1, (path, o[:70])
        s = s.replace(o, n)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/technical-reference/natural-extension-verdicts.md",
    [
        (
            "| (f) cross-fitted clustered `LTMLE` | [F22](../roadmap.md#f22-grouped-cross-fitting-beyond-point-treatment-tmle) | Díaz et al. (2023), Section 5.2, page 852, and Theorem 3, page 853 | a cluster as the unit, with whole-cluster folds and a cluster-summed curve | F22 recorded an absence of a source, not a defect | qualifies for implementation, after part (g) | [X25](../roadmap.md#x25-cross-fitted-clustered-longitudinal-tmle) |",
            "| (f) cross-fitted clustered `LTMLE` | none; the refusal is removed | Díaz et al. (2023), Section 5.2, page 852, and Theorem 3, page 853 | a cluster as the unit, with whole-cluster folds and a cluster-summed curve | F22 recorded an absence of a source, not a defect | shipped, with the rules of part (g). Cross-fitted `msm=` stays refused for every fit, and [X27](../roadmap.md#x27-cross-fitted-longitudinal-msm-targeting) holds it | [longitudinal clusters](longitudinal-tmle.md#clusters) |",
        ),
    ],
)
edit(
    "docs/development/method-benchmarking.md",
    [
        (
            "| R `lmtp` 1.5.4 with R `ife` 0.2.3 | clustered point-treatment effects, deterministic regimes,",
            "| R `lmtp` 1.5.4 with R `ife` 0.2.3 | clustered point-treatment effects, clustered cross-fitted longitudinal regimen effects at equal cluster sizes, deterministic regimes,",
        ),
    ],
)
print("ok")

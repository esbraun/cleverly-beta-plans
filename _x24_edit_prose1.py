from pathlib import Path


def edit(path: str, pairs: list[tuple[str, str]]) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (path, old[:100])
        s = s.replace(old, new)
    p.write_text(s, encoding="utf-8", newline="\n")


edit(
    "docs/architecture-invariants.md",
    [
        (
            """`cluster_reference_df`. A derived estimate takes the smallest `reference_df` of its inputs at its
own `make_estimate` call. Every interval""",
            """`cluster_reference_df`.

A derived estimate takes the smallest `reference_df` of its inputs at its own `make_estimate`
call. Every interval""",
        ),
    ],
)
edit(
    "docs/technical-reference/cv-tmle.md",
    [
        (
            """([unequal cluster sizes](inference.md#unequal-cluster-sizes)). Wang et al. (2024), Section 4.2
and Theorem 4(b), prove""",
            """([unequal cluster sizes](inference.md#unequal-cluster-sizes)).

Wang et al. (2024), Section 4.2 and Theorem 4(b), prove""",
        ),
    ],
)
edit(
    "docs/technical-reference/inference.md",
    [
        (
            """the delta-method variance of that ratio at $\\mu_I$, so it holds at unequal sizes. A weighted fit
replaces $N_j$ by the weight mass of the cluster. At equal sizes""",
            """the delta-method variance of that ratio at $\\mu_I$, so it holds at unequal sizes. A weighted fit
replaces $N_j$ by the weight mass of the cluster.

At equal sizes""",
        ),
        (
            """$J-2$ is the rule that Nugent et al. (2024) and Benitez et al. (2023), Sections 3.1.2 and 3.2.1,
state for cluster-randomized trials. An arm mean of this package is a one-sample mean of $J$
cluster totals, whose classical reference has $J-1$ degrees of freedom. R `ltmle` uses $J-1$. So
$J-2$ is conservative by one degree of freedom here. Wang et al. (2024), Remark 3, caution
against complex nuisance learners at about 20 clusters. The registered few-cluster evidence uses
parametric nuisance learners only.""",
            """$J-2$ is the rule that Nugent et al. (2024) and Benitez et al. (2023), Sections 3.1.2 and 3.2.1,
state for cluster-randomized trials. An arm mean of this package is a one-sample mean of $J$
cluster totals, whose classical reference has $J-1$ degrees of freedom. R `ltmle` uses $J-1$. So
$J-2$ is conservative by one degree of freedom here.

Wang et al. (2024), Remark 3, caution against complex nuisance learners at about 20 clusters. The
registered few-cluster evidence uses parametric nuisance learners only.""",
        ),
    ],
)
print("ok")

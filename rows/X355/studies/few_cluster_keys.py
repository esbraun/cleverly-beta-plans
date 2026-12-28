"""The registered draws with an empty history behind every passing cell of the two few-cluster studies.

    python few_cluster_keys.py OUT.csv designs|msm PART PARTS [step|one]

For each draw key of a passing cell that reads the stochastic plan (every coefficient of a working
model does), the draws up to the look that decided the cell are drawn again and screened. ``step``
reads the step keys only, and ``one`` the designs with one visit. A cell can turn only if its worst case does: every such draw withheld and
every one of them covered (few_cluster_margins.py).
"""
import sys, pandas as pd
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as M
from few_cluster import empty

ROOT = "tests/canonical/few_cluster_longitudinal_"


def cells(study):
    q = pd.read_csv(f"{ROOT}{study}/properties.csv")
    q = q[(q.role == "positive") & q.passed.eq(True)]
    parts = q.cell.str.extract(r"^(?P<fit>.*?)-(?P<design>k.*?)-(?P<name>.*)__(?P<sizes>\w*?40(?:_step)?)__j(?P<J>\d+)__")
    q = pd.concat([q, parts.astype({"J": int})], axis=1)
    if study == "designs": q = q[q.name.str.contains("stochastic")]
    return q[~q.design.str.contains("lc")]


def main():
    out, study, part, parts = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); step = sys.argv[5:] == ["step"]
    q = cells(study); q = q[q.sizes.str.endswith("_step") == step]
    if sys.argv[5:] == ["one"]: q = q[q.design.str.startswith("k1")]
    keys = q.groupby(["design", "sizes", "J"]).decision_look.max().reset_index()
    seed = {"designs": D.SEED, "msm": M.SEED}[study]
    for i, k in enumerate(keys.itertuples()):
        if i % parts != part: continue
        de = law.DESIGNS_BY_NAME[k.design]; base = D.STEP_LAWS.get(k.sizes, k.sizes); stream = D.PROPERTY_STEP_STREAM if step else D.PROPERTY_STREAM
        extra = {"latent": "step"} if step else {}
        found = [r for r in range(int(k.decision_look)) if empty(de, law.draw(de, k.J, base, D.draw_seed(k.design, k.sizes, k.J, r, stream, seed), **extra))]
        with open(out, "a") as f: f.write(f"{study},{k.design},{k.sizes},{k.J},{int(k.decision_look)},{' '.join(map(str, found))}\n")


if __name__ == "__main__": main()

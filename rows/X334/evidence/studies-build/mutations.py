"""Compute only the missing ordering ablations on the two paired one-node pilots."""

from pilot import cache, out, json, pd, np
from tests.studies import correlated_contrast_interval as c, x334_parts as oracle
from unittest.mock import patch
from scipy.stats import norm, t


def one(cell, row):
    drawn = c._sample(cell, c.SIZES[cell], int(row.seed))
    e, truth = c._fit_point(*drawn)
    np.testing.assert_allclose([e.psi, e._hidden], [row.estimate, row.T], rtol=1e-8, atol=1e-13)
    full = oracle.reach

    def ablated(order, mass, y, target=None):
        if target is not None:
            return 0.0
        if cell == "graded_pair":
            order = np.ones_like(order)
        return full(order, mass, y)

    with patch.object(oracle, "reach", ablated):
        hidden = oracle.variance(*(arm._record for arm in e.components))
    value = max(0.0, hidden - (e.node.node_variance if e.node else 0.0))
    z = norm.isf(0.025)
    delta = e.acceleration * (2 * z * z + 1)
    width = np.sqrt(e.variance + value) * (
        t.isf(0.025, e.effective_df) + np.maximum([-delta, delta], 0)
    )
    return dict(
        rep=row.rep,
        seed=row.seed,
        cell=cell,
        mutant=value,
        hit=int(e.psi - width[0] <= truth <= e.psi + width[1]),
    )


for cell in ["graded_pair", "tied_parts"]:
    path = cache / (cell + "-ablation.jsonl")
    data = {}
    if path.exists():
        with path.open("rb+") as f:
            while line := f.readline():
                if not line.endswith(b"\n"):
                    f.truncate(f.tell() - len(line))
                    break
                r = json.loads(line)
                data[r["rep"]] = r
    with path.open("a", newline="\n") as f:
        for row in pd.read_parquet(out / (cell + ".parquet")).itertuples():
            if row.rep in data:
                continue
            r = one(cell, row)
            f.write(json.dumps(r) + "\n")
            f.flush()
            data[row.rep] = r
    assert set(data) == set(range(1000))
    df = pd.DataFrame(data.values())
    df.to_parquet(out / (cell + "-ablation.parquet"), index=False)
    print(cell, df.hit.mean(), flush=True)

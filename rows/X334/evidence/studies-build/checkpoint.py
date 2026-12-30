"""Verify pilot identity and retain the two initial checkpoint tables without fitting."""

from pilot import out, cache, np, pd, json
from tests.studies.mtp_boundary_pilot import CELLS, pilot_seed

for cell, limit in zip(CELLS, (373, 1000), strict=True):
    data = []
    with (cache / (cell + ".ndjson")).open() as f:
        for i, line in enumerate(f):
            rows = json.loads(line)
            assert line.endswith("\n") and all(
                row["rep"] == i and row["cell"] == cell and row["seed"] == pilot_seed(cell, i)
                for row in rows
            )
            data.extend(rows)
    df = pd.DataFrame(data)
    assert df.rep.nunique() == limit and df.seed.nunique() == limit
    path = out / (cell + ".parquet")
    if path.exists():
        pd.testing.assert_frame_equal(df, pd.read_parquet(path))
    else:
        df.to_parquet(path, index=False)
    print(cell, limit, df.groupby("rep").seconds.first().mean(), df.lost.sum())

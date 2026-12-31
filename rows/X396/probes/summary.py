import json
from pathlib import Path

import numpy as np

root = Path(__file__).parent
print(
    "case N old normal skew full roots factor oracle exact anyT moves meanwidth medianwidth min/max rootRatio min/max factorRatio seconds"
)
for k in "ait1 aio1 ait5 aio5 aithigh1 aiohigh1 point long ordait1 ordaio1 ordait5 ordaio5 ordpoint ordlong".split():
    rows = list(map(json.loads, (root / (k + ".txt")).read_text().splitlines()))
    assert len({r["i"] for r in rows}) == len(rows) and all(
        r["status"] == "ok" for r in rows
    )

    def x(name):
        return np.array([r.get(name, 0) for r in rows])

    print(
        k,
        len(rows),
        *[
            int(x(j).sum())
            for j in "old normal skew full roots factor oracle exact anyT moves".split()
        ],
        *np.round(
            [
                x("width").mean(),
                np.median(x("width")),
                x("rootwidth").min(),
                x("rootwidth").max(),
                x("factorwidth").min(),
                x("factorwidth").max(),
                x("sec").mean(),
            ],
            4,
        ),
    )

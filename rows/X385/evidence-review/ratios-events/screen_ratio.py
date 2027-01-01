"""The plan's ratio screens, with the whole bound paid when a level is constant.

Use, in the layout of runner-brief-ratios.md: RATIOS=<evidence/ratios> OUT=<folder> python screen_ratio.py LO HI [ROUTE ...]
Only the private candidate of a pair with a constant level changes. A pair without one is the
package's own ratio, with its line of 1.3.
"""

import os
import sys
import warnings

warnings.filterwarnings("ignore")
sys.path.insert(0, os.environ["RATIOS"])
from multiprocessing import Pool

import cleverly.inference.influence as influence
import ratios
from cleverly.exceptions import DataError

build = ratios.ratio_contrast


def paid(*args, **kw):
    influence.HIDDEN_FLAG = 1.0
    try:
        return build(*args, **kw)
    finally:
        influence.HIDDEN_FLAG = 1.3


ratios.ratio_contrast = paid
import screens


def one(a):
    try:
        return [a[0], a[1], a[2], *screens.draw(*a)]
    except DataError as exc:
        # A thin draw can show one outcome value in every row. No fit exists, here or on main.
        if "on every row the outcome regression is fitted on" not in str(exc):
            raise
        return [a[0], a[1], a[2], *[0, "no fit", 0, 0, 0, "nan", "nan"] * 2]


if __name__ == "__main__":
    lo, hi = map(int, sys.argv[1:3])
    only = sys.argv[3:] or screens.routes
    with Pool(4) as pool:
        for route in only:
            for thin in (0, 1):
                path = f"{os.environ['OUT']}/ratio-{route}-{thin}-{lo}.csv"
                if os.path.exists(path):
                    continue
                rows = pool.map(
                    one, [(route, thin, j) for j in range(lo, hi)], chunksize=10
                )
                with open(path + ".part", "w") as f:
                    for r in rows:
                        print(*r, sep=",", file=f)
                os.replace(path + ".part", path)
                print(route, thin, "done", flush=True)

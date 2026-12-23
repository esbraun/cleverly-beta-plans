"""Sequential g-computation at 2 and at 10 columns on about 490 followers, with more draws than routes.py: is its low ratio at .02 width, size or noise?"""
import sys

import routes  # noqa: F401  (sets the runner's fit function)
from law import run

CELLS = [dict(name=f"gcomp-more-d{p}", route="gcomp", K=2, n=2000, p=p) for p in (2, 10)]
if __name__ == "__main__":
    run(CELLS, int(sys.argv[2]), sys.argv[1])

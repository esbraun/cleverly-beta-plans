"""Reproduce the routing decisions on BASE and the worktree."""

import sys
from pathlib import Path
import cleverly
from cleverly.exceptions import CapabilityError
from cleverly.sensitivity import simulated_confounding, ConfounderStrengthGrid
from tests.unit.test_drtmle_projection_once import build, sample
from tests.unit import test_replicate_projection_fits as rep
from witness import DRTMLE

tree = sys.argv[1]
assert Path(cleverly.__file__).parts[-4] == tree
print(tree, "src/cleverly/__init__.py")
f = sample(n=500)
f["unit"] = f.index // 25
r = build(f)


def check(label, call):
    try:
        call()
    except CapabilityError as e:
        print(label, type(e).__name__, str(e).splitlines()[0])
    else:
        raise AssertionError(label)


check(
    "jackknife", lambda: build(f, inputs={"id": "unit"}, cluster_variance="jackknife")
)
check(
    "confounding",
    lambda: simulated_confounding(
        r,
        estimand="cate_projection[W]",
        grid=ConfounderStrengthGrid(treatment=(0.0, 0.1), outcome=(0.0, 0.2)),
        random_state=5,
    ),
)
args = rep.design(rep.units(), "JK1")
opts = dict(terms=("V",), estimator=DRTMLE, treatment_probabilities={1: "p", 0: "p"})
check("refit", lambda: rep.point(*args, replicate_variance="refit", **opts))
print("linearized", list(rep.point(*args, **opts).estimates))

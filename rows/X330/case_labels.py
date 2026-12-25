"""Print how every support case classifies in one tree, whole and with one changed axis.

    python case_labels.py <cleverly checkout> <shard> <shards>
"""
import dataclasses, re, sys, warnings
from pathlib import Path
root = Path(sys.argv[1]).resolve(); shard, shards = int(sys.argv[2]), int(sys.argv[3])
sys.path[:0] = [str(root / "src"), str(root)]
warnings.simplefilter("ignore")
import cleverly
from cleverly import _support as s
from tests.studies import support_cases as c
assert Path(cleverly.__file__).is_relative_to(root) and Path(c.__file__).is_relative_to(root)
def show(x):
    row = None if x.row is None else x.row.id
    return f"{row} {x.label} nearest={x.nearest} conditions={x.conditions} width={x.design_width}"
def stable(text):  # sets print in hash order; the run fixes PYTHONHASHSEED
    return re.sub(r" at 0x[0-9a-f]+", "", text)
for index, case in enumerate((*c.CASES, *c.PLAN_CASES)):
    if index % shards != shard: continue
    found = c.classification(case)
    print(stable(f"{index:04} {case.row} {case.cell} {show(found)}"))
    if found.row is None: continue
    key = found.key
    for axis, value in (("engine", ("ipw",)), ("weighting", "no_such"), ("dependence", "no_such"), ("options", (("no_such", 1),))):
        if hasattr(key, axis) and getattr(key, axis) != value:
            miss = s.classify_key(dataclasses.replace(key, **{axis: value}), found.learners)
            print(stable(f"{index:04}   {axis}: {show(miss)}"))

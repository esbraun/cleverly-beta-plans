"""Classify names from search.sh relative to the library checkout."""
from pathlib import Path
import sys
from tests.tiers import tier_of
folder=Path(__file__).parent
near=set((folder/"near.txt").read_text().splitlines())
pairs={"dose_response_study","torch_core","torch_joint_learner"}
sample={s.split("::")[0].split()[1] for s in (folder/"matrix.txt").read_text().splitlines()}
sample.add("tests/unit/test_cluster_jackknife.py")
for name in sorted(set(sys.stdin.read().splitlines())|near):
    p=Path(name)
    if name.endswith("/test_continuous_survival_memory.py"):
        print("partial",name)
        continue
    group=("static" if tier_of(p)=="static" else
           "run" if name in near or p.stem[5:] in pairs else
           "sample" if name in sample else "omitted")
    print(group,name)

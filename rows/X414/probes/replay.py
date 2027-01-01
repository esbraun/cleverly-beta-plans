"""Use identical reviewed replay sources for both runs. Run from each library root."""
import dataclasses
import sys
from tests.studies import cautions_replay as r

r.PRIVATE={"support","band_support","simultaneous_support","adjustment_support",
           "bootstrap_support","fold_evaluated_support","pooled_support","support_key"}
original=r.snapshot
def snapshot(*args,**kwargs):
    result=original(*args,**kwargs)
    return {k:v for k,v in result.items() if k!="adjustment_support" and not k.startswith("support/")}

def controls():
    r.snapshot=original
    try:
        planted()
    finally:
        r.snapshot=snapshot
    @dataclasses.dataclass
    class Item:
        cautions: tuple=()
        assumptions: tuple=()
    for field in ("cautions","assumptions"):
        assert r.digest(Item())!=r.digest(Item(**{field:("changed",)}))

planted=r.planted_snapshots
r.snapshot=snapshot
r.planted_snapshots=controls
if "--audit" in sys.argv or "--compact" in sys.argv:
    raise ValueError("Use full paired replay")
r.main()

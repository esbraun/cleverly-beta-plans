"""Deterministic two-worker binding, fail, seal and merge. No study data."""
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
from unittest.mock import patch

from tests.canonical import regenerate
from tests.studies.evidence import shards
from tests.unit.test_study_shards import finish,fixture_plan,loop


def fit(t,_):
    if t.replicate==1:
        raise FloatingPointError("synthetic")
    return t.replicate


if __name__=="__main__":
    start=monotonic()
    p=fixture_plan(4,2)
    with TemporaryDirectory() as tmp, patch.object(regenerate,"git_state",return_value={"head":p.commit,"clean":True}),patch.object(regenerate,"python_versions",return_value={}):
        roots=finish(p,Path(tmp),loop(fit))
        values=list(shards.merge(p,roots[::-1]))
        assert [v for t,v,f in values]==[0,None,2,3]
        assert values[1][2]["class"]=="fitting_failure"
        print("4 outcomes, 1 recorded failure, reverse merge correct",round(monotonic()-start,3),"s")

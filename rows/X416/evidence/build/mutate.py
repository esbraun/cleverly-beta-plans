"""Run each source mutation in isolation with an in-memory function replacement."""
import inspect
import tempfile
import textwrap
from pathlib import Path
import pytest
from tests.studies.evidence import shards as s, reading as r, replication as c, properties as pr, inference as inf
from tests.unit import test_study_shards as st, test_study_reading as rt


def run(test):
    with tempfile.TemporaryDirectory() as d, pytest.MonkeyPatch.context() as m:
        args={"tmp_path":Path(d),"monkeypatch":m}
        if "local" in inspect.signature(test).parameters:
            st.local.__wrapped__(m)
            args["local"]=None
        test(**{k:args[k] for k in inspect.signature(test).parameters})


def mutation(owner,name,old,new,test):
    original=getattr(owner,name)
    source=textwrap.dedent(inspect.getsource(original))
    assert old in source,old
    changed={}
    exec(source.replace(old,new),original.__globals__,changed)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(owner,name,changed[name])
        try:
            run(test)
        except (Exception,pytest.fail.Exception) as exc:
            print(test.__name__,name,old,"caught",type(exc).__name__)
        else:
            raise AssertionError(f"survived {old}")
    run(test)


mutation(s,"contiguous","position * total","0 * total",st.test_plan)
mutation(s.Plan,"__post_init__","integer(d[\"cap\"], 1)","True",st.test_plan)
mutation(s.Plan,"__post_init__","len(set(paths)) == len(paths)","True",st.test_plan)
mutation(s,"verify",'state["clean"]','True',st.test_binding)
mutation(s.Scope,"bind",'actual.seed == r["seed"]','True',st.test_binding)
mutation(s,"merge",'census("Shard",','None if True else census("Shard",',st.test_shards)
mutation(s,"copy_files","sha(path) != digest","sha(path) == digest",st.test_restore)
mutation(c,"_pool","time.monotonic() >= deadline","False",st.test_limit)
mutation(c,"_work","if stored is not None:","if False:",st.test_interruption)
mutation(c,"fit_replicates","plan.binding is None and len(records)","len(records)",st.test_failures)
mutation(s,"merge","len(head) == core.SYSTEMATIC_PREFIX","False",st.test_failures)
mutation(s,"merge",'plan.losses == "refuse"',"False",st.test_failures)
mutation(r,"read",'census("Row", expected.keys(), actual)',"pass",rt.test_rows)
mutation(r,"read",'census("Row", membership[o],','None if True else census("Row", membership[o],',rt.test_rows)
mutation(r,"coverage","lo <= truth <= hi","False",rt.test_hits)
mutation(r.Counts,"passes",'self.shown < gate.get("minimum", 1)',"False",rt.test_verdicts)
mutation(pr,"_flags","map(bit, values)","map(bool, values)",rt.test_size_boundary)
mutation(inf,"binary_pairs","shown = total - held","shown = total",rt.test_withheld)

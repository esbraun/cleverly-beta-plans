"""Synthetic X158 decision, publication and restoration checks. No fitting."""
from copy import deepcopy
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import dose_main as d
from dose_plan import check, counts, seeds, targets, TOTAL, location
import dose_stats as st
from dose_worker import configure, supervisor


def fails(func,*args):
    try:
        func(*args)
    except (ValueError, FileExistsError, supervisor.Hold):
        return
    raise AssertionError("invalid fixture accepted")


def decisions():
    for m,a,b in ((500,459,462),(3000,2811,2824),(4000,3754,3771),
                  (2000,1869,1878),(12000,11312,11362),(16000,15094,15161)):
        stage = "main" if m in (500,3000,4000) else "confirm"
        assert st.decision(a,0,m,stage,True)["decision"]=="clear_alarm"
        for k in (a+1,b):
            assert st.decision(k,0,m,stage,True)["decision"]==(
                "pending_4R" if stage=="main" else "inconclusive_confirmation")
            x = st.decision(k,k,m,stage,True)
            assert x["near"] and x["request_4R"]==(stage=="main") and not x["control_pass"]
        assert st.decision(b+1,0,m,stage,True)["decision"]=="no_alarm"
        assert st.decision(a,a,m,stage,True)["decision"]=="inconclusive_control"
        assert st.decision(a,0,m,stage,False)["decision"]=="descriptive"
    assert st.decision(0,0,499,"main",True)["decision"]=="insufficient"
    assert st.decision(459,434,500,"main",True)["control_pass"]
    assert not st.decision(459,435,500,"main",True)["control_pass"]
    assert st.rate(0,0)["p"] is None
    flat = st.spread([-1.,1.]*70,[.5]*140,True)
    assert flat["degenerate"] and flat["flag"] is None
    psi = [-1.2,-.8,.8,1.2]*35
    for se,flag in ((.5,True),(1.,False)):
        reading = st.spread(psi,[se]*140,True)
        assert reading["jack_mcse"]>0 and reading["shrink_control"] and reading["flag"] is flag
    good = {"density":st.sign_check([.01]*500,True)}
    bad = {"density":st.sign_check([.2]*500,True)}
    mutant = st.rate(500,500)
    assert not st.validity_holds(0,good,mutant)
    assert st.validity_holds(1,good,mutant)==["attempt_review"]
    assert st.validity_holds(0,bad,mutant)==["density"]
    assert st.validity_holds(0,good,st.rate(250,500))==["density_mutation"]
    assert st.validity_holds(0,good,st.rate(0,0))==["density_mutation"]
    assert st.bias(psi,-1.,True)["flag"] and not st.bias(psi,0.,True)["flag"]
    assert st.sign_check([.01]*500,True)["resolved"]
    assert not st.sign_check([.2]*500,True)["resolved"]


def fixtures():
    x = dict(label="supported",inference="influence_curve",issued=True,below=False,
             kish=80.,window=100,window_check=100,capped=0,reason=d.HIGH,no_density=.001,
             retarget=0.,kish_error=0.,os=.5,os_se=.1,noR=.4,flip=.3,
             psi=.5,se=.1,ci=[.304,.696])
    def make(i):
        seed,fitseed = seeds("main","a2",i)
        return dict(i=i,seed=seed,fitseed=fitseed,state="fit",warnings=[],
                    qdiff=0.,density_error=.01,wrong_density_in_band=0.,
                    rows=[dict(x,h=h,d=t) for h,t in d.pairs("alarm-a-2000")])
    records = [make(i) for i in range(10)]
    base = records[0]
    assert not d.anomalies(base,"a2")
    r = deepcopy(base)
    p = r["rows"][0]
    p.update(window=59,window_check=59)
    assert "floor/reason" in d.anomalies(r,"a2")
    p.update(below=True,reason=d.LOW,label="experimental",inference="low_dose_support_plugin")
    assert d.anomalies(r,"a2")==["warning"]
    p["issued"] = False
    assert "label/issuance" in d.anomalies(r,"a2")
    x_missing = dict(x,issued=False)
    z = st.interval_rows([x,x_missing],.5,3,True,"main")
    assert z["coverage"]["m"]==1 and z["yield_all"]["p"]==1/3 and z["withheld"]==1
    tiny = []
    def collect(**row):
        d.raw(row)
        tiny.append(row)
    truth = d.checked_truth("a2")
    full = [dict(base,i=i) for i in range(4000)]
    st.summarize("main","a2",full,targets("main","a2",""),truth,collect,0)
    assert all(not x["validity_holds"] and x["screen_only"] for x in tiny if x["event"]=="pair")
    assert sum(bool(x.get("primary")) for x in tiny)==4
    assert sum(x.get("label")=="experimental" and x["coverage"]["m"]==0 for x in tiny)==8
    fails(st.summarize,"main","a2",full[:-1],(),truth,collect,0)
    return records


def check_supervisor(stamp):
    sha = stamp["plans"]
    def args(stage,*cells):
        return [str(d.ROOT),"0","rmain-dose-"+stage+"-test",sha,"7200","84",*cells]
    for stage in TOTAL:
        cells = (["targets=1,5","a4"] if stage=="confirm" else list(TOTAL[stage]))
        job = supervisor.Worker(*configure(args(stage,*cells)))
        assert supervisor.OUT==location(stage) and supervisor.SIZES==counts(stage)
        assert all(stop-start<=84 for kind,_,start,stop in job.plan if kind=="fit")
    fails(configure,args("confirm","a2"))
    fails(configure,args("confirm","targets=3","a2"))
    fails(configure,args("history","uneven"))
    fails(configure,args("main","a2:799:800"))
    fails(configure,args("main","a4","a4"))
    fails(configure,args("main","a2:100:30"))
    assert seeds("history","coarse",41)==(5041,41) and seeds("main","a2",0)==(20000,20000)
    assert seeds("confirm","a2",15999)==(8215999,8215999)


def checkpoints(stamp,records):
    with TemporaryDirectory() as root:
        old = Path.cwd()
        try:
            os.chdir(root)
            cell = "a2"
            def tasks():
                return list(d.tasks_for("main",cell,stamp,(1,2,5,6),0,1))
            folder = location("main")/"main"/cell
            folder.mkdir(parents=True)
            path,meta = tasks()[0]
            d.publish(path,meta,records)
            assert d.all_records(tasks())==records
            fails(d.read,path,dict(meta,plans="0"*40))
            fails(d.read,path,dict(meta,stage="confirm"))
            fails(d.read,path,dict(meta,primary=[1]))
            fails(d.read,path,dict(meta,packages={}))
            fails(d.read,path,dict(meta,chunk=1))
            fails(d.publish,path,meta,records)
            fails(tasks)
            files = list(folder.glob(".pending-*"))
            assert len(files)==1 and d.read(files[0],meta)==records
            bad = deepcopy(records)
            bad[0]["seed"] += 1
            fails(d.publish,folder/"00001.json.gz",meta,bad)
            fails(d.publish,folder/"00001.json.gz",meta,records[:-1])
        finally:
            os.chdir(old)


def mock_fit():
    # The same interception as the driver, exercised without using an estimator.
    original = d.dose.msm
    def example(*args):
        result = SimpleNamespace(psi=0.,plugin_std_error=1.,std_error=1.,ci=(-2.,2.),
            plugin_interval=(-2.,2.),supplies_inference=True,inference="influence_curve",
            support=SimpleNamespace(label="experimental",reason="synthetic"),alpha=.05)
        return dict(rows=[d.dose.estimate(result) for _ in range(2)])
    try:
        d.dose.msm = example
        record = d.run_attempt("history","fine",0)
        d.validate(record,"history","fine",0)
        assert record["state"]=="fit" and not d.anomalies(record,"fine")
        outputs = []
        st.compare("fine",dict(fine=[record],coarse=[record]),lambda **r: outputs.append(r))
        assert len(outputs)==4 and all(x["inspect"]==0 and x["mutated"]==1 for x in outputs)
    finally:
        d.dose.msm = original


if __name__=="__main__":
    stamp = d.provenance(sys.argv[1])
    d.dose.sources(d.ROOT)
    for group in TOTAL.values():
        for cell in group:
            d.checked_truth(cell)
    d.emit(event="provenance",stamp=stamp)
    decisions()
    d.emit(event="passed",test="critical hits, control and confirmation")
    records = fixtures()
    mock_fit()
    d.emit(event="passed",test="issuance, synthetic floor and summary")
    check_supervisor(stamp)
    checkpoints(stamp,records)
    d.emit(event="passed",test="disjoint stages, assignments, missing or corrupt checkpoints")
    d.emit(event="end",fits=0)

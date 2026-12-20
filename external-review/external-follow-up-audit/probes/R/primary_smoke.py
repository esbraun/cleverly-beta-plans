"""Implementation smoke only. Run python -B probes/R/primary_smoke.py "$AUDIT_SHA".

Use the reviewed main brief's environment. Every fit is replaced by a deterministic
fixture, and draw and process-pool creation are disabled. No study directory is read.
"""
from contextlib import redirect_stdout
from io import StringIO
import gzip
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Obj
from unittest.mock import patch
import warnings

from scipy.stats import binom
from cleverly.exceptions import refuse_inference
import primary_main as m


def check(ok, message):
    if not ok:
        raise AssertionError(message)


def reject(text, fn):
    try:
        fn()
    except ValueError as exc:
        check(text in str(exc), f"expected {text}, got {exc}")
    else:
        raise AssertionError(f"accepted {text}")


class Result(dict):
    inference_status = "influence_curve"


class Giant:
    inference = "no_cluster_variance_plugin"
    supplies_inference = False
    support = Obj(label="experimental", reason="fixture giant", row=None)
    psi, effective_clusters, alpha = .1, 1.25, .05

    @property
    def ci(self):
        refuse_inference(self.inference, operation=".ci")

    @property
    def std_error(self):
        refuse_inference(self.inference, operation=".std_error")


def estimate(**kw):
    defaults = dict(inference="influence_curve", supplies_inference=True,
                    support=Obj(label="supported", reason="fixture", row="fake"),
                    psi=.1, effective_clusters=None, alpha=.05, leverage=Obj(label_count=25.),
                    ci=(0.,.2), std_error=.05)
    return Obj(**(defaults | kw))


def fixture(cell, rep, stage):
    if rep==0:
        warnings.warn("synthetic warning", UserWarning)
        raise RuntimeError("planted fit failure")
    result = Result({k:estimate() for k in m.names(cell)})
    if rep==1:
        result["att"] = estimate(ci=(.3,.2))
    return result


def records():
    result = Result(ate=Giant())
    result.inference_status = Giant.inference
    row = m.record(0,"ate",result)
    m.validate(row)
    check(row["state"]=="withheld" and row["details"].count("CapabilityError")==2
          and row["effective"]==1.25 and row["supplies_inference"] is False,
          "giant withholding")
    issued = m.record(2,"att",Result(att=estimate()))
    m.validate(issued)
    check(issued["state"]=="issued" and issued["count"]==25., "issued ATT")
    for kwargs in [dict(ci=(.2,.1)),dict(ci=(0.,float("inf"))),dict(std_error=-1.),
                   dict(supplies_inference=False),dict(leverage=None),
                   dict(leverage=Obj(label_count=23.99)),dict(leverage=Obj(label_count=2001.))]:
        bad = m.record(3,"att",Result(att=estimate(**kwargs)))
        m.validate(bad)
        check(bad["state"]=="invalid" and bad["details"],"invalid fixture unflagged")
    reject("invalid ATT count",lambda: m.validate(dict(issued,count=23.)))
    reject("status and interval disagree",lambda: m.validate(dict(issued,supplies_inference=False)))
    reject("wrong row schema",lambda: m.validate(dict(issued,extra=0)))
    with patch.object(m,"fit",fixture):
        failures = m.replicate("att6",0,"main")
    check([r["key"] for r in failures]==["ate","ey1","ey0","att"],"error keys")
    for r in failures:
        m.validate(r)
        check(r["state"]=="error" and "planted fit failure" in r["details"]
              and r["warnings"]==["UserWarning: synthetic warning"],"error preservation")


def invoke(sha, root, stage, chunk, *flags):
    args = ["primary_main.py",stage,str(root),"att6","--plans",sha,
            "--start",str(chunk),"--stop",str(chunk+1),*flags]
    with patch.object(sys,"argv",args), redirect_stdout(StringIO()) as out:
        m.main()
    return out.getvalue()


def checkpoints(sha, stamp, root):
    folder = root/"main"/"att6"
    folder.mkdir(parents=True)
    path = folder/"00000.json.gz"
    meta = dict(stamp,stage="main",cell="att6",R=10000,start=0,stop=50,
                seed_prefix=[20261219,151,1,9],keys=["ate","ey1","ey0","att"],chunk=0)
    with patch.object(m,"fit",side_effect=fixture) as mock, redirect_stdout(StringIO()):
        m.unit((path,meta))
        check(mock.call_count==50,"chunk size")
        original = path.read_bytes()
        m.unit((path,meta))
        check(mock.call_count==50 and path.read_bytes()==original,"unit did not skip")
    rows = m.read(path,meta)
    check(len(rows)==200 and rows[3]["state"]=="error" and rows[7]["state"]=="invalid"
          and rows[11]["state"]=="issued","read-back states")
    for modes in [("--verify",),()]:
        log = invoke(sha,root,"main",0,*modes)
        check("verified range main att6 0 1" in log and path.read_bytes()==original,
              "CLI skip or verification")
    reject("missing chunk",lambda:invoke(sha,root,"main",1,"--verify"))
    reject("checkpoint provenance mismatch",lambda:m.read(path,dict(meta,script="wrong")))
    pending = folder/".pending-fixture"
    pending.write_bytes(b"incomplete")
    reject("unresolved pending",lambda:invoke(sha,root,"main",0,"--verify"))
    pending.unlink()
    # Same bytes under a different chunk name must never be accepted or refitted.
    wrong = folder/"00001.json.gz"
    wrong.write_bytes(original)
    for modes in [("--verify",),()]:
        reject("checkpoint provenance mismatch",lambda:invoke(sha,root,"main",1,*modes))
    check(wrong.read_bytes()==original,"wrong-range bytes overwritten")
    corrupt = root/"duplicate.json.gz"
    corrupt.write_bytes(gzip.compress(m.canonical(dict(meta=meta,rows=rows[:-1]+[rows[0]]))))
    reject("incorrect rep/key set",lambda:m.read(corrupt,meta))
    # The last confirm chunk has its own seed prefix, stage and fourfold attempt count.
    target = root/"confirm"/"att6"/"00799.json.gz"
    target.parent.mkdir(parents=True)
    cm = dict(meta,stage="confirm",R=40000,start=39950,stop=40000,
              seed_prefix=[20261219,151,2,9],chunk=799)
    with patch.object(m,"fit",fixture),redirect_stdout(StringIO()):
        m.unit((target,cm))
    check("verified range confirm att6 799 800" in invoke(sha,root,"confirm",799,"--verify"),
          "4R range")
    reject("chunk range",lambda:invoke(sha,root,"confirm",800,"--verify"))
    # Force a failed validation before publication and check retained pending bytes.
    failed = root/"broken"/"00000.json.gz"
    failed.parent.mkdir()
    with patch.object(m,"replicate",return_value=[]):
        reject("incorrect rep/key set",lambda:m.unit((failed,meta)))
    check(not failed.exists() and any(p.stat().st_size for p in failed.parent.glob(".pending-*")),
          "failed pending file preservation")


def synthetic(hits,n,kept=0):
    t = m.truth("att6",128)["att"]
    template = m.record(0,"att",Result(att=estimate()))
    # Half-width .1. Distances .01, .06 and .2 mean both hit, only original hits, both miss.
    for rep in range(n):
        center = t+(.01 if rep<kept else .06 if rep<hits else .2)
        yield dict(template,rep=rep,psi=center,lo=center-.1,hi=center+.1)


def decisions():
    def describe(h,n=1000,kept=0,stage="main",group="supported"):
        return m.describe("att6","att",group,list(synthetic(h,n,kept)),n,stage)
    # Invert a binomial CDF independently of primary_main's beta quantile.
    h = int(binom.ppf(.005,1000,.95))
    for hits,alarm in [(h-1,True),(h,False)]:
        d = describe(hits)
        check(d["request_4R"] and d["decision"]=="pending_4R"
              and d["alarm"]==alarm and d["control_pass"],"near-line CP decisions")
    check(describe(400,499)["decision"]=="insufficient","minimum eligible count")
    check(describe(400,500)["decision"]=="clear_alarm","at minimum")
    check(describe(0,0)["coverage"]["estimate"] is None,"empty group")
    check(describe(900,kept=850)["control_pass"],"exact five-point reduction")
    check(describe(900,kept=851)["decision"]=="inconclusive_control","weak control")
    check(describe(1000,kept=950)["decision"]=="inconclusive_control","non-alarming control")
    check(describe(970)["decision"]=="no_alarm","nonalarm")
    check(describe(h,kept=h)["request_4R"],"near line despite control failure")
    check(describe(h,group="floor_to_2x")["decision"]=="descriptive","secondary scope")
    for hits,expected in [(3500,"clear_alarm"),(int(binom.ppf(.005,4000,.95)),
                                            "no_clear_confirmation")]:
        d = describe(hits,4000,stage="confirm")
        check(not d["request_4R"] and d["decision"]==expected,"confirmation decision")
    # Only synthetic read data here. Keep all eligible ATT records in the boundary group.
    fake = list(synthetic(h,1000))
    fake.extend([dict(m.blank(1000,"att"),details="fixture error"),
                 dict(m.blank(1001,"att"),state="invalid",details="fixture invalid")])
    with patch.object(m,"names",return_value=("att",)), patch.object(m,"read",return_value=fake), \
            redirect_stdout(StringIO()) as output:
        m.summarize([(None,dict(cell="att6",stage="main",R=1002))])
    rows = [json.loads(line) for line in output.getvalue().splitlines()]
    check(rows[0]["review_errors"]==2 and all(x["requires_error_review"] for x in rows[1:]),
          "review flag propagation")
    check({(x["cell"],x["key"],x["group"]) for x in rows if x.get("request_4R")}==
          {("att6","att",g) for g in ("pooled","supported","boundary")},"trigger triples")
    pool = next(x for x in rows if x.get("group")=="pooled")
    check(pool["coverage"]["n"]==1000 and pool["yield_all"]["n"]==1002 and
          pool["states"]["error"]==pool["states"]["invalid"]==1,"separate denominators")


def run(sha):
    stamp = m.provenance(sha)
    check(stamp["plans"]==sha and stamp["library"]==m.PIN and stamp["workers"]==7,
          "provenance")
    reject("wrong plans commit",lambda:m.provenance("not-the-pin"))
    print("PASS provenance")
    # No process pool or real fit is allowed, including in an unexpected dispatch.
    with patch.object(m,"draw",side_effect=AssertionError("unexpected draw")) as draw, \
            patch.object(m,"fit",side_effect=AssertionError("unexpected fit")) as fit, \
            patch.object(m,"ProcessPoolExecutor",side_effect=AssertionError("dispatch")) as pool:
        records()
        print("PASS issued withheld invalid error and warning fixtures")
        with TemporaryDirectory(prefix="r-primary-smoke-") as folder:
            checkpoints(sha,stamp,Path(folder))
        print("PASS chunk provenance skip verification rejection and recovery guards")
        decisions()
        print("PASS synthetic coverage decisions controls review flags and 4R")
        check(not any(x.called for x in (draw,fit,pool)),"study work attempted")
    print("PASS implementation smoke only")


if __name__=="__main__":
    try:
        run(sys.argv[1])
    except Exception as exc:
        print("FAIL implementation smoke",type(exc).__name__,str(exc)[:250])
        raise

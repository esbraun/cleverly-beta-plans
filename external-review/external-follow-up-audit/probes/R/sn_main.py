"""Run-only first look under the correctly specified law. Only via R_worker."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
from multiprocessing import get_context
import os
from pathlib import Path
import resource
from time import monotonic
import warnings

import cleverly
import numpy as np
from scipy.stats import binom, binomtest
from cleverly.exceptions import CleverlyError
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean

import sn_correct as law
from sn_main_common import JOB, LIBRARY, OUT, ROOT, SETS, STEP, WIDTH, check, git, proof
from long_sampling_transport import capture, log, produce, read


def estimate(e,row):
    issued = bool(e.supplies_inference)
    values = dict(psi=float(e.psi),plugin=list(map(float,(e.plugin_std_error,*e.plugin_interval))),
                  issued=issued,label=e.support.label,row=e.support.row,reason=e.support.reason,
                  status=str(e.inference),scale=str(e.interval_scale),df=e.effective_df,
                  public=None,frame=None,frame_support=row["support"])
    if issued:
        values["public"] = list(map(float,(e.std_error,*e.ci)))
        values["frame"] = [float(row[x]) for x in ("psi","std_err","ci_lower","ci_upper")]
    return values


def fit(cell,seed,fit_seed):
    start = monotonic()
    f = law.frame(cell,seed,fit_seed)
    folds = law.partitions(fit_seed)
    codes = (2*f.A1+f.A2).to_numpy()
    c = np.bincount(codes,minlength=4).tolist()
    train = [np.bincount(codes[folds!=j],minlength=4).tolist() for j in range(5)]
    pairs = (c[:2],c[2:],[sum(c[:2]),sum(c[2:])])
    info = min((u*v/(u+v) if u+v else 0.) for u,v in pairs)
    absent = [j for j,t in enumerate(train) if min(t)==0]
    expected = ("missing" if min(c)==0 else "floor" if info<5 else
                "split" if absent else "return")
    row = dict(cell=cell,seed=seed,fit_seed=fit_seed,counts=c,k=c[2],training=train,
               rare_W1=int(f.W.to_numpy()[codes==2].sum()),info=info,expected=expected)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        try:
            result = StructuralNestedMean(
                {"a":1,"n":0},reference="n",blip_features={1:[],2:["A1"]},
                outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),
                n_folds=5,random_state=fit_seed).fit(
                    f,outcome="Y",treatment=["A1","A2"],baseline=["W"],
                    time_varying=[[],["L2"]],family="gaussian")
        except CleverlyError as exc:
            row.update(refusal=type(exc).__name__,message=str(exc))
        else:
            report = result.to_frame().set_index("estimand")
            ratios = np.concatenate(result.structural_diagnostics.identification_ratio)
            row.update(folds_match=bool(np.array_equal(result.folds.assignment,folds)),
                       fitted_ratios=ratios.tolist(),
                       estimates={k:estimate(result.estimates[k],report.loc[k]) for k in law.KEYS})
    row["warnings"] = dict(Counter(x.category.__name__ for x in caught))
    row["messages"] = {x.category.__name__:str(x.message)[:600] for x in caught}
    if "estimates" in row:
        # Independent reconstruction is diagnostic only. Retain the original fit on mismatch.
        try:
            row["wiring"] = law.wiring(f,result,folds)
        except (ValueError,ArithmeticError,np.linalg.LinAlgError) as exc:
            row["wiring_error"] = str(exc)
    log("attempt",**row,seconds=monotonic()-start,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def ids(meta):
    cell = meta["cell"]
    _,data,split,_ = SETS[cell]
    for i in range(meta["start"],meta["stop"]):
        yield cell,data+i,split+i


def attempts(meta):
    for ident in ids(meta):
        yield ident,fit,ident


def validate(meta,rows):
    for ident,r in zip(ids(meta),rows,strict=True):
        check((r["cell"],r["seed"],r["fit_seed"])==ident and r["event"]=="attempt"
              and r["seconds"]>0 and r["rss_kib"]>0,"attempt",ident)
        c = r["counts"]
        check(len(c)==4 and sum(c)==2000 and c[2]==r["k"] and 0<=r["rare_W1"]<=c[2]
              and len(r["training"])==5 and all(sum(t)==1600 for t in r["training"])
              and all(sum(col)==4*x for col,x in zip(zip(*r["training"]),c,strict=True)),
              "counts",ident)
        check(set(r["warnings"])==set(r["messages"]),"warning record",ident)
        check(("refusal" in r)!=("estimates" in r),"ambiguous return",ident)
        if "estimates" in r:
            check(set(r["estimates"])==set(law.KEYS),"target set",ident)
        else:
            check(r["refusal"] and r["message"],"refusal",ident)


def inventory(cell,rows):
    check(len(rows)==SETS[cell][0],"inventory size")
    if cell=="tail":
        p6 = float(law.tail_mass()[0])
        loss = float(5*binom.sf(5,400,law.P)*(1-law.P)**1600/binom.sf(5,2000,law.P))
        n = len(rows)
        tests = {"six":(sum(r["k"]==6 for r in rows),n,p6,n),
                 "clump":(sum(any(t[2]==0 for t in r["training"]) for r in rows),n,loss,n),
                 "rare_W1":(sum(r["rare_W1"] for r in rows),sum(r["k"] for r in rows),.75,0)}
        for tag,(k,m,p,bad) in tests.items():
            log("sampler",name=tag,k=k,n=m,p=p,actual=binomtest(k,m,p).pvalue,
                mutation=binomtest(bad,m,p).pvalue)
    log("inventory",attempts=len(rows),expected=Counter(r["expected"] for r in rows),
        refusal=Counter(r["refusal"] for r in rows if "refusal" in r),
        returned=sum("estimates" in r for r in rows),below_six=sum(r["k"]<6 for r in rows),
        warned=sum(bool(r["warnings"]) for r in rows),performance="deferred")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode",choices=["main"])
    parser.add_argument("out",type=Path)
    parser.add_argument("cell",choices=SETS)
    parser.add_argument("--plans",required=True)
    parser.add_argument("--start",type=int)
    parser.add_argument("--stop",type=int)
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--verify",action="store_true")
    command.add_argument("--summary",action="store_true")
    a = parser.parse_args()
    root = Path(os.environ["SN_MAIN_ROOT"]).resolve()
    check(git(root,"rev-parse","HEAD")==LIBRARY and not git(root,"status","--porcelain")
          and Path(cleverly.__file__).resolve()==root/"src/cleverly/__init__.py"
          and Path(law.__file__).resolve()==ROOT/"probes/R/sn_correct.py","library/pilot pin")
    check(OUT==a.out and os.environ["SN_MAIN_REV"]==a.plans and not list(OUT.rglob(".pending-*")),
          "stage or pending files")
    stamp = proof(a.plans,JOB)
    cell = a.cell
    size = SETS[cell][0]//WIDTH
    begin,end = (0,size) if a.summary else (a.start,a.stop)
    check((a.summary and a.start is a.stop is None) or
          (not a.summary and begin in range(0,size,STEP) and end==min(size,begin+STEP)),
          "window")
    folder = OUT/"main"/cell
    existing = {f"{i:05d}.json.gz" for i in range(end if a.summary or a.verify else begin)}
    check(folder.is_dir() and not folder.is_symlink()
          and {p.name for p in folder.iterdir()}==existing,"chunk tree")
    batch = [(folder/f"{i:05d}.json.gz",dict(stamp=stamp,cell=cell,chunk=i,
              start=i*WIDTH,stop=(i+1)*WIDTH)) for i in range(begin,end)]
    _,truth = capture(law.exact_law,.5 if cell=="dense" else law.RARE)
    log("start",stamp=stamp,truth=truth,cell=cell,first=begin,end=end)
    if a.summary:
        inventory(cell,[r for path,meta in batch for r in read(path,meta,validate)])
    elif a.verify:
        for path,meta in batch:
            rows = read(path,meta,validate)
            log("verify",chunk=meta["chunk"],attempts=len(rows),sha256=sha256(path.read_bytes()).hexdigest())
    else:
        with ProcessPoolExecutor(max_workers=7,mp_context=get_context("spawn")) as pool:
            jobs = [pool.submit(produce,t,attempts,validate) for t in batch]
            try:
                for done in as_completed(jobs):
                    log("published",**done.result())
            except BaseException:
                for job in jobs:
                    job.cancel()
                raise
    log("complete",cell=cell,first=begin,end=end)


if __name__=="__main__":
    main()

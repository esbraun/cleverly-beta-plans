"""Replay known longitudinal rule draws from BASE, with no changes to the library."""
import argparse
import csv
import inspect
import json
import platform
import subprocess
import sys
import time
import warnings
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import cleverly
import numpy as np
import pandas as pd
import scipy
import cleverly.longitudinal.estimator as E
from cleverly.inference.influence import one_value
from tests.studies import default_band_properties as bands, sdr_repeated_properties as sdr
from tests.studies.evidence.schema import reported_inference

here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here))
from replay_gates import frame_mask, constant

root=Path(cleverly.__file__).resolve().parents[2]
print(root.name+"/src/cleverly/__init__.py")
commit=subprocess.check_output(["git","-C",root,"rev-parse","HEAD"],text=True).strip()
assert commit=="edd7cb45c590c772503660c31868caca9dd77a6e"
assert Path(bands.__file__).resolve().is_relative_to(root/"tests")
original=E._parameter_status
def levels(data,fit):
    h=fit.horizon
    step=next(s for s in fit.scored_nodes if s.time==h)
    y=np.asarray(data.event_by(h,fit.cause) if data.is_survival else data.outcome_at(h),float)
    mask=(data.weights>0)&data.uncensored_through(h)&step.trained_on&(step.clever!=0)&np.isfinite(y)
    if data.is_survival and h>1:
        mask &= data.event_free_through(h-1)
    scale=float(np.max(abs(y[mask]),initial=0))
    if one_value(y[mask],scale): return []
    hits=[]
    for t in range(h):
        a=data.treatment[:,t]
        for b in np.unique(a[mask]):
            z=y[mask&(a==b)]
            if one_value(z,scale):
                hits.append((h,fit.cause,t+1,float(b),float(z[0]),len(z)))
    return hits

def pair(fit,key,drawn):
    out={}
    for on in (False,True):
        hits=[]
        def status(data,inference,*read,**kw):
            value=original(data,inference,*read,**kw)
            flags=[hit for f in read for hit in levels(data,f)]
            hits.extend(flags)
            return E.precedent_status((value,E.CONSTANT_NODE_STATUS)) if on and flags else value
        side={}
        with patch.object(E,"_parameter_status",status), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                reader=fit
                if on and fit is sdr._fit_drawn:
                    source=inspect.getsource(fit)
                    assert source.count("result[estimand].std_error")==1
                    ns=dict(vars(sdr),reported_inference=reported_inference)
                    exec(source.replace("result[estimand].std_error","reported_inference(result[estimand])[0]"),ns)
                    reader=ns[fit.__name__]
                side["rows"]=reader(key,drawn)
            except Exception as e:
                side["failure"]=type(e).__name__+" "+str(e)
        side["flags"]=sorted(set(hits),key=str)
        out["on" if on else "off"]=side
    return out

def tasks(study,start,end):
    if study=="longitudinal-repeated-sdr":
        spec=next(x for x in sdr.FIT_SETS if x[0]=="correction_necessity")
        for (key,) in sdr._payloads((spec,))[start:end]:
            x=sdr._draw(key)
            keep=(x.A1==1)&(x.C1==1)
            for t in (2,3):
                keep &= (x[f"A{t}"]==(x[f"Y{t-1}"]>0))&(x[f"C{t}"]==1)
            if constant(x.Y3.to_numpy(),keep.to_numpy(),[x.A2.to_numpy(),x.A3.to_numpy()]):
                yield key[0],key[2],key[4],sdr._fit_drawn,key,x
    else:
        for key in bands._payloads():
            label,i,n,count,seed=key[0]
            if label not in ("survival_crossfit","competing_crossfit") or not start<=i<end: continue
            x=bands._draw(key)
            if any(frame_mask(x,"long")):
                yield label,i,seed,bands._fit_replication,key,x

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("study",choices=["default-simultaneous-bands","longitudinal-repeated-sdr"])
    parser.add_argument("checkpoint",type=Path)
    parser.add_argument("--start",type=int,default=0)
    parser.add_argument("--end",type=int,default=2400)
    parser.add_argument("--pairs",type=int,default=2)
    args=parser.parse_args()
    stamp=dict(commit=commit,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,pandas=pd.__version__,study=args.study,start=args.start,end=args.end,
               readers={p.name:sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),here/"replay_gates.py",Path(bands.__file__),Path(sdr.__file__),Path(inspect.getfile(bands.joint_coverage_rows))]})
    print(stamp)
    path=args.checkpoint
    saved=json.loads(path.read_text()) if path.exists() else dict(stamp=stamp,results=[],cpu=0)
    assert saved["stamp"]==stamp
    if saved.get("stop"): raise SystemExit(saved["stop"])
    start=time.process_time()
    for label,i,seed,fit,key,x in tasks(args.study,args.start,args.end):
        if any((label,i)==(r["label"],r["index"]) for r in saved["results"]): continue
        if len(saved["results"])>=args.pairs: break
        print(label,i,seed,flush=True)
        result=pair(fit,key,x)
        for side,v in result.items():
            print(side,v["flags"],v.get("failure",len(v.get("rows",[]))))
        saved["results"].append(dict(label=label,index=i,seed=seed,**result))
        if any("failure" in v for v in result.values()): saved["stop"]="STOP required reader failed"
        if fit is sdr._fit_drawn and repr(result["off"].get("rows"))!=repr(result["on"].get("rows")):
            saved["stop"]="STOP Class A rows differ"
        saved["cpu"]+=time.process_time()-start
        start=time.process_time()
        tmp=path.with_suffix(".partial")
        tmp.write_text(json.dumps(saved,default=str,indent=2)+"\n",newline="\n")
        tmp.replace(path)
        print("CPU seconds",saved["cpu"],flush=True)
        if saved.get("stop"): raise SystemExit(saved["stop"])
        if len(saved["results"])>=args.pairs: break

if __name__=="__main__": main()

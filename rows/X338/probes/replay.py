"""Replay committed property IDs, screening for a necessary condition of any change."""
import json, warnings
from pathlib import Path
import numpy as np
import cleverly.longitudinal.estimator as E
import cleverly.longitudinal.blip as B
from tests.studies import (
    longitudinal_mtp_properties as mtp, stochastic_categorical_ltmle_properties as pol,
    longitudinal_sdr_properties as sdr, longitudinal_repeated_crossfit_properties as rep,
    in_sample_design_width_longitudinal_properties as width, hazard_multinode_properties as multi,
    projection_thin_cells as thin, blip_projection_properties as blip, hazard_msm_properties as haz)
warnings.simplefilter("ignore")
old=E._msm_estimates
orig=B.fit_prefix_retention
def spy(data,msm_fits,**kw):
    for m in msm_fits:
        acc["causes"]+=1
        acc["terms"]+=len(m.model.terms)
        for x in m.fits:
            acc["small"]+=int(E._admits_small(x))
            acc["clip"]+=int(x.omitted_curve_scaled is not None)
            acc["floor"]+=int(E.LongitudinalResult._max_truncated(x)[0]>.05)
    return old(data,msm_fits,**kw)
def retention(*args,**kwargs):
    obj=orig(*args,**kwargs)
    acc["pre"]+=int(np.any(np.cumprod(obj.factors,axis=1)!=obj.cumulative) or np.any(obj.cumulative<.01))
    return obj
E._msm_estimates=spy
B.fit_prefix_retention=retention
def cases(i):
    for mod in (mtp,pol,sdr):
        for family,label,config,n,R,law in mod.FIT_SETS:
            if "msm" not in label: continue
            def run():
                d=mod._draw_fit_set((family,label,config,i,n,R,law))
                if mod is sdr: return mod.msm_fit(d[0],"logit" if label.endswith("logit") else "identity")
                return mod.msm_fit(d)
            yield mod.__name__.split(".")[-1]+"."+label,run
    for name in ("calibration_m","band_m"):
        key=(name,i,rep.FIT_SETS[name][-1])
        yield "repeat."+name,lambda:rep.fit_set_rows(key,rep.draw(key))
    key=("msm_4k",i,20000)
    yield "width",lambda:width._fit_replication(key,width._draw(key))
    for mod in (multi,haz):
        for family,stream,config,n,R,label in mod.FIT_SETS:
            if mod is multi and label!="msm": continue
            key=((family,stream,config,i,n,R,label),)
            yield mod.__name__.split(".")[-1]+"."+family+"."+stream+"."+config,lambda:mod._fit_key(key,mod._draw(key))
    for k in blip.smoke_keys(1,start=i):
        yield "blip."+str(blip.cell_of(k)),lambda:blip.fit_keys([k])
    for k,c in thin.CELLS.items():
        if c.law.family in ("ltmle","sdr","hazard","blip"):
            yield "thin."+k,lambda:thin.kept_fit(c,lambda a:thin.sample_rng(k,i,a))
log=Path(__file__).with_name("replay.ndjson")
seen={(a["name"],a["id"]) for a in map(json.loads,log.open())} if log.exists() else set()
for i in range(10):
    for name,func in cases(i):
        if (name,i) in seen: continue
        acc=dict(name=name,id=i,causes=0,terms=0,small=0,clip=0,floor=0,pre=0)
        try:
            func()
            assert acc["causes"]>0
        except Exception as ex:
            print(name,type(ex).__name__,str(ex)[:120],flush=True)
            continue
        with log.open("a",newline="\n") as h: print(json.dumps(acc),file=h)
        if any(acc[x] for x in ("small","clip","floor","pre")): print(acc,flush=True)
    print("completed",i,flush=True)

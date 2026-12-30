"""Few-event cells that the plan keeps in the replay: clipping and the joint rule, first ids of the property stream."""
import sys; K=int(sys.argv[1]); names=sys.argv[2].split(","); sys.argv=["x","zzz","0"]
exec(open("/tmp/rv/margin.py").read())
from tests.studies import working_model_few_events as few, working_model_few_events_law as fl
from lib import rule
for nm in names:
    c=few.CELLS[nm]; tot=dict(fits=0,clipfits=0,lowR=0,hold=0,terms=0,refused=0); mn=9; t=time.process_time(); hold={}
    for s in range(K):
        try:
            fr=fl.draw(c.law,few.sample_rng(nm,s,0)); acc.update(min=9.,pre=9.,clip=0); f=fl.fit(c.law,fr)
        except Exception as ex: tot["refused"]+=1; continue
        tot["fits"]+=1; tot["clipfits"]+=acc["clip"]>0; mn=min(mn,acc["min"],acc["pre"])
        if hasattr(f,"repeats") and len(getattr(f.repeats[0],"msm_fits",()))==1 and acc["clip"]:
            r=rule(f)
            for k,v in r.items():
                tot["terms"]+=1; tot["lowR"]+=v["R"]<.95; tot["hold"]+=v["hold"]
                if v["hold"]: hold[k,v["pub"]]=hold.get((k,v["pub"]),0)+1
    print(nm,"n",c.law.n,"bound",getattr(getattr(f,"config",None),"g_bounds",None),"min",round(mn,5),tot,hold,"targets",c.targets,"sec/fit",round((time.process_time()-t)/K,2),flush=True)

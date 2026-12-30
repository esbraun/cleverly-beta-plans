import sys; sys.argv=["x","zzz","0"]
exec(open("/tmp/rv/margin.py").read())
import importlib
def go(tag,f,ids):
    mn=9.;cl=0;n=0;er=0;t=time.process_time()
    for i in ids:
        acc.update(min=9.,pre=9.,clip=0)
        try: f(i)
        except Exception as ex: er+=1; msg=type(ex).__name__+str(ex)[:120]; continue
        n+=1; mn=min(mn,acc["min"],acc["pre"]); cl+=acc["clip"]
    print(tag,"fits",n,"errors",er,(msg if er else ""),"smallest",round(mn,5),"clipped",cl,"sec",round((time.process_time()-t)/max(len(ids),1),2),flush=True)
from tests.studies import blip_projection_ladder_properties as lp, blip_projection_ladder as l1
go("ladder L-2000",lambda i:lp.fit_keys(lp.smoke_keys(1,start=i)),range(8))
def prim(i):
    from tests.studies import blip_projection as bp
    import inspect
    fr=l1.draw_scenario(l1.PRIMARY_SCENARIO,l1.PRIMARY_N,i)[0]
    sc=bp.SCENES[l1.PRIMARY_SCENARIO]; key=[k for k in blip.smoke_keys(1,start=i)]
    raise RuntimeError(str([x for x in dir(bp) if "fit" in x.lower()]))
go("ladder L-1000",prim,range(1))
from tests.studies import canonical_longitudinal_msm as cm, canonical_crossfit_longitudinal_msm as cc, long_horizon_properties as lh
print("longitudinal_msm bounds",cm.G_BOUNDS,"crossfit",cc.G_BOUNDS)

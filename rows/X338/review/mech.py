"""Cost of a screen that fits only the mechanism: stop each fit once every plan's scored minimum is known."""
import sys; sys.argv=["x","zzz","0"]
exec(open("/tmp/rv/margin.py").read())
import cleverly.longitudinal.sequential as S, itertools
class Stop(Exception): pass
of=E.fit_mechanism
def fm(data,plans,*a,**k):
    m=of(data,plans,*a,**k)
    raise Stop(m)
def ti(name,i):
    for nm,f in cases(i):
        if nm==name:
            acc.update(min=9.,pre=9.,clip=0); t=time.process_time()
            try: f(); e=""
            except Stop: e="stopped after mechanism"
            except Exception as x: e=type(x).__name__+str(x)[:80]
            return time.process_time()-t,e
for name in ("repeat.calibration_m","blip.scene/n_sl","blip.scene/p_cf","blip.scene/q_cf","hazard_msm_properties.iterated_mean_difference.overlap.both_correct"):
    E.fit_mechanism=of; a=ti(name,1); E.fit_mechanism=fm; b=ti(name,1); print(name,"full",round(a[0],2),a[1],"mechanism of the first fit",round(b[0],2),b[1],flush=True)

"""Compare with today's fit, shared nuisance, at ordinary scale."""
from unit import base,trial,cal,ec,np
from tests.studies import score_assessment as sa
from tests.studies.evidence.seeds import stream_seed
import warnings, time, sys
warnings.simplefilter("ignore")
raw=sa.fit_group

def run(group,n,phase):
    log=group.scale=="log_ratio"
    diff=[]
    cpu=[]
    for i in range(n):
        seed=stream_seed(sa.STUDY,phase,group.label,i)
        d,_=sa.draw_from_seed(group.label,group.n,seed)
        results=[]
        def capture(*args,**kw):
            results.append((args,kw))
            return base(*args,**kw)
        ec.score_assessment=capture
        start=time.process_time()
        try:
            old=raw(group,d,random_state=i)
        except Exception as ex:
            print("base failed",i,str(ex)[:90])
            continue
        elapsed=time.process_time()-start
        args,kw=results[0]
        a=base(*args,**kw)
        try:
            start=time.process_time()
            b=trial(*args,**kw)
            c=cal(*args,**kw) if log else b
            cpu.append([elapsed,time.process_time()-start])
            delta=[]
            for (_,k,e),(_,_,r),(_,_,p) in zip(a.rows(),b.rows(),c.rows()):
                h=p if k.startswith("calibration") else r
                if e.support.label!=h.support.label or e.inference!=h.inference:
                    print("change",group.label,i,k,e.support.label,e.inference,h.support.label,h.inference,flush=True)
                delta.append([abs(h.psi-e.psi),abs(h.plugin_std_error-e.plugin_std_error),
                              abs(h.score-e.score),np.max(abs(h.influence_curve-e.influence_curve))])
            diff.append(np.max(delta,axis=0))
        except Exception as ex:
            print("second failed",group.label,i,a.status,type(ex).__name__,str(ex)[:160],flush=True)
    if diff: print(group.label,len(diff),"max",np.max(diff,axis=0),"cpu",np.mean(cpu,axis=0),flush=True)

if __name__=="__main__":
    for g in sa.GROUPS:
        if g.scale=="log_ratio" and "dr" not in g.kind:
            run(g,int(sys.argv[1]),"se_ratio_pilot")

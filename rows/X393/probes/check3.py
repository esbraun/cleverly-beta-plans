from replay3 import case,run
import time

def mark(x):
    for draw in x.repeats:
        b=draw.replay_recipe.node_bounds
        if not b or not draw.fits:
            continue
        last=max(f.horizon for f in draw.fits.values())
        for f in draw.fits.values():
            if f.hazard is not None:
                if not f.hazard.converged:
                    for c,nodes in b.items():
                        for t in nodes:
                            if t<=last:
                                return ("hazard",c,t,f.hazard.failure)
            else:
                for s in f.steps:
                    u=s.fluctuation
                    if s.time in b.get(f.cause,{}) and u is not None and not u.converged:
                        return ("mean",f.regimen.label,f.cause,f.horizon,s.time)
    return None

if __name__=="__main__":
    start=time.process_time()
    for seed,h,p in [(90000,False,.08),(412,True,.10),(90000,False,.10),(393,False,.32)]:
        covers=[]
        for b in (True,False):
            x,refs,w=run(*case(seed,h,b,p))
            e=list(x.estimates.values())[0 if h else 1]
            before=(e.psi,e.std_error,e.ci,e.support)
            hits=[i for i,r in enumerate(refs) if mark(r)]
            assert before==(e.psi,e.std_error,e.ci,e.support)
            covers.append(e.ci[0]<=p<=e.ci[1])
            print(seed,p,b,x.converged,hits,mark(refs[hits[0]]) if hits else None,e.ci,covers[-1])
            if (seed,p) in [(90000,.08),(412,.10),(393,.32)]:
                assert bool(hits)==(b and seed!=393)
        print("truth would flag bounded-only miss",covers==[False,True])
    print("CPU seconds",time.process_time()-start)

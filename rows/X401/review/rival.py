from narrow import *
import patch, multi
"""law lo hi: shown coefficients with a hit, under the rival."""
def run(fitter,truth,rng,tag):
    c=Counter(); t=time.time()
    for i in rng:
        d=fitter[0](i)
        patch.S._set_variance=patch._old
        try: r=fitter[1](d)
        except Exception as x: c[type(x).__name__]+=1; continue
        H=hits(r); c["fits"]+=1
        if not any(H.values()): continue
        base={k:r.estimates[k].supplies_inference for k in H}
        patch.on(); q=fitter[1](d)
        for k,h in H.items():
            if not h or not base[k]: continue
            e=r.estimates[k]; cov=e.ci[0]<=truth[k]<=e.ci[1]
            c[k[12:-1],"rival shows" if q.estimates[k].supplies_inference else "rival withholds","cov" if cov else "MISS"]+=1
    print(tag,{str(k):v for k,v in c.items()},round(time.time()-t),"s",flush=True)
if __name__=="__main__":
    warnings.simplefilter("ignore"); law=sys.argv[1]; lo,hi=map(int,sys.argv[2:4])
    from both import panel
    if law=="codex": run((panel,lambda d:fit(d,SDR)),{"msm_regimen[a]":.0432,"msm_regimen[intercept]":1-.8*.999},[i for i in range(lo,hi) if not panel(i).pipe(lambda d:d.Y2[d.B==1].sum())],law)
    else: run((lambda i:draw(law,i)[0],lambda d:fit(d,SDR)),draw(law,0)[1],range(lo,hi),law)

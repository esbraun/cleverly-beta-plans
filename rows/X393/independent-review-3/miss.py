"""Per-fit precision of the alert, the silent misses, and hazard failure codes."""
import sys; sys.argv=[sys.argv[0],sys.argv[1],"0",sys.argv[2]]
import numpy as np
exec(open(__import__("pathlib").Path(__file__).with_name("own.py")).read().split("rows = []")[0])
case=sys.argv[1]
al=[];sil=[]
for s in range(int(sys.argv[3])):
    kw,nb,data=make(case,s)
    x,refs,ws=fit(LTMLE(node_bounds=nb,**kw),data); z,zr,zw=fit(LTMLE(**kw),data)
    W=[witness(q) for q in refs]; h=sum(w is not None for w in W)
    R={k:v.std_error/z.estimates[k].std_error for k,v in x.estimates.items() if v.supplies_inference and z.estimates[k].supplies_inference and z.estimates[k].std_error>0}
    if not R: continue
    if h and x.converged:
        al.append(min(R.values()))
        if case.startswith("haz"): print(s,"alert",h,W[[w is not None for w in W].index(True)],round(min(R.values()),3),[{(f.hazard.converged,f.hazard.failure,f.hazard.algorithm,len(f.hazard.targets)) for f in q.fits.values()} for q,w in zip(refs,W) if w][:2])
    if not h and min(R.values())<.93:
        k=min(R,key=R.get); print(s,"SILENT",k,round(R[k],3),"se",x.estimates[k].std_error,z.estimates[k].std_error,"psi",x.estimates[k].psi,z.estimates[k].psi)
        print("   bounded refits",[round(q.estimates[k].psi,4) for q in refs]); print("   free refits   ",[round(q.estimates[k].psi,4) for q in zr])
        print("   free fit converged",z.converged,"free refits converged",[q.converged for q in zr],"free warnings",[str(w.message)[:110] for w in zw][:2],"bounded",[str(w.message)[:110] for w in ws][:2])
al=np.array(al); print(case,"alerted converged fits",len(al),"with some interval ratio<.95",int((al<.95).sum()),"<.9",int((al<.9).sum()))

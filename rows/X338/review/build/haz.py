exec(open("base_defs.py").read())
# saturated by plan at the last horizon
lab=list(P)
def sat(l,h,w): return np.column_stack([np.ones(len(w)),np.full(len(w),float(str(l)=="e")),np.full(len(w),float(str(l)=="a"))])
S=MSM(design=sat,terms=("n","e","a"),design_kind="known")
for sm in ("hazard",):
  for clus in (0,1):
    for b in ((.12,1.),(.25,1.)):
      try:
        f=go(LTMLE,6000,True,b,1,clus,P,S,survival_model=sm,horizons=[3],**(dict(targeting="one_step") if sm=="hazard" else {})); q=go(LTMLE,6000,True,b,1,clus,P,None,survival_model=sm,horizons=[3],**(dict(targeting="one_step") if sm=="hazard" else {}))
        print(sm,clus,b); 
        A=list(f.estimates.items()); B=[(k,v) for k,v in q.estimates.items()]
        for k,v in A: print("  msm",k,round(v.psi,5),v.bound_ratio,v.omission_reach,v.inference)
        for k,v in B: print("  plan",k,round(v.psi,5),v.bound_ratio,v.omission_reach,v.inference)
      except Exception as x: print(sm,clus,b,type(x).__name__,str(x)[:300])

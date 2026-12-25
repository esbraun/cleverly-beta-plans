from b1 import *
PL={"never":(0,0,0),"always":(1,1,1),"p100":(1,0,0),"p110":(1,1,0),"p011":(0,1,1)}
def sat(labels,link="identity"):
    def X(label,h,w):
        n=len(w);return np.column_stack([np.ones(n)]+[np.full(n,float(str(label)==l)) for l in labels[1:]])
    return MSM(design=X,terms=("1",*labels[1:]),link=link,design_kind="known")
def frame(seed,J=24):
    f=law.draw(law.DESIGNS_BY_NAME["k3_l2_none_end"],J,"equal40",seed);g=f[law.ID].to_numpy(int);r=np.random.default_rng([seed,5])
    A=f[["A1","A2","A3"]].to_numpy().copy()
    in_=(A==(1,1,0)).all(1);A[in_&(g>=4)]=(1,1,1)
    for c in range(4):
        rows=np.flatnonzero(g==c);r.shuffle(rows);A[rows[in_[rows]]]=(1,1,1);A[rows[:20]]=(1,1,0)
    f[["A1","A2","A3"]]=A;return f
if __name__=="__main__":
    from cleverly.longitudinal import Regimen
    d=law.DESIGNS_BY_NAME["k3_l2_none_end"];f=frame(3)
    for fam in ds.FAMILIES:
        for msm in(sat(tuple(PL)),None):
            c=law.columns(d);y=c.pop("outcome")
            e=ds.subject(d,24,fam,"estimated",**({"reference":None,"msm":msm} if msm else {}));e.regimens={k:Regimen(k,v) for k,v in PL.items()}
            r=e.fit(f,outcome=y,id=law.ID,**c)
            for m,q in r.estimates.items():
                if "p110" in m or m in("msm_regimen[1]","ey_regimen[never]","msm_regimen[always]","ate_regimen[always vs never]"):
                    try:ci=np.round(q.ci,3)
                    except Exception as x:ci=type(x).__name__
                    print(fam,m,"%.6f %.6f"%(q.psi,q.std_error),"df",round(q.reference_df or 0,3),"floor",getattr(q,"estimand_floor",None),"eff",q.effective_clusters,q.inference,ci,q.support)

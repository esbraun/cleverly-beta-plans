from part2_probes import *
d0=frame(np.arange(150)).assign(wt=1.); d0.loc[i,"V"]=d0.loc[i,"A"]; d0.loc[i[0],"V"]=1-d0.A[i[0]]
for w0 in (1e-22,1e-21,3e-20,1e-19,1e-18,1e-16,1e-14,1e-10,1e-8):
    d0.loc[i[0],"wt"]=w0; o=[]
    for s in (0,1):
        try: r=fit(d0.assign(V=d0.V+s),**msm(additive=True),targeting_scheme="fold",outcome_learner=DummyRegressor(),columns={"weights":"wt"}).single(); o.append(f"{list(r.estimates.values())[1].psi:.6f}")
        except Exception as e: o.append(type(e).__name__)
    print(w0,o)

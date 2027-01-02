import warnings; warnings.simplefilter("ignore")
exec(open("out/p1.py").read().split("f=P.forest")[0])
from cleverly.plotting._sensitivity import truncation
Y3=Y1.copy(); Y3[A==1]=1; Y3[np.flatnonzero(A==1)[:5]]=0
r3=list(m(Y3).values())[0] if hasattr(m(Y3),"values") else m(Y3)[0]
print([(c.code,c.count,c.non_events,c.where) for c in r3["ate"].cautions])
c=r3.sensitivity.truncation_curve() if hasattr(r3.sensitivity,"truncation_curve") else r3.diagnostics.truncation_curve()
f=truncation(c,estimand="ate"); print("TRUNC",*P.notes(f),sep="\n  ")
print(str(r3.summary()).split("Notes:")[1])
print(r3["ate"].to_dict()["caution_counts"][:3])
for e in("ate","ey1"):
    try: print("MB",r3.sensitivity.marginal_bounds(estimand=e,gamma=[1,1.5]).summary())
    except Exception as x: print("MB",type(x).__name__,str(x)[:900])
print([k for k in dir(r3.sensitivity) if not k.startswith("_")])
print("STATUS",r3.inference_status if not callable(r3.inference_status) else r3.inference_status(), {k:e.inference for k,e in r3.estimates.items()})

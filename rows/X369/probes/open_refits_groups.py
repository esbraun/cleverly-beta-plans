"""Fold choices of the silent fitted samples; groups by open refits; overlap with the fixed plan's silent samples.

    PYTHONPATH=<copy with held.patch> python open_refits_groups.py <design> <folder of open_refits.py output>"""
import sys, glob, collections
folder, sys.argv = sys.argv[2], ["x", sys.argv[1], "0", "0"]
exec(open(__file__.replace("_groups", "")).read())
from scipy.stats import t
R=[x for p in glob.glob(f"{folder}/{sys.argv[1]}-4*.txt") for x in map(str.split,open(p)) if x[1]=="limited" and x[3]=="1" and int(x[4])>0]
S={x[0]:x for x in R if x[2]=="fitted"}; O={x[0] for x in R if x[2]=="one"}
c=lambda x: abs(float(x[6]))<t.ppf(.975,float(x[8]))*float(x[7])
G=collections.defaultdict(list); P=collections.Counter()
for k,x in S.items():
    n=int(x[4]); G["1" if n==1 else "2-3" if n<4 else "4+"].append(c(x))
    rng=np.random.default_rng(int(k)); n=J*m; A=rng.integers(2,size=n); picked.clear()
    d=pd.DataFrame(dict(id=np.repeat(np.arange(J),m),W=rng.normal(size=n),A=A,Y=rng.binomial(1,np.where(A,p1,p0))))
    r=LTMLE([DynamicRegimen("q",(FittedPolicy("low",fit=step,target="fold_average"),))],outcome_learner=outcome(),treatment_learner=LogisticRegression(),n_folds=V,random_state=0,simultaneous=False,**limited).fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
    P[tuple(picked[:V])]+=1
print(sys.argv[1],{k:(sum(v),len(v)) for k,v in sorted(G.items())},"choices",dict(P),"overlap",len(O&set(S)))

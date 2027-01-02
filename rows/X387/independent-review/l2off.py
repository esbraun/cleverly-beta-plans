"""LTMLE and TMLE rule means at a constant level: ordinary status (check off) and restored status, repaired or not."""
import sys
sys.argv=["x","/home/user/x387","0","0","/dev/null"]
exec(open("same.py").read().split("out={}")[0])
from collections import Counter
c=Counter()
def con(o,e): return (o.ci[0]>=e.ci[0] and o.ci[1]<=e.ci[1]) if o.supplies_inference and e.supplies_inference else None
for i in range(80):
    g=np.random.default_rng([38,i]); n=int(g.choice([80,300,1000])); q=float(g.choice([.02,.1,.5])); p=float(g.choice([.01,.3,.98]))
    w=g.uniform(size=n); a=g.binomial(1,.4,n); l=g.binomial(1,.5,n); b=g.binomial(1,.4,n); y=g.binomial(1,np.where((b==1)&(w>1-q),p,.4))
    f=pd.DataFrame(dict(W=w,A=a,L=l,B=b,Y=y))
    R=DynamicRegimen("rule",(1,lambda h:(h["W"]>1-q).astype(float)),rule_kind="known")
    def run():
        return LTMLE({"rule":R},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=1).fit(f,outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],["L"]]).estimates["ey_regimen[rule]"]
    try: e=run()
    except Exception: continue
    if e._level_source is None: continue
    LTMLE._check_levels=False; o=run(); LTMLE._check_levels=True
    c[n,o.inference,o.support.label,"->",e.inference,e.support.label,"contains",con(o,e),"same V",o.variance==e.variance]+=1
for k,v in c.items(): print(v,*k)

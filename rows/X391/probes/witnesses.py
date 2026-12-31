"""Current fits, designs and actual reported limits."""
from rev2 import gate, update, np
from noise import trial, sample, run, fit, Exact, random_partition
import single
import imbalance

assert not gate([1]*5)
assert not update(np.ones(10),2)
run(2,'fold')
assert not gate([1,2]*5)
assert not update(np.array([8,72]*5),80)
assert update(np.full(10,8),16)
b=trial(3)
v=b.estimates['att']
print('ATT3',v.psi,v.ci)
from grid import evaluate
hits=[]
for block in range(32):
    for i in range(100):
        z=sample(3,[391,3,block,i])
        vals=dict(evaluate(3,b,z,check=False))
        hits.append([vals[k][0] for k in ('att cv','att stack')])
print('ATT3',np.mean(hits,0))
for V in [5,10,50]:
    n=100*V
    m=100
    rows=[]
    j=np.array([t for _,t in random_partition(n,V,seed=0)])
    for i in range(400):
        rng=np.random.default_rng([39107,i,V])
        x=rng.uniform(-1,1,n)
        a=(rng.random(n)<.1).astype(int)
        k=a[j].sum(1)
        if k.min()==0 or k.max()==m:continue
        z=single.pd.DataFrame(dict(x=x,a=a,y=5+x+a*(1+x),w=1.))
        b=fit(z,t='att',n_folds=V,cv_evaluation=True,outcome_learner=Exact(),g_bounds=(.05,.95)).single()
        e=b.estimates['att']
        t=b.cv_targeting.pooled['att']
        rows.append([gate(k),k.min()>=8,e.ci[0]<=1<=e.ci[1],t.ci[0]<=1<=t.ci[1]])
    s,o,c,d=np.array(rows).T
    print('ATT full',V,len(s),s.sum(),o.sum(),'held,shown hits fold,stack',[(c[g].sum().item(),d[g].sum().item()) for g in (~s,s)],flush=True)

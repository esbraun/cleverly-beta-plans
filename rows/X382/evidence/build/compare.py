"""Native fits, no prototype installed. Run once in each worktree."""
import hashlib, json, os, sys, warnings, pickle
from datetime import datetime
from pathlib import Path
import cleverly
from cleverly import provenance
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/'src')
here=Path(__file__).resolve().parent
review=here.parents[1]/'evidence-review'
tree=Path.cwd().name
class Fixed(datetime):
    @classmethod
    def now(cls,tz=None):
        return cls(2026,12,30,tzinfo=tz)
provenance.datetime=Fixed
src=(review/'simple.py').read_text(encoding='utf8')
exec(src.split('mods=')[0]+src[src.index('LR,OLS='):src.index('def run(')]+src[src.index('P={"LTMLE"'):src.index('for nm,f in P.items()')])
from cleverly.exceptions import DataError
rows={}
def record(group,key,r):
    es=r.estimates
    nums=[]; statuses=[]
    for name,e in es.items():
        spread=[e.std_error,*e.ci,e.pvalue] if e.supplies_inference else []
        nums.extend([e.psi,e.plugin_std_error,*e.plugin_interval,*spread])
        statuses.append([name,e.inference,e.support.label,e.node is not None,e.supplies_inference])
    raw=np.asarray(nums,dtype='<f8').tobytes()+b''.join(np.asarray(e.influence_curve,dtype='<f8').tobytes() for e in es.values())
    rows[group+'/'+str(key)]=[hashlib.sha256(raw).hexdigest(),[float(e.psi) for e in es.values()],statuses]
    return statuses
def panel(nm,f,d,k,key):
    result=f().fit(d,**k)
    a=record('masked',key,result)
    oracle=f().fit(d[d.wt>0].reset_index(drop=True),**k)
    b=record('deleted',key,oracle)
    if tree=='tmle': assert a==b,(key,a,b)
    def control(group,frame,options):
        try: record(group,key,f().fit(frame,**options))
        except DataError as e:
            assert "GLM:" in str(e)
            rows["refusal/"+group+key]=[str(e),[],[]]
    control('positive',d.assign(wt=1.+d.W),k)
    if key.endswith('/7') or key.endswith('/'+str(ks[0])):
        control('unweighted',d,dict(k,weights=None))
for nm,f in P.items():
    for label,keys,samp,k in [('one',seeds,t.sample,kw),('two',ks,tv,two)]:
        if nm=='IPSI' and label=='one': continue
        for i in keys: panel(nm,f,samp(i),k,f'{nm}/{label}/{i}')
    print(nm,len(rows),flush=True)
d=t.sample(7)
d.loc[(d.A==1)&(d.Y1==0)&(d.index%4==0),'Y2']=1.
for weight in ('wt',None):
    record('control','G-comp'+str(weight),P['G-comp']().fit(d.assign(wt=1.+d.W),**dict(kw,weights=weight)))
for nm,f in M.items():
    for i in seeds:
        d=t.sample(i)
        record('projection',nm+str(i),f().fit(d,**kw))
        record('positive',nm+str(i),f().fit(d.assign(wt=1.+d.W),**kw))
from sklearn.tree import DecisionTreeRegressor
cost=(review/'cost.py').read_text(encoding='utf8')
exec(cost[cost.index('for i in range(20)'):cost.index('                a,b=run')].replace('for f in(1,4):','for f in (1,):')+"""
                record('cost',f'{i}/{ln}/{c.__name__}',g().fit(d,**k))
""")
from tests.unit import test_riesz_longitudinal as rz, test_joint_stack as joint
for mode in ['weighted','static']:
    record('control','riesz/'+mode,rz._pair(mode)[1])
record('control','joint',joint._captured()[0])
from tests.unit import test_mtp_tuned_caps as mtp
record('control','fold average',mtp._fold_average_fit(mtp.lawq.sample(1500,11))[0])
for opt in [dict(survival_model='hazard'),dict(n_folds=3),dict(step_bound=.5),dict(node_bounds={2:(0.,.95)})]:
    opts=dict(L,simultaneous=False,n_folds=1,reference='b')|opt
    if 'survival_model' in opt: del opts['pseudo_learner']
    d=t.sample(7)
    for w in ['positive','unweighted']+(['masked-hazard'] if 'survival_model' in opt else []):
        record('control',w+str(opt),LTMLE(ab,**opts).fit(d.assign(wt=1.+d.W) if w=='positive' else d,**dict(kw,weights=None if w=='unweighted' else 'wt')))
for i in range(4):
    d=t.sample(7)
    d.wt=1.+d.W
    d.wt*=np.where(np.arange(len(d))%4==i,.5,1.5)
    record('positive','multiplier'+str(i),t.fit(d,LTMLE))
print('native records',len(rows))
(here/(tree+'-records.json')).write_text(json.dumps(rows,sort_keys=True)+'\n',encoding='utf8',newline='\n')
if tree=='tmle':
    base=json.loads((here/'base-records.json').read_text())
    assert base.keys()==rows.keys()
    for g in sorted(set(k.split('/')[0] for k in rows)):
        names=[k for k in rows if k.startswith(g+'/')]
        def diff(k): return max((abs(x-y) for x,y in zip(rows[k][1],base[k][1],strict=True)),default=0.)
        print(g,len(names),'bit-identical',sum(rows[k]==base[k] for k in names),'max point change',max(map(diff,names)),flush=True)
        for k in names:
            if g in ('cost','projection'): assert base[k][2]==rows[k][2] and diff(k)<=1e-12,k
            elif g=='masked': assert diff(k)<=1e-10,k
            else: assert base[k]==rows[k],k
    for route in P:
        names=[k for k in rows if k.startswith('masked/'+route+'/')]
        print(route,len(names),'matched deletion, max point change',max(map(diff,names)))
    print('max difference after deletion',max(abs(x-y) for k in rows if k.startswith('masked/LTMLE/one/') for x,y in zip(rows[k][1],rows[k.replace('masked','deleted')][1])))


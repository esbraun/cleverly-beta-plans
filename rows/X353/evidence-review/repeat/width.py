import sys,importlib.abc,subprocess,json
from pathlib import Path
rev=sys.argv[1]
if rev!='head':
    class Source(importlib.abc.MetaPathFinder,importlib.abc.Loader):
        def find_spec(self,name,*a):
            if name in changed:return importlib.util.spec_from_loader(name,self)
        def exec_module(self,m):
            f=changed[m.__name__]
            m.__file__=str(Path('tmle')/f)
            exec(compile(git('show',rev+':'+f),f,'exec'),vars(m))
    def git(*args):return subprocess.check_output(['git','-C','tmle',*args]).decode()
    changed={f[4:-3].replace('/','.'):f for f in git('diff','--name-only',rev,'ad1c3101','--','src').splitlines()}
    sys.meta_path.insert(0,Source())
import numpy as np,pandas as pd
from tests.unit.test_boundary_node_variance import _fit,_frame
from tests.unit.test_boundary_node_mass import LTMLE,CellMeans,logistic,LinearRegression,DynamicRegimen,drawn,share_of,quiet
data={}
def add(tag,r):
    for k,a in r.estimates.items():
        data[tag+k]=[float(x).hex() for x in [a.psi,a.variance,*(a.ci if a.supplies_inference else [])]]
for hz in (False,True):
    for folds in (1,2):
        add(str((hz,folds)),_fit(_frame(),hazard=hz,n_folds=folds))
add('repeat',_fit(_frame(quiet={1:(2,3)}),hazard=True,n_folds=2,repeats=2))
add('cluster',_fit(_frame(quiet={1:(2,3)},cluster_size=10,weighted=True),hazard=True,n_folds=2))
rng=np.random.default_rng(36)
n=5000
w=np.arange(n)%2
a=rng.binomial(1,.5,n)
y=rng.binomial(1,.2,n)
b=rng.binomial(1,np.where(w,.01,.5))
df=pd.DataFrame(dict(W=w,A1=a,Y1=y,A2=np.where(y,np.nan,b),Y2=np.maximum(y,(1-b)*rng.binomial(1,.2,n))))
plan=DynamicRegimen('plan',(drawn(lambda h: share_of(.5,h),'half'),1))
for opt in ({},{'ratio_trim':.9},{'g_bounds':(.25,1.)}):
    r=quiet(lambda:LTMLE({'plan':plan},outcome_learner=logistic(),treatment_learner=CellMeans(),pseudo_learner=LinearRegression(),n_folds=1,random_state=0,simultaneous=False,**opt).fit(df,treatment=['A1','A2'],outcome=['Y1','Y2'],baseline=['W']))
    add(str(opt),r)
    for k,e in r.estimates.items():
        if e.node:
            print(opt,k,sum(w*b*(1-y)),e.psi,e.inference,e.ci if e.supplies_inference else '-',e.node.loadings.nodes)
path=Path(__file__).parent
if rev!='head':
    (path/(rev+'.out')).write_text(json.dumps(data)+'\n',newline='\n')
else:
    for key in ['20d12fd2','fcae02df']:
        old=json.loads((path/(key+'.out')).read_text())
        for tag in ['(','cluster','repeat','{']:
            keys=[k for k in data if k.startswith(tag)]
            for k in keys:
                if len(data[k])==4 and len(old[k])==4:
                    width=lambda v:float.fromhex(v[3])-float.fromhex(v[2])
                    if width(data[k])<width(old[k]):print('narrower',k,width(data[k]),width(old[k]))
            print(key,tag,len(keys),sum(old[k]==data[k] for k in keys),'smaller',sum(float.fromhex(data[k][1])<float.fromhex(old[k][1]) for k in keys))

import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import numpy as np, pandas as pd, warnings; warnings.simplefilter("ignore")
from scipy.special import expit
from tests.studies import snmm_clustered_thin as S
from cleverly.longitudinal import _structural_leverage as SL
from cleverly.inference import _projection_leverage as L
log=[]; real=SL._unit_roots
def spy(V,P,T):
    o=real(V,P,T); n=np.linalg.norm(o[0],2,axis=(1,2)); g=int(np.argmax(n)); log.append((n[g],np.linalg.eigvals(o[0][g]).real.max())); return o
SL._unit_roots=spy
from cleverly.longitudinal import StructuralNestedMean
res={}
for J in (8,12,25):
  for binary in (0,1):
    out=[];bad=0
    for x in range(60):
        rng=np.random.default_rng([J,binary,x]); size=np.maximum(4,(40*np.exp(rng.normal(0,.5,J))).astype(int)); c=np.repeat(np.arange(J),size); n=c.size
        w=rng.normal(size=n)+rng.normal(0,.5,J)[c]; pj=expit(rng.normal(0,1.2,J))[c]
        a=rng.binomial(1,pj); l=.5*w+.4*a+rng.normal(size=n); b=rng.binomial(1,pj)
        m=-1.5+w+.5*a+.5*l+.5*b*(1+a); y=rng.binomial(1,expit(m-2)).astype(float) if binary else m+rng.normal(size=n)
        f=pd.DataFrame(dict(W=w,A1=a,L2=l,A2=b,Y=y,id=c,weight=np.exp(rng.normal(0,1,n)))); log.clear()
        try:
            StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:["W"],2:["A1"]},n_folds=5,random_state=1,simultaneous=False,**S.floor.learners("glm")).fit(f,family="binomial" if binary else "gaussian",outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]],id="id",weights="weight")
        except Exception as e: bad+=1; err=repr(e)[:80]; 
        out+=log
    q=np.array(out) if out else np.zeros((1,2)); print(J,binary,"calls",len(out),"bad",bad,"norm q50/max",q[:,0].round(2).max(),np.median(q[:,0]).round(2),"eig max",q[:,1].max().round(2),"max norm/eig",(q[:,0]/np.maximum(q[:,1],1e-9)).max().round(2), err if bad else "")

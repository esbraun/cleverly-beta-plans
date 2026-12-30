"""An independent cluster delete-one calculation for both errors on a weighted fit."""
from pathlib import Path
import numpy as np, warnings,pickle
from tests.unit.test_score_silent_cells import assess,frame,pattern,LogisticRegression
from cleverly import effect_curves as ec
warnings.simplefilter('ignore')
d=frame(pattern(1200,0.,1.)).assign(seen=lambda x:(x.index%11!=0).astype(int))
d.loc[d.seen==0,"Y"]=np.nan
d['wt']=np.where(d.psu==0,0.,1+d.psu%7)
s=.15+.25*d.W.to_numpy()
for scale in ['difference','log_ratio']:
 for missing in [False,True]:
  data=d if missing else frame(pattern(1200,0.,1.)).assign(wt=d.wt)
  extra=dict(missingness='seen',missingness_learner=LogisticRegression()) if missing else {}
  for replay in [False,True]:
   calls=[]
   original=ec.score_assessment
   ec.score_assessment=lambda *a,**kw:calls.append((a,kw))
   try: assess(data,scale,weights='wt',cluster='psu',**extra)
   finally:ec.score_assessment=original
   (fit,rows,_),opts=pickle.loads(pickle.dumps(calls[0])) if replay else calls[0]
   reads=[]
   lost=ec._pair_lost
   def check(D,p,w,pair,curve):
    delta,tau=lost(D,p,w,pair,curve)
    B=np.vstack([p.numerators_t,p.numerators_r])
    y=np.concatenate(pair.risk)*np.tile(w>0,2)/pair.size
    left=y-B@np.linalg.solve(B.T@B,B.T@y)
    v=w*(p.weight_t*(p.y-p.q_t)*left[:len(w)]+p.weight_r*(p.y-p.q_r)*left[len(w):])
    def se(x,weighted):
     mass=np.bincount(D.cluster,weights=w if weighted else np.ones(len(w)))
     use=mass>0
     share=mass[use]/mass.sum()
     total=np.bincount(D.cluster,weights=x)[use]
     a=(total-share*total.sum())/(1-share)
     return np.sqrt((len(a)-1)/len(a)*(a@a))/len(w)
    expected=(abs(v.mean())+2*se(v,True))/se(curve/pair.size,True)
    alternative=(abs(v.mean())+2*se(v-v.mean(),False))/se(curve/pair.size,False)
    np.testing.assert_allclose(tau,expected,rtol=1e-10)
    reads.append((delta,tau,alternative))
    return delta,tau
   ec._pair_lost=check
   try:
    try:original(fit,rows,{'S':s,'Z':s+1e-11*np.sign(s)},**opts)
    except ec.DataError as ex:assert 'too close' in str(ex)
    else:raise AssertionError()
   finally:ec._pair_lost=lost
   assert len(reads)==1
   print(scale,missing,replay,'delta, tau, unweighted tau',reads[0])

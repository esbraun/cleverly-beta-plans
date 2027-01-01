"""Ill-conditioned but ordinary bases: a raw polynomial of a year or an age. Base vs guard. args: kind seed"""
from guard import *
import sys,warnings
from sklearn.linear_model import LogisticRegression
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE
from time import process_time
kind,mx=sys.argv[1],1500
warnings.simplefilter('ignore')
def go(d,terms,design,walk):
    rec=[]
    def spy(*a,**k):
        s,f=walk(*a,**k); rec.append(f); return s,f
    with patch.object(h,'walk_curve',spy):
        r=LTMLE({'treat':1,'control':0},n_folds=1,msm=MSM(design=design,terms=terms,design_kind='known',link='logit'),
          outcome_learner=LogisticRegression(),treatment_learner=L.DummyClassifier(),censoring_learner=L.DummyClassifier(),max_iter=mx,**L.HAZARD).fit(
          d,treatment='A',outcome=['Y1','Y2'],baseline=['W'],censoring=['C1','C2'],time_varying=[[],[]])
    return r,rec[0]
for seed in range(int(sys.argv[2])):
    d=L.frame(500,seed=[7,seed]); x=d.W.to_numpy()
    deg=2
    if kind=='year2': d.W=2010+np.clip(np.round(3*x),-9,9)
    if kind=='age2': d.W=50+10*x
    if kind=='age3': d.W=50+10*x; deg=3
    if kind=='income2': d.W=40000+12000*x
    if kind=='year1': d.W=2010+np.clip(np.round(3*x),-9,9); deg=1
    if kind=='centred2': pass
    terms=('one','a')+tuple('w%d'%k for k in range(1,deg+1))+tuple('aw%d'%k for k in range(1,deg+1))
    def design(label,horizon,z):
        w=np.asarray(z['W'],float); a=float(str(label)=='treat')
        P=[w**k for k in range(1,deg+1)]
        return np.column_stack([np.ones_like(w),np.full_like(w,a)]+P+[a*p for p in P])
    o=[]
    for w in (h.walk_curve,fixed):
        t=process_time()
        try:
            r,f=go(d,terms,design,w); e=list(r.estimates.values())[1]
            o.append((f.n_iter,f.converged,'%.2g'%f.relative_score,'last %.2g'%f.trace[-1],'%.6g'%e.psi,'se %.3g'%e.plugin_std_error,'%.1fs'%(process_time()-t)))
        except Exception as ex: o.append((type(ex).__name__,str(ex)[:70]))
    print(kind,seed,'BASE',*o[0],'| GUARD',*o[1],flush=True)

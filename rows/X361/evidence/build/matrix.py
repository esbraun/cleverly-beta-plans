"""Enumerate unchanged and arithmetic-only controls. No prototype installation."""
import sys
sys.argv[1:]=['matrix']
from controls import digest, M, np, f, DRTMLE, warnings, Means, Shares, LogisticRegression, fit
from sklearn.linear_model import LinearRegression
from cleverly import SplitPlan
from cleverly.learners import random_partition
from cleverly._support import classify,support_for
from cleverly.validation import score_check
from routing2 import CausalData
from itertools import product
from pathlib import Path
def record(name,job,arithmetic=False):
 np.random.seed(361)
 with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    a=job()
 x=a.extra['drtmle']
 est=list(a.estimates.values())
 payload=[(draw.nuisance,draw.fluctuations) for draw in a.repeats]
 payload+=[[(e.psi,e.plugin_std_error,e.ci if e.supplies_inference else None,e.inference,e.influence_curve) for e in est],a.covariance(),score_check(a).rows,x]
 if not arithmetic:
    payload.extend([a.estimates,[(m.category.__name__,str(m.message)) for m in w],a.fit_warnings])
 print(name,digest(payload),est[0].psi,est[0].support.label,est[0].support.row,len(w),flush=True)
def job(kn,guard,route,order='drtmle',red='univariate',k='linear',n=5):
 cf=route!='sample'
 kw=M.reduced(k if isinstance(k,str) else 'linear')
 if isinstance(k,int):kw.update(dict(zip(kw,(Means(k),Shares(k),Means(k)))))
 if cf:
    kw.update(split_plan=SplitPlan.from_folds([random_partition(len(f),n,seed=i) for i in range(2)]),repeats=2)
 s=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),treatment_learner=LogisticRegression(C=np.inf,max_iter=2000),estimands=('ate','ey0','ey1'),guard=guard,cross_fit=cf,reduced_crossfit='pooled' if route=='pooled' else 'foldwise',update_order=order,reduction=red,n_folds=n,random_state=0,simultaneous=False,**kw)
 return s.fit(f,outcome='Y',treatment='A',covariates=['V','W'],treatment_probabilities={0:'p0',1:'p1'} if kn else None).single()
guards=[(),('Q',),('g',),('Q','g'),('g','Q')]
for kn,guard in product([False,True],guards):
 def projection():
    return M.fit(f,'binary','two',guard=guard,**M.reduced('linear'),**{}) if kn else DRTMLE(guard=guard,cross_fit=False,random_state=0,simultaneous=False,outcome_learner=LogisticRegression(C=np.inf,max_iter=2000),treatment_learner=LogisticRegression(C=np.inf,max_iter=2000),effect_modification=M.EffectModification(M.Linear(['V','W']),M.Modifiers(['V','W']),'difference'),**M.reduced('linear')).fit(f,outcome='Y',treatment='A',covariates=['V','W']).single()
 record('projection-'+str(kn)+'-'+''.join(guard),projection)
for kn,route,red,order in product([True,False],['sample','pooled','foldwise'],['univariate','bivariate'],['drtmle','benkeser']):
 for guard in guards:
    k='tree' if route=='foldwise' or not guard else 'linear'
    record(f"{kn}-{route}-{red}-{order}-{''.join(guard)}",lambda:job(kn,guard,route,order,red,k))
for kn,n in product([True,False],[5,10]):
 record(f'fold-{kn}-{n}',lambda:job(kn,guards[3],'foldwise',k=5,n=n))
for i,k in product(range(3),[4,5,20]):
 kw={list(M.reduced("cubic"))[i]:(Means,Shares,Means)[i](k)}
 record(f'width-{i}-{k}',lambda:fit(f,'cubic',False,**kw),k>4)
record('residual',lambda:fit(f,'r100',True),True)
df,_=M.draw('two','binary',1000,np.random.default_rng([991361,0,1000]))
record('pooled_est',lambda:fit(df,'linear',False,cross_fit=True,reduced_crossfit='pooled',reduced_outcome_learner=Means(100)),True)

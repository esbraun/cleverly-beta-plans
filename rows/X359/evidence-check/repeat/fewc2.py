# finding 4: paired few-cluster fits, today's guarded fit against a prototype of the corrected form (guard=() with C put in; Q_r out of fold, pooled targets)
import sys,time,warnings;warnings.simplefilter('ignore')
from unittest.mock import patch
from dataclasses import replace
from form import fit as proto
import numpy as np,pandas as pd
from cleverly.targets import base
from tests.studies import few_cluster_point_estimands as st, few_cluster_floor as fl
orig=base.effect_modification_coefficients
law,J,R=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);S0=int(sys.argv[4]);opt='projection_difference';key=(law,opt,J)
def head(frame):
    d=st.OPTIONS[opt].overrides
    def go():
        o=st.OPTIONS[opt];new=replace(o,overrides=lambda s,f:{**o.overrides(s,f),'guard':(),'reduced_crossfit':'pooled'})
        with patch.dict(st.OPTIONS,{opt:new}):return st.fit_result('drtmle_known',opt,law,frame,J)
    r=go();fold=np.empty(len(frame),int)
    for k,(tr,te) in enumerate(r.nuisance.folds):fold[te]=k
    def corrected(y,t,h,model,w,scaler,obs,corrections=None,**kw):
        q=np.column_stack([t.arms[k] for k in(0,1)]);a=kw['treatment'].astype(int);g=frame[['g0','g1']].to_numpy()
        C=proto(model.design,a,y,g,q,w,fold,degree=1,solve=False)[4];pr=model.project
        def ch(self,p,ww):
            f=pr(p,ww);return replace(f,beta=f.beta-np.linalg.solve(f.jacobian,(ww[:,None]*C).mean(0)))
        with patch.object(type(model),'project',ch):return orig(y,t,h,model,w,scaler,obs,{1.:C,0.:0*C},**kw)
    with patch.object(base,'effect_modification_coefficients',corrected):return go(),r
spec=st.law(law);T=st.truths(opt,spec);out=[];t0=time.time()
for i in range(S0,S0+R):
    fr=st.draw(law,J,opt,st.draw_seed(law,opt,J,i,'property'));fr,_=st.positivity_frame(key,i,'property',fr)
    b=st.fit_result('drtmle_known',opt,law,fr,J);h,o=head(fr)
    for e in b.estimates:
        for nm,res in(('base',b),('head',h),('ord',o)):
            x=res.estimates[e];df=x.reference_df or np.inf
            from scipy.stats import t as T_;wd=bool(fl.trigger_of(x))
            out.append((e,i,nm,x.psi-T[e],x.plugin_std_error,(not wd)and abs(x.psi-T[e])<=T_.ppf(.975,df)*x.plugin_std_error,wd))
z=pd.DataFrame(out,columns='e i nm err se hit wd'.split());z.to_pickle(f'fewc_{law}_{J}_{S0}.pkl')
print(law,J,R,round(time.time()-t0),'s')
for e,g in z.groupby('e'):
    p=g.pivot(index='i',columns='nm');sd=p.err.base.std()
    d=(p.err['head']-p.err.base)/sd;lo=p.hit.base.astype(int)-p.hit['head'].astype(int)
    print('  ',e,f"base cover {p.hit.base.mean():.3f} head {p.hit['head'].mean():.3f} ord {p.hit['ord'].mean():.3f} | shift/SD {d.mean():+.3f} 99% half {2.576*d.std()/R**.5:.3f} | spread ratio {p.err['head'].std()/sd:.3f} SE ratio {p.se['head'].mean()/p.se.base.mean():.3f} | hits lost {int((lo>0).sum())} gained {int((lo<0).sum())} net {lo.mean():+.3f} 99% half {2.576*lo.std()/R**.5:.3f}",flush=True)

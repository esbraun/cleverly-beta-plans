"""Contrasts of a hazard fit over two causes or two horizons, and an average over modifiers with two causes.
usage: contrasts.py <draws> <law,...>
laws: two_<k>_<risk>_<own fall>_<other fall>  two causes, model 1, d, v, horizon 2: v of R, R less D, R plus D
      hor_<k>_<risk>_<fall>                    one cause, horizons 1 and 2, model 1, d, v, h, vh: vh, and v at horizon 2
      avg_<risk of R>_<risk of D>              two causes, 600 rows, 8 terms of three modifiers: average effect, average mean
silent: for some node and cause the thin rows at risk that follow a regimen share one value"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import sim,hz,numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,LongitudinalData
from cleverly.msm import MSM
from sklearn.linear_model import LogisticRegression
from scipy import stats
from joblib import Parallel,delayed
from cleverly.inference._projection_leverage import DecidingCombination
def one(name,seed):
    warnings.simplefilter('ignore'); hz.C.clear(); k_,*q=name.split('_'); r=np.random.default_rng(seed); T=2; J=1 if k_=='hor' else 2
    n=600 if k_=='avg' else 1000; x=r.normal(size=n); f=dict(X=x); v=np.zeros(n)
    if k_=='avg': r1=r2=None; rr=np.array([[float(q[0])]*2,[float(q[1])]*2]); mods=('B1','B2','B3'); f.update({m:r.binomial(1,z,n)*1. for m,z in zip(mods,(.5,.3,.1))})
    else:
        v[:int(q[0])]=1; f['V']=v; mods=('V','X'); rk=float(q[1]); rr=np.array([[rk,rk*float(z)] for z in q[2:2+J]])
    thin=v>.5; fol=np.ones(n,bool); sil=False
    al=np.ones(n,bool); a=r.binomial(1,.5,n)*1.; F=np.zeros((T+1,J,2)); S=np.ones(2); i=v.astype(int); nm='RD'[:J]
    for t in range(1,T+1):
        a0=a
        if t>1: a=r.binomial(1,.5,n)*1.
        fol&=(a==a0); z0=thin&al&fol
        u=r.uniform(size=n); lo=np.zeros(n); f['A%d'%t]=np.where(al,a,np.nan); new=al.copy()
        for j in range(J):
            hi=lo+rr[j][i]; ev=(u>=lo)&(u<hi); lo=hi; f['%s%d'%(nm[j],t)]=np.where(al,ev*1.,np.nan); new&=~ev; sil=sil or (z0.any() and np.ptp(ev[z0]*1.)==0)
        al=new; F[t]=F[t-1]+S*rr; S=S*(1-rr.sum(0))
    out={c:['%s%d'%(c,t) for t in(1,2)] for c in nm} if J>1 else ['R1','R2']
    d=LongitudinalData.from_frame(pd.DataFrame(f),outcome=out,treatment=['A1','A2'],baseline=list(mods))
    def des(label,h,data):
        o=np.ones(n); s=np.full(n,1. if 'always' in str(label) else 0.)
        if k_=='avg': b=[np.asarray(data[m],float) for m in mods]; return np.column_stack([o,s]+b+[s*z for z in b])
        V=np.asarray(data['V'],float); z=[o,s,V]; e=float(h==2) if h is not None else 1.
        return np.column_stack(z+([o*e,V*e] if k_=='hor' else []))
    terms={'avg':('1','d','b1','b2','b3','db1','db2','db3'),'two':('1','d','v'),'hor':('1','d','v','h','vh')}[k_]; p=len(terms)
    fin=F[T]
    if k_=='avg': c1=np.r_[0,1,0,0,0,.5,.3,.1]; c2=np.r_[1,0,.5,.3,.1,0,0,0]; Z=np.zeros(8); CN=[('effect',np.r_[c1,Z],0.),('mean',np.r_[c2,Z],fin[0,0])]
    elif k_=='two': e=np.eye(6); dd=fin[:,1]-fin[:,0]; CN=[('R',e[2],dd[0]),('R-D',e[2]-e[5],dd[0]-dd[1]),('R+D',e[2]+e[5],dd.sum())]
    else: e=np.eye(5); g1=F[1,0,1]-F[1,0,0]; g2=fin[0,1]-fin[0,0]; CN=[('vh',e[4],g2-g1),('v at 2',e[2]+e[4],g2)]
    try:
        res=LTMLE({'never':0,'always':1},outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,simultaneous=False,msm=MSM(design=des,terms=terms,design_kind='known',link='identity'),horizons=[1,2] if k_=='hor' else [2],survival_model='hazard',targeting='one_step',tol=1e-2).fit(d)
    except Exception as ex: return [dict(law=name,err=repr(ex)[:90])]
    es=list(res.estimates.values()); IC=np.column_stack([e.influence_curve for e in es]); b=np.array([e.psi for e in es]); des_=es[0].deciding[0].design; o=[]
    for lab,c,tv in CN:
        rep=((IC@c)**2).sum(); df=DecidingCombination(des_,c).deciding_df; crit=stats.t.ppf(.975,df) if 0<df<39 else 1.96
        s,err=hz.shares(c,rep); o.append(dict(law=name,c=lab,seed=seed,silent=bool(sil),shown=df>=2,cov=float(abs(b@c-tv)<=crit*np.sqrt(rep)/n),gap=err,s=s[-1]))
    return o
if __name__=='__main__':
    import contrasts as X
    N=int(sys.argv[1]); t=pd.DataFrame(sum(Parallel(4)(delayed(X.one)(l,s) for l in sys.argv[2].split(',') for s in range(N)),[]))
    if 'err' in t: print(t.err.value_counts().to_string()); t=t[t.err.isna()]
    q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    print('largest gap between the map and the solved loading',t.gap.max())
    for (l,c),d in t.groupby(['law','c'],sort=False):
        d=d[d.shown.astype(bool)]; w=d.s>.1; z=d.silent.astype(bool); print(l,c,'| today',q(d),'| withheld',q(d[w]),'| kept',q(d[~w]),'| silent',int(z.sum()),'withheld',int((w&z).sum()),'| varies',int((~z).sum()),'withheld',int((w&~z).sum()))

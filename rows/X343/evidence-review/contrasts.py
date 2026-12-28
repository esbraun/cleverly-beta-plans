"""Findings 1 and 3 on hazard fits: contrasts over two causes or two horizons, and an average over modifiers.
usage: contrasts.py <probes dir> <draws> <law,...> <out.csv>
laws: two_<k>_<risk>_<own fall>_<other fall>  two causes, model 1, d, v, horizon 2: v of R, R less D, R plus D
      hor_<k>_<risk>_<fall>                    one cause, horizons 1 and 2, model 1, d, v, h, vh: vh, and v at horizon 2
      avg_<risk of R>_<risk of D>              two causes, 600 rows, 8 terms of three modifiers: average effect, average mean
rules, each a share s:
  plan   : leading rows by the plan's weight summed over the cells and causes; silent part by the quotient, 0 where it is 0/0
  solved : leading rows by eta/(w max H) with the solved eta; silent part by the walk's own linear map
  last   : `solved` with the cells seen at the last node only, the slip of oth.compzone"""
import sys; sys.path.insert(0,sys.argv[1])
import sim,numpy as np,pandas as pd,warnings,copy
import cleverly.longitudinal.msm as M, cleverly.longitudinal.hazard as H
from cleverly.longitudinal import LTMLE,LongitudinalData
from cleverly.msm import MSM
from sklearn.linear_model import LogisticRegression
from scipy import stats
from joblib import Parallel,delayed
from cleverly.inference._projection_leverage import DecidingCombination
C={}
_w=H.MSMTargets.walk_piece
def wp(self,state,inputs,horizons): C['w']=(self,state,inputs,tuple(horizons)); return _w(self,state,inputs,horizons)
H.MSMTargets.walk_piece=wp
_r=H.read_constant_cells
def rc(data,model,fits): C.setdefault('f',[]).append((data,model,fits)); return _r(data,model,fits)
H.read_constant_cells=rc
_c=H.correct_working_model
def cw(p,j,data,**k): C['j']=j; return _c(p,j,data,**k)
H.correct_working_model=cw
def shares(a,rep):
    tg,state,inputs,hz=C['w']; data,model,_=C['f'][0]; n=data.n; w=np.asarray(data.weights,float); J=len(C['f']); T=max(hz)
    p=model.n_terms; K=model.design.shape[1]; G=(np.linalg.inv(C['j']).T@a).reshape(J,p)
    ph=np.einsum('icp,jp->jic',model.design,G)                       # loading of cell c for cause j's block
    Pc=np.zeros((K,n,T)); Ac=np.zeros((K,n,T,J)); ones=np.ones_like(model.design)
    for c in range(K):
        W=np.zeros_like(model.weights); W[:,c]=model.weights[:,c]
        mc,tc=copy.copy(model),copy.copy(tg); object.__setattr__(mc,'design',ones); object.__setattr__(mc,'weights',W); object.__setattr__(tc,'model',mc)
        s,e=tc._walk_design(state,inputs,hz)
        Pc[c]=s[:,:T,0]; Ac[c]=e[:,:T,:,0]
    pc=tg.walk_piece(state,inputs,hz); U=(pc.design(np.arange(n))@np.linalg.inv(C['j']).T@a).reshape(n,-1,J)*w[:,None,None]; R=np.asarray(pc.residual).reshape(n,-1,J)
    fits=[f[2] for f in C['f']]; causes=[f[0].cause for f in fits]
    hm=np.zeros((n,T))
    for f in fits[0]:
        for nd in f.scored_nodes: hm[:,nd.time-1]=np.maximum(hm[:,nd.time-1],np.abs(nd.clever)*nd.trained_on)
    out={}; hid=dict(plan=0.,solved=0.,last=0.); err=0.
    for l in range(J):
        obs,val=M.cell_outcomes(data,fits[l]); obs=obs&(w[:,None]*model.weights>0)
        lst=np.stack([f.scored_nodes[-1].trained_on for f in fits[l]],1)&obs
        def parts(ob):
            F=np.zeros((J,n,K))
            for j in range(J):
                if ob.any() and np.abs(G[j]).max()>0: F[j][ob]=sim.part(model.design[ob],val[ob],G[j])
            return F
        F,Fl=parts(obs),parts(lst); B=dict(plan=[],solved=[],last=[])
        for t in range(T):
            sh=np.stack([(np.asarray(data.event_by(t+1),float)>0)|(f.horizon==t+1) for f in fits[l]],1)
            ls=np.stack([np.full(n,f.horizon==t+1) for f in fits[l]],1)
            def through(X): return w*sum(Pc[c][:,t]*X[l][:,c]-sum(Ac[c][:,t,j]*X[j][:,c] for j in range(J)) for c in range(K))
            eta=U[:,t,l]; err=max(err,np.abs(through(ph)-eta).max()/max(np.abs(eta).max(),1e-300))
            live=hm[:,t]>0; y=np.nan_to_num(np.asarray(data.event_by(t+1,causes[l]),float)); s2=np.mean(R[live,t,l]**2)
            lp=w*sum(Pc[c][:,t]*ph[:,:,c].sum(0) for c in range(K)); fp=w*sum(Pc[c][:,t]*(F[:,:,c].sum(0)*sh[:,c]) for c in range(K))
            z=np.abs(lp)>1e-9*max(np.abs(w*sum(Pc[c][:,t]*np.abs(ph[:,:,c]).sum(0) for c in range(K))).max(),1e-300)
            q=np.divide(eta*fp,lp,out=np.zeros(n),where=z); d=np.where(live,w*hm[:,t],1.)
            B['plan'].append((np.where(z,lp/d,0.)[live],eta[live],q[live],y[live],s2))
            B['solved'].append(((eta/d)[live],eta[live],through(F*sh)[live],y[live],s2))
            B['last'].append(((eta/d)[live],eta[live],through(Fl*ls)[live],y[live],s2))
        for k in B: s=sim.share2(B[k],rep)[-1]; hid[k]+=rep*s/(1-s) if s<1 else np.inf
    return {k:(v/(v+rep) if np.isfinite(v) else 1.) for k,v in hid.items()},err
def one(name,seed):
    warnings.simplefilter('ignore'); C.clear(); k_,*q=name.split('_'); r=np.random.default_rng(seed); T=2; J=1 if k_=='hor' else 2
    n=600 if k_=='avg' else 1000; x=r.normal(size=n); f=dict(X=x); v=np.zeros(n)
    if k_=='avg': r1=r2=None; rr=np.array([[float(q[0])]*2,[float(q[1])]*2]); mods=('B1','B2','B3'); f.update({m:r.binomial(1,z,n)*1. for m,z in zip(mods,(.5,.3,.1))})
    else:
        v[:int(q[0])]=1; f['V']=v; mods=('V','X'); rk=float(q[1]); rr=np.array([[rk,rk*float(z)] for z in q[2:2+J]])
    al=np.ones(n,bool); a=r.binomial(1,.5,n)*1.; F=np.zeros((T+1,J,2)); S=np.ones(2); i=v.astype(int); nm='RD'[:J]
    for t in range(1,T+1):
        if t>1: a=r.binomial(1,.5,n)*1.
        u=r.uniform(size=n); lo=np.zeros(n); f['A%d'%t]=np.where(al,a,np.nan); new=al.copy()
        for j in range(J):
            hi=lo+rr[j][i]; ev=(u>=lo)&(u<hi); lo=hi; f['%s%d'%(nm[j],t)]=np.where(al,ev*1.,np.nan); new&=~ev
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
        s,err=shares(c,rep); o.append(dict(law=name,c=lab,seed=seed,shown=df>=2,cov=float(abs(b@c-tv)<=crit*np.sqrt(rep)/n),err=err,**s))
    return o
if __name__=='__main__':
    import contrasts as X
    N=int(sys.argv[2]); t=pd.DataFrame(sum(Parallel(4)(delayed(X.one)(l,s) for l in sys.argv[3].split(',') for s in range(N)),[])); t.to_csv(sys.argv[4],index=False)
    if 'err' in t and t.err.dtype==object: print(t.err[t.err.map(type)==str].value_counts().to_string()); t=t[t.shown.notna()]
    q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    print('largest relative gap between the direct map and the solved loading',t.err.max())
    for (l,c),d in t.groupby(['law','c'],sort=False):
        d=d[d.shown.astype(bool)]; print(l,c,'| today',q(d),*(f"| {k}: withheld {q(d[d[k]>.1])}, kept {q(d[d[k]<=.1])}" for k in('plan','solved','last')))

import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd, dataclasses, proto2 as P
from one_value import one_value
from cleverly.longitudinal import StructuralNestedMean, structural as S
from cleverly.learners import GLM
from cleverly.inference.influence import influence_variance
def one_scaled(D,z,w,y,tol=1e-3):
    # candidate: rows scaled by their residual design (what they can contribute), and a tolerance on what the other rows hold
    m=np.linalg.norm(z/np.sqrt(np.mean(z**2,axis=0)),axis=1); k=(w>0)&(m>0); d=D[k]*m[k,None]; d=d/np.sqrt(np.mean(d**2,axis=0)); d=d@np.linalg.inv(np.linalg.qr(d,mode='r'))
    v,c=np.unique(y[k],return_inverse=True); cnt=np.bincount(c); out=np.zeros(len(d),bool)
    for j in np.flatnonzero(cnt>1):
        g=c==j; e,Q=np.linalg.eigh(d[g].T@d[g]); N=Q[:,e>1-tol]
        if N.shape[1]: out|=g&(np.linalg.norm(d@N,axis=1)>1e-6*np.linalg.norm(d,axis=1))
    f=np.zeros(len(y),bool); f[np.flatnonzero(k)]=out; return f
def analyze(res):
    st,sol,data=P.CAP['stage'],P.CAP['sol'],P.CAP['data']; n=data.n; w=sol.weights; T=P.rowroot(st,sol); mu=S._reference_curve(st,sol.psi,w,T)[1]
    regs=P.CAP['regimens'] or []; ref=P.CAP['reference']
    lev={g.label:S._level_curve(sol,S._regimen_inputs(data,P.CAP['nodes'],g.codes),T,mu) for g in regs}
    load={f'ey_regimen[{k}]':v[2] for k,v in lev.items()}
    blips=[k for k in res.estimates if k.startswith('blip[')]
    pairs={k:tuple(f'ey_regimen[{x}]' for x in k[12:-1].split(' vs ')) for k in res.estimates if k.startswith('ate_regimen')}
    des=S._reference_design(st,sol,np.arange(n),{b:i for i,b in enumerate(blips)},load,pairs)
    F=np.column_stack([one_value(np.hstack([S._phi(data,nd),st.z[nd.time-1]]),w,st.y) for nd in P.CAP['nodes']])
    F2=np.column_stack([one_scaled(np.hstack([S._phi(data,nd),st.z[nd.time-1]]),st.z_res[(nd.time,nd.time)],w,st.y) for nd in P.CAP['nodes']])
    out={}
    for k in blips+list(pairs):
        h,x=des._curve_parts({k:1.}); Sig=(w[:,None]*x).T@x/w.sum(); v=lambda C:np.einsum('it,ts,is->',C,Sig,C)
        h0=h.copy(); h0[:,:F.shape[1]][F]=0; h1=h.copy(); h1[:,:F.shape[1]][F2]=0; u=np.einsum("it,ts,is->i",h,Sig,h); u=u/u.sum(); vals=np.unique(st.y,return_inverse=True)[1]; ev=(1-np.bincount(vals,u).max())/np.sum(u**2); share2=ev; share=1-v(h0)/v(h); d=des.deciding_df({k:1.})
        c=T[:,blips.index(k)] if k in blips else lev[pairs[k][0][11:-1]][1]-lev[pairs[k][1][11:-1]][1]
        e=res[k]; b=dataclasses.replace(e,influence_curve=c,variance=float(influence_variance(c,None)))
        if round(d+1)<40: b=dataclasses.replace(b,deciding_df=d)
        out[k]=dict(psi=e.psi,share=share,share2=share2,d=d,today=e.ci,new=b.ci,se0=e.std_error,se=b.std_error)
    return out,F
def fit(f,feat,kind,regs=None,tv=('L2',),base=('W',),ref=None,folds=5,seed=1,**k):
    G=lambda q:GLM(family=q); cont=k.pop('cont',False); tl=k.pop('tl',None) or G('binomial')
    return StructuralNestedMean(regs,reference=ref,blip_features=feat,n_folds=folds,random_state=seed,simultaneous=False,outcome_learner=G('binomial' if kind=='bin' else 'gaussian'),treatment_learner=tl,regression_learner=G('gaussian')).fit(f,outcome='Y',treatment=['A1','A2'],baseline=list(base),time_varying=[[],list(tv)],family='binomial' if kind=='bin' else 'gaussian',**k)
def report(name,O,target,truth):
    A=[o[target] for o in O]; psi=np.array([a['psi'] for a in A]); sh=np.array([a['share'] for a in A]); ev=np.array([a["share2"] for a in A]); hid=(sh>.10)|(ev<.5)|(np.array([a["d"] for a in A])<2)
    cov=np.array([a['new'][0]<=truth<=a['new'][1] for a in A]); c0=np.array([a['today'][0]<=truth<=a['today'][1] for a in A]); sd=psi.std(ddof=1)
    z=np.abs(psi-truth)<1.96*sd; se=np.array([a['se'] for a in A])
    f=lambda x:f"{x.mean():.3f}" if len(x) else '-'
    print(f"{name} {target}: fits {len(A)} SD {sd:.4f} median d {np.median([a['d'] for a in A]):.1f} | withheld {hid.mean():.3f} | coverage today all {f(c0)}, withheld(today) {f(c0[hid])}, shown(new) {f(cov[~hid])} | oracle {f(z)} | shown SE<SD/3: {np.mean(se[~hid]<sd/3) if (~hid).any() else 0:.3f}, coverage there {f(cov[~hid][se[~hid]<sd/3])} | median share {np.median(sh):.3f} | events<.5 {np.mean(ev<.5):.3f} median events {np.median(ev):.2f} label {np.mean((sh>.01)&(sh<=.10)):.3f} [mean bias {psi.mean()-truth:+.4f}]",flush=True)

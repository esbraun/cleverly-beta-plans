"""Prototype of the X327 rule on StructuralNestedMean, by capturing the solved stage of a real fit."""
import dataclasses, numpy as np
from cleverly.longitudinal import structural as S
from cleverly.inference import _projection_leverage as L
from cleverly.inference.influence import influence_variance
CAP={}
_orig=S.StructuralNestedMean._estimates
def _spy(self,data,nodes,regimens,reference,stage,solution,status,classification=None):
    out=_orig(self,data,nodes,regimens,reference,stage,solution,status,classification)
    CAP.update(data=data,nodes=nodes,regimens=regimens,reference=reference,stage=stage,sol=solution); return out
S.StructuralNestedMean._estimates=_spy
def designs(stage):
    T=len(stage.sizes); P=stage.offsets[-1]; n=stage.y.shape[0]
    U=np.zeros((n,T,P)); D=np.zeros((n,T,P))
    for t in range(1,T+1):
        U[:,t-1,stage.offsets[t-1]:stage.offsets[t]]=stage.z_res[(t,t)]
        for j in range(t,T+1): D[:,t-1,stage.offsets[j-1]:stage.offsets[j]]=stage.z_res[(t,j)]
    return U,D
def corrected(stage,sol):
    """rows: the V W^-1 root with one weighted pooled covariance of the node residuals."""
    U,D=designs(stage); w=sol.weights; n=len(w); r=np.column_stack(sol.residuals)
    U=U*w[:,None,None]; Gi=np.linalg.inv(sol.gram)/n
    Sig=(w[:,None]*r).T@r/w.sum(); C=np.linalg.cholesky(Sig).T
    F=(C@U)@Gi.T                       # psi scale factors, V_i=F'F
    V=np.swapaxes(F,1,2)@F; tot=V.sum(0)
    M=Gi@np.swapaxes(U,1,2)@D          # pull in the psi scale
    ev,Q=np.linalg.eigh(tot); W=(Q/np.sqrt(ev)).T; Wi=Q*np.sqrt(ev)
    root,own,_=L._unit_roots(W@V@W.T, W@M@Wi, np.eye(len(ev)))
    s=np.einsum('itp,it->ip',U,r)@Gi.T
    A=Wi@root@W
    lost=np.diag(Wi@own@Wi.T)/np.diag(tot)
    return n*np.einsum('ipq,iq->ip',A,s), V, tot, lost
def readings(res,names):
    """today, and the new rule: corrected curve and deciding df."""
    st,sol,data=CAP['stage'],CAP['sol'],CAP['data']; n=data.n
    curve,V,tot,lost=corrected(st,sol)
    mu0=S._reference_curve(st,sol.psi,sol.weights,curve)[1]
    blips=[k for k in res.estimates if k.startswith('blip[')]
    lev={};load={}
    for g in CAP['regimens']:
        v,c,l=S._level_curve(sol,S._regimen_inputs(data,CAP['nodes'],g.codes),curve,mu0); lev[g.label]=c; load[f'ey_regimen[{g.label}]']=l
    pairs={k:tuple(f'ey_regimen[{x}]' for x in k[12:-1].split(' vs ')) for k in res.estimates if k.startswith('ate_regimen')}
    des=S._reference_design(st,sol,np.arange(n),{b:i for i,b in enumerate(blips)},load,pairs)
    out={}
    for k in names:
        e=res[k]
        if k in blips: c=curve[:,blips.index(k)]
        elif k=='ey_reference': c=mu0
        elif k in pairs: a,b=pairs[k]; c=lev[a[11:-1]]-lev[b[11:-1]]
        else: c=lev[k[11:-1]]
        d=des.deciding_df({k:1.0})
        dd=None if round(d+1)>=40 else d
        import warnings
        f=lambda **kw: dataclasses.replace(e,**kw)
        cur=lambda x: dict(influence_curve=x,variance=float(influence_variance(x,None)))
        def nt(x,dfc=dd,ct=e.curve_t_reference): 
            return f(**cur(x),deciding_df=dfc,curve_t_reference=ct)
        A=f(deciding_df=dd); B=nt(c); 
        # binary: t at d alone (no moment df)
        C_=nt(c,ct=False)
        def row(z): lo,hi=z.ci; return (z.std_error,lo,hi)
        out[k]=dict(psi=e.psi,d=d,m=e.small_sample_df,today=row(e),dfonly=row(A),new=row(B),newplain=row(C_))
    return out

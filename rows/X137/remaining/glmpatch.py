import numpy as np
from cleverly.learners import glm as G
from cleverly.longitudinal import baselines as Bz
from cleverly.exceptions import DataError
B=4096; GLM=G.GLM
def X2(x):
    m=np.asarray(x,dtype=float); return m.reshape(-1,1) if m.ndim==1 else m
_fd=GLM.full_design
def full_design(self,x):
    m=X2(x)
    if int(self.interactions)>1: return _fd(self,x)
    o=np.empty((m.shape[0],m.shape[1]+1)); o[:,0]=1.; o[:,1:]=m; return o
def bl(self,x,active=True):
    m=X2(x)
    for s in range(0,len(m),B):
        d=self.full_design(m[s:s+B]); yield slice(s,min(s+B,len(m))),(d if not active or self.active_.all() else d[:,self.active_])
def fit(self,x,y,sample_weight=None):
    m=X2(x); t=np.asarray(y); w=np.ones(len(t)) if sample_weight is None else np.asarray(sample_weight,float).reshape(-1)
    if not np.any(w>0): raise DataError("no rows")
    for s in range(0,len(m),B): G._refuse_non_finite(m[s:s+B],"GLM")
    fam=self._resolve_family(t); self.family_=fam; g=fam=="gaussian"
    R=None
    for at,D in bl(self,m,False):
        ww=w[at]; k=ww>0
        if not k.any(): continue
        rt=np.sqrt(ww[k])[:,None]; M=np.hstack([D[k],t[at][k].astype(float)[:,None]]) if g else D[k]
        M=M*rt; R=np.linalg.qr(M if R is None else np.vstack([R,M]),mode="r")
    npos=int((w>0).sum()); P=self.full_design(m[:1]).shape[1]; D=R[:,:P]
    self.active_=a=G._gram_schmidt_keep(D); rc=np.finfo(float).eps*max(npos,P)
    self.alias_=np.linalg.lstsq(D[:,a],D[:,~a],rcond=rc)[0]
    if g: self.coef_=np.linalg.lstsq(D[:,a],R[:,P],rcond=np.finfo(float).eps*max(len(w),int(a.sum())))[0]; self.n_iter_=0; return self
    if fam!="binomial": raise NotImplementedError
    v=self._binomial_target(t)
    def si(c):
        S=np.zeros(len(c)); I=np.zeros((len(c),)*2)
        for at,D in bl(self,m):
            mu=G._expit(D@c); S+=D.T@(w[at]*(v[at]-mu)); I+=(D*(w[at]*mu*(1-mu))[:,None]).T@D
        return S,I
    self.coef_,self.n_iter_=self._newton(np.zeros(int(a.sum())),si,"binomial")
    self._check_separation(self.linear_predictor(m),w); return self
def cat(self,x,f):
    return np.concatenate([f(at,D) for at,D in bl(self,x)])
def lp(self,x): return cat(self,x,lambda at,D:D@self.coef_)
def info(self,x,sample_weight=None):
    m=X2(x); w=np.ones(len(m)) if sample_weight is None else np.asarray(sample_weight,float).reshape(-1); I=0
    for at,D in bl(self,m):
        ww=w[at]
        if self.family_=="binomial": mu=G._expit(D@self.coef_); ww=ww*mu*(1-mu)
        I=I+(D*ww[:,None]).T@D
    return I
def resid(self,x,y,w):
    t=np.asarray(y); v=(np.asarray(t==self.classes_[-1],float) if self.family_=="binomial" and hasattr(self,"classes_") and self.classes_.size==2 else t.astype(float)); return w*(v-self.predict(x))
def dot(self,x,v): return cat(self,x,lambda at,D:D@v)
def tdot(self,x,u):
    s=0
    for at,D in bl(self,x): s=s+D.T@u[at]
    return s
def slope(self,x):
    if self.family_=="gaussian": return np.ones(len(X2(x)))
    mu=self.predict(x); return mu*(1-mu)
def install():
    GLM.full_design=full_design; GLM.fit=fit; GLM.linear_predictor=lp; GLM.information=info
    F=Bz._Factor
    def _factor(time,model,design,label,fit_weights,n):
        d=design(); I=info(model,d,fit_weights)/n; r=resid(model,d,label,fit_weights); tot=np.abs(tdot(model,d,r)); mass=0
        for at,D in bl(model,d): mass=mass+np.abs(D*r[at][:,None]).sum(0)
        assert not np.any(tot>Bz._SCORE_TOLERANCE*np.maximum(1,mass))
        return F(node=time,model=model,design=design,label=label,fit_weights=fit_weights,information=I)
    Bz._factor=_factor
    def call(self,summand,time):
        mean=float(np.mean(summand)); curve=summand-self.weights*mean
        if self.factors is None: return mean,curve
        mv=np.where(self.free[:,time-1],summand,0.)
        for f in self.factors:
            if f.node>time: continue
            d=f.design(); r=resid(f.model,d,f.label,np.ones(self.n)); sl=-tdot(f.model,d,r*mv)/self.n
            curve=curve+f.fit_weights*(r*dot(f.model,d,Bz._solve(f.information,sl)))
        return mean,curve
    Bz._Means.__call__=call
    def sgc(data,plan,nodes,psi,*,cause):
        n=data.n; w=np.asarray(data.weights,float); first=nodes[0]
        c=first.initial if first.initial_marginal is None else first.initial_marginal; curve=w*(c-psi)
        def der(node):   # label nodes only: (design, row slope)
            d=Bz.outcome_design(data,plan,node.time); m=node.model; k=np.asarray(node.at_risk,bool)
            if m.family_=="gaussian": mu=m.predict(d); k=k&(mu>=0)&(mu<=1)
            return m,d,np.where(k,slope(m,d),0.)
        m,d,s=der(first); chain=tdot(m,d,w*s)/n
        for i,node in enumerate(nodes):
            m=node.model; d=Bz.outcome_design(data,plan,node.time); fw=np.where(node.fitted_on,w,0.)
            t=Bz.as_target(node.pseudo_outcome,Bz._node_task(data,node.time,nodes[-1].time))
            pr=Bz._solve(info(m,d,fw)/n,chain); along=dot(m,d,pr); curve=curve+resid(m,d,t,fw)*along
            if i+1==len(nodes): break
            m2,d2,s2=der(nodes[i+1]); fac=1-data.event_by(node.time) if data.is_survival else np.ones(n)
            chain=tdot(m2,d2,fw*fac*s2*along)/n
        return curve
    Bz.stacked_gcomp_curve=sgc

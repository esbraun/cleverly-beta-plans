"""Single-process numerical prototype. Only patch in memory."""
import inspect
from textwrap import dedent
from dataclasses import replace
import numpy as np
from scipy.special import expit
from cleverly.learners import parametric as p
from cleverly.estimators import _oat_stack as st, ctmle
M=p.ParametricMechanism
base=M.fit
predict=M.predict
rescues=[]
def check(v,y,d):
    knots,i=np.unique(v,return_inverse=True)
    lo=np.ones(len(knots))
    hi=np.zeros(len(knots))
    np.minimum.at(lo,i,y)
    np.maximum.at(hi,i,y)
    pure=np.flatnonzero((lo==1)|(hi==0))
    gaps=np.diff(pure)-1
    need=len(knots)-len(pure)+np.count_nonzero((gaps%2)!=(np.diff(lo[pure])!=0))
    if len(pure) and need<=d: raise p.DataError('separation')
    if len(knots)<=d: raise p.DataError('collinear')
def basis(v,m,s,d):
    return np.column_stack([((v-m)/s)**j for j in range(d+1)])
def fit(self,x,y,sample_weight=None):
    if type(self) is not M: return base(self,x,y,sample_weight)
    z=self.design_matrix(x)
    y=p._fit_target(y)
    w=p._fit_weights(sample_weight,len(z))
    pos=w>0
    if not pos.any() or not np.all((y>=0)&(y<=1)): return base(self,x,y,w)
    if not np.isfinite(z).all() or not np.isfinite(w.sum()): raise p.DataError('nonfinite')
    d=z.shape[1]-1
    check(z[pos,1],y[pos],d)
    try: return base(self,x,y,w)
    except (p.DataError,np.linalg.LinAlgError): pass
    v=z[pos,1]
    t=w[pos]/max(w[pos])
    m=np.average(v,weights=t)
    s=np.sqrt(np.average((v-m)**2,weights=t))
    if s<=0 or min(t)==0: raise p.DataError('scale')
    B=basis(v,m,s,d)
    b,diag=p.logistic_newton(B,y[pos],t,label='retry')
    eta=B@b
    mu=expit(eta)
    S=B/np.sqrt(np.average(B**2,axis=0,weights=t))
    H=(S*(t*mu*(1-mu))[:,None]).T@S/t.sum()
    r=S.T@(t*(y[pos]-mu))/t.sum()
    if not p._reciprocal_condition(H)>=1e-12 or not max(abs(S@np.linalg.solve(H,r)))<=1e-8:
        raise p.DataError('residual')
    P=np.polynomial.Polynomial
    a=np.pad(P(b)(P([-m/s,1/s])).coef,(0,0))
    a=np.pad(a,(0,d+1-len(a)))
    if not max(abs(z[pos]@a-eta))<=1e-8: raise p.DataError('conversion')
    diag=replace(diag,learner='ParametricMechanism',coef=tuple(a),
        score_norm=max(abs(z[pos].T@(t*(y[pos]-mu))/t.sum())))
    object.__setattr__(diag,'retry',(m,s,b))
    rescues.append((m,s))
    self.coef_,self.classes_,self.converged_,self.score_norm_,self.diagnostics_=a,np.array([0,1]),True,diag.score_norm,diag
    return self
def pred(self,x):
    rec=getattr(self.diagnostics_,'retry',None)
    if rec is None: return predict(self,x)
    m,s,b=rec
    return expit(basis(self.design_matrix(x)[:,1],m,s,len(b)-1)@b)
old=st.FoldCoefficients.from_entries
def entries(cls,outcome,mechanism,*,folds,arms):
    o=old(outcome,mechanism,folds=folds,arms=arms)
    maps={(j,k):e.retry for k,arm in mechanism.items() for j,e in enumerate(arm) if hasattr(e,'retry')}
    object.__setattr__(o,'maps',maps)
    return o
def install(stack=True):
    M.fit,M.predict=fit,pred
    if not stack: return
    st.FoldCoefficients.from_entries=classmethod(entries)
    st._basis=basis
    ns={}
    src=dedent(inspect.getsource(st.FoldStackProblem._arm_state)).replace('    mechanism = expit', '''    if (j,k) in getattr(self,'maps',{}):
        m,s,b=self.maps[j,k]
        phi=_basis(phi[:,1],m,s,len(b)-1)
        dphi[:,1:]=phi[:,:-1]*np.arange(1,len(b))/s*dphi[:,1,None]
    mechanism = expit''')
    exec(src,st.__dict__,ns)
    st.FoldStackProblem._arm_state=ns['_arm_state']
    src=inspect.getsource(st.stack_from_fit).replace('    gaps = np.max','''    problem.maps=getattr(record,'maps',{})
    for (j,k),(_,_,b) in problem.maps.items():
        theta[problem.slices[problem.gamma_name(j,k)]]=b
    gaps = np.max''')
    exec(src,st.__dict__,ns)
    ctmle.stack_from_fit=st.stack_from_fit=ns['stack_from_fit']

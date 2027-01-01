"""Does rounding in the bound B turn a solved fit into 'not converged'?  Saturated or correct learners, no weights unless named.
args: case ...  Prints main, the plan's guard, and the guard with a rounding allowance."""
from guard import *
import sys,inspect
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
STEPS=1500
def allowed(state,inputs,horizons,combination,score,scale,tol):
    """The plan's guard, with B also accepted below L * || |T|' (8 eps scale) ||, the rounding of the score."""
    raw=h.relative_score(score.ravel(),scale.ravel())
    if combination is None or not raw<=tol: return raw
    b=Bound(); b._combination=combination
    gram,cov=b._whitened(state,inputs,horizons); T=gram.transform
    x=cov(np.flatnonzero(inputs.weights>0)); L=np.sqrt(np.square(x@T).sum(-1).max())
    B=L*np.linalg.norm(T.T@score.ravel())
    floor=L*np.linalg.norm(np.abs(T).T@(8*np.finfo(float).eps*scale.ravel()))
    return raw if B<=max(tol,floor) else B
ns=dict(vars(h),guard=allowed); exec("from __future__ import annotations\n"+src,ns); third=ns['walk_curve']
def table(d,shift,learner,weight=None):
    out=[]
    for w in (h.walk_curve,fixed,third):
        with patch.object(h,'walk_curve',lambda *a,w=w,**k:w(*a,**(k|dict(max_steps=STEPS)))):
            try:
                _,e,f,_=run(d,shift,outcome_learner=learner); out.append('%d %s raw %.0e last %.0e psi %.5f se %.3g'%(f.n_iter,'ok ' if f.converged else 'NOT',f.relative_score,f.trace[-1],e.psi,e.plugin_std_error))
            except Exception as ex: out.append(type(ex).__name__)
    return ' | '.join(out)
def binary(n,m,seed,wt=1.):
    d=L.frame(n,seed=[8,seed]); k=np.arange(m); r=np.arange(n)<m
    d.W=r*1.; d.loc[:m-1,'A']=k%2; d.loc[:m-1,'Y1']=(k%5==0)*1; d.loc[:m-1,'Y2']=(k%3==0)*1; d['Y2']=np.maximum(d.Y1,d.Y2)
    if wt!=1.: d['wt']=np.where(r,wt,1.)
    return d
if __name__=='__main__':
    tree=DecisionTreeClassifier(max_depth=2,random_state=0)
    for n,m in ((300,20),(2000,20),(2000,10),(8000,20)):
        for s in (1,100,2010):
            if sys.argv[1]==str(n): print('n',n,'group',m,'shift',s,'::',table(binary(n,m,1),s,tree),flush=True)
    if sys.argv[1]=='light':
        for wt,s in ((1e-4,2010),(1e-6,2010),(1e-9,1)):
            for dep in (1,2): print('weight',wt,'shift',s,'depth',dep,'::',table(binary(300,20,1,wt),s,DecisionTreeClassifier(max_depth=dep,random_state=0)),flush=True)
    if sys.argv[1]=='year':
        for i in range(4):
            d=L.frame(1000,seed=[8,i]); d.W=np.round(2*d.W); print('year',i,'::',table(d,2010,LogisticRegression()),flush=True)
    if sys.argv[1]=='rare':
        for s in (0,1):
            print('scope case shift',s,'::',table(cell(),s,DecisionTreeClassifier(random_state=0)) ,flush=True)

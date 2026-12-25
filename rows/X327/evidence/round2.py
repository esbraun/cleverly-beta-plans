"""Zero-by-algebra rows with an ill-conditioned feature: solve each node in an orthonormal basis, then clear a row whose terms cancel. Needs PYTHONPATH=the cleverly-tmle checkout."""
import warnings; warnings.simplefilter('ignore')
import numpy as np, pandas as pd, scipy.linalg as sl
import proto2 as P
from cleverly.longitudinal import StructuralNestedMean
from cleverly.longitudinal import structural as S
from cleverly.learners import GLM, glm
from cleverly.inference import satterthwaite_df
orig=glm.GLM.fit
def curves(st,sol,eps=1e-9):
    w=sol.weights; o=st.offsets; T=len(st.sizes); Pn=o[-1]; Bi=np.zeros((Pn,Pn)); Zs=[]
    for t in range(1,T+1):
        Z=st.z_res[(t,t)]; sc=np.linalg.norm(Z,axis=0); R=np.linalg.qr(Z*np.sqrt(w)[:,None]/sc,mode='r'); inv=sl.solve_triangular(R,np.eye(len(R)))/sc[:,None]
        Bi[o[t-1]:o[t],o[t-1]:o[t]]=inv*np.sqrt(len(w))
    q=lambda t,j: st.z_res[(t,j)]@Bi[o[j-1]:o[j],o[j-1]:o[j]]
    G=np.zeros((Pn,Pn)); s=np.zeros((len(w),Pn))
    for t in range(1,T+1):
        s[:,o[t-1]:o[t]]=(w*sol.residuals[t-1])[:,None]*q(t,t)
        for j in range(t,T+1): G[o[t-1]:o[t],o[j-1]:o[j]]=(w[:,None]*q(t,t)).T@q(t,j)/len(w)
    c=np.linalg.solve(G,s.T).T; out=c@Bi.T; size=np.abs(c)@np.abs(Bi).T
    return np.where(np.abs(out)<=eps*size,0.,out), out, size
def fit(mean,sd,order=None):
    rng=np.random.default_rng(3); n=2000
    M=rng.integers(0,2,n); X=mean+sd*rng.normal(size=n); A1=rng.integers(0,2,n); L2=rng.normal(size=n); A2=(rng.random(n)<.3+.3*M)*1
    f=pd.DataFrame(dict(M=M,X=X,A1=A1,L2=L2,A2=A2,Y=(X-mean)/sd+A1+A2*(.5+.5*M)+L2+rng.normal(size=n)))
    if order is not None:
        r2=np.random.default_rng(order)
        def ft(self,x,y,sample_weight=None,**k):
            p=r2.permutation(len(y)); return orig(self,np.asarray(x)[p],np.asarray(y)[p],None if sample_weight is None else np.asarray(sample_weight)[p],**k)
        glm.GLM.fit=ft
    else: glm.GLM.fit=orig
    StructuralNestedMean(None,blip_features={1:[],2:['M','X',('M','X')]},n_folds=5,random_state=1,simultaneous=False,outcome_learner=GLM(family='gaussian'),treatment_learner=GLM(family='binomial'),regression_learner=GLM(family='gaussian')).fit(f,outcome='Y',treatment=['A1','A2'],baseline=['M','X'],time_varying=[[],['L2']],family='gaussian')
    return M,P.CAP['stage'],P.CAP['sol']
if __name__=='__main__':
    for mean,sd in ((0,1),(60,10),(2020,1),(2020,5),(1e5,1e4)):
        M,st,sol=fit(mean,sd); j=st.offsets[1]; c,raw,size=curves(st,sol); z=M==1; real=np.abs(raw[~z,j])/size[~z,j]
        old=sol.psi_curve[:,j]; print(f"X mean {mean:g} sd {sd:g}: zero rows left nonzero {int((c[z,j]!=0).sum())} of {z.sum()}; largest |sum|/sum|terms| on them {(np.abs(raw[z,j])/size[z,j]).max():.1e}; smallest on real rows {real.min():.1e}; real rows cleared {int((c[~z,j]==0).sum())}; largest move of a real row / top {np.abs(raw[~z,j]-old[~z]).max()/np.abs(old).max():.1e}")
    for o in range(4):
        M,st,sol=fit(2020,1,o); j=st.offsets[1]; c=curves(st,sol)[0][:,j]; old=sol.psi_curve[:,j]
        print('order',o,'df today',round(satterthwaite_df(old,rows=old!=0),3),'1e-12 of the top',round(satterthwaite_df(old,rows=np.abs(old)>1e-12*np.abs(old).max()),3),'new solve',round(satterthwaite_df(c,rows=c!=0),6))

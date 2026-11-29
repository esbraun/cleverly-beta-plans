# A31m-shaped check: S1 law at L=31 (alpha=2, sigma_c=1.2, gamma=0.8, beta=1), in-sample TMLE,
# correct logistic g, outcome LinearRegression per arm omitting W1. Reports the (L) stratified
# SE (BRR = Karim eq. 3 on the stored curve) over the empirical SD, for the misspecified and the
# correct outcome model: SE/SD well above 1 under misspecification means (L) is conservative
# there and (R)'s nuisance term is visible.
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from cleverly.data.causal_data import CausalData
from cleverly.estimators.tmle import TMLE
rng=np.random.default_rng(4); L=31; M=200; m=20
def draw():
    Z=np.linspace(-1.5,1.5,L); rows=[]
    for h in range(L):
        for j in range(2):
            c=rng.normal(0,1.2); W1=c+rng.normal(size=M); W2=rng.normal(size=M); W3=rng.binomial(1,.5,M)
            g=expit(-0.2+0.5*W1-0.4*W2+0.3*W3+0.3*Z[h]); A=rng.binomial(1,g)
            Y=2*Z[h]+(1+2.0*Z[h]+W1)*A+W1+0.5*W2+0.5*W3+rng.normal(size=M)
            p=np.exp(0.8*W1); p/=p.sum(); idx=rng.choice(M,size=m,p=p)
            rows.append(np.column_stack([np.full(m,2*h+j),0.5/(m*p[idx]),W1[idx],W2[idx],W3[idx],np.full(m,Z[h]),A[idx],Y[idx]]))
    return np.vstack(rows)
def fit(X,mis):
    psu=X[:,0].astype(int); w=X[:,1]; W=X[:,2:6]; A=X[:,6].astype(int); Y=X[:,7]
    q=make_pipeline(ColumnTransformer([("k","passthrough",[1,2,3])]),LinearRegression()) if mis else LinearRegression()
    r=TMLE(outcome_learner=q,treatment_learner=LogisticRegression(max_iter=1000),cross_fit=False,outcome_by_arm=True).fit(CausalData.from_arrays(Y,A,W,weights=w,id=psu)).single()
    e=r.estimates["ate"]; ic=np.asarray(e.influence_curve); n=len(ic); T=np.bincount(psu,ic)
    J=len(T); return e.psi, np.sum((T[0::2]-T[1::2])**2)/n**2, e.variance, J/(J-1)*np.sum((T-T.mean())**2)/n**2, np.var(ic,ddof=1)/n
out={True:[],False:[]}
for _ in range(300):
    X=draw()
    for mis in (True,False): out[mis].append(fit(X,mis))
for mis in (True,False):
    a=np.array(out[mis]); print("misspecified" if mis else "correct", "bias/SD",round((a[:,0].mean()-1)/a[:,0].std(ddof=1),2),"(L) SE/SD",round(np.sqrt(a[:,1].mean())/a[:,0].std(ddof=1),3))

for mis in (True,False):
    a=np.array(out[mis]); sd=a[:,0].std(ddof=1)
    print("mis" if mis else "cor","SD",round(sd,4),"strat SE",round(np.sqrt(a[:,1].mean()),4),"pkg var SE",round(np.sqrt(a[:,2].mean()),4),"my cluster SE",round(np.sqrt(a[:,3].mean()),4),"iid SE",round(np.sqrt(a[:,4].mean()),4))

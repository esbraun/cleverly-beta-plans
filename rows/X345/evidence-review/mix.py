import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from sklearn.linear_model import LinearRegression,LogisticRegression
from scipy.special import logit
warnings.filterwarnings("ignore")
rng=np.random.default_rng(861)
for N,m,H in [(3000,[4,6],[10,3]),(400,[6],[30])]:
 n=N+sum(m)
 q=np.r_[N,np.multiply(m,H)]
 q=q/q.sum()
 y=np.zeros(n)
 y[rng.choice(N,30 if N==3000 else 200,replace=False)]=1
 f=pd.DataFrame(dict(W=np.arange(n)%2,A=np.repeat(np.arange(len(q)),[N]+m),Y=y))
 rule=DynamicRegimen("mix",(Stochastic(lambda h:np.tile(q,(n,1)),"mix",density_kind="known"),))
 r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,g_bounds=(.0001,.9999),n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 e=r.estimate
 t=next(iter(r.fits["mix"].steps))
 v=np.mean((t.targeted[:N]-y[:N])**2)
 a=6
 h=1-.025**(1/a)
 add=h*(1-h)*sum(t.clever[-a:]**2)/n**2
 left=v*sum(t.clever[N:-a]**2)/n**2
 print(N,e.inference,e.psi,e.plugin_std_error,left/(left+e.variance),left/(left+e.variance+add),np.sqrt(add))

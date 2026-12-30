import numpy as np,pandas as pd,warnings
from cleverly import ReplicateDesign
import cleverly.longitudinal.estimator as E
from cleverly.longitudinal import SDR,DynamicRegimen
from cleverly.inference.replicate import linearized_variance
from cleverly.estimators._arm_leverage import with_sparse_note
from cleverly._inference_status import CONSTANT_OUTCOME_REASON as note
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
old=E._judge_unseen_means
def judge(data,estimates,contributors,support_of,scaler):
 global share,before
 out=old(data,estimates,contributors,support_of,scaler)
 for key,e in out.items():
  s=contributors[key][0].steps[0]
  eta=s.clever*data.weights
  i=(eta!=0)&(a==0)
  v=np.mean((s.targeted[i]-s.pseudo_outcome[i])**2)
  d=v*sum(np.bincount(psu,weights=eta*a)**2)/len(a)**2
  share=d/(d+linearized_variance(e,data.replicates))
  before=e.inference
  if .01<share<=.1:out[key]=with_sparse_note(e,note)
 return out
J=9
psu=np.repeat(np.arange(J),100)
cols=tuple("jk"+str(j) for j in range(J))
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
def fit():
 return SDR({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(data).estimate
flat=label=lost=fixed=0;
for seed in range(100):
 g=np.random.default_rng(seed)
 a=g.binomial(1,.5,len(psu))
 w=g.binomial(1,.02,len(psu))
 y=g.binomial(1,np.where(a,.05,.3))
 if np.ptp(y[a*w==1]):continue
 flat+=1
 f=pd.DataFrame(dict(A=a,W=w,Y=y,wt=1.))
 for j,k in enumerate(cols):f[k]=(psu!=j)*J/(J-1)
 data=E.LongitudinalData.from_frame(f,outcome="Y",treatment=["A"],baseline=["W"],weights="wt",time_varying=[[]],replicates=ReplicateDesign(columns=cols,type="JK1"))
 E._judge_unseen_means=old
 base=fit()
 E._judge_unseen_means=judge
 e=fit()
 if .01<share<=.1:
  label+=1
  lost+=note not in e.support.reason
  fixed+=note not in with_sparse_note(e,note).support.reason
  if label==1:print(seed,round(share,4),base.inference,before,e.inference)
print(flat,label,lost,fixed)

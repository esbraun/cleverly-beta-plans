import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import SequentialIPW,DynamicRegimen
from cleverly.learners import GLM
warnings.filterwarnings("ignore")
rng=np.random.default_rng(747)
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
n=400
out=[]
for seed in range(2500):
 w=rng.binomial(1,.08,n)
 a=rng.binomial(1,.4,n)
 y=rng.binomial(1,np.where(a,.05,.2))
 i=(a*w==1)
 if not i.any() or np.ptp(y[i]): continue
 f=pd.DataFrame(dict(W=w,A=a,Y=y))
 r=SequentialIPW({"mix":rule},random_state=0).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],treatment_probabilities=np.full((n,1),.4))
 e=r.estimate
 s=r.fits["mix"].steps[0]
 c=s.clever
 d=sum(c[i]**2)*min(3/i.sum(),np.var(y[(a==w)&~i]))/n**2
 mass=c.mean()
 out.append((e.supplies_inference,mass,d/(e.variance+d),d/(mass**2*e.variance+d)))
x=np.array(out)
bad=(x[:,2]>.1)!=(x[:,3]>.1); print(len(x),x[:,0].sum(),sum(bad),x[bad][:2])

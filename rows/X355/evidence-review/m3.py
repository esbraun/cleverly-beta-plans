"""M3: the policy's probability of the missing path against the number the warning prints, for a fitted tilt."""
from common import *
from cleverly.longitudinal.estimator import _unseen_sentences
f=table({(0,0):500,(0,1):500,(1,0):250,(1,1):250,(1,2):500})
for v in (2.,1.375):
    p=DynamicRegimen("q",(Incremental(1.),Incremental({0:1.,1:4.,2:v})))
    r=quiet(lambda:IPSI({"q":p},**settings(**(ITERATED|dict(treatment_learner=DummyClassifier())))).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]]))
    x=next(iter(r.fits.values())); q=np.asarray(x.policy[1])[:,2]; a0=(f.A1==0).to_numpy()
    print(v,"policy probability of (0,2)",np.mean(a0*q),"recorded",x.unseen_history.share,_unseen_sentences([x]))

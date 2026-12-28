"""Finding 4: the reason a score assessment gives when the planned rule withholds its slope (deciding_df forced to 0)."""
import numpy as np,pandas as pd,warnings; warnings.simplefilter('ignore')
from cleverly import CausalStudy,ConditionalContrast,PointTreatment
from cleverly.bases import Linear,Modifiers
from sklearn.linear_model import LogisticRegression
from cleverly.inference._projection_leverage import DecidingCombination as DC
n=600;a=np.arange(n)%2;r=np.random.default_rng(7);v=r.uniform(0,.02,n);k=48;v[:k]=r.uniform(.9,1,k);y=r.binomial(1,.4,n)*1.;y[:k]=0
f=pd.DataFrame(dict(W=v,S=v,A=a,Y=y)); old=DC.deciding_df.func
for force in (False,True):
    DC.deciding_df=property((lambda s:0. if s.coefficients[2]==1 else old(s)) if force else (lambda s:old(s)))
    for scale in ('difference','log_ratio'):
        try:
            e=CausalStudy(f,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W',))).identify(ConditionalContrast(Modifiers(['W']),scale=scale,model=Linear(['W'])))
            s=e.assess_score('S',computed_from=['W'],score_kind='external',scale=scale,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=0,cross_fit=False)
            c=s.estimates['calibration[S]']; print(force,scale,c.inference,round(c.deciding[0].row_count,1),'|',s.status_reason)
        except Exception as x: print(force,scale,type(x).__name__,str(x)[:160])

from common import _jk1
from common import *
for mode in ('zero','jk','plain','copy','near'):
 d=frame(pattern(500,0.,1.),seed=381)
 d.loc[::5,'wt']=0
 kw={}
 if mode=='zero':d.wt=0.
 if mode=='jk':
  reps=pd.DataFrame(_jk1(d.psu.to_numpy()//4)*d.wt.to_numpy()[:,None],columns=list('abcdefghij'))
  d=pd.concat([d,reps],axis=1);kw['replicates']=ReplicateDesign(tuple(reps),'JK1')
 c=.3*d.W.to_numpy()
 d['X']=np.where(d.wt==0,9.,c+dict(copy=0,near=1e-9).get(mode,.01))
 try:
  ef=CausalStudy(d,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W','S'),weights='wt',**kw)).identify(ConditionalContrast(Modifiers(['S'])))
  ef._register_curve(c)
  ef.targeting_curve('X',computed_from=['W'],score_kind='external',outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),n_half_samples=100,random_state=0)
  print(mode,'ok')
 except Exception as e:print(mode,type(e).__name__,str(e)[:120])


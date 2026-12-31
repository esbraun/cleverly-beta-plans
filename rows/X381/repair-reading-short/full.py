from common import *
s,a,b,r=balanced(40)
d=pd.DataFrame(dict(Y=.5+.05*r,A=a,W=b,S=s,Z=b,psu=np.arange(s.size)//16))
def forbid(*args):
 raise AssertionError('full rank called _pair_lost')
with pytest.MonkeyPatch.context() as m:
 m.setattr(ec,'_pair_lost',forbid)
 q=assess(d,cluster='psu',q_bounds=(0.,1.))
 print(q.span, q.status, q[key].plugin_std_error)
d=frame(pattern(500,0.,1.),seed=381)
d.loc[::5,'wt']=0
c=.3*d.W.to_numpy()
d['X']=np.where(d.wt==0,9.,c)
d['Z']=d.W**2
effect=CausalStudy(d,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W','S'),weights='wt')).identify(ConditionalContrast(Modifiers(['S'])))
effect._register_curve(c)
for read in (effect.assess_score,effect.targeting_curve):
 try:read('Z',computed_from=['W'],score_kind='external',compare='X',compare_computed_from=['W'])
 except CapabilityError as e:
  assert 'fitted on' in str(e)
  print(read.__name__,'copy in compare refused')
 else:raise AssertionError()

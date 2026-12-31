from common import *
from sklearn.dummy import DummyClassifier
if tree=='tmle':
 from signalprobe import monitor
for k in (2,3,4,12):
 v,a,r=np.tile(np.indices((k,2,2)).reshape(3,-1),40).astype(float)
 s=(v-1)*.25
 d=pd.DataFrame(dict(Y=r,S=s,A=a,W=v%2,psu=np.arange(len(a))//(4*k)))
 for kind,z in [('minus',-s),('offset',s+.25)]:
    for scale in ['log_ratio','difference']:
        print(k,kind,scale,end=' ')
        if tree=='tmle':
            axes=[ec._axis('x',x,np.ones_like(s)) for x in (s,z)]
            print('count',ec._score_directions(axes,scale,np.ones(len(a),bool)),end=' ')
        try:
            q=assess(d.assign(Z=z),scale,cluster='psu',treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyClassifier(strategy='uniform'))
            print(q.status,q.span['rank'],q[key].psi)
        except Exception as e:print(str(e)[:60])

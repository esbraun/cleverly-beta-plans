"""Beyond the review: object arrays, an uncopyable member beside an ordinary one, and finding 7."""
from part_b_common import *
from cleverly.learners._settled import own_copy
def t(name,mk,check):
    v=mk()
    try: c=own_copy(v,{}); print(name,"->",check(v,c))
    except Exception as e: print(name,"RAISES",type(e).__name__,e)
def zero(x):
    a=np.empty((),dtype=object); a[()]=x if not isinstance(x,(list,np.ndarray)) else None
    if isinstance(x,(list,np.ndarray)): a=np.empty(1,dtype=object); a[0]=x; a=a.reshape(()) 
    return a
t("0-d obj array of dict",lambda:zero({"a":1}),lambda v,c:(c.item(),c.item() is not v.item()))
t("0-d obj array of list",lambda:zero([1,2]),lambda v,c:(c.item(),c.item() is not v.item()))
t("0-d obj array of pipeline",lambda:zero(make_pipeline(Ridge())),lambda v,c:type(c.item()))
t("obj array of lists",lambda:(lambda a:(a.__setitem__(0,[1]),a.__setitem__(1,[2]),a)[-1])(np.empty(2,object)),lambda v,c:(list(c),c[0] is not v[0]))
t("obj array of pipelines",lambda:np.array([make_pipeline(Ridge()),None],dtype=object) ,lambda v,c:type(c[0]))
t("obj array of arrays",lambda:(lambda a:(a.__setitem__(0,np.arange(3)),a)[-1])(np.empty(2,object)),lambda v,c:(c[0],np.shares_memory(c[0],v[0])))
t("masked array",lambda:np.ma.array([1,1],mask=[0,1]),lambda v,c:(type(c).__name__,c))
t("structured",lambda:np.array([(1,2.)],dtype=[("a",int),("b",float)]),lambda v,c:c)
# frozen + lock hides ordinary edits of the learner around it
m=LinearRegression().fit(X,Y); m.lock_=threading.Lock()
from sklearn.ensemble import VotingRegressor
rd=Ridge()
for lab,mem in (("copyable",LinearRegression().fit(X,Y)),("uncopyable",m)):
    v=VotingRegressor([("prior",FrozenEstimator(mem)),("ridge",Ridge())])
    r=fit(v); a=refit(r); v.set_params(ridge__alpha=1e4)
    print("voting",lab,num(r),a,"after set_params on the ridge member",refit(r), "own:",r.estimator.outcome_learner is not v)
q=RegimeMean(dict(a=np.array([1,1]),b=[0,0]))
e=CausalStudy(PANEL,design=LongitudinalTreatment(**NODES)).identify(q); r=e.estimate(**ls())
try: print("eq",r.identified_effect==e)
except Exception as x: print("eq",type(x).__name__,x)

import sys; from lib import *; import cleverly; T=cleverly.__file__[5:15]
def gen0(seen):
    def gen(r):
        z,f=cells(6,5)(r); z['d']=(np.arange(60)<seen)*1; z.loc[z.d==0,'y']=np.nan; return z,np.arange(60)//2%5
    return gen
for seen in (2,3,4,8): run((T,'in-sample, outcomes seen',seen),gen0(seen),60,1,msm=model,targeting_scheme='pooled',cross_fit=False,cols=dict(delta='d'),missingness_learner=DummyClassifier())
def ex(k):
    def gen(r):
        z,f=cells(2,4,zero=1)(r); z['g']=np.arange(len(z))//(2 if k=='pair' else 1); z['s']=np.arange(len(z))//2%2; return z,f
    return gen
run((T,'cluster of 2, empty fold'),ex('pair'),30,1,msm=model,cols=dict(id='g'))
run((T,'singleton clusters, empty fold'),ex('one'),30,1,msm=model,cols=dict(id='g'))
run((T,'strata, empty fold'),ex('one'),30,1,msm=model,cols=dict(strata='s'))
def cl(r):
    z,f=cells(1,20)(r); z['g']=np.arange(len(z)); return z,f
run((T,'singleton clusters, 1 per arm'),cl,60,1,msm=model,cols=dict(id='g'))
def cl2(r):
    # clusters of 3 rows, one an arm in each of 20 folds
    n=120; f=np.repeat(np.arange(20),6); g=np.arange(n)//3; A=g%2
    return pd.DataFrame(dict(y=5+A+r.normal(size=40)[g]*.5+r.normal(size=n),a=A,x=np.arange(n),w=1.,g=g)),f
run((T,'clusters of 3, 1 per arm'),cl2,60,1,msm=model,cols=dict(id='g'))

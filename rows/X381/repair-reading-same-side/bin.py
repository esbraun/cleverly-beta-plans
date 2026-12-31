from lib import *
h,a,b,r=balanced(1600); s=-.5*h
y=np.where(h,(1+r)/2,(1+b*(2*a-1))/2); f=(np.arange(len(y))%32<8)&(r>0); y[f]=1-y[f]
for name,z in (('1.7e-15',s+1e-7*h+1.7e-15*b),('exact linear',s+1e-7*h),('minus',-s)):
    d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(len(y))//32))
    o=read(d,cluster='psu',cross_fit=True,n_folds=10,random_state=381,treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyClassifier(strategy='uniform')); print(TREE,name,o[0],'%.12e %.2e'%o[1:3],o[3])

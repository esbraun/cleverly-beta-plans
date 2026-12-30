from common import *
lab=random_partition(n,5,seed=0).assignment
z=d.assign(w=(lab!=0)*r.uniform(.5,2,n))
for j,p in [(0,100),(1,100),(1,80)]:
 b=fit(z[lab>=j].reset_index(drop=True),f=lab[lab>=j],n_folds=5-j,targeting_scheme='fold',outcome_learner=Ridge(alpha=p))
 print('ridge',j,p,b.estimates['ate'].psi)
z=d.assign(w=0.)
for j in range(5):
 i=np.where(lab==j)[0][0]; z.loc[i,['w','y']]=[1,j+1]
for cv in [True,False]:
 v=fit(z,('ey_obs',),cv_evaluation=cv).estimates['ey_obs']
 print('one',cv,v.psi,v.std_error,v.ci)
tiny=np.where((lab==1)&(a==1),1e-300,1.)
print('tiny',tiny[(lab==1)&(a==1)].sum()/tiny[lab==1].sum())
try: fit(d.assign(w=tiny),('att',),targeting_scheme='fold')
except Exception as exc: print(type(exc).__name__,str(exc)[:165])
draw=np.array([np.random.default_rng(s).integers(n,size=n) for s in np.random.SeedSequence(0).spawn(60)])
for shift in range(n):
 w=np.roll(np.arange(n)<24,shift)
 def status(ix):
  b=np.bincount(2*lab[w[ix]]+a[ix[w[ix]]],minlength=10).reshape(5,2)>0
  return -1 if (b.sum(1)==1).any() else int(not b.all())
 if status(np.arange(n))!=0:continue
 ss=np.array([status(ix) for ix in draw])
 if (ss==1).any(): break
print('shift',shift,np.unique(ss,return_counts=True),np.where(ss==1))
b=fit(d.assign(w=w*1.),('att','atc'),targeting_scheme='fold',n_bootstrap=60)
q=b.bootstrap
for t in q.draws:
 v=q.draws[t]; old=v if len(v)==(ss==0).sum() else v[ss[ss>=0]==0]
 print(t,len(v),q.interval(t).ci,np.quantile(old,[.025,.975]))
 if sys.argv[1]=='base':np.save('scratch/'+t,old)
 else:print('delta',np.max(abs(old-np.load('scratch/'+t+'.npy'))))
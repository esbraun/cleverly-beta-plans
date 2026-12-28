import sys; from tr import *
Q=float(sys.argv[1]); n=int(sys.argv[2]); st=float(sys.argv[3]); gb="auto" if sys.argv[4]=="auto" else float(sys.argv[4]); N=int(sys.argv[5])
def q(h): p=np.where(np.asarray(h["A1"])==0,Q*np.asarray(h["W"]),.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(q,"b",density_kind="known")))
mass=.95*.25*Q; R=[]
for s in range(N):
  try:
    r=LTMLE({"x":reg},horizons=[2],outcome_learner=lr(),treatment_learner=SatC(),pseudo_learner=Sat(),n_folds=1,random_state=0,simultaneous=False,g_bounds=gb).fit(law(s,n,st),outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values()))
  except Exception as x: print(str(x)[:80]); continue
  U,B=z.read(r)[0][3:]; f=next(iter(r.fits.values())); g=f.steps[0].clever; u=z.unit(f)[:,1]; Uu=(u*f.cumulative[:,0]/f.cumulative_unbounded[:,0]).mean()
  R.append((U,B,B*Uu/max(U,1e-9),e.inference,e.ci is not None,*(e.ci if e.ci is not None else (np.nan,np.nan))))
R=pd.DataFrame(R,columns="U B Bunb inf has lo hi".split()); S=R[(R.B<.5)&R.has]; t0=1-.95*.82
print(sys.argv[1:],"true mass",round(mass,4),"mean U,B,Bunb",R[["U","B","Bunb"]].mean().round(3).tolist(),"shown",len(S),"of",len(R),dict(R.inf.value_counts()),"unb rule would show",((R.Bunb<.5)&R.has).sum())
print("coverage of shown: extra risk",{ex:round(float(((S.lo<=t0+mass*ex)&(t0+mass*ex<=S.hi)).mean()),2) for ex in (0,.1,.2,.3,.38)})

import os,sys; sys.path[:0]=[os.environ["PROBES"]]
os.chdir(os.environ["TMLE"])
from real import *
rng=np.random.default_rng(1); n=600
a=rng.integers(2,size=n); w=(rng.random(n)<.3); v=rng.normal(50,10,n); y=np.where((a==1)&w,5.,rng.normal(5,1,n).clip(0,10))
for dt in("float64","float32"):
  for where in("product in design","product stored"):
    g=w.astype(dt); g=(g-g.mean())/g.std(); x=v.astype(dt); x=(x-x.mean())/x.std()
    d=pd.DataFrame(dict(A=a,Y=y,G=g,X=x,GX=g*x))
    def design(l,time,h):
        A=np.full(len(h),float(l=="always")); gx=h.G*h.X if where[11]=="n" or "design" in where else h.GX
        return np.c_[np.ones(len(h)),A,h.G,h.X,gx,A*h.G,A*h.X,A*gx]
    names=("b","a","g","x","gx","ag","ax","agx")
    msm=t["MSM"](design=design,terms=names,design_kind="known",link="identity")
    r=LTMLE({"always":1,"never":0},n_folds=1,random_state=0,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),q_bounds=(-1.,12.),msm=msm).fit(d,treatment=["A"],baseline=["G","X","GX"],outcome="Y")
    print(dt,where,str(d.GX.dtype),"withheld:",[k for k in names if not r.estimates[f"msm_regimen[{k}]"].supplies_inference])

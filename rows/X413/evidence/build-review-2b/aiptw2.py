"""A limit that touches nobody, and the limit bias AdaptiveIPTW reports: default form against one_step."""
from more import *
for (s,p,lab) in((.04,.03,"group 4% at .03"),(.1,.05,"group 10% at .05"),(.3,.2,"group 30% at .2"),(0.5,.3,"half at .3")):
    for seed in range(3):
        r=np.random.default_rng([79,seed]); n=3000; x=r.binomial(1,s,n); a=r.binomial(1,np.where(x,p,.5)); D=pd.DataFrame(dict(X=x*1.,A=a,Y=r.binomial(1,.1+.4*x*a))); row=[]
        for form in({},{"form":"one_step"}):
            f,c,l=cap(lambda:Es.AdaptiveIPTW(cross_fit=False,estimands=("ey1","ey0","ate"),**{**opt,"g_bounds":(1e-4,1-1e-4)},**form).fit(D,**kw).single()); row+=[round(l["arm 1"],3),[k.code for k in f["ey1"].cautions if k.code=="limits_bind"]]
        print(lab,"smallest chance",round(float(np.asarray(f.nuisance.propensity.values).min()),4),"default",row[:2],"one_step",row[2:])

from base import *
from scipy.stats import beta,binom
rng=np.random.default_rng(8)
for wins in [294,0,75]:
    # re-draw the pilot, then the study, with nested coverage for floor and gain
    p=np.array([75,219,706])/1000
    a,b,_=rng.multinomial(1000,p,size=20000).T
    m=rng.binomial(2400,(a+b)/1000)
    old=rng.binomial(m,a/(a+b))
    new=m if wins==294 else old if wins==75 else 0*m
    ok=(beta.ppf(.005,np.maximum(new,1),m-new+1)>=.9)&(beta.ppf(.995,old+1,m-old)<.9)&(new-old>=8)
    print(wins,ok.sum(),len(ok))
print("gain minimum",binom.cdf(0,8,.5),"floor minimum",np.flatnonzero(beta.ppf(.005,np.arange(1,707),707-np.arange(1,707))>=.9)[0]+1)
args=(2000,.5,1.,1.,.3,.004,".15,0,0",".02,.4,.4",True)
for i in range(40):
    seed=810000+i
    mode(False)
    try:
        r=fit(seed,*args)
        key="risk_regimen[stay @ t=2]"
        e=r.estimates[key]
        if e.node is None and e.supplies_inference: continue
        mode(True)
        before=fit(seed,*args).estimates[key]
        def covered(e): return e.supplies_inference and abs(L(e.psi)-L(.281))<=1.959964*e.std_error/(e.psi*(1-e.psi))
        print(seed,before.inference,e.inference,covered(before),covered(e),e.node is not None)
    except Exception as err: print(seed,type(err).__name__,str(err)[:70])


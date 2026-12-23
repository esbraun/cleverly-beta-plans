# Oracle-nuisance pilot: library target_pair with the true Q and g; interval rules compared on the same draws.
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import numpy as np
from multiprocessing import Pool
from scipy.stats import norm,t as T
from scipy.special import expit
from cleverly.dose_response import equivalent_kernel as ek,target_pair,node_kish
from cleverly.inference import make_estimate
from cleverly.inference.influence import curve_acceleration
from tests.studies import dose_response_law as L
z=norm.ppf(.975); GL=np.polynomial.legendre.leggauss(24)
def alarm(n,s):
    r=np.random.default_rng(s); w1=r.normal(size=n); w2=r.binomial(1,.4,n)*1.; m=2.5+.6*w1-.5*w2; a=m+r.normal(size=n)
    q=lambda a:expit(-.5+.6*np.sin(a)+.5*w1-.4*w2); return a,q,(lambda a:norm.pdf(a-m)),(r.random(n)<q(a))*1.
def con(n,s,g=False):
    r=np.random.default_rng(s); W=r.normal(size=(n,3)); m=L.dose_mean(W); a=m+1.5*r.normal(size=n); u=.7*W[:,0]-.5*W[:,2]
    lin=lambda a:L.f(a)+L.c(a)*u
    return a,(lin if g else lambda a:expit(lin(a))),(lambda a:norm.pdf((a-m)/1.5)/1.5),(lin(a)+r.normal(size=n) if g else (r.random(n)<expit(lin(a)))*1.)
X=norm.ppf((np.arange(4000)+.5)/4000)
def alarm_curve(a):
    return np.array([sum(p*expit(-.5+.6*np.sin(x)+.5*X-.4*w).mean() for w,p in((0,.6),(1,.4))) for x in np.atleast_1d(a)])
CE={'contrast':(2000,(0.,5.),((1,.1),(1,4.9),(.5,.25),(.5,4.75),(1,2.5))),'gauss':(2000,(0.,5.),((1,.1),(1,4.9),(.5,.25),(1,2.5))),
 'alarm':(2000,(.5,4.5),((.8,3.8),(1.2,3.8),(.8,3.5),(.8,2.5))),'tail':(1000,(0.,5.),((.5,.4),(1,.25)))}
def setup(c):
    n,S,P=CE[c]; out=[]
    for h,x in P:
        e=np.linspace(max(S[0],x-h),min(S[1],x+h),3); t=np.concatenate([(b-a)/2*GL[0]+(a+b)/2 for a,b in zip(e,e[1:])]); w=np.concatenate([(b-a)/2*GL[1] for a,b in zip(e,e[1:])])
        k=ek(t,x,h,S); cur=alarm_curve(t) if c=='alarm' else L.curve(t,gaussian=c=='gauss')
        out.append((h,x,t,k,w*k,float(np.sum(w*k*cur)),float(np.sum(w*np.maximum(-k,0)))))
    return n,S,out
def run(arg):
    c,s0,m=arg; n,S,PS=setup(c); R=[]
    for s in range(s0,s0+m):
        a,q,g,y=alarm(n,s) if c=='alarm' else con(n,s,c=='gauss'); qo=q(a); go=g(a)
        for j,(h,x,t,k,pw,tr,neg) in enumerate(PS):
            N=q(t[:,None]).T; G=g(t[:,None]).T; wo=ek(a,x,h,S)
            r=target_pair(y,qo,N,wo/go,wo,k,pw,np.ones(n),fluctuation='linear' if c=='gauss' else 'logistic')
            ic=r.influence_curve if hasattr(r,'influence_curve') else r.curve
            kk=node_kish(n,pw,float((np.where(k!=0,k*pw,0)/G).sum()))
            R.append((j,tr,neg,r.psi,ic.std(ddof=1)/n**.5,max(make_estimate('x',r.psi,ic,n=n,rule_widened=False).small_sample_df,5),curve_acceleration(ic),kk))
    return R
if __name__=='__main__':
    for c in (sys.argv[2:] or CE):
        M=int(sys.argv[1]); 
        with Pool(4) as p: r=np.array([x for y in p.imap_unordered(run,[(c,7_000_000+i,50) for i in range(0,M,50)]) for x in y])
        for j,pp in enumerate(CE[c][2]):
            d=r[(r[:,0]==j)]; tr,neg,p,s,df,ac,kk=d[:,1:].T; f=T.ppf(.975,df); K=2*z*z+1; o=[]
            def add(nm,lo,hi,t=tr): o.append(f"{nm} "+'/'.join(f'{v:.3f}' for v in(((lo<=t)&(t<=hi)).mean(),(hi<t).mean(),(lo>t).mean())))
            add('wald',p-z*s,p+z*s); add('t',p-f*s,p+f*s); add('skewt',p-s*np.maximum(f,f-ac*K),p+s*np.maximum(f,f+ac*K))
            if c!='gauss':
                for nm,q,m in(('lgt01',z,0*neg),('lgtW',z,neg),('lgtW_t',f,neg)):
                    F=lambda v:np.log((v+m)/(1+m-v)); sl=(1+2*m)/((p+m)*(1+m-p)); add(nm,F(p)-q*s*sl,F(p)+q*s*sl,F(tr))
            print(c,pp,f'k={kk.mean():.0f} W-={neg[0]:.3f} T={tr[0]:.3f} df={np.median(df):.0f} accel={ac.mean():+.3f} se_r={s.mean()/p.std():.3f}',' | '.join(o),flush=True)

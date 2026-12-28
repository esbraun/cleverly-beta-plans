"""B2: known chance .02, 1,000 rows, survival to visit 2 of 1-h1, hazard h2 at visit 2, iterated mean, always treated.
Exact fit by hand: the iterated mean and the hazard walk give the same numbers here (no covariate, no dropout, known chance).
psi = N-weighted: visit-1 events among treated / (n g) in the Horvitz form is not used; targeting makes both forms the plug-in below."""
import numpy as np
rng=np.random.default_rng(3); z=1.959964; D=1_000_000
h=lambda m:1-.025**(1/np.maximum(m,1))
def run(n,g,h1,h2):
    N=rng.binomial(n,g,D); e1=rng.binomial(N,h1); m=N-e1; e2=rng.binomial(m,h2); T=h1+(1-h1)*h2
    ok=(m>0)&(e1>0); N,e1,m,e2=(x[ok] for x in (N,e1,m,e2)); f=e2==0
    r1=e1/N; r2=e2/m; psi=r1+(1-r1)*r2
    # curve with the known weight 1/g: node-1 residual (Y1 + (1-Y1) r2 - psi)/g, node-2 residual (Y2-r2)/g; the intercept part has mean 0
    v=((e1*(1-psi)**2+m*(r2-psi)**2)+(e2*(1-r2)**2+(m-e2)*r2**2))/g**2/n**2
    H=h(m); p=np.minimum(H,.5); a=m/(n*g); old=f*m*H*(1-H)/(n*g)**2
    def rule(mass): R=H*np.maximum(mass,a); return f*np.maximum(m*p*(1-p)/(n*g)**2,(R/z)**2)
    forms=dict(none=0*v,today=old,plan=rule(a),true_mass=rule(np.full(m.shape,1-h1)))
    s=psi*(1-psi); L=lambda x:np.log(x/(1-x)); good=(psi<1)&(psi>0)
    out={}
    for k,x in forms.items():
        c=np.abs(L(psi[good])-L(T))<=z*np.sqrt(v+x)[good]/s[good]; out[k]=(round(c.mean(),4),round(c[f[good]].mean(),4))
    R=np.sqrt(rule(a))*z; miss=(f&((1-h1)*h2>R)).sum()/D
    print(f"n {n} g {g} h1 {h1} h2 {h2}: flagged {f.mean():.3f}; P(hidden error at the true mass > reach, no event) {miss:.4f}; coverage all, flagged:",out)
for a in ((1000,.02,.5,.3),(1000,.02,.5,.2),(1000,.02,.5,.4),(1000,.03,.5,.25),(2000,.02,.5,.15),(4000,.02,.3,.05),(1000,.02,.3,.2)): run(*a)

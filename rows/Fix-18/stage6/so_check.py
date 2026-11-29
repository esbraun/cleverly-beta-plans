import numpy as np
rng=np.random.default_rng(1); n=4_000_000
h=rng.normal(size=n); a=h+rng.normal(size=n); ad=a+0.5  # shift policy
def g(x,h): return np.exp(-0.5*(x-h)**2)/np.sqrt(2*np.pi)
def r(x,h): return g(x-0.5,h)/g(x,h)
S=lambda x,h: np.exp(0.3*x)            # true conditional residual variance
y_e2=S(a,h)*rng.chisquare(1,n)          # e^2 with E[e^2|A,H]=S
R=r(a,h); c=np.mean(R**0.8); rh=lambda x,hh: r(x,hh)**0.8/c   # shrunk ratio (renormalised)
Rh=rh(a,h); Rhd=rh(ad,h)
theta=np.mean(R**2*S(a,h))
for name,Sh in [("S_hat=S",S),("S_hat=0.5S",lambda x,hh:0.5*S(x,hh)),("S_hat=1",lambda x,hh:np.ones_like(x))]:
    plug=np.mean(Rh**2*y_e2)
    so=plug+2*(np.mean(Rhd*Sh(ad,h))-np.mean(Rh**2*Sh(a,h)))
    pred=np.mean((R-Rh)**2*S(a,h))+2*np.mean(Rh*(R-Rh)*(S(a,h)-Sh(a,h)))
    print(f"{name:11s} theta {theta:.4f} plug/theta {plug/theta:.3f} so/theta {so/theta:.3f} theta-so {theta-so:+.4f} predicted {pred:+.4f}")
# r_hat = r, S_hat wrong: bracket mean zero
so=np.mean(R**2*y_e2)+2*(np.mean(R*0) )
br=np.mean(r(ad,h)*0.5*S(ad,h))-np.mean(R**2*0.5*S(a,h)); print("bracket with r_hat=r, S_hat=0.5S:",round(br,4),"(MC sd ~", round(np.std(R**2*0.5*S(a,h))/np.sqrt(n),4),")")
# contrast scale - natural: target E[(r-1)^2 S]
thc=np.mean((R-1)**2*S(a,h)); D=Rh-1
plugc=np.mean(D**2*y_e2)
naive=plugc+2*(np.mean(Rhd*S(ad,h))-np.mean(Rh**2*S(a,h)))          # plan's single-plan bracket reused
phi=lambda x,hh:(rh(x,hh)-1)*S(x,hh)
full=plugc+2*(np.mean(phi(ad,h))-np.mean(phi(a,h))-np.mean(D*phi(a,h)))   # contrast bracket
print(f"contrast: plug/theta {plugc/thc:.3f} plan-bracket/theta {naive/thc:.3f} contrast-bracket/theta {full/thc:.3f}  residual {thc-full:+.4f} vs E[(D-Dhat)^2 S] {np.mean(((R-1)-D)**2*S(a,h)):+.4f}")

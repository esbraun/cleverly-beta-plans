# Monte Carlo spot-check of size.py's G0 pass probability for A15 (df 15, R=5600), with
# estimates from a scaled t to reach kurtosis 3.5 (t with 16 df has kurtosis 3.5), SE^2 ~ chi2_nu/nu
# independent, and the 99% interval of the SE ratio from the delta-method SD used by size.py's
# formula with the sample kurtosis.
import numpy as np
rng=np.random.default_rng(0); R=5600; nu=15; reps=2000
t=rng.standard_t(16,size=(reps,R)); t/=np.sqrt(16/14)
se=np.sqrt(rng.chisquare(nu,size=(reps,R))/nu)
ratio=se.mean(1)/t.std(1,ddof=1)
k=((t-t.mean(1,keepdims=True))**4).mean(1)/t.var(1)**2
sd=ratio*np.sqrt(((k-1)/4+se.var(1)/se.mean(1)**2)/R)
ok=(ratio-2.576*sd>=0.93)&(ratio+2.576*sd<=1.07)
print("MC pass A15-like:",ok.mean(),"mean ratio",ratio.mean().round(4),"mean kurt",k.mean().round(2))

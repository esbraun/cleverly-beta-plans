"""Joint predictive pass probability of the near-floor gates from the pilot counts (Jeffreys posterior)."""
import re,glob,numpy as np
from scipy.stats import beta,binom
t=''.join(open(f).read() for f in sorted(glob.glob('/tmp/acc/blk/*.txt'))); rng=np.random.default_rng(1); B=200_000
raw=[(m[0],m[1],int(m[2]),int(m[3]),int(m[4])) for m in re.findall(r"^(binary|gauss) (\([\d., ]+\)).*?wald (\d+)/\d+=.*?skewt (\d+)/(\d+)=",t,re.M)]
keys=list(dict.fromkeys(r[:2] for r in raw)); cells=[(*k,*(sum(r[j] for r in raw if r[:2]==k) for j in(2,3,4))) for k in keys]
for c in cells: print(c[0],c[1],f'draws {c[4]} wald {c[2]/c[4]:.4f} skewt {c[3]/c[4]:.4f}')
for R in (16000,24000,32000,40000,48000,64000):
    x=np.arange(int(.92*R),int(.97*R)); need=x[beta.ppf(.005,x,R-x+1)>=.94][0]; wmax=x[beta.ppf(.995,x+1,R-x)<.945][-1]; al=x[beta.ppf(.995,x+1,R-x)<.948][-1]
    joint={'binary':1.,'gauss':1.}; out=[]
    for c,p,w,s,M in cells:
        q=rng.beta(s+.5,M-s+.5,B); g=float(binom.sf(need-1,R,q).mean()); a=float((binom.cdf(al,R,q)-binom.cdf(need-1,R,q)).clip(0).mean())
        k=float(binom.cdf(wmax,R,rng.beta(w+.5,M-w+.5,B)).mean()); joint[c]*=g; out.append(f"{c}{p} pass {g:.4f} pass&alarm {a:.4f} waldctl {k:.4f}")
    print(f"R={R} need {need} ({need/R:.5f}) joint binary {joint['binary']:.4f} gauss {joint['gauss']:.4f} all {joint['binary']*joint['gauss']:.4f}"); print('   '+'\n   '.join(out))

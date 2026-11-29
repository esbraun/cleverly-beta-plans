import math, re, numpy as np
from scipy.stats import norm, binom, beta
from tests.studies import mediation_static_sizing as sz
Z=2.5758
# 1. calibration
for R in (3600,4000,4400):
    p=sz.calibration_row_pass(R,0.572); print(f"calib R={R}: row {p:.4f} family27 {p**27:.3f}")
def row_pass_at(ratio,R,c=0.572):
    sd=math.sqrt(c/R); return norm.cdf((1.07-ratio)/sd-Z)-norm.cdf((0.93-ratio)/sd+Z)
for r in (0.95,0.96,0.97,0.98,1.0,1.02,1.03,1.04):
    print(f"  SE ratio {r}: row pass at R=4000 {row_pass_at(r,4000):.3f}")
# coverage rule at R=4000: exact 99% interval inside (0.92,0.98)
def cov_pass(cv,R=4000):
    tot=0
    for k in range(int(R*0.85),R+1):
        lo=beta.ppf(0.005,k,R-k+1) if k>0 else 0; hi=beta.ppf(0.995,k+1,R-k) if k<R else 1
        if lo>0.92 and hi<0.98: tot+=binom.pmf(k,R,cv)
    return tot
for cv in (0.94,0.945,0.95): print(f"  coverage {cv}: pass at R=4000 {cov_pass(cv):.4f}")
# 2. c-hat noise: bootstrap c at R_p=1000 for N(0,1) estimates, SE cv 5%
rng=np.random.default_rng(1); cs=[]
for t in range(60):
    est=rng.normal(size=1000); se=1+0.05*rng.normal(size=1000)
    b=np.empty(500)
    for k in range(500):
        i=rng.integers(0,1000,1000); b[k]=se[i].mean()/est[i].std(ddof=1)
    cs.append(1000*b.var(ddof=1))
cs=np.array(cs); print(f"c-hat at R_p=1000 (normal, true c~0.50): mean {cs.mean():.3f} sd {cs.std():.3f}; P(>0.572) {np.mean(cs>0.572):.2f}")
# 3. must-fail controls at R=2000 (plan's prediction and pilot; bound uses 1.645/sqrt(R_p))
mf={"S g1+q1 ite":(0.52,0.48,1000),"S g2+b3 iie":(0.72,0.72,400),"S g1+p1 iie":(1.48,1.48,400),"S q1+b1 ite":(1.87,2.03,400),
    "S h1+b2 ide":(4.50,4.47,400),"S h2+b3 iie":(0.41,0.44,1000),"S r1+b1 ite":(0.58,0.56,1000),"S q3+L1u ite":(0.64,0.66,1000),
    "S0 g1+b4 nie":(0.66,0.65,1000),"S0 g2+b3 nie":(1.74,1.79,400),"S0 g1+p1 nie":(1.91,1.95,400),"S0 h1+b2 nde":(4.78,4.80,400)}
prod=1
for k,(p,m,rp) in mf.items():
    lb=m-1.645/math.sqrt(1000)  # engine pilot runs at R_p=1000
    a,b=sz.p_discriminated(p,2000),sz.p_discriminated(lb,2000); prod*=a
    print(f"  {k}: P(disc) at pred {p}: {a:.5f}; at engine-pilot-size bound {lb:.3f}: {b:.5f}")
print(f"must-fail family (at predictions) {prod:.5f}")
# 4. static consistent family on the plan pilots through the code's sizing (R_p=400)
base="/home/user/cleverly-beta-plans/rows/X5/scripts/plan/"
S_cons="g1 g2 q1 q2 q3 h1 h2 r1 b1 b2 b3 p1 p2 g1+h1 g1+r1 q1+h1 q1+r1 h1+r1 h1+p1 r1+p1 b1+p1 b2+p2".split()
S0_cons="g1 g2 h1 h2 b2 b3 b4 p1 p2 g1+h1 h1+p1 b2+p2 b4+p1".split()
rows={}
for law,files,cons in (("S",["own_S_static.txt","own_S_static_c.txt"],S_cons),("S0",["own_S0_static.txt","own_S0_static_c.txt"],S0_cons)):
    for f in files:
        for l in open(base+f):
            if " R=" in l and l.split()[2] in cons:
                for k,mo,oe in re.findall(r"\| (\S+): mean/ownSD ([+-]\d+\.\d+) ownSD/effSD (\d+\.\d+)",l):
                    rows[(law,l.split()[2],k)]=float(mo)
pr=[sz.PilotRow(k,v,400) for k,v in rows.items()]
print(len(pr),"rows; max |mean|",max(abs(v) for v in rows.values()))
for s in (0.003,0.005):
    for R in (2000,2400,2800):
        print(f"  share {s} R={R}: family pass {sz.family_pass([(r.mean,r.draws) for r in pr],35,R,s):.4f}")
# same rows as if read at R_p=1000
for s in (0.003,0.005):
    f=sz.size_family([sz.PilotRow(r.key,r.mean,1000) for r in pr],35,s,4000)
    print(f"  as R_p=1000, share {s}: R={f.replicates}, read_by_bound={f.read_by_bound}")
# 5. type-I and power
def rej_pass(p,R,ceil=0.10):
    tot=0
    for k in range(0,R+1):
        hi=beta.ppf(0.995,k+1,R-k) if k<R else 1
        if hi<=ceil: tot+=binom.pmf(k,R,p)
        else: break
    return tot
for p in (0.05,0.06,0.07,0.075): print(f"  type-I size {p}: pass {rej_pass(p,1000):.4f}")
print("--- fixed path on plan pilot means read at R_p=1000")
big=sorted(((abs(v),k) for k,v in rows.items()),reverse=True)[:10]; print(big)
for s in (0.003,0.005):
    pr1=[sz.PilotRow(r.key,r.mean,1000) for r in pr]
    f=sz.size_family(pr1,35,s,4000); print(" share",s,"drivers",f.drivers)
    ext={k:rows[k] for k in f.drivers}
    g=sz.size_family(pr1,35,s,4000,extended_means=ext,extended_share=s)
    print("  after extended (same means):",g.replicates,"read_by_path",g.read_by_path,"read_by_bound",g.read_by_bound)
    print("  family pass at R_max 4000 all declared:", round(sz.family_pass([(r.mean,r.draws) for r in pr1],35,4000,s),4))

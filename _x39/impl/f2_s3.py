import re, math, numpy as np, tests.long_horizon_design as D
lines=open('/home/claude/cleverly-beta-plans/_x39/impl/merge2.log').read().split('\n')[424:494]
for study in ['S1','S2','S3']:
    arms=[]
    for l in lines:
        m=re.match(rf"{study}:(\S+): SE ratio ([\d.]+) \(SD ([\d.]+)\) coverage ([\d.]+) \(binomial error ([\d.]+)\)",l)
        if m: arms.append(tuple(float(x) for x in m.groups()[1:]))
    r,sd,c,e=zip(*arms)
    out=[]
    for R in [2000,4000,6000,8000,10000,12000,14000,16000]:
        p=D.f2_family_pass(r,[s*s for s in sd],R,coverages=c,coverage_errors=e)
        out.append(f"{R}:{p:.3f}")
    print(study,len(arms)," ".join(out))

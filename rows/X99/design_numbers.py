"""X99 plan design numbers: laws P and Q at node 2, the exact EIF, and its Gateaux check.

Run: python rows/X99/design_numbers.py  (numpy, scipy; about 3 min). Plan rev 6.1, sections 2.4 and 5.
Part 1 prints the truths, the IC SDs, the later-node-drop SE ratio and the complete-case bias.
Part 2 checks the derived EIF of section 2 against a complex-step Gateaux derivative of the
functional computed from the trajectory table of law Q (pre-node censoring), at every point.
"""
import itertools, numpy as np
from scipy.special import expit
# Law P (and Q with pre-t censoring) for X99 design numbers.
def make(pre_censor=False, linear=False, cens=True):
    P={}
    P['A1']=lambda w: expit(-0.3+0.6*w)
    P['C1']=(lambda w,a1: expit(2.0-2.0*w+1.5*a1)) if pre_censor else (lambda w,a1:1.0)
    P['L2']=lambda w,a1: expit(-0.2+0.5*w+0.7*a1)
    P['A2']=lambda w,a1,l2: expit(-0.4+0.8*l2+0.5*a1-0.3*w)
    P['C2']=(lambda w,a1,l2,a2: expit(2.2-0.6*l2-0.4*a2)) if cens else (lambda *x:1.0)
    P['L3']=lambda w,a1,l2,a2: expit(-0.1+0.6*l2+0.6*a2-0.3*a1)
    P['A3']=lambda w,a1,l2,a2,l3: expit(-0.2+0.7*l3+0.4*a2)
    P['C3']=(lambda w,a1,l2,a2,a3_,l3=None: 1.0)
    P['C3']=(lambda w,a1,l2,a2,l3,a3: expit(2.4-0.5*l3-0.3*a3)) if cens else (lambda *x:1.0)
    if linear:
        # identity-scale outcome mean, blips linear in (1, L2, A1) at node 2 and (1,W) at node 1
        P['Y']=lambda w,a1,l2,a2,l3,a3: 0.2+0.1*w+0.15*l3+a1*(0.1+0.05*w)+a2*(0.12+0.1*l2-0.08*a1)+a3*(0.08+0.05*l3)
    else:
        P['Y']=lambda w,a1,l2,a2,l3,a3: expit(-0.6+0.5*w+0.6*l3+a1*(0.4+1.2*w)+a2*(0.5+0.9*l2*a1-0.6*l2+1.5*w)+a3*(0.3+0.5*l3))
    return P
def b(p,x): return p if x==1 else 1-p
def mu2(P,w,a1,l2,a):  # E[Y(a1 natural, a, 0) | H2]
    return sum(b(P['L3'](w,a1,l2,a),l3)*P['Y'](w,a1,l2,a,l3,0) for l3 in (0,1))
def mu1(P,w,a):
    return sum(b(P['L2'](w,a),l2)*mu2(P,w,a,l2,0) for l2 in (0,1))
def h2law(P, cond_c1=False):
    out=[]
    for w,a1,l2 in itertools.product((0,1),repeat=3):
        p=0.5*b(P['A1'](w),a1)*b(P['L2'](w,a1),l2)
        if cond_c1: p*=P['C1'](w,a1)
        out.append(((w,a1,l2),p))
    tot=sum(p for _,p in out); return [(h,p/tot) for h,p in out]
phi2=lambda h: np.array([1.0,h[2],h[1]])  # (1, L2, A1)
phi1=lambda w: np.array([1.0,w])
wt2=lambda h: 1.0+0.5*h[0]   # known nonconstant weight in W
def beta2(P,cond_c1=False):
    M=0;bb=0
    for h,p in h2law(P,cond_c1):
        f=phi2(h); g=mu2(P,*h,1)-mu2(P,*h,0)
        M=M+p*wt2(h)*np.outer(f,f); bb=bb+p*wt2(h)*f*g
    return np.linalg.solve(M,bb), M
def beta1(P):
    M=0;bb=0
    for w in (0,1):
        f=phi1(w); M=M+0.5*np.outer(f,f); bb=bb+0.5*f*(mu1(P,w,1)-mu1(P,w,0))
    return np.linalg.solve(M,bb), M
def trajectories(P):
    # yields (prob, dict) observed data
    for w in (0,1):
      for a1 in (0,1):
        p1=0.5*b(P['A1'](w),a1)
        for c1 in (0,1):
          pc1=b(P['C1'](w,a1),c1)
          if pc1==0: continue
          if c1==0: yield p1*pc1, dict(w=w,a1=a1,c1=0); continue
          for l2 in (0,1):
            for a2 in (0,1):
              p2=p1*pc1*b(P['L2'](w,a1),l2)*b(P['A2'](w,a1,l2),a2)
              for c2 in (0,1):
                pc2=b(P['C2'](w,a1,l2,a2),c2)
                if pc2==0: continue
                if c2==0: yield p2*pc2, dict(w=w,a1=a1,c1=1,l2=l2,a2=a2,c2=0); continue
                for l3 in (0,1):
                  for a3 in (0,1):
                    p3=p2*pc2*b(P['L3'](w,a1,l2,a2),l3)*b(P['A3'](w,a1,l2,a2,l3),a3)
                    for c3 in (0,1):
                      pc3=b(P['C3'](w,a1,l2,a2,l3,a3),c3)
                      if pc3==0: continue
                      if c3==0: yield p3*pc3, dict(w=w,a1=a1,c1=1,l2=l2,a2=a2,c2=1,l3=l3,a3=a3,c3=0); continue
                      for y in (0,1):
                        yield p3*pc3*b(P['Y'](w,a1,l2,a2,l3,a3),y), dict(w=w,a1=a1,c1=1,l2=l2,a2=a2,c2=1,l3=l3,a3=a3,c3=1,y=y)
def eif2(P, drop_later=False, drop_pre=False, pre=False):
    beta,M=beta2(P); Minv=np.linalg.inv(M)
    rows=[]
    for p,o in trajectories(P):
        w,a1=o['w'],o['a1']
        # pre-t part
        def F(h): return wt2(h)*phi2(h)*(mu2(P,*h,1)-mu2(P,*h,0)-phi2(h)@beta)
        R1=sum(b(P['L2'](w,a1),l2)*F((w,a1,l2)) for l2 in (0,1))
        pi1=P['C1'](w,a1)
        d=R1.copy()
        if o['c1']==1:
            h=(w,a1,o['l2'])
            d=d+(0 if drop_pre else 1)*(F(h)-R1)/pi1 if not drop_pre else d+(F(h)-R1)
            post=np.zeros(3)
            for a in (1,0):
                s=1 if a==1 else -1
                if o['a2']!=a: continue
                g2=b(P['A2'](*h),a); c2p=P['C2'](*h,a)
                Q2=mu2(P,*h,a)
                if o['c2']==1:
                    l3=o['l3']; Q3=P['Y'](w,a1,h[2],a,l3,0)
                    post+= s*wt2(h)*phi2(h)*(Q3-Q2)/(g2*c2p)
                    if not drop_later and o['a3']==0 and o['c3']==1:
                        g3=b(P['A3'](w,a1,h[2],a,l3),0); c3p=P['C3'](w,a1,h[2],a,l3,0)
                        post+= s*wt2(h)*phi2(h)*(o['y']-Q3)/(g2*c2p*g3*c3p)
                else:
                    post+= s*wt2(h)*phi2(h)*(0-Q2)/(g2*c2p)*0  # censored at 2: no term beyond
                    # censored after A2: indicator C2=0 kills node-2 term
            d=d+post/pi1
        rows.append((p,Minv@d))
    mean=sum(p*r for p,r in rows); var=sum(p*np.outer(r-mean,r-mean) for p,r in rows)
    return beta, mean, var
def beta2_unweighted(P):
    M=0;bb=0
    for h,p in h2law(P):
        f=phi2(h); g=mu2(P,*h,1)-mu2(P,*h,0); M=M+p*np.outer(f,f); bb=bb+p*f*g
    return np.linalg.solve(M,bb)

def eif_at(P, o):
    beta,M=beta2(P); Minv=np.linalg.inv(M)
    w,a1=o['w'],o['a1']
    F=lambda h: wt2(h)*phi2(h)*(mu2(P,*h,1)-mu2(P,*h,0)-phi2(h)@beta)
    R1=sum(b(P['L2'](w,a1),l2)*F((w,a1,l2)) for l2 in (0,1)); pi1=P['C1'](w,a1); d=R1.copy()
    if o['c1']==1:
        h=(w,a1,o['l2']); d=d+(F(h)-R1)/pi1; post=np.zeros(3)
        for a in (1,0):
            s=1 if a==1 else -1
            if o['a2']!=a: continue
            g2=b(P['A2'](*h),a); c2p=P['C2'](*h,a); Q2=mu2(P,*h,a)
            if o['c2']==1:
                l3=o['l3']; Q3=P['Y'](w,a1,h[2],a,l3,0); post+=s*wt2(h)*phi2(h)*(Q3-Q2)/(g2*c2p)
                if o['a3']==0 and o['c3']==1:
                    g3=b(P['A3'](w,a1,h[2],a,l3),0); c3p=P['C3'](w,a1,h[2],a,l3,0)
                    post+=s*wt2(h)*phi2(h)*(o['y']-Q3)/(g2*c2p*g3*c3p)
        d=d+post/pi1
    return Minv@d

def beta_from_table(p, obs):
    def S(pred): return sum(pi for pi,o in zip(p,obs) if pred(o))
    M=0;bb=0
    for w,a1,l2 in itertools.product((0,1),repeat=3):
        pw=S(lambda o:o['w']==w)
        pa=S(lambda o:o['w']==w and o['a1']==a1)/pw
        den=S(lambda o:o['w']==w and o['a1']==a1 and o['c1']==1)
        pl=S(lambda o:o['w']==w and o['a1']==a1 and o['c1']==1 and o['l2']==l2)/den
        h=(w,a1,l2)
        def mu(a):
            base=lambda o:o['w']==w and o['a1']==a1 and o['c1']==1 and o['l2']==l2 and o['a2']==a and o['c2']==1
            d2=S(base); tot=0
            for l3 in (0,1):
                pl3=S(lambda o:base(o) and o['l3']==l3)/d2
                b3=lambda o:base(o) and o['l3']==l3 and o['a3']==0 and o['c3']==1
                tot+=pl3*S(lambda o:b3(o) and o['y']==1)/S(b3)
            return tot
        f=phi2(h); M=M+pw*pa*pl*wt2(h)*np.outer(f,f); bb=bb+pw*pa*pl*wt2(h)*f*(mu(1)-mu(0))
    return np.linalg.solve(M,bb)

def cv_bias(P):
    """Node-2 bias of control C-V: stage-A regressions on (L2, A1) and later nodes, without W."""
    T=list(trajectories(P))
    def S(pred): return sum(p for p,o in T if pred(o))
    beta,_=beta2(P)
    def muV(l2,a1,a):
        base=lambda o:o['c1']==1 and o.get('l2')==l2 and o['a1']==a1 and o.get('a2')==a and o.get('c2')==1
        d=S(base); tot=0
        for l3 in (0,1):
            b3=lambda o:base(o) and o['l3']==l3
            q3=lambda o:b3(o) and o['a3']==0 and o['c3']==1
            tot+=S(b3)/d*S(lambda o:q3(o) and o['y']==1)/S(q3)
        return tot
    M=0;bb=0
    for h,p in h2law(P):
        f=phi2(h); g=muV(h[2],h[1],1)-muV(h[2],h[1],0)
        M=M+p*wt2(h)*np.outer(f,f); bb=bb+p*wt2(h)*f*g
    return np.linalg.solve(M,bb)-beta

# ----------------------------------------------------------------------------- sizing (section 5.4)
# Convention of guide/studies.md "Sizing": every calibration row is sized at SE ratio r = 1 (r is the
# mean reported SE over the empirical SD, the orientation of the shipped performance.py:157) and nominal
# coverage; the family product must reach 0.95 at the smallest multiple of 400.
WALD_DF=(5,5,7,8,7,5,5)   # joint Wald over each calibration cell's coefficients: P-cf P-is Q-cf K-cf S-cf V-cf N-dl (N-sl before rev 6.2)
CELL_ROWS=WALD_DF         # SE-ratio rows per cell (42 in all)
C_ANCHOR=0.572            # var of the SE-ratio estimate = c/R; c reproduces the guide's R = 2,400 point (as X5 5.1)

import functools
@functools.lru_cache(maxsize=None)
def _accepted(R,lo_b=0.92,hi_b=0.98):
    """The covered counts whose exact 99% Clopper-Pearson interval lies inside the band, as the
    shipped accepted_counts (tests/studies/repeated_sizing.py:248) at Margins defaults."""
    from scipy.stats import beta as B
    k=np.arange(R+1)
    lo=np.where(k>0,B.ppf(0.005,np.maximum(k,1),R-k+1),0.0)
    hi=np.where(k<R,B.ppf(0.995,k+1,np.maximum(R-k,1)),1.0)
    ok=k[(lo>=lo_b)&(hi<=hi_b)]
    return int(ok[0]),int(ok[-1])

def _cp_band_pass(R,coverage):
    """P(the exact 99% interval of the coverage lies inside [0.92, 0.98]): the shipped
    joint_band_pass_probability (tests/studies/repeated_sizing.py:411)."""
    from scipy.stats import binom
    a,c=_accepted(R)
    return float(binom.cdf(c,R,coverage)-binom.cdf(a-1,R,coverage))

def se_row_pass(R,r=1.0,c=C_ANCHOR):
    """SE-ratio half of a calibration row: r-hat ~ N(r, c/R), the 99% interval r-hat +- z sqrt(c/R)
    inside [0.93, 1.07]. With c = 2 r^2 R/(R-1) this is the shipped calibration_pass SE half."""
    from scipy.stats import norm
    z=norm.ppf(0.995); sd=np.sqrt(c/R)
    return max(0.0,norm.cdf((1.07-r)/sd-z)-norm.cdf((0.93-r)/sd+z))

def row_pass(R,r=1.0,c=C_ANCHOR):
    """A calibration row: SE half times the coverage half (Wald coverage 2 Phi(1.96 r) - 1 inside
    [0.92, 0.98]), as the shipped calibration_pass (repeated_sizing.py:302) multiplies them."""
    from scipy.stats import norm
    return se_row_pass(R,r,c)*_cp_band_pass(R,2*norm.cdf(1.959964*r)-1)

def family_pass(R,c=C_ANCHOR):
    """42 SE-ratio rows at r = 1 and 7 joint rows at nominal coverage 0.95, rows independent."""
    return row_pass(R,1.0,c)**sum(CELL_ROWS)*_cp_band_pass(R,0.95)**len(WALD_DF)

def plug_in_cell_pass(R,rhat,c=C_ANCHOR):
    """The guide's plug-in pass probability of one cell: its rows at their pilot SE ratios."""
    return float(np.prod([row_pass(R,r,c) for r in rhat]))

def pilot_path(R=4400,Rp=400,Rx=2000,draws=1000,seed=99):
    """At r = 1 in every row: P(a cell's plug-in pass at R is below 0.90 on the R_p pilot) and
    P(it stays below 0.90 on the R_x extended pilot as well), rows independent (conservative)."""
    rng=np.random.default_rng(seed); out={}
    for k in sorted(set(CELL_ROWS)):
        low=np.array([plug_in_cell_pass(R,1+rng.normal(0,np.sqrt(C_ANCHOR/Rp),k))<0.90 for _ in range(draws)])
        ext=np.array([plug_in_cell_pass(R,1+rng.normal(0,np.sqrt(C_ANCHOR/Rx),k))<0.90 for _ in range(draws)])
        out[k]=(low.mean(),ext.mean())
    return out

def pass_probabilities():
    for R in (3600,4000,4400):
        print(f"  R={R}: SE-ratio row {se_row_pass(R):.5f}, row with coverage {row_pass(R):.5f}, "
              f"joint row {_cp_band_pass(R,0.95):.6f}, family of 49 {family_pass(R):.3f} "
              f"(shipped calibration_pass spread, c = R/(2(R-1)): {family_pass(R,R/(2.0*(R-1))):.3f})")
    print("  pilot SD of r-hat: R_p=400",round(np.sqrt(C_ANCHOR/400),4),"R_x=2000",round(np.sqrt(C_ANCHOR/2000),4))
    print("  family >= 0.95 at R=4400 up to (k rows at c, rest at 0.572):",{k:round(v,3) for k,v in tolerance_limits().items()})
    for name,(n,pp,upp,pr,upr,pa,upa,fam) in dispersion_step().items():
        print(f"  step 4, {name} (family {fam:.3f}, {n} pilots): pooled stop {pp:.4f} (ub {upp:.4f}), per-row stop {pr:.4f} (ub {upr:.4f}), either {pa:.4f} (ub {upa:.4f})")
    for r,(p,pse,pcov,joint) in confirmation_rates().items():
        print(f"  step 3 per-row confirmation at uniform r={r}: SE-ratio row {p:.4f} (SE leg {pse:.4f}, coverage leg {pcov:.4f}); joint row df5 {joint[5]:.4f} df8 {joint[8]:.4f}")
    for k,(a,b_) in pilot_path().items():
        print(f"  cell of {k} rows at r=1: P(plug-in<0.90 | pilot 400) {a:.3f}, P(<0.90 | extended 2000) {b_:.4f}")

C_STOP=0.6387    # family_pass(4400, c) = 0.95 at this c (root 0.63873); R is fixed at 4,400
R_CAL=4400
PLUGIN_STOP=0.92  # per-row dispersion guard: stop when the per-row plug-in family is below this

def _lognormal_v(c):
    """Spread of a lognormal reported SE (mean 1) that adds c - 0.5 to the normal-theory 0.5."""
    return np.sqrt(np.log(1+max(c-0.5,0.0)))

def stop_rule(theta,se,z=None):
    """Step 4 as the study runs it, on one extended pilot. theta, se: (R_x, rows) estimates and
    reported SEs, the 42 rows paired by replicate index across the cells (independent seed streams,
    so q_i is iid). s uses ddof 1. psi = the delta-method influence of r-hat = mean(SE)/s per
    replicate and row; q_i = mean over rows of psi^2; c-hat = mean(q); SE(c-hat) = sd(q, ddof 1)/
    sqrt(R_x). Pooled stop: c-hat - z_0.99 SE > C_STOP. Per-row stop (X5 5.1's per-row reading):
    the plug-in family prod_j row_pass(4400, max(0.572, c-hat_j)) times the joint rows is below
    PLUGIN_STOP = 0.92 (below 0.95 to absorb the pilot noise of c-hat_j: with rows perfectly
    correlated at c = 0.572 the plug-in is below 0.95 in about 0.025 of pilots, below 0.92 in 0.004).
    Returns (c-hat, pooled lower bound, per-row c-hat_j, pooled stop, per-row stop)."""
    from scipy.stats import norm
    z=norm.ppf(0.99) if z is None else z
    Rx,rows=theta.shape; s=theta.std(0,ddof=1); m=se.mean(0); r=m/s
    psi=(se-m)/s-r*((theta-theta.mean(0))**2-s**2)/(2*s**2)
    p2=psi**2; q=p2.mean(1); ch=q.mean(); lb=ch-z*q.std(ddof=1)/np.sqrt(Rx)
    cj=p2.mean(0); cov=_cp_band_pass(R_CAL,2*norm.cdf(1.959964)-1)
    fam=np.prod([se_row_pass(R_CAL,1.0,max(C_ANCHOR,float(c))) for c in cj])*cov**rows*_cp_band_pass(R_CAL,0.95)**7
    return ch,lb,cj,bool(lb>C_STOP),bool(fam<PLUGIN_STOP)

def tolerance_limits():
    """The largest c of k dispersed rows (the rest at 0.572) at which the family at R = 4,400 still
    reaches 0.95."""
    from scipy.optimize import brentq
    f=lambda k,c: np.prod([row_pass(R_CAL,1.0,c)]*k+[row_pass(R_CAL,1.0,C_ANCHOR)]*(42-k))*_cp_band_pass(R_CAL,0.95)**7-0.95
    return {k:brentq(lambda c:f(k,c),0.6,1.5) for k in (1,3,5)}

def dispersion_step(Rx=2000,rows=42,seed=11):
    """End-to-end simulation of step 4 (both stops), with the Clopper-Pearson 99% upper bound of
    each stop rate. Correlated cases share one draw across all rows (the worst case for the pooled
    mean); the boundary case c = 0.6387 runs 2,000 pilots, the others 1,000."""
    from scipy.stats import beta as B
    rng=np.random.default_rng(seed); out={}
    def draw(cs,shared):
        if shared:
            v=_lognormal_v(cs[0]); th=rng.normal(0,1,(Rx,1)); se=np.exp(rng.normal(0,v,(Rx,1))-v*v/2)
            return np.repeat(th,rows,1),np.repeat(se,rows,1)
        v=np.array([_lognormal_v(c) for c in cs]); th=rng.normal(0,1,(Rx,rows))
        return th,np.exp(rng.normal(0,1,(Rx,rows))*v-v*v/2)
    cases={"c=0.572, correlated":([0.572]*rows,True,4000),
           "c=0.572, independent":([0.572]*rows,False,1000),
           "c=0.50, correlated":([0.50]*rows,True,1000),
           "c=0.6387 (boundary), correlated":([C_STOP]*rows,True,2000),
           "c=0.70, correlated":([0.70]*rows,True,1000),
           "c=0.75, correlated":([0.75]*rows,True,1000),
           "5 rows at 0.75, 37 at 0.572":([0.75]*5+[0.572]*37,False,1000),
           "3 rows at 0.90, 39 at 0.572":([0.90]*3+[0.572]*39,False,1000),
           "1 row at 1.20, 41 at 0.572":([1.20]+[0.572]*41,False,1000)}
    for name,(cs,shared,n) in cases.items():
        res=[stop_rule(*draw(cs,shared)) for _ in range(n)]
        kp=sum(r[3] for r in res); kr=sum(r[4] for r in res); ka=sum(r[3] or r[4] for r in res)
        ub=lambda k: B.ppf(0.99,k+1,n-k) if k<n else 1.0
        fam=float(np.prod([row_pass(R_CAL,1.0,c) for c in cs])*_cp_band_pass(R_CAL,0.95)**7)
        out[name]=(n,kp/n,ub(kp),kr/n,ub(kr),ka/n,ub(ka),fam)
    return out

def confirmation_rates(rs=(1.0,0.97,0.96,0.95),Rx=2000,c=C_ANCHOR,tests=91):
    """Step 3, per leg at level 1 - 0.01/91 (42 SE-ratio rows with two legs each, 7 joint rows): an
    SE-ratio row is confirmed when its interval of the SE ratio excludes 1 or its exact coverage
    interval excludes 0.95; a joint row when its exact coverage interval excludes 0.95. Rates at a
    uniform true SE ratio r (legs independent)."""
    from scipy.stats import norm, chi2, binom, beta as B
    a=0.01/tests; z=norm.ppf(1-a/2); sd=np.sqrt(c/Rx)
    k=np.arange(Rx+1)
    lo=np.where(k>0,B.ppf(a/2,np.maximum(k,1),Rx-k+1),0.0); hi=np.where(k<Rx,B.ppf(1-a/2,k+1,np.maximum(Rx-k,1)),1.0)
    excl=(lo>0.95)|(hi<0.95)
    out={}
    for r in rs:
        pse=norm.cdf((1-r)/sd-z)+norm.sf((1-r)/sd+z)  # interval r-hat +- z sd excludes 1
        cov=2*norm.cdf(1.959964*r)-1; pcov=float(binom.pmf(k,Rx,cov)[excl].sum())
        joint={df:float(binom.pmf(k,Rx,1-chi2.sf(r*r*chi2.ppf(0.95,df),df))[excl].sum()) for df in (5,8)}
        out[r]=(1-(1-pse)*(1-pcov),pse,pcov,joint)
    return out

def m14_gap(shift_w=0.4):
    """M14 on law Q, node 2, exactly: node-3 initial = true Qbar3 on the logit scale + 0.3 + shift_w*W;
    per-cell logistic fluctuation on phi2 with loss weight w*kappa (correct) or w (M14), solved on the
    sub-panel law (C1 = 1), projected on the full law. Returns (correct error, M14 error).
    (After plan review 2, command 2.)"""
    from scipy.special import logit
    from scipy.optimize import fsolve
    P=make(pre_censor=True); beta,M=beta2(P)
    full=dict(h2law(P)); sub=dict(h2law(P,cond_c1=True))
    q3=lambda h,c,l3: P['Y'](h[0],h[1],h[2],c,l3,0)
    q3s=lambda h,c,l3,e: expit(logit(q3(h,c,l3))+0.3+shift_w*h[0]+e@phi2(h))
    pl3=lambda h,c,l3: b(P['L3'](h[0],h[1],h[2],c),l3)
    def solve(c,W):
        f=lambda e: sum(sub[h]*W(h)*phi2(h)*sum(pl3(h,c,l)*(q3(h,c,l)-q3s(h,c,l,e)) for l in (0,1)) for h in sub)
        e,info,ier,msg=fsolve(f,np.zeros(3),xtol=1e-13,full_output=True)
        assert np.max(np.abs(f(e)))<1e-14, "m14 solve residual"
        return e
    kappa=lambda h: 1/P['C1'](h[0],h[1])
    out=[]
    for W in (lambda h: wt2(h)*kappa(h), wt2):
        e={c:solve(c,W) for c in (0,1)}
        bb=sum(full[h]*wt2(h)*phi2(h)*sum(pl3(h,1,l)*q3s(h,1,l,e[1])-pl3(h,0,l)*q3s(h,0,l,e[0]) for l in (0,1)) for h in full)
        out.append(np.linalg.solve(M,bb)-beta)
    return out

def m15_gap(margin=1e-3):
    """M15 and branch (ii) on law Q, node 2, exactly: the 9 stage-B components of F with main-terms
    linear initials on (1, W, A1) among C1 = 1, each scaled by the range of F, clipped into
    [margin, 1 - margin] (the m5 rule), and an intercept logistic fluctuation with loss weight C1/pi1
    (correct) or C1 (M15). Returns (correct error, M15 error, untargeted error, clipped components).
    (After plan review 2, command 3.)"""
    from scipy.special import logit
    from scipy.optimize import brentq
    P=make(pre_censor=True); beta,_=beta2(P)
    full=dict(h2law(P)); sub=dict(h2law(P,cond_c1=True))
    def F(h):
        f=phi2(h); g=mu2(P,*h,1)-mu2(P,*h,0); w=wt2(h)
        return np.concatenate([w*f*g,(w*np.outer(f,f))[np.triu_indices(3)]])
    def pwa(law):
        out={}
        for h,pr in law.items(): out[h[:2]]=out.get(h[:2],0)+pr
        return out
    ps=pwa(sub); pf=pwa(full)
    ER={wa:sum(b(P['L2'](*wa),l2)*F(wa+(l2,)) for l2 in (0,1)) for wa in ps}
    X=np.array([[1,*wa] for wa in ps]); Wt=np.array([ps[wa] for wa in ps]); Yr=np.array([ER[wa] for wa in ps])
    coef=np.linalg.solve(X.T@(Wt[:,None]*X),X.T@(Wt[:,None]*Yr)); R0={wa:np.array([1,*wa])@coef for wa in ps}
    lo,hi=padded_range(np.array([F(h) for h in full]))
    clipped=set()
    def target(L):
        out={}
        for j in range(9):
            s0={wa:(R0[wa][j]-lo[j])/(hi[j]-lo[j]) for wa in ps}
            if not all(margin<v<1-margin for v in s0.values()): clipped.add(j)
            s0={k:min(max(v,margin),1-margin) for k,v in s0.items()}
            star=lambda e,wa: lo[j]+(hi[j]-lo[j])*expit(logit(s0[wa])+e)
            e=brentq(lambda e: sum(ps[wa]*L(wa)*(ER[wa][j]-star(e,wa)) for wa in ps),-20,20,xtol=1e-15)
            for wa in ps: out.setdefault(wa,np.zeros(9))[j]=star(e,wa)
        return out
    def beta_of(R):
        m=sum(pf[wa]*R[wa] for wa in pf); Mv=np.zeros((3,3)); Mv[np.triu_indices(3)]=m[3:]
        Mv=Mv+Mv.T-np.diag(np.diag(Mv)); return np.linalg.solve(Mv,m[:3])
    kappa=lambda wa: 1/P['C1'](*wa)
    return beta_of(target(kappa))-beta, beta_of(target(lambda wa:1.0))-beta, beta_of(R0)-beta, sorted(clipped)


DELTA=1e-3
def padded_range(vals,delta=DELTA):
    """The stage-B scaling range of section 2.5: the data range padded by 10 delta of its width on
    each side, so every value inside the data range maps into (delta, 1 - delta) and only an
    extrapolating initial reaches the clip."""
    lo=vals.min(0); hi=vals.max(0); r=np.maximum(hi-lo,1e-12)
    return lo-10*delta*r, hi+10*delta*r

def fluctuate(cells,weight,target,init,lo,hi,margin=DELTA):
    """One stacked intercept fluctuation per component on the scaled logit: solve
    sum_x weight(x) (target(x) - R*(x)) = 0. cells: x -> mass of the regression rows."""
    from scipy.special import logit
    from scipy.optimize import brentq
    q=len(lo); out={x:np.zeros(q) for x in cells}; clipped=set()
    for j in range(q):
        s0={x:(init[x][j]-lo[j])/(hi[j]-lo[j]) for x in cells}
        if any(not (margin<v<1-margin) for v in s0.values()): clipped.add(j)
        s0={x:min(max(v,margin),1-margin) for x,v in s0.items()}
        star=lambda e,x: lo[j]+(hi[j]-lo[j])*expit(logit(s0[x])+e)
        e=brentq(lambda e: sum(cells[x]*weight(x)*(target[x][j]-star(e,x)) for x in cells),-30,30,xtol=1e-15)
        for x in cells: out[x][j]=star(e,x)
    return out,sorted(clipped)

def _vech_mat(v,p):
    Mv=np.zeros((p,p)); Mv[np.triu_indices(p)]=v; return Mv+Mv.T-np.diag(np.diag(Mv))

def _beta_from_mean(m,p):
    """(b, vech M) -> beta, for a p-dimensional feature."""
    Mv=np.zeros((p,p)); Mv[np.triu_indices(p)]=m[p:]; Mv=Mv+Mv.T-np.diag(np.diag(Mv))
    return np.linalg.solve(Mv,m[:p]), Mv

def b11_i_clip():
    """B11 (i) on Q at node 2: saturated stage-B initials, wrong pi-hat (logistic of C1 on W alone,
    fitted on the law), under rev 3's unpadded range and under the padded range. (Review 3, command 4.)"""
    from scipy.optimize import minimize
    P=make(pre_censor=True); beta,_=beta2(P)
    full=dict(h2law(P))
    def F(h):
        f=phi2(h); g=mu2(P,*h,1)-mu2(P,*h,0); w=wt2(h)
        return np.concatenate([w*f*g,(w*np.outer(f,f))[np.triu_indices(3)]])
    pf={}
    for h,pr in full.items(): pf[h[:2]]=pf.get(h[:2],0)+pr
    sub={x:pf[x]*P['C1'](*x) for x in pf}
    ER={x:sum(b(P['L2'](*x),l2)*F(x+(l2,)) for l2 in (0,1)) for x in pf}
    th=minimize(lambda th: -sum(pf[x]*(P['C1'](*x)*np.log(expit(th[0]+th[1]*x[0]))+(1-P['C1'](*x))*np.log(1-expit(th[0]+th[1]*x[0]))) for x in pf),
                np.zeros(2),method="BFGS",options={"gtol":1e-12}).x
    wrong=lambda x: 1/expit(th[0]+th[1]*x[0])
    vals=np.array([F(h) for h in full]); out={}
    for name,(lo,hi) in (("rev 3 range",(vals.min(0)-1e-9,vals.max(0)+1e-9)),("padded range",padded_range(vals))):
        R,cl=fluctuate(sub,wrong,ER,ER,lo,hi)
        bn,_=_beta_from_mean(sum(pf[x]*R[x] for x in pf),3); out[name]=(bn-beta,cl)
    return out

# ------------------------------------------------------------------- law Mk4 (B19, M16), K = 4
def make_mk4():
    """Mk4: Markov of order 1. W; L1 | W; A_s | (W, L_s, A_{s-1}); C_s | (W, L_s, A_s) for s = 1..3;
    L_{s+1} | (W, L_s, A_s); Y | (W, L4, A3, A4). Declared node 4, features (1, L1), w = 1 + 0.5 W."""
    K={}
    K['L1']=lambda w: expit(-0.3+0.6*w)
    K['L']=lambda w,l,a: expit(-2.95+3.5*l+0.5*a-0.2*w)
    K['A']=lambda w,l,ap: expit(-1.0+2.0*l+0.5*ap-0.3*w)
    K['C']=lambda w,l,a: expit(1.5-0.8*w-1.5*l+2.5*a)
    K['Y']=lambda w,l4,a3,a4: expit(-0.5+0.4*w+0.6*l4+0.3*a3+a4*(-1.0+3.0*l4+0.5*w))
    return K

def mk4_numbers():
    """Exact Mk4 numbers: beta_4; the M16 B2 gap (stage B on the windowed design at oracle g, pi);
    the B19 B1 gap (windowed initials, pi-hat main terms without A_s); and the unwindowed run under
    the same wrong pi-hat (exact by double robustness)."""
    from scipy.optimize import minimize
    K=make_mk4(); wt=lambda x: 1+0.5*x[0]
    # x_s = (W, L1, A1, ..., L_s, A_s); h4 = x_3 + (L4,)
    def pnat_x(s):
        out={}
        for v in itertools.product((0,1),repeat=1+2*s):
            w=v[0]; pr=0.5*b(K['L1'](w),v[1]); ap=0
            for k in range(1,s+1):
                l=v[2*k-1]; a=v[2*k]
                if k>1: pr*=b(K['L'](w,v[2*k-3],v[2*k-2]),l)
                pr*=b(K['A'](w,l,ap),a); ap=a
            out[v]=pr
        return out
    X={s:pnat_x(s) for s in (1,2,3)}
    cbar=lambda x,s: np.prod([K['C'](x[0],x[2*k-1],x[2*k]) for k in range(1,s+1)])
    obs={s:{x:p*cbar(x,s) for x,p in X[s].items()} for s in (1,2,3)}   # mass with Cbar_s = 1
    def nxt(x,s):   # transitions x_s -> x_{s+1} (s<3), or x_3 -> h4
        w=x[0]; l=x[-2]; a=x[-1]
        for l2 in (0,1):
            pl=b(K['L'](w,l,a),l2)
            if s==3: yield x+(l2,),pl
            else:
                for a2 in (0,1): yield x+(l2,a2),pl*b(K['A'](w,l2,a),a2)
    def F(h):
        w=h[0]; l1=h[1]; l4=h[7]; a3=h[6]
        g=K['Y'](w,l4,a3,1)-K['Y'](w,l4,a3,0); phi=np.array([1.0,l1]); ww=wt(h)
        return np.concatenate([ww*phi*g,(ww*np.outer(phi,phi))[np.triu_indices(2)]])
    H4={}
    for x,p in X[3].items():
        for h,pl in nxt(x,3): H4[h]=H4.get(h,0)+p*pl
    beta,M=_beta_from_mean(sum(p*F(h) for h,p in H4.items()),2)
    lo,hi=padded_range(np.array([F(h) for h in H4]))
    window=lambda x,s: x if s<3 else (x[0],x[3],x[4],x[5],x[6])     # order-1 window at s = 3
    def cond(target,s):   # E[target(x_{s+1}) | x_s] under natural transitions
        return {x:sum(pl*target[y] for y,pl in nxt(x,s)) for x in X[s]}
    Fd={h:F(h) for h in H4}
    def initials(windowed):
        R={}; up=Fd
        for s in (3,2,1):
            full=cond(up,s)
            if windowed and s==3:
                num={};den={}
                for x in X[s]:
                    k=window(x,s); num[k]=num.get(k,0)+obs[s][x]*full[x]; den[k]=den.get(k,0)+obs[s][x]
                full={x:num[window(x,s)]/den[window(x,s)] for x in X[s]}
            R[s]=full; up=full
        return R
    def target(R0,pibar):
        Rs={4:Fd}
        for s in (3,2,1):
            Rs[s],_=fluctuate(obs[s],lambda x: 1/pibar[s][x],cond(Rs[s+1],s),R0[s],lo,hi)
        return Rs
    pi_true={s:{x:cbar(x,s) for x in X[s]} for s in (1,2,3)}
    # wrong pi-hat: logistic main terms of C_s on the window minus A_s, fitted among Cbar_{s-1} = 1
    pi_wrong={}; facs={}
    for s in (1,2,3):
        rows=[(x,(obs[s-1][x[:-2]] if s>1 else 1.0)*X[s][x]/(X[s-1][x[:-2]] if s>1 else 1.0)) for x in X[s]]
        des=lambda x: np.array([1.0,x[0],x[2*s-1]]+([x[2*s-3],x[2*s-2]] if s>1 else []))
        def nll(th):
            tot=0
            for x,m in rows:
                pc=K['C'](x[0],x[2*s-1],x[2*s]); q_=expit(des(x)@th); tot-=m*(pc*np.log(q_)+(1-pc)*np.log(1-q_))
            return tot
        th=minimize(nll,np.zeros(len(des(rows[0][0]))),method="BFGS",options={"gtol":1e-12}).x
        facs[s]={x:expit(des(x)@th) for x in X[s]}
        pi_wrong[s]={x:np.prod([facs[k][x[:1+2*k]] for k in range(1,s+1)]) for x in X[s]}
    def beta_n(Rs): return _beta_from_mean(sum(p*Rs[1][x] for x,p in X[1].items()),2)[0]
    Rw=initials(True); Rf=initials(False)
    out={'beta4':beta}
    out['unwindowed, oracle pi']=beta_n(target(Rf,pi_true))-beta
    out['windowed, oracle pi (B1)']=beta_n(target(Rw,pi_true))-beta
    out['B19 windowed, wrong pi']=beta_n(target(Rw,pi_wrong))-beta
    out['unwindowed, wrong pi']=beta_n(target(Rf,pi_wrong))-beta
    # M16 B2 gap at oracle nuisances: D_pre of the windowed targeted R* against the true R
    Rt=target(Rw,pi_true); R0=Rf; Minv=np.linalg.inv(M)
    def Fb(v): return v[:2]-_vech_mat(v[2:],2)@beta
    mR={k:sum(p*R[1][x] for x,p in X[1].items()) for k,R in (("w",Rt),("0",{1:R0[1]}))}
    gap=0.0
    for h in H4:
        for stop in (1,2,3,4):   # censored at node stop (C_stop = 0), or 4 = uncensored through 3
            def D(R,m):
                d=R[1][h[:3]]-m
                for s in range(1,min(stop,4)):
                    if s>=stop: break
                    nxtv=Fd[h] if s==3 else R[s+1][h[:3+2*s]]
                    d=d+(nxtv-R[s][h[:1+2*s]])/pi_true[s][h[:1+2*s]]
                return d
            R0f=dict(R0); R0f[4]=Fd
            gap=max(gap,float(np.max(np.abs(Minv@(Fb(D(Rt,mR['w']))-Fb(D(R0f,mR['0'])))))))
    out['M16 B2 gap']=gap
    out['min pibar_3']=min(pi_true[3].values())
    return out

# ------------------------------------------------------------ law El (M17, M20): V with a second cause
def make_el():
    """El: survival, two causes. Node 1: A1 | W; C1 (Q's); D1, the eliminated cause, | (W, A1), before
    the remaining cause, as Mechanism.competing reads P(D_t = 0 | H_t, C_t = 1); Y1 | (W, A1).
    Node 2: L2, A2, Y2 hazard; node 3: L3, Y3 hazard at A3 = 0. Blip at node 2 on (1, L2, A1)."""
    E={}
    E['A1']=lambda w: expit(-0.3+0.6*w)
    E['C1']=lambda w,a1: expit(2.0-2.0*w+1.5*a1)
    E['D1']=lambda w,a1: expit(-1.6+0.8*w-0.9*a1)
    E['Y1']=lambda w,a1: expit(-2.2+0.5*w+0.4*a1)
    E['L2']=lambda w,a1: expit(-0.2+0.5*w+0.7*a1)
    E['Y2']=lambda w,a1,l2,a2: expit(-1.4+0.6*l2+0.3*a1+0.4*w+a2*(0.6-0.9*l2+0.8*w))
    E['L3']=lambda w,a1,l2,a2: expit(-0.1+0.6*l2+0.6*a2-0.3*a1)
    E['Y3']=lambda w,a1,l2,a2,l3: expit(-1.6+0.5*l3+0.3*a2+0.4*w)
    return E

def el_numbers():
    """Exact El numbers at node 2: the truth, and the M17 (censoring factor alone) and M20 (competing
    factor alone) gaps: B1 under branch (ii) (main-terms linear initials on (1, W, A1)) and B2 at
    oracle nuisances."""
    E=make_el()
    def mu(w,a1,l2,a):
        h2=E['Y2'](w,a1,l2,a)
        return h2+(1-h2)*sum(b(E['L3'](w,a1,l2,a),l3)*E['Y3'](w,a1,l2,a,l3) for l3 in (0,1))
    def F(w,a1,l2):
        f=np.array([1.0,l2,a1]); ww=1+0.5*w; g=mu(w,a1,l2,1)-mu(w,a1,l2,0)
        return np.concatenate([ww*f*g,(ww*np.outer(f,f))[np.triu_indices(3)]])
    X=list(itertools.product((0,1),repeat=2)); px={x:0.5*b(E['A1'](x[0]),x[1]) for x in X}
    surv=lambda x: 1-E['Y1'](*x)
    ER={x:surv(x)*sum(b(E['L2'](*x),l2)*F(*x,l2) for l2 in (0,1)) for x in X}   # E[1{alive} F | x, C1 = 1, D1 = 0]
    beta,M=_beta_from_mean(sum(px[x]*ER[x] for x in X),3)
    piC=lambda x: E['C1'](*x); piD=lambda x: 1-E['D1'](*x)
    sub={x:px[x]*piC(x)*piD(x) for x in X}
    vals=np.array([F(w,a1,l2) for w,a1,l2 in itertools.product((0,1),repeat=3)]+[np.zeros(9)])
    lo,hi=padded_range(vals)
    Xd=np.array([[1,*x] for x in X]); Wt=np.array([sub[x] for x in X]); Yr=np.array([ER[x] for x in X])
    coef=np.linalg.solve(Xd.T@(Wt[:,None]*Xd),Xd.T@(Wt[:,None]*Yr)); R0={x:np.array([1,*x])@coef for x in X}
    out={'beta2':beta}; Minv=np.linalg.inv(M)
    def Fb(v): return v[:3]-_vech_mat(v[3:],3)@beta
    for name,L in (("product",lambda x:1/(piC(x)*piD(x))),("M17 censoring factor alone",lambda x:1/piC(x)),("M20 competing factor alone",lambda x:1/piD(x))):
        R,_=fluctuate(sub,L,ER,R0,lo,hi)
        err=_beta_from_mean(sum(px[x]*R[x] for x in X),3)[0]-beta
        # B2 at oracle (saturated R): the curve's pre-node term with weight L against the product
        gap=0.0
        for x in X:
            for l2 in (0,1):
                for alive in (0,1):
                    R2=(F(*x,l2) if alive else np.zeros(9))
                    gap=max(gap,float(np.max(np.abs(Minv@Fb((L(x)-1/(piC(x)*piD(x)))*(R2-ER[x]))))))
        out[name]=(err,gap)
    return out

def sine_miss():
    """Share of the variance of sin(pi W1), W1 ~ U(-1, 1), that a basis leaves (Gauss-Legendre, 200
    points): the quadratic of rev 2's N-sl stage-B library, and a cubic B-spline basis with interior
    knots at -0.5, 0, 0.5 (the spline member added in rev 3)."""
    from scipy.interpolate import BSpline
    x,wq=np.polynomial.legendre.leggauss(200); wq=wq/2; y=np.sin(np.pi*x)
    def miss(B):
        c=np.linalg.lstsq(B*np.sqrt(wq)[:,None],y*np.sqrt(wq),rcond=None)[0]; r=y-B@c
        return float(wq@r**2/(wq@(y-wq@y)**2))
    quad=np.column_stack([np.ones_like(x),x,x*x])
    t=np.r_[[-1.0]*4,-0.5,0.0,0.5,[1.0]*4]; nb=len(t)-4
    spl=np.column_stack([BSpline(t,np.eye(nb)[i],3)(x) for i in range(nb)])
    return miss(quad), miss(spl)

if __name__=="__main__":
    for name,kw in [("P",dict()),("Q",dict(pre_censor=True))]:
        P=make(**kw); b2,_=beta2(P); _,m,v=eif2(P); _,_,v2=eif2(P,drop_later=True)
        sd=np.sqrt(np.diag(v))
        print(name,"beta2",np.round(b2,4),"beta2 at w=1",np.round(beta2_unweighted(P),4),"beta1",np.round(beta1(P)[0],4))
        print("  IC sd",np.round(sd,3),"SE ratio with later-node terms dropped",np.round(np.sqrt(np.diag(v2))/sd,3))
        if kw:
            bcc,_=beta2(P,cond_c1=True)
            print("  complete-case bias",np.round(bcc-b2,4),"bias/SD n=4000",np.round((bcc-b2)/(sd/np.sqrt(4000)),2))
    P=make(); print("P0 (no censoring) beta2",np.round(beta2(make(cens=False))[0],4),"(censoring does not move the truth)")
    print("C-V node-2 bias",np.round(cv_bias(P),4),"bias/SD n=4000",np.round(cv_bias(P)/(np.sqrt(np.diag(eif2(P)[2]))/np.sqrt(4000)),2))
    pass_probabilities()
    P=make(pre_censor=True); sdQ=np.sqrt(np.diag(eif2(P)[2]))/np.sqrt(4000)
    for sw in (0.0,0.4):
        c,m=m14_gap(sw)
        print(f"M14 on Q node 2, initial logit+0.3+{sw}W: correct error {np.round(c,7)}, M14 error {np.round(m,6)} ({np.round(m/sdQ,3)} SD)")
    c,m,u,cl=m15_gap()
    print(f"M15 on Q node 2 (branch ii): correct error {np.round(c,7)}, M15 error {np.round(m,6)} ({np.round(m/sdQ,3)} SD); untargeted {np.round(u,6)}; components clipped {cl}")
    for name,(err,cl) in b11_i_clip().items():
        print(f"B11 (i) on Q node 2, saturated initials, wrong pi-hat, {name}: error {np.round(err,10)}, components clipped {cl}")
    mk=mk4_numbers(); print("Mk4 beta4",np.round(mk.pop('beta4'),4))
    for kk,v in mk.items(): print(f"  Mk4 {kk}: {np.round(v,6) if not np.isscalar(v) else round(v,6)}")
    el=el_numbers(); print("El beta2",np.round(el.pop('beta2'),4))
    for kk,(err,gap) in el.items(): print(f"  El {kk}: B1 error under branch (ii) {np.round(err,6)}, B2 gap at oracle {gap:.4f}")
    q,sp=sine_miss(); print(f"sin(pi W1) variance left: quadratic {q:.3f}, cubic B-spline (3 interior knots) {sp:.2e}")
    P=make(pre_censor=True); T=list(trajectories(P)); obs=[o for _,o in T]
    p0=np.array([p for p,_ in T],dtype=complex); eps=1e-20; gap=0.0
    for i in range(len(T)):
        pe=p0*(1-1j*eps); pe[i]+=1j*eps
        gap=max(gap,float(np.max(np.abs(beta_from_table(pe,obs).imag/eps-eif_at(P,obs[i])))))
    print("Gateaux check on law Q:",len(T),"support points, max abs gap",gap)

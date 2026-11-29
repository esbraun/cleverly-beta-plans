"""X99 plan design numbers: laws P and Q at node 2, the exact EIF, and its Gateaux check.

Run: python rows/X99/design_numbers.py  (numpy, scipy; about 3 s). Plan rev 2, sections 2.4 and 5.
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

def pass_probabilities():
    """SE-ratio row pass probability from each guide anchor, and the joint-Wald size rule."""
    from scipy.stats import norm, beta as B
    from scipy.optimize import brentq
    z=norm.ppf(0.995)
    def p(R,s): return 2*norm.cdf(0.07*np.sqrt(R)/s-z)-1
    for anchor,(R0,p0) in (("0.80 at 1600",(1600,0.80)),("0.95 at 2400",(2400,0.95))):
        s=brentq(lambda s:p(R0,s)-p0,0.1,3)
        for R in (4000,4400):
            print(f"  anchor {anchor}: R={R} row {p(R,s):.5f} family of 42 SE-ratio rows {p(R,s)**42:.3f}")
    for R in (4000,4400):
        from scipy.stats import binom
        def inside(k):
            lo=B.ppf(0.005,k,R-k+1) if k>0 else 0.0; hi=B.ppf(0.995,k+1,R-k)
            return lo>=0.03 and hi<=0.07
        pr=sum(binom.pmf(k,R,0.05) for k in range(R+1) if 0.02*R<k<0.08*R and inside(k))
        print(f"  joint Wald size rule (99% Clopper-Pearson inside [0.03, 0.07]) R={R}: {pr:.4f}, 7 rows {pr**7:.3f}")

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
    P=make(pre_censor=True); T=list(trajectories(P)); obs=[o for _,o in T]
    p0=np.array([p for p,_ in T],dtype=complex); eps=1e-20; gap=0.0
    for i in range(len(T)):
        pe=p0*(1-1j*eps); pe[i]+=1j*eps
        gap=max(gap,float(np.max(np.abs(beta_from_table(pe,obs).imag/eps-eif_at(P,obs[i])))))
    print("Gateaux check on law Q:",len(T),"support points, max abs gap",gap)

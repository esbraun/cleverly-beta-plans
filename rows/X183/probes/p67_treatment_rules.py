"""p67: make_treatment_rules, treatment_rule_value, treatment_rule_effect -- independent checks."""
import sys, numpy as np
from scipy.integrate import quad
from cleverly.datasets import make_treatment_rules, treatment_rule_value, treatment_rule_effect

def ex(x): return 1/(1+np.exp(-x))
def Q(a, w, s): return ex(0.8-0.6*w-0.3*s + a*(0.1+w))
def g(w, s): return ex(-0.1+0.5*w+0.3*s)

def sim(n, rng):
    w = rng.uniform(-1,1,n); s = (rng.random(n)<0.5).astype(float)
    a = (rng.random(n)<g(w,s)).astype(float); y = (rng.random(n)<Q(a,w,s)).astype(float)
    return w,s,a,y

def qval(p, brk=()):  # exact-ish value by adaptive quadrature
    tot=0
    for s in (0.,1.):
        f=lambda w: p(w,s)*Q(1,w,s)+(1-p(w,s))*Q(0,w,s)
        tot+=0.5*quad(f,-1,1,points=list(brk) or None,epsabs=1e-13,epsrel=1e-13,limit=500)[0]/2
    return tot

seed = int(sys.argv[1]) if len(sys.argv)>1 else 7
out=[]; P=lambda *a: (print(*a), out.append(" ".join(map(str,a))))
# ---- law check
fr, tr = make_treatment_rules(n=1_000_000, seed=seed)
W=fr["need"].to_numpy(); S=fr["lives_alone"].to_numpy(); A=fr["offer"].to_numpy(); Y=fr["home_30"].to_numpy()
w,s,a,y = sim(1_000_000, np.random.default_rng(seed+1000))
P("columns", list(fr.columns), "range need", W.min(), W.max(), "alone mean", S.mean())
bins=np.linspace(-1,1,9); zmax=0
for b in range(8):
    for sv in (0,1):
        m1=(W>=bins[b])&(W<bins[b+1])&(S==sv); m2=(w>=bins[b])&(w<bins[b+1])&(s==sv)
        for name,x1,x2 in (("offer",A[m1],a[m2]),):
            z=(x1.mean()-x2.mean())/np.sqrt(x1.var()/len(x1)+x2.var()/len(x2)); zmax=max(zmax,abs(z))
        for av in (0,1):
            y1=Y[m1&(A==av)]; y2=y[m2&(a==av)]
            z=(y1.mean()-y2.mean())/np.sqrt(y1.var()/len(y1)+y2.var()/len(y2)); zmax=max(zmax,abs(z))
z=(W.mean()-w.mean())/np.sqrt(W.var()/1e6*2); zmax=max(zmax,abs(z))
P("LAW max |z| over 48 cells + need mean:", round(zmax,2))
# ---- truth: closed form independent via quad
P("truth", tr)
ref={"ey_all":qval(lambda w,s:1.0),"ey_none":qval(lambda w,s:0.0),
     "ey_best_rule":qval(lambda w,s:float(w>-0.1),[-0.1]),"ey_natural_course":qval(g)}
ref["ate"]=ref["ey_all"]-ref["ey_none"]
for k,v in ref.items(): P(f"QUAD {k}: truth {tr[k]:.10f} quad {v:.10f} gap {tr[k]-v:.2e}")
P("best_rule_cutoff", tr["best_rule_cutoff"], "(blip zero at -0.1)", "ate identity gap", tr["ate"]-(tr["ey_all"]-tr["ey_none"]))
# ---- MC with CRN, N=4e6
rng=np.random.default_rng(seed+2000); N=4_000_000
w=rng.uniform(-1,1,N); s=(rng.random(N)<0.5).astype(float); u=rng.random(N); ua=rng.random(N)
pols={"ey_all":np.ones(N),"ey_none":np.zeros(N),"ey_best_rule":(w>-0.1).astype(float),"ey_natural_course":(ua<g(w,s)).astype(float)}
ys={k:(u<Q(p,w,s)).astype(float) for k,p in pols.items()}
for k,yy in ys.items():
    se=yy.std()/np.sqrt(N); P(f"MC {k}: mc {yy.mean():.6f} truth {tr[k]:.6f} z {(tr[k]-yy.mean())/se:.2f}")
d=ys["ey_all"]-ys["ey_none"]; P(f"MC ate z {(tr['ate']-d.mean())/(d.std()/np.sqrt(N)):.2f}")
# ---- IPW on generator data
gh=g(W,S); n=len(W)
for k,p in (("ey_all",np.ones(n)),("ey_none",np.zeros(n)),("ey_best_rule",(W>-0.1).astype(float))):
    wt=(A*p+(1-A)*(1-p))/(A*gh+(1-A)*(1-gh)); phi=wt*Y
    P(f"IPW {k}: {phi.mean():.6f} truth {tr[k]:.6f} z {(tr[k]-phi.mean())/(phi.std()/np.sqrt(n)):.2f}")
P(f"NATCOURSE sample mean z {(tr['ey_natural_course']-Y.mean())/(Y.std()/np.sqrt(n)):.2f}")
# ---- treatment_rule_value for other policies
cases={
 "threshold_0.3":(lambda f:(f["need"]>0.3).astype(float), lambda w,s:float(w>0.3), [0.3]),
 "best_rule":(lambda f:f["need"]>-0.1, lambda w,s:float(w>-0.1), [-0.1]),
 "multi_switch":(lambda f:((f["need"].abs()>0.5)|((f["lives_alone"]==1)&(f["need"]>0)&(f["need"]<0.2))).astype(float),
                 lambda w,s:float(abs(w)>0.5 or (s==1 and 0<w<0.2)), [-0.5,0,0.2,0.5]),
 "random_expit":(lambda f:ex(2*f["need"]-f["lives_alone"]), lambda w,s:ex(2*w-s), []),
 "constant_0.37":(lambda f:np.full(len(f),0.37), lambda w,s:0.37, []),
 "natural_g":(lambda f:g(f["need"].to_numpy(),f["lives_alone"].to_numpy()), g, []),
}
for nm,(pf,pq,brk) in cases.items():
    v=treatment_rule_value(pf); r=qval(pq,brk)
    pv=pf(__import__("pandas").DataFrame({"need":w,"lives_alone":s}))
    pv=np.asarray(pv,dtype=float); off=(ua<pv).astype(float)  # random draw for random policies
    yy=(u<Q(off,w,s)).astype(float)
    P(f"TRV {nm}: trv {v:.9f} quad {r:.9f} gap {v-r:.2e} | MC {yy.mean():.6f} z {(v-yy.mean())/(yy.std()/np.sqrt(N)):.2f}")
P("TRV natural_g vs truth ey_natural_course gap", treatment_rule_value(cases["natural_g"][0])-tr["ey_natural_course"])
P("TRV all/none vs exact:", treatment_rule_value(lambda f:np.ones(len(f)))-tr["ey_all"], treatment_rule_value(lambda f:np.zeros(len(f)))-tr["ey_none"])
P("doc 0.7197:", round(treatment_rule_value(lambda f:f["need"]>-0.1),4))
# ---- treatment_rule_effect
grid=np.linspace(-1,1,201)
mine=0.5*(Q(1,grid,1)-Q(0,grid,1))+0.5*(Q(1,grid,0)-Q(0,grid,0))
P("EFFECT max abs gap vs independent:", np.abs(treatment_rule_effect(grid)-mine).max())
P("doc [0.0,0.134]:", treatment_rule_effect([-0.1,0.5]).round(4).tolist(), "doc 0.0434:", round(tr["ey_best_rule"]-tr["ey_all"],4))
# effect sign change: averaged over alone it is zero at -0.1?
P("effect at -0.1 exact:", treatment_rule_effect([-0.1])[0])
# ---- invariance / reproducibility
_,t1=make_treatment_rules(n=5,seed=0); _,t2=make_treatment_rules(n=50000,seed=99)
P("truth invariant to n/seed:", t1==t2==tr)
f1,_=make_treatment_rules(n=1000,seed=3); f2,_=make_treatment_rules(n=1000,seed=3)
P("seed reproduces:", f1.equals(f2))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p67_treatment_rules.txt" if seed==7 else f"/tmp/audit-X183/C/p67_seed{seed}.txt","w").write("\n".join(out)+"\n")

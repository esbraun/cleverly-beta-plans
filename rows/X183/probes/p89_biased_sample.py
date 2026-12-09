"""Group D: make_biased_sample -- independent law + truth check (selection, ate_selected, sample_* keys)."""
import numpy as np
from cleverly.datasets import make_biased_sample
def expit(x): return 1/(1+np.exp(-x))
def g_(w1,w2): return expit(0.4*w1-0.3*w2)
def q(w1,w2,a,het=1.2): return 1+w1+0.5*w2+a*(1+het*w1)
def pi_(w1): return np.clip(expit(0.9*w1-0.2),0.15,0.9)
for het in (1.2,0.0,2.5):
    NP=2_000_000
    frame,truth=make_biased_sample(NP,seed=891,heterogeneity=het)
    print(f"=== heterogeneity={het}; keys:",sorted(truth))
    w1=frame["W1"].to_numpy();w2=frame["W2"].to_numpy();a=frame["A"].to_numpy();y=frame["Y"].to_numpy();ps=frame["sampling_prob"].to_numpy();sw=frame["sampling_weight"].to_numpy();n=len(y)
    print("LAW sampling_prob formula:",bool(np.allclose(ps,pi_(w1))),"weight=1/prob:",bool(np.allclose(sw,1/ps)),"n_selected:",n,truth["n_selected"],"n_population",truth["n_population"])
    exp_sel=NP*np.mean(pi_(np.random.default_rng(1).standard_normal(4_000_000)))
    print(f"LAW n_selected vs E: {n} vs {exp_sel:.0f} z={(n-exp_sel)/np.sqrt(exp_sel*(1-exp_sel/NP)):.2f}")
    G=g_(w1,w2); d=a-G; print(f"LAW A|W in selected: z={d.mean()/(d.std()/np.sqrt(n)):.2f}")
    r=y-q(w1,w2,a,het); print(f"LAW Y resid mean z={r.mean()*np.sqrt(n)/r.std():.2f} sd={r.std():.4f} (expect 1); *A*W1 z={(r*a*w1).mean()/((r*a*w1).std()/np.sqrt(n)):.2f}")
    hw=(w1*sw).sum()/sw.sum(); print(f"HT weighted mean W1 (pop 0): {hw:.5f}")
    # population truth by MC
    rng=np.random.default_rng(8911); W1=rng.standard_normal(8_000_000); W2=rng.standard_normal(8_000_000)
    gg=g_(W1,W2); e=q(W1,W2,1,het)-q(W1,W2,0,het); N=len(W1)
    mcv={"ey1":q(W1,W2,1,het),"ey0":q(W1,W2,0,het),"ate":e}
    for k,v in mcv.items(): print(f"  TRUTH {k}: lib={truth[k]:.6f} mc={v.mean():.6f} se={v.std()/np.sqrt(N):.2e} gap/se={(truth[k]-v.mean())/(v.std()/np.sqrt(N)):.2f}")
    for k,wt in (("att",gg),("atc",1-gg)):
        R=(wt*e).sum()/wt.sum(); se=((wt*e-R*wt)/wt.mean()).std()/np.sqrt(N)
        print(f"  TRUTH {k}: lib={truth[k]:.6f} mc={R:.6f} se={se:.2e} gap/se={(truth[k]-R)/se if se>0 else 0:.2f}")
    # population selected-ATE estimand vs reported ate_selected (in-sample)
    sel=rng.random(N)<pi_(W1); pop_sel=e[sel].mean(); se=e[sel].std()/np.sqrt(sel.sum())
    ins=(q(w1,w2,1,het)-q(w1,w2,0,het)).mean()
    print(f"  ate_selected: lib={truth['ate_selected']:.6f}; in-sample mean over returned rows={ins:.6f} (diff {truth['ate_selected']-ins:.1e}); population E[tau|S=1] (MC)={pop_sel:.6f} se={se:.1e}")
    # sample_* keys: refer to the returned frame or to the unreturned population draw?
    S={"ate":ins}
    print(f"  sample_ate={truth['sample_ate']:.6f} vs returned-frame in-sample ate={ins:.6f}; sample_ey1={truth['sample_ey1']:.5f} vs frame {q(w1,w2,1,het).mean():.5f}")
    # weighted IPW on selected rows (known g and pi) -> population ATE
    ipw=(sw*(a*y/G-(1-a)*y/(1-G))); est=ipw.sum()/sw.sum()
    print(f"  IPW weighted ate on sample: {est:.5f} lib={truth['ate']:.5f} (unweighted {np.mean(a*y/G-(1-a)*y/(1-G)):.5f}, ate_selected {truth['ate_selected']:.5f})")
# n / seed dependence of ate_selected
vals=[make_biased_sample(4000,seed=s)[1]["ate_selected"] for s in range(5)]
print("ate_selected across seeds at default n_population=4000:",np.round(vals,4))
f1,t1=make_biased_sample(4000,seed=3);f2,t2=make_biased_sample(4000,seed=3); print("REPRO",f1.equals(f2),t1==t2)

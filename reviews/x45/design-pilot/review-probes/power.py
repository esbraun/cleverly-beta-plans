import math, numpy as np
from scipy.stats import norm
import tests.unit.test_parametric_gformula_design as d
from tests.studies import parametric_gformula_properties as p
P = d.DESIGN_PILOT; sh = d._shrunk_ratios()
labels=list(P); ratio=np.array([P[x][1] for x in labels]); cnt=np.array([P[x][0] for x in labels],float); noise=np.array([P[x][2] for x in labels])
sampling = ratio**2*(1/(2*(cnt-1))+noise**2/cnt)
print("var(ratio)=%.6f mean sampling=%.6f tau2=%.6f" % (np.var(ratio,ddof=1), sampling.mean(), max(0,np.var(ratio,ddof=1)-sampling.mean())))
z=norm.ppf(0.995)
def bias_pass(R,b): se=math.sqrt((1+b*b/2)/R); return norm.cdf((0.25-z*se-b)/se)-norm.cdf((-0.25+z*se-b)/se)
prod1=prodS=prodP=1
print(f"{'label':28s} shrunk  P(r=1) P(shrunk) P(pilot) P(bias pilot)")
for x in labels:
    R=2400
    a=d._pass_probability(R,x,1.0); b=d._pass_probability(R,x,sh[x]); c=d._pass_probability(R,x,P[x][1])
    prod1*=a; prodS*=b; prodP*=c
    print(f"{x:28s} {sh[x]:.4f} {a:.3f} {b:.3f} {c:.3f}")
print("family product 16 labels: r=1 %.3f shrunk %.3f pilot-point %.3f"%(prod1,prodS,prodP))
# n_draws_1 cells
pm=1
for x in d.MC_SHARE:
    law=x.split('_')[1].upper(); R=p.ACCOUNTING_REPLICATES[law]
    v=d._pass_probability(R,x,sh[x]); pm*=v
    # power to catch the missing MC term: positive cell FAILS when ratio scaled by sqrt(1-share)
    r_mut = sh[x]*math.sqrt(1-d.MC_SHARE[x]*(1-1/500))  # ~ same as without term
    r_mut0 = sh[x]*math.sqrt(1-d.MC_SHARE[x])
    print(f"n_draws_1 {x:22s} R={R} pass={v:.3f}  mutant ratio={r_mut0:.4f} catch={1-d._pass_probability(R,x,r_mut0):.3f}  ctrl_power(plug-in)={d.control_power(x,R):.3f}")
print("product n_draws_1 positive:", round(pm,3))
# predictive power of the gated control: integrate base ratio uncertainty
x="nice_g2_treat_all"; R=6400
se_base = sh[x]*math.sqrt(1/(2*1199)+P[x][2]**2/1200)
print("se of pilot base ratio", se_base)
for sd_b in (0.0, 0.01, se_base):
    g=np.random.default_rng(0).normal(sh[x], sd_b, 200000) if sd_b>0 else np.array([sh[x]])
    share=d.MC_SHARE[x]
    ratio=g*np.sqrt(1-share*(1-1/500)); spread=ratio*math.sqrt(1/(2*(R-1))+P[x][2]**2/R)
    print(f" base sd {sd_b:.4f}: predictive power {np.mean(norm.cdf((0.93-z*spread-ratio)/spread)):.3f}")
# with accounting pilot base (n_draws_1 ratio 0.9549 at 400)
for base in (0.9549, 1.0, 1.0153):
    ratio=base*math.sqrt(1-0.2018*(1-1/500)); spread=ratio*math.sqrt(1/(2*(R-1))+P[x][2]**2/R)
    print(f" base {base}: power {norm.cdf((0.93-z*spread-ratio)/spread):.3f}")
# ICE necessity: NICE arm bias leg at R=1200 under fixed bias
for b in (0.0,0.1,0.136,0.153):
    print("nice arm bias", b, "bias-pass", round(bias_pass(1200,b),3))
for b in (0.0,0.026,0.05,0.1):
    print("calib bias", b, "R=2400 bias-pass", round(bias_pass(2400,b),4))

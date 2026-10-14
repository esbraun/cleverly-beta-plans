from scipy.stats import norm
import math
def pass_eq(b, R, m=0.25, z=2.5758):
    se = 1/math.sqrt(R); t = m - z*se
    return norm.cdf((t-b)/se) - norm.cdf((-t-b)/se)
def disc(b, R, m=0.25, z=2.5758):
    se = 1/math.sqrt(R); t = m + z*se
    return norm.cdf((abs(b)-t)/se)
rows = [
 ("LA correct", -0.011*1, 800), ("LA correct 95% bound", 0.068, 800),
 ("LA nofinal mutant", 0.266, 800), ("LA nofinal lower", 0.209, 800),
 ("LA stuck0 mutant", 0.059, 800), ("LA plugin mutant", 1.07, 800),
 ("LB correct", -0.028, 800), ("LB correct bound", 0.085, 800),
 ("LB stuck0 mutant", 4.05, 800), ("LB plugin", 5.26, 800),
 ("DR treat stand-in", -0.075, 1200), ("DR treat bound", -0.107, 1200),
 ("multi stand-in", 0.005, 1200),
]
for name, b, R in rows:
    print(f"{name:25s} b={b:+.3f} R={R} pass={pass_eq(b,R):.5f} fail={1-pass_eq(b,R):.5f}")
for name,b,R in [("both_wrong lasso",4.478,1200),("both_wrong learners",4.266,1200),("necessity control",5.81,800),("multi control (scaled)",2.76,1200),("constQ mainG witness",3.70,1200)]:
    print(f"{name:25s} discriminated={disc(b,R):.5f}")
for b in (0.217,):
    print("necessity positive precedent pass", pass_eq(b,800))

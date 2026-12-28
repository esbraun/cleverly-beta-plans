"""One hazard case: python finished_hazard.py cell WEIGHT ALPHA SHIFT | cluster SEED K TOL SHIFT, optional last argument RULE."""
import sys,finished_repro as repro
a=sys.argv
t=("cell",(float(a[2]),float(a[3]),0),a[5] if len(a)>5 else "scaled_var",float(a[4])) if a[1]=="cell" else ("cluster",(int(a[2]),int(a[3]),float(a[4])),a[6] if len(a)>6 else "scaled_var",int(a[5]))
print(*a[1:],"| psi %.8f se %.5f steps %d converged %s ratio %s raw score %.3g"%repro.hz(t)[1])

"""Statuses and labels with the shipped rule and with rev 7, same draws. cmp.py K"""
import sys; K=int(sys.argv[1]); sys.argv=['x']; from laws7 import *
def f1(a):
    s,args,st=a; o=[]
    for ship in (True,False):
        P.hz.HazardInputs.boundary_cells=P._bc if ship else P.boundary_cells; P.use("ship" if ship else "new")
        try: r=fit(s,*args,st)
        except Exception as x: return ("err "+type(x).__name__+str(x)[:60],0,0,0,0)
        o.append({k:(e.psi,e.inference,e.support.label,e.node is not None,e.plugin_std_error) for k,e in r.estimates.items()})
    a,b=o; return ("ok",len(a),sum(a[k][:4]!=b[k][:4] for k in a),sum(b[k][4]<a[k][4]*(1-1e-12) for k in a),sum(b[k][4]>a[k][4]*(1+1e-9) for k in a))
L_=[(61,(2000,.5,.6,.15,.3,.004,0,.4),False),(37,(2000,.5,.3,.003,.004,.06,.3,.002),False),(33,(2000,.5,.15,.15,.003,.003,.5,.5),False),(31,(2000,.5,.05,.05,.004,.004,.3,.3),False),(81,(2000,.5,1,1,.3,.004,"0.15,0,0","0.02,.4,.4"),True)]
for sd,a,st in L_:
    R=Parallel(4)(delayed(f1)((sd*10000+i,a,st)) for i in range(K)); E=[r for r in R if r[0]!="ok"]
    print(sd,"fits",len(R)-len(E),"err",E[:1],"estimates, status/label/estimate changed, narrower, wider:",np.array([r[1:] for r in R]).sum(0).tolist(),flush=True)

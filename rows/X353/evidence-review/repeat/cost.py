from base import *
args=(2000,.5,1.,1.,.3,.004,".15,0,0",".02,.4,.4",True)
seeds=[6,7,8,9,14,15,17,18,20,25,32,34,39]
def covered(e,se): return abs(L(e.psi)-L(.281))*e.psi*(1-e.psi)<=1.959964*se
out=[]
for i in seeds:
    def run(cuts):
        P.CUTS=cuts
        return fit(810000+i,*args).estimates["risk_regimen[stay @ t=2]"]
    mode(True)
    a=run(True)
    mode(False)
    b=run(False)
    c=run(True)
    bad=np.sqrt(c.variance+99*c.node.node_variance)
    out.append([covered(a,a.std_error),covered(b,b.std_error),covered(c,c.std_error),covered(c,bad),bad/c.std_error])
print("today one-cut rule 10x",np.sum(out,axis=0)[:4],"median SE multiplier",np.median(np.array(out)[:,4]))
print("paired median <= 2: reference, mutant",1<=2,np.median(np.array(out)[:,4])<=2)
print("pilot SE ratios",.62,1.32,"lower bound for 10x",.62+10*(1.32-.62))


"""Run from the library root. CPU need of caution_counts from development draws only. python cost.py draws   (scaled to G1 and G2 at 0.229 s on the study's machine)"""
import os,sys; 
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[v]="1"
sys.path[:0]=["src","."]
import time,warnings; warnings.simplefilter("ignore")
from multiprocessing import Pool
import tests.studies.caution_counts as S
K=int(sys.argv[1]); S.DEVELOPMENT=90210
def one(law):
    S.draw(law,0,True); t=time.process_time(); r=[S.draw(law,i,True) for i in range(1,K+1)]; c=(time.process_time()-t)/K
    q=min(sum((k in x["estimates"]) and x["estimates"][k]["covered"] is not None and not x["estimates"][k]["fire"] for x in r)/K for k in S.targets(law))
    return law,c,q,min(S.CAP,S.GOAL/max(q,1e-9))
if __name__=="__main__":
    with Pool(4) as p: R=p.map(one,list(S.LAWS),chunksize=1)
    s=0.229/((R[0][1]+R[1][1])/2); tot={}; cum=0
    for l,c,q,n in R:
        h=c*s*n/3600; w=c*s*S.CAP/3600; cum+=h; tot.setdefault(S.LAWS[l],[0,0]); tot[S.LAWS[l]][0]+=h; tot[S.LAWS[l]][1]+=w; print(f"{l:15s} cpu {c*s:.3f} silent share {q:.2f} draws {n:6.0f} hours {h:.2f} cum {cum:.2f} at cap {w:.2f}")
    print("scale",round(s,2),{k:[round(x,2) for x in v] for k,v in tot.items()},"all at cap",round(sum(v[1] for v in tot.values()),1))

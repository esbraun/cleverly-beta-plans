"""The laws of grid.csv (run grid.py first) that the package reports: 5 or more expected events per arm, odds .5 to 2."""
import sys;sys.path.insert(0,".")
import grid
import pandas as pd
from multiprocessing import Pool
if __name__=="__main__":
    D=pd.read_csv("grid.csv");J=[(r.kind,int(r.n),r.g,r.p1,r.p0,r.odds,20000,i) for i,r in D.iterrows() if r.ev0>=5 and r.ev1>=5 and (r.kind=="ate" or r.odds<=2)]
    with Pool(4) as P: E=pd.DataFrame(P.map(grid.one,J,chunksize=8))
    N=["wald","mover","hull","cf","shift3","skew_z","skew_t"]
    for k in N:E[k]=1-E[k+"_lo"]-E[k+"_hi"];E[k+"_tail"]=E[[k+"_lo",k+"_hi"]].max(axis=1)
    E.to_csv("grid2.csv",index=False)
    for key,g in E.groupby(E.r>.3):
        print("r>.3" if key else "r<=.3",len(g));print(pd.DataFrame({k:dict(min=g[k].min(),q05=g[k].quantile(.05),med=g[k].median(),n93=(g[k]<.93).sum(),tail=g[k+"_tail"].max(),len=g[k+"_len"].median(),lenmax=g[k+"_len"].max(),pow=g[k+"_pow"].mean()) for k in N}).T.round(3).to_string())
    c=["n","g","p1","p0","odds","ev1","ev0","r","acc","nu","skew_t","wald","mover","mover_len"]
    print(E[E.r>.3].sort_values("mover")[c].head(8).round(4).to_string());print(E[E.r>.3].sort_values("skew_t")[c].head(8).round(4).to_string())

"""Pooled reading over the parquet files of probe.py, exactp.py, cellp.py, msmp.py: coverage by R, and what each cut shows."""
import pandas as pd,sys
D=pd.concat([pd.read_parquet(p) for p in sorted(sys.argv[1:])]); D["R"]=D.se/(D.ser**2+D.B**2)**.5; D["cov"]=(D.lo<=D.t)&(D.t<=D.hi);D["cov0"]=(D.lo0<=D.t)&(D.t<=D.hi0)
F=D[~D.cfg.str.contains("auto|law5")]; ok=F[F.groupby(["cfg","k"]).cov0.transform("mean")>=.925]; print(len(ok),ok.groupby(["cfg","k"]).ngroups)
p=lambda m:f"n {m.sum()} clipped fit {ok['cov'][m].mean():.3f} unclipped {ok.cov0[m].mean():.3f}"
for lo,hi in((0,.6),(.6,.75),(.75,.85),(.85,.91),(.91,.95),(.95,.98),(.98,.99999),(.99999,9)): print(f"R {lo}-{hi}",p((ok.R>=lo)&(ok.R<hi)))
for c in (.85,.88,.91,.93,.95,.97): print("cut",c,"shown",round((ok.R>=c).mean(),3),p(ok.R>=c),"| withheld",p(ok.R<c))
t=ok.share>.05; print("5% line shown",round((~t).mean(),3),p(~t),"| withheld",p(t)); print("5% line fires, R>=.95:",p(t&(ok.R>=.95))); print("5% line silent, R<.95:",p(~t&(ok.R<.95)))

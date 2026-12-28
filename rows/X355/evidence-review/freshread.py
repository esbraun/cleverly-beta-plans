import glob,pandas as pd,numpy as np
d=pd.concat([pd.read_csv(f,header=None) for f in ["fresh.csv"]]); d.columns="i miss psi se old new truth cov status t".split(); z=(d.psi-d.truth)/d.se
print("last sample",d.i.max(),"fits",len(d))
for n,m in (("all with an empty history",d.old>=0),("shown by both",d.old<.5),("newly shown",(d.old>=.5)&(d.new<.5)),("withheld by both",d.new>=.5)):
    k=m.sum(); c=d["cov"][m].mean(); print(f"{n}: {k}, coverage {c:.3f} (MC SE {np.sqrt(c*(1-c)/max(k,1)):.3f}), mean z {z[m].mean():.2f}, SD z {z[m].std():.2f}, mean SE {d.se[m].mean():.4f}, misses low/high {(z[m]<-1.96).sum()}/{(z[m]>1.96).sum()}")
print("corr est, se %.2f"%np.corrcoef(d.psi,d.se)[0,1],"max new B %.2f"%d.new.max(), d.status.value_counts().to_dict())

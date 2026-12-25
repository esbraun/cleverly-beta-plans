import pandas as pd,glob
for L in "A":
    d=pd.concat(pd.read_csv(f,names="s z on inf psi se cov".split()) for f in glob.glob(f"./mix{L}*.csv"))
    print(L,len(d)//2); print(d.groupby(["on","z","inf"],dropna=False).agg(n=("cov","size"),cov=("cov","mean"),se=("se","mean")).round(4)); print(d.groupby("on")["cov"].agg(["size","mean"]).round(4)); 
    e=d[(d.on==1)].psi.std(); print("mc sd",round(e,4))

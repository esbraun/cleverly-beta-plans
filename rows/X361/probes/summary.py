"""python summary.py <forms output.csv> ..."""
import sys
import numpy as np
import pandas as pd

def show(a):
    print("k form n failed coverage0,1,d SE/SD0,1,d SD0,1,d interval width d cpu")
    p=["p0","p1","diff"]
    for key,x in a.groupby(["k","form"]):
        sd=x[p].std().to_numpy()
        report=lambda r:" ".join(f"{v:.4f}" for v in r)
        print(*key,len(x),int(x.fail.sum()),report(x[["hit0","hit1","hitd"]].sum()/len(x)),
              report(x[["se0","se1","sed"]].mean().to_numpy()/sd),report(sd),
              round(x.width.mean(),5),round(x.cpu.sum(),2))
if __name__=="__main__":
    for file in sys.argv[1:]:
        print(file)
        show(pd.read_csv(file))

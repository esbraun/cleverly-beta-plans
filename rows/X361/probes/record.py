"""Run after all simulations. Save compact receipts in place of large completed tables."""
from pathlib import Path
import contextlib
import pandas as pd
from read import report
from summary import show

def receipt():
    for tag in ["known","estimated","residual","confirm","supported"]:
        report(tag)
        v=pd.read_csv(tag+".csv")
        g=v[v.label=="supported"]
        for k,d in g.groupby(["k","target"]):
            print(k,"scores passed",int(d.score.sum()),"convergence warnings",
                  d.warn.str.contains("ConvergenceWarning",na=False).sum())
    for tag in ["known","estimated"]:
        for start in [50100,70000]:
            name=f"{tag}-binary-{start}.csv"
            print(name)
            show(pd.read_csv(name))
    for law in ["two","D06","L"]:
        show(pd.read_csv("price"+law+".csv"))

if __name__=="__main__":
    for name,n in [("confirm",12000),("supported",12000),("known-binary-70000",24000),("estimated-binary-70000",12000)]:
        v=pd.read_csv(name+".csv")
        assert len(v)==n and v.seed.nunique()==3000
        assert not v.duplicated(["seed","k","target" if "target" in v else "form"]).any()
    with Path("readings.txt").open("w",newline="\n",encoding="utf-8") as h, contextlib.redirect_stdout(h):
        receipt()

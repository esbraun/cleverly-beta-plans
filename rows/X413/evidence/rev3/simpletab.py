"""Tables of sim3.py with the largest error of an unseen group at 1 (yes/no) or 2 SD (other outcomes). python simpletab.py <seed>"""
import pandas as pd,sys,glob
o=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"simple1-{sys.argv[1]}-?.csv.gz"))])
cont=o.law.str.contains("cont|normal"); o.loc[cont,"un"]/=2; o=o[o.cover.notna()]
def s(d):
    r=dict(cover=d.cover.mean())
    for H in(12,20):
        f=(d.dec<H)|(d.un>1)|(d.bias>.65); q=~f; r.update({f"fire{H}":f.mean(),f"cs{H}":d.cover[q].mean(),f"n{H}":q.sum(),f"miss{H}":((d.cover==0)&q).mean()})
    f=(d.un>1)|(d.bias>.65); r["unit"]=(d.un>1).mean(); r["limit"]=(d.bias>.65).mean(); r["today"]=1-d["sup"].mean(); q=d["sup"]==1; r["today_miss"]=((d.cover==0)&q).mean(); return pd.Series(r)
t=o.groupby("law",sort=False).apply(s,include_groups=False).round(3)
if __name__=="__main__":
    print(t.to_string()); print("lowest where silent, 50 draws or more, lines 12 and 20"); print(t[t.n12>=50].sort_values("cs12").cs12.head(6).to_string()); print(t[t.n20>=50].sort_values("cs20").cs20.head(6).to_string())

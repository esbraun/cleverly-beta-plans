"""Tables of visits4.py: half count and one-follower shift, several visits. python simpletab2.py <seed>"""
import pandas as pd,sys,glob
o=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"simple2-{sys.argv[1]}-*.csv.gz"))]); o=o[(o.est!="lost")&o.cover.notna()]
def s(d):
    r=dict(cover=d.cover.mean(),unit=(d.reach>1).mean())
    for H in(12,20):
        f=(d.half<H)|(d.reach>1); q=~f; r.update({f"fire{H}":f.mean(),f"n{H}":q.sum(),f"cs{H}":d.cover[q].mean(),f"miss{H}":((d.cover==0)&q).mean()})
    return pd.Series(r)
t=o.groupby(["law","est"],sort=False).apply(s,include_groups=False).round(3)
if __name__=="__main__":
    print(t.to_string())
    for H in(12,20): print(H,"lowest, 50 silent draws or more"); print(t[t[f"n{H}"]>=50].sort_values(f"cs{H}")[[f"cs{H}",f"n{H}"]].head(8).to_string()); r=t[(t[f"n{H}"]<50)&(t[f"n{H}"]>0)]; print("rest pooled",r[f"n{H}"].sum(),(r[f"n{H}"]*r[f"cs{H}"]).sum()/r[f"n{H}"].sum(),"max silent miss where cover<.9",t[t.cover<.9][f"miss{H}"].max())

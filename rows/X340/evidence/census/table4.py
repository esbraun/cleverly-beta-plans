"""table4.py DIR...: one line per registered cell and estimate that a bound clips, from the parquet files of census4.py."""
import sys,json,glob,pandas as pd
rows=[]; none=[]; cut=[]
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d+"/*.json")):
        I=json.load(open(f)); D=pd.read_parquet(f[:-4]+"parquet"); slug=I["slug"]
        if I["trunc"] or not I.get("done"): cut.append(slug)
        D=D[D["mode"]!="off"]; D=D.assign(w=D.status=="truncated_cumulative_plugin")
        g=D.groupby(["label","cell","rep","eng","name"]).agg(share=("share","max"),R=("R","min"),z=("z","max"),old=("old","max"),w=("w","max")).reset_index()
        n=0
        for (l,c,e,k),q in g.groupby(["label","cell","eng","name"]):
            if (q.share>0).any(): n+=1; rows.append((slug,f"{l}/{c}",e,k,len(q),(q.share>0).mean(),q.share.max(),q.z.mean(),q.R.median(),q.old.mean(),q.w.mean()))
        if not n: none.append(slug)
T=pd.DataFrame(rows,columns="study cell engine estimate draws clips max_share raw0 R_median old_rule new_rule".split())
if __name__=="__main__":
    print(T[(T.old_rule>0)|(T.new_rule>0)].round(3).to_string(index=False)); print("clip but never withheld:",T[(T.old_rule==0)&(T.new_rule==0)].groupby("study").cell.nunique().to_dict()); print("no clipping:",none); print("cut short:",cut)
    T.to_csv("/tmp/census/table4.csv",index=False)

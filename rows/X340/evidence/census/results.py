"""results.py OUT.md DIR...: results.md, by study and by what the fits read, from the parquet files of census4.py.

The census ran while a raw 0 was still replaced (rev 6). ``z`` records each estimate that read one, so the rule of
rev 7 is applied here: such an estimate is withheld. Every other ratio is the one the library computes today.
"""
import sys,json,glob,re,pandas as pd
rows=[]; none=[]; cut=[]; seen=set()
for d in sys.argv[2:]:
    for f in sorted(glob.glob(d+"/*.json")):
        I=json.load(open(f)); slug=I["slug"]
        if slug in seen: continue
        seen.add(slug); D=pd.read_parquet(f[:-4]+"parquet")
        if I["trunc"] or not I.get("done"): cut.append(slug)
        D=D[D["mode"]!="off"]; D=D.assign(w=(D.status=="truncated_cumulative_plugin")|D.z.astype(bool)|(D.R<.95))
        g=D.groupby(["label","cell","rep","eng","name"]).agg(share=("share","max"),R=("R","min"),z=("z","max"),old=("old","max"),w=("w","max")).reset_index()
        hit=0
        for (l,c,e,k),q in g.groupby(["label","cell","eng","name"]):
            if (q.share>0).any():
                hit+=1; short=re.sub(r"^.*?/","",(c.split("|")[0]+"/"+c.split("|")[-1].split(";")[0].split("/")[0]) if "|" in c else c)
                name=c.split("|")[0].split("/")[-1]
                rows.append((slug,name,e,k,len(q),q.share.max(),q.z.mean(),q.old.mean(),q.w.mean()))
        if not hit: none.append(slug)
T=pd.DataFrame(rows,columns="study cell engine estimate draws share zero old new".split())
A=T[(T.old>0)|(T.new>0)]; o=[]
o.append("# X340 census: the registered studies under the rule of rev 7\n\nWritten by `results.py`. 20 draws of each cell, fewer where the study hit its time limit. A row is the largest over the fits that a cell makes of a draw, so a cell of `cumulative-bound-rate` shows its arm with the bound .01 and not `auto`. *Clipped* is the largest share of a scored row set that the bound clips, *raw 0* the share of draws in which the estimate reads one. The last two columns are the shares of draws withheld by the 5% line and by the rule of rev 7. Only estimates that one of the two rules withholds in some draw are listed. The `structural-nested-mean` rows are the `LTMLE` inside `check_model`, which files no such status any more (plan section 3).\n")
o.append("| study | cell | engine | estimate | draws | clipped | raw 0 | 5% line | new rule |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
for r in A.itertuples(): o.append(f"| `{r.study}` | `{r.cell[:70]}` | {r.engine} | `{r.estimate}` | {r.draws} | {r.share:.3f} | {r.zero:.2f} | {r.old:.2f} | {r.new:.2f} |")
c=T[(T.old==0)&(T.new==0)].groupby("study").cell.nunique()
o.append("\n**The bound clips and neither rule withholds (cells):** "+(", ".join(f"`{k}` {v}" for k,v in c.items()) or "none")+".")
o.append("\n**No scored row clipped, in the cells that ran:** "+", ".join(f"`{x}`" for x in none)+".")
o.append("\n**Stopped by its time limit, so not every cell has 20 draws:** "+", ".join(f"`{x}`" for x in cut)+".")
open(sys.argv[1],"w").write("\n".join(o)+"\n"); print(len(A),"rows",len(seen),"studies"); print(A.groupby("study")[["old","new"]].agg(["mean","max"]).round(2).to_string())

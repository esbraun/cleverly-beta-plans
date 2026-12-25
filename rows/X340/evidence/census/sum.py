import sys,pandas as pd,glob
d=sys.argv[1]; T="truncated_cumulative_plugin"
A=[]
for f in glob.glob(d+"/*.parquet"):
    D=pd.read_parquet(f); D=D[D["mode"]!="off"]
    if not (D["share"]>0).any(): continue
    D["study"]=f.split("/")[-1][:-8]; A.append(D)
D=pd.concat(A); D["cellx"]=D.cell.str.split("|").str[0]
D["old"]=D.status==T; D["lost"]=(D.new==True)&~D.old&(D.status=="influence_curve"); D["zero"]=D.R==0
# per draw (any repeat)
g=D.groupby(["study","label","cellx","name","rep"]).agg(old=("old","max"),lost=("lost","max"),R=("R","min"),share=("share","max"),zero=("zero","max"),n=("n","first")).reset_index()
h=g.groupby(["study","label","cellx","name"]).agg(draws=("rep","size"),n=("n","first"),clipd=("share",lambda x:(x>0).mean()),shmax=("share","max"),old=("old","mean"),lost=("lost","mean"),raw0=("zero","mean"),Rmin=("R","min"),Rmed=("R","median")).reset_index()
h=h[(h.clipd>0)&((h.lost>0)|(h.old>0))]; pd.set_option("display.width",230,"display.max_colwidth",44,"display.max_rows",400)
print(h.round(3).to_string(index=False))

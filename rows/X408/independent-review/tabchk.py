import pickle,io,pandas as pd
R=[r for p in range(4) for r in pickle.load(open(f"/tmp/w3/new{p}.pkl","rb"))]
n=0;w=0
con={}
for r in R:
    if len(r)==9 and r[2].startswith("C ") and "np.str_" not in r[2]:
        q=eval(r[2][2:].replace("np.float64",""));
        if len(q[0])==2 and q[0][0].startswith("cif"): con[r[0],r[1],q[0][0].split("[")[1].split(",")[0],int(q[0][0].split("t=")[1][:-1])]=r
for r in R:
    if r[2]=="TAB":
        T=pd.read_csv(io.StringIO(r[3]))
        for _,x in T.iterrows():
            c=con[r[0],r[1],x.regimen,x.time]; n+=1
            if "std_err" in T:
                assert pd.notna(x.std_err)==c[4],(r[:2],x,c)
            else: assert not c[4]
            if c[4]: assert abs(x.std_err-float.fromhex(c[6][3]))<1e-9
            else: w+=1; assert pd.notna(x.plugin_std_err)
print("table rows",n,"withheld",w)

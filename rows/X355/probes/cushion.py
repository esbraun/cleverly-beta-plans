import pandas as pd, sys; from scipy.stats import beta,norm
sys.path.insert(0,"/home/user/cleverly-tmle")
cp=lambda k,n,c:(beta.ppf((1-c)/2,k,n-k+1),beta.ppf((1+c)/2,k+1,n-k))
print("gate example",cp(1938,2000,.99),cp(1938,1995,.99))
P="/home/user/cleverly-tmle/tests/canonical/few_cluster_longitudinal_designs/"
p=pd.read_csv(P+"properties.csv",low_memory=False); p=p[(p.role=="positive")&p.cell.str.contains("k3_l3")&p.cell.str.contains("stochastic")&~p.cell.str.contains("ate_regimen")]
p["J"]=p.cell.str.extract(r"__j(\d+)__")[0].astype(int); p["d"]=p.cell.str.extract(r"(k3_l3_\w+?)-")[0]
q=p[p.passed.astype(str).eq("True")&p.J.between(10,20)].copy(); q["hits"]=(q.all_draw_coverage*q.requested_draws).round()
def room(r):
    n=int(r.requested_draws); z=2.584 if n==8000 else 3.89; c=1-2*norm.sf(z); k=int(r.hits); m=0
    while cp(k-m,n,c)[0]>=.9: m+=1
    return m/n
q["room"]=q.apply(room,axis=1); print(q.groupby(["d","J"]).agg(cells=("cell","size"),cov=("all_draw_coverage","min"),room=("room","min"),withheld=("withheld_draws","max"),n=("requested_draws","min")).round(4).to_string())
x=pd.concat([pd.read_csv(f) for f in __import__("glob").glob("c_*_16.csv")+__import__("glob").glob("c_*_20.csv")]); print(x[x.B>.4][["design","sizes","J","fit","est","B","inf"]].to_string())

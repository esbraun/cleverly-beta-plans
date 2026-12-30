"""Fixed count gates. All rates are prospective scenarios. No simulated fits."""
from pathlib import Path
import json
from statistics import mean
from scipy.stats import betabinom, binom
here = Path(__file__).parent
lines = ["# Prospective size calculation", "", "Pass tails, with worst-case union over the indicated copies. Pilot counts below are design assumptions. Predictive uses Jeffreys half counts. For upper gates use the complementary event. Bad pass is the chance of passing under the stated adverse rate, without pilot shrinkage.", "",
"|Gate (success)|Copies|Pilot n|Run n|Null|Minimum hits|Design p|Pass|Predictive pass|Bad p|Bad pass|",
"|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
risk=[0.,0.]
def gate(label,m,P,N,p0,p,bad,k=None):
    if k is None:
        k=int(binom.ppf(.995,N,p0))+1
    miss=binom.cdf(k-1,N,p)
    h=round(P*p)
    pred=betabinom.cdf(k-1,N,h+.5,P-h+.5)
    for i,x in enumerate((miss,pred)):
        risk[i]+=m*max(0.,x)
    lines.append(f"|{label}|{m}|{P}|{N}|{p0}|{k}|{p}|{1-miss:.8f}|{1-pred:.8f}|{bad}|{binom.sf(k-1,N,bad):.4g}|")
# 9 harmful cells plus I8, 4 sibling controls, two default controls, ordinary
gate("C caught or S/N/O kept",17,6000,16000,.99,.999,.98)
gate("C reference and S/N/O shown",17,5700,15000,.925,.942,.91)
gate("C miss",10,5700,15000,.105,.14,.08)
gate("S/N/O no lost hit",7,5700,15000,.985,.997,.975)
gate("E selected enough",2,12000,30000,"quota",.43,.25,9000)
gate("E withheld enough",2,12000,30000,"quota",.35,.10,4500)
gate("E shown",2,4800,9000,.90,.93,.88)
gate("E reference",2,4800,9000,.925,.945,.91)
gate("Mix all and added enough",2,30000,80000,"quota",.31,.20,20000)
gate("Mix withheld enough",1,30000,80000,"quota",.60,.10,12000)
gate("Mix all and added coverage",2,9000,20000,.90,.915,.89)
lines.extend(["",f"Whole pass at least {1-risk[0]:.7f} fixed and {1-risk[1]:.7f} predictive."])
lines.extend(["","## Cost","","|Cells|Pilot pairs|Run pairs|Pilot CPU h|Run CPU h|","|---|---:|---:|---:|---:|"])
def rate(k):
    return mean(json.loads(l)["sec"] for l in (here/(k+".jsonl")).open())
costs=[0.,0.]
for name,cells,p,n in [
  ("C and I","C1 C2 C3 C4 C5 C6 C7 C8 G1 C8",6000,16000),
  ("S and N","C1 C2 C3 C4 N1 N2",6000,16000),
  ("O","rare",6000,16000),
  ("E","E1 E2",12000,30000),
  ("Mix","mix",30000,80000),
  ("Rare report","rare",0,4000)]:
    t=sum(rate(k) for k in cells.split())/3600
    costs[0]+=p*t
    costs[1]+=n*t
    lines.append(f"|{name}|{p*len(cells.split())}|{n*len(cells.split())}|{t*p:.2f}|{t*n:.2f}|")
lines.extend(["",f"Total {costs[0]:.2f} + {costs[1]:.2f} CPU h, with 30% reserve {sum(costs)*1.3:.2f}. O uses rare as timing proxy."])
print(*lines,sep="\n")
# Historical exploratory inputs, deliberately distinct from the prospective rates.
lines += ["","## How little the screens establish","","Predictive pass of selected individual gates from the historical counts alone. The pilot is still required.","","|Gate|Recorded hits|Predictive pass|","|---|---|---:|"]
for label,h,m,n,k in [
 ("E1 shown",49,54,9000,8174),("E1 reference",50,54,9000,8390),
 ("Mix added",48,52,20000,18110),("C8 inner reference",92,100,15000,13958),
 ("C1 S1 miss",17,100,15000,1673),("C1 caught",100,100,16000,15872)]:
    lines.append(f"|{label}|{h}/{m}|{betabinom.sf(k-1,n,h+.5,m-h+.5):.4f}|")
print(*lines[-6:],sep="\n")

from math import ceil
lines += ["","## Initial shard packing","","One stream and phase per shard. Fit times include 30% reserve. Split further on observed time and memory.","","|Stream|Pilot shards|Max IDs|Declared shards|Max IDs|","|---|---:|---:|---:|---:|"]
counts=[0,0]
for name,proxy in zip("C1 C2 C3 C4 C5 C6 C7 C8 I8 C9 S1 S2 S3 S4 N1 N2 O E1 E2 Mix Rare".split(),
                      "C1 C2 C3 C4 C5 C6 C7 C8 C8 G1 C1 C2 C3 C4 N1 N2 rare E1 E2 mix rare".split(),strict=True):
    sizes={"Mix":(30000,80000),"Rare":(0,4000),"E1":(12000,30000),"E2":(12000,30000)}.get(name,(6000,16000))
    row=[name]
    for j,n in enumerate(sizes):
        cap=4*int(5*3600/(1.30*rate(proxy)))
        h=ceil(n/cap)
        counts[j]+=h
        row.extend([str(h),str(ceil(n/h) if n else 0)])
    lines.append("|"+"|".join(row)+"|")
lines+=["",f"Initial allocation {counts[0]} pilot plus {counts[1]} declared shards."]
print(lines[-1])
(here/"sizing.md").write_text("\n".join(lines)+"\n",encoding="utf8",newline="\n")

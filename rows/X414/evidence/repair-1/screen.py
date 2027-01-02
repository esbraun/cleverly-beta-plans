from collections import defaultdict
import csv,gzip,statistics as st
groups=defaultdict(list)
with gzip.open('tests/studies/mtp_policy_variance_screen.csv.gz','rt') as src:
 for r in csv.DictReader(src):
    if r['config']=='lawP:price_down:3':
        for se in ('se_pw_d5','se_pw_d3'):
            groups[r['estimator'],r['estimand'],se].append((float(r["psi"]),float(r["truth"]),max(float(r["se_ic"]),float(r[se]))))
for k,rows in groups.items():
 print(k,len(rows),'ratio',round(st.mean(v for _,_,v in rows)/st.stdev(x for x,_,_ in rows),5),'coverage',st.mean(abs(x-t)<=1.95996398454*v for x,t,v in rows))

import csv,numpy as np
from scipy.stats import binom,beta
rng=np.random.default_rng(359)
def read(path):
    with open('tmle/tests/'+path,encoding='utf8') as h:
        return {r['cell']:r for r in csv.DictReader(h) if r['cell'].startswith('drtmle_known-projection_difference')}
a=read('canonical/few_cluster_point_estimands/properties.csv')
b=read('diagnostics/x313_later_code/reading.csv')
L={}
for name,v in b.items():
    prev=a[name+'__t_reference']
    lower=float(prev['all_draw_ci_lower'])
    loss=max(0,int(v['hits_lost'])-int(v['hits_gained']))/int(v['paired'])+int(v['x343_hits_lost'])/max(1,int(v['x343_draws']))
    n=int(v["draws"]);h=round(float(v["coverage"])*n)
    L[name]=max(lower-loss,beta.ppf(.005,h,n-h+1)-int(v['x343_hits_lost'])/max(1,int(v['x343_draws'])))
print(len(a),len(L),min(L.values()),max(float(t['scaled_se_ratio_upper']) for t in b.values()))
for j,n in [(20,400),(30,200),(39,200)]:
    k=min((x for x in L if x.endswith('j'+str(j))),key=L.get)
    d=L[k]-.9
    print(k,L[k],b[k]['coverage'],d)
    for R in [n,2000,8000]:
        print(R,'no change / .01 beyond / .02 beyond',*[round(float(binom.cdf(int(d*R),R,p)),4) for p in (0,d+.01,d+.02)])


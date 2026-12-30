import gzip,csv,collections
D='tests/canonical/few_cluster_longitudinal_designs/'
floors={(r['family'],r['design'],r['kind']):int(r['floor']) for r in csv.DictReader(open(D+'point-floors.csv'))}
w=collections.defaultdict(float)
for r in csv.DictReader(gzip.open(D+'pilot-cells.csv.gz','rt')):
 k=tuple(r[t] for t in ['family','design','kind','sizes','estimand'])
 if floors[k[:3]]<40 and r['paired_ratio']:w[k]=max(w[k],float(r['paired_ratio']))
near=sorted((v,k) for k,v in w.items() if v>.7)
print(len(near),len([v for v,k in near if v<=.707]))
for z in near[:6]:print(z)
print('closest',next((v,k) for v,k in near if 'competing' in k[1]))

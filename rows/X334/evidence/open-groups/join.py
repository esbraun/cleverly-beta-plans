import csv,glob,os
E='/tmp/og/plans/rows/X334/evidence/studies-build/'; O='/tmp/og/old/'
os.makedirs('/tmp/og/final',exist_ok=True); tot={}
for f in sorted(glob.glob(E+'read-*.csv')):
    n=os.path.basename(f); new=list(csv.DictReader(open(f))); old={r['group']:r for r in csv.DictReader(open(O+n))}
    out=[]
    for r in new:
        if r['after']=='open': r={**r,**old[r['group']]}
        out.append(r)
        k='same' if r['after'] in('rev 15 stands',r['before']) else 'CHANGED/OPEN '+r['group']+r['after']
        tot[(n,k)]=tot.get((n,k),0)+1
    keys=list(dict.fromkeys(k for r in out for k in r))
    w=csv.DictWriter(open('/tmp/og/final/'+n,'w',newline=''),keys,lineterminator='\n');w.writeheader();w.writerows(out)
for k,v in tot.items():print(k,v)

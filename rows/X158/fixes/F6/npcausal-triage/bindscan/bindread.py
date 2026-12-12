import json, sys, collections
r=[json.loads(l) for l in open(sys.argv[1])]
r=[x for x in r if 'refused' not in x]
by=collections.defaultdict(lambda:[0,0,0,0,0,0])
for x in r:
    k=x['cell']; s=by[k]; s[0]+=1
    if x['capped']>0:
        s[1]+=1
        if not x['below']:
            s[2]+=1; s[3]+=x['cov']; s[4]+=x['cov_off']
print("cell pairfits bind bind_supported cov_on cov_off")
for k,s in sorted(by.items()): print(k,s[:5])
# bands
band=collections.defaultdict(lambda:[0,0,0,0])
for x in r:
    if x['below']: continue
    b=int(min(x['kish'],400)//20*20) if x['kish']<200 else 200
    s=band[b]; s[0]+=1; s[1]+=x['capped']>0; s[2]+=x['cov']; s[3]+=x.get('cov_off',x['cov'])
print("kish band, supported fits, bind, cov_on, cov_off")
for b in sorted(band): s=band[b]; print(b,s[0],s[1],round(s[2]/s[0],4),round(s[3]/s[0],4))

import csv, collections, re
rows=[r for r in csv.DictReader(open('/home/claude/cleverly-beta-plans/_x39/banddiag/truthse.csv')) if r['gated']=='True']
plans={'binary_k3':4,'binary_k4':4,'binary_k5':6,'categorical_k3':6,'categorical_k4':5,'categorical_k4_high':2,'categorical_k4_static':2,'categorical_k5':4,'categorical_k5_static':3,'categorical_k5_switch':2,'categorical_k5_high':2,'categorical_k5_mix':2,
 'sdr_binary_k3':5,'sdr_binary_k4':5,'sdr_binary_k5':5,'sdr_categorical_k5':4,'sdr_categorical_k5_static':3,'sdr_categorical_k5_switch':2,'sdr_categorical_k5_high':2,'sdr_categorical_k5_mix':2,'sdr_policy_k5':3,'sdr_policy_k5_mix':3,'sdr_policy_k5_taper':2}
t={'binary_k3':.002,'binary_k4':.004,'binary_k5':.029,'categorical_k3':.006,'categorical_k4':.024,'categorical_k4_high':.004,'categorical_k4_static':.005,'categorical_k5':.118,'categorical_k5_static':.028,'categorical_k5_switch':.015,'categorical_k5_high':.018,'categorical_k5_mix':.059}
by=collections.defaultdict(set)
for r in rows:
    s=r['scen']
    if s not in plans: continue
    if int(r['n'])<2*float(r['nk']):
        by[s]|=set(re.findall(r'\[(\w+)(?: vs (\w+))?\]',r['est'])[0])-{''}
frac={s:len(by[s])/plans[s] for s in plans}
for s in plans: print(s, sorted(by[s]), round(frac[s],2))
S1=sum(t[s] for s in ('binary_k3','binary_k4','binary_k5')); S1n=sum(t[s]*frac[s] for s in ('binary_k3','binary_k4','binary_k5'))
S2s=[s for s in t if s.startswith('categorical')]; S2=sum(t[s] for s in S2s); S2n=sum(t[s]*frac[s] for s in S2s)
# S3: weight each sdr scenario by its S2 companion cost proxy (binary by S1 cost*plans ratio; policy by mix-law proxies)
proxy={'sdr_binary_k3':.002*5/4,'sdr_binary_k4':.004*5/4,'sdr_binary_k5':.029*5/6,'sdr_categorical_k5':.118,'sdr_categorical_k5_static':.028,'sdr_categorical_k5_switch':.015,'sdr_categorical_k5_high':.018,'sdr_categorical_k5_mix':.059,
       'sdr_policy_k5':.059*3/2*44/96,'sdr_policy_k5_mix':.059*3/2,'sdr_policy_k5_taper':.059*76/96}
S3p=sum(proxy.values()); S3pn=sum(proxy[s]*frac[s] for s in proxy)
S3=0.65; S3n=S3*S3pn/S3p
print(f"engine resample sum: S1 {S1:.3f}->{S1n:.3f}  S2 {S2:.3f}->{S2n:.3f}  S3 {S3:.3f}->{S3n:.3f} (proxy ratio {S3pn/S3p:.3f})")
full=S1+S2+S3; nar=S1n+S2n+S3n
def ph(x,R): return x*399*2.9*R/3600
for lab,x in (('design',full),('narrow',nar)):
    tb=ph(x,400); pr=ph(x,1200)
    print(lab, f"truth_bootstrap {tb:.0f} primary {pr:.0f} sum {tb+pr:.0f} ; with band 191+239 and C1 317 -> {tb+pr+191+239+317:.0f}; phi=3 -> {3*(tb+pr+191+239)+317:.0f}")
# B=199
print('B=199 design total phi=1:', round(ph(full,400)/2+ph(full,1200)/2+(191+239)/2+317))

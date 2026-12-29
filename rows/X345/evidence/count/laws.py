"""Expected arm-set flags. Summing marginal probabilities needs no independence across cells."""
from expect import st_prob,D
from tests.studies import known_mechanism_law as km, cde_tmle_properties as cde
from tests import discrete_law_cde as law
import numpy as np, json
def one(u,t,n):
    return (1-u)**n+(1-t)**n-2*(1-u-t)**n
def cde_events(prob,n,zs=(0,1)):
    return sum(one(*prob[:,a,z,:2].sum(axis=0),n) for a in range(2) for z in zs)
def known():
    w1,w2,w3,mass=km._grid()
    g=km.mechanism(w2,3)
    total=0.
    for i in range(3):
        q=km.outcome_probability(i,w1,w2,w3)
        total+=one(mass@(g[:,i]*q),mass@(g[:,i]*(1-q)),2000)
    return 1400*total
r={'adaptive_iptw':4400*st_prob(3000),'adaptive_iptw_pairing':1000*st_prob(3000),'known_score_att':known()}
for k in ['tmle_cde','band_t_reference','default_bands']:
    value=3200*cde_events(law.PROBS,2000) if k=='tmle_cde' else 0.
    for row in json.loads((D/f'{k}.G.json').read_text()):
        _,tag,reps,*_=row
        if k=='tmle_cde':
            n=int(tag[1][2:]) if tag[1].startswith('n_') else 2000
            value+=reps*cde_events(cde.NULL_PROBS if tag[0]=='type_i_error' else law.PROBS,n)
        elif tag[0].startswith('cde_z'):
            value+=reps*cde_events(law.PROBS,8000 if '8000' in tag[0] else 2000,[int(tag[0][5])])
    r[k]=value
(D/'laws.json').write_text(json.dumps(r,indent=1),newline='\n')
print(r)

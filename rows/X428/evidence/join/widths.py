"""Verify the clustered nonzero comparison against both parent intervals."""
from compare import read,same
counts=[0,0]
for b,s,j in zip(read('base'),read('side'),read('tmle'),strict=True):
    for k,v in j[4].items():
        if not j[0] or k.startswith('0.0/') or k.split('/')[-1] not in ('par','paf'):
            continue
        for i,x in enumerate((b,s)):
            w=x[4][k]
            assert v[2]<=w[2]+1e-12 and v[3]>=w[3]-1e-12
            assert same(v,w)
            counts[i]+=1
assert counts==[40,40]
print('cluster nonzero intervals equal and contain parent intervals',counts)

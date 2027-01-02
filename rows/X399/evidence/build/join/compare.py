"""Compare every original test record with its post-join counterpart."""
import json,math,sys
from collections import Counter
left,right=(json.load(open(arg)) for arg in sys.argv[1:3])
counts=Counter()
largest=0.
relative=0.
worst=""
def compare(a,b,key):
    global largest,relative,worst
    if isinstance(a,dict):
        assert a.keys()==b.keys(),(key,a.keys(),b.keys())
        for k in a:
            compare(a[k],b[k],key+"/"+k)
    elif isinstance(a,list):
        assert len(a)==len(b),(key,len(a),len(b))
        for i,(x,y) in enumerate(zip(a,b,strict=True)):
            compare(x,y,key+f"/{i}")
    elif isinstance(a,float):
        counts["numbers"]+=1
        if math.isnan(a):
            assert math.isnan(b),key
            counts["nan"]+=1
        elif math.isfinite(a):
            assert math.isfinite(b),(key,a,b)
            gap=abs(a-b)
            if gap>largest:
                largest=gap
                worst=key
            relative=max(relative,gap/max(1,abs(a)))
            if a!=b:
                counts["rounding"]+=1
            assert gap<=1e-10+1e-9*abs(a),(key,a,b)
        else:
            assert a==b,(key,a,b)
    else:
        counts["exact"]+=1
        assert a==b,(key,a,b)
for name,records in left.items():
    assert name in right,name
    for key,values in records.items():
        counts[key]+=len(values)
    compare(records,right[name],name)
print("original tests with records",len(left),"new tests with records",len(set(right)-set(left)))
print(dict(counts))
print("max absolute gap",largest,"max gap scaled by max(1,abs(original))",relative,worst)

import json
a,b=json.load(open("base.json")),json.load(open("chg.json"))
n=l=bad=0
for k in a.keys()&b.keys():
    if len(a[k])<7: 
        if a[k]!=b[k]: print("diff",k,a[k],b[k])
        continue
    n+=1; x,y=a[k],b[k]
    if x[:3]!=y[:3]: bad+=1; print("BITS",k)
    if x[3:6]!=y[3:6]:
        l+=1
        if not (y[6] and y[3]=="truncated_cumulative_plugin"): bad+=1; print("STATUS",k,x[3:],y[3:])
print(n,"terms",l,"moved, all joint hits unless listed; bad",bad)

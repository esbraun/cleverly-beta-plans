import pickle
a=pickle.load(open("/tmp/b0.pkl","rb"));b=pickle.load(open("/tmp/b1.pkl","rb"))
print(a.keys()==b.keys())
same=[k for k in b if repr(a.get(k))==repr(b[k])];print(len(same),"same")
for k in b:
    if k not in same: print(k,"\n  ",a.get(k),"\n  ",b[k])

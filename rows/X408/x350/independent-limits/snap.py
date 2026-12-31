import numpy as np, pickle
def read(f):
 with open("scratch/"+f+".snap","rb") as handle: return pickle.load(handle)
r=read("ref")
for f in ("clean","record12","flip12","bias12"):
 s=read(f)
 assert s.keys()==r.keys()
 changed=lambda a,b:a.tobytes()!=b.tobytes()
 diff=[k for k in r if changed(r[k][2],s[k][2])]
 print(f,len(s),'changed curves',len(diff),'rows',len({k[0] for k in diff}),'opposite',sum(np.array_equal(-r[k][2],s[k][2]) for k in diff),'unequal numbers/df/status',sum(r[k][:2]+r[k][3:]!=s[k][:2]+s[k][3:] for k in r))

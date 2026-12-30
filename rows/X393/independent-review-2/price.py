import tarfile,math
from scipy.stats import t
with tarfile.open("plans/rows/X369/probes/open-refits/samples.tar.xz") as archive:
    for prefix in ("bound-4","bound-rare-4"):
        data={}
        for name in archive.getnames():
            if name.startswith(prefix):
                for line in archive.extractfile(name):
                    seed,mode,arm,*v=line.decode().split()
                    if v[0]=="error": continue
                    conv,k,n,err,se,df=map(float,v)
                    data[seed,mode,arm]=(conv and k>0,math.isfinite(se),
                        bool(abs(err)<=t.ppf(.975,df)*se))
        for arm in ("fitted","one"):
            rows=[(s,c) for (s,m,a),(flag,shown,c) in data.items()
                  if m=="limited" and a==arm and flag and shown]
            paired=[c for s,c in rows if data[s,"default",arm][1]]
            print(prefix,arm,len(rows),sum(c for s,c in rows),len(paired),sum(paired))

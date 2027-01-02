from attack import tm,wrap,old
from tests.studies import x424
from check import np,patch

def exact(i,func):
    fresh=np.random.default_rng([433928671,6,i,53,16])
    rng=np.random.default_rng
    with patch.object(tm,"_with_arm_components",func), patch.object(
            np.random,"default_rng",lambda key: fresh if isinstance(key,list) else rng(key)):
        return x424.one(7,i,True)

hits=[0,0]
for i in range(220):
    for j,func in enumerate((old,wrap)):
        x=exact(i,func)
        hits[j]+=int(x[4]<=1-.155/.0925<=x[5])
print(hits,3485+4000*(hits[1]-hits[0])/220)

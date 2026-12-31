from common import *
if tree=='tmle':
 from signalprobe import monitor
def probe():
 for s,z in [([0,0,1,1,2],[0,1,0,1,2]),([0,0,1,1,2],[1,2,1,2,-1]),([0,0,1,1,2,2],[0,1,0,1,0,1])]:
    one=frame(pattern(60,*s),z=pattern(60,*z),seed=6)
    d=pd.concat([one]*40,ignore_index=True).assign(psu=np.repeat(np.arange(40),60))
    for scale in SCALES:
        if tree=='tmle':
            axes=[ec._axis('x',np.array(v,float),np.ones(len(s))) for v in (s,z)]
            print('count',ec._score_directions(axes,scale,np.ones(len(s),bool)),end=' ')
        try:
            q=assess(d,scale,cluster='psu')
            print(scale,q.status,q.span['rank'],q[key].psi)
        except Exception as e:print(scale,str(e)[:65])
probe()
if tree=='tmle':
 print('cap first-arm space by additive dimension')
 old=ec._score_directions
 def capped(axes,scale,on):
    n=old(axes,scale,on)
    if scale!='log_ratio':return n
    a,b=(ax.raw[on] for ax in axes)
    design=np.column_stack([v[:,None]==np.unique(v) for v in (a,b)])
    return min(n,3+np.linalg.matrix_rank(design.astype(float)))
 with pytest.MonkeyPatch.context() as m:
    m.setattr(ec,'_score_directions',capped)
    probe()

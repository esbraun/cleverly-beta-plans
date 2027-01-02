import sys
from tests.studies import mar_hidden as M
b=int(sys.argv[1]); bad=[]
for i in range(100*b,100*b+100):
    try: M.one(11,i,False)
    except AssertionError as e:
        tb=e.__traceback__
        while tb.tb_frame.f_code.co_name!='one': tb=tb.tb_next
        L=tb.tb_frame.f_locals; f=L['focal']; w,a,r,y=(L[k] for k in 'wary')
        c={(int(A),int(W)):(int(((a==A)&(w==W)).sum()),int(r[(a==A)&(w==W)].sum()),int((r*y)[(a==A)&(w==W)].sum())) for A in (0,1) for W in (0,1)}
        bad.append((i,c))
print('block',b,'samples that fail',len(bad),bad[:4],flush=True)

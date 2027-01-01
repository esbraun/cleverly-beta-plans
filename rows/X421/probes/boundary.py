from check import sample, fit
from repair import repair

d,e = sample(9,980)
def read(tag,frame,k=None):
    r,w = fit(frame,k,.5,True)
    print(tag,w)
    for s in r.pair_support:
        x = r.estimates[s.name]
        print(s.dose,s.rows,s.kish,x.psi,x.std_error,
              x.ci if x.supplies_inference else None,x.inference,x.support.label)

read('delete',d)
read('base',e)
with repair():
    read('positive',e)
    read('positive fixed 21',e,21)

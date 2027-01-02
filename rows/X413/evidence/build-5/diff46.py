import sys
exec(open('plans/rows/X413/evidence/build-5/check.py').read().split('cases=list')[0])
print(r.random_fit(46).summary())

import sys; from lib import *; import cleverly; w=sys.argv[1]; R=int(sys.argv[2])
C={'a':[(1,5,0,0),(1,20,0,0)],'b':[(1,20,1,0),(1,60,1,0)],'c':[(1,2,0,3),(1,4,0,1),(2,2,0,3)],'d':[(2,4,0,1),(3,3,0,2),(30,4,0,1)],'e':[(2,5,0,0),(1,20,3,0),(1,20,6,0)]}[w]
for m,F,x,h in C: run((cleverly.__file__[5:15],'m,F,extra,weightless',m,F,x,h),cells(m,F,x,zero=h),R,1,msm=model)

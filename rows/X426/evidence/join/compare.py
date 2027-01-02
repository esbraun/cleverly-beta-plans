import collections,json,math
def read(f):
    return [r for line in open(f+'.jsonl') for r in json.loads(line)]
a,b=map(read,('driver','tmle'))
assert len(a)==len(b)==3840
def eq(x,y):
    return (math.isnan(x) and math.isnan(y)) or abs(x-y)<=1e-12
print('cell output lo_equal lo_moved hi_equal hi_moved off_lo_equal off_lo_moved off_hi_equal off_hi_moved')
for j in range(16):
    for k,key in enumerate('rr natural or ey0 ey1 ate'.split()):
        counts=[0]*4
        for i in range(40):
            n=(40*j+i)*6+k
            x,y=a[n],b[n]
            assert x[:3]==y[:3]==[j,i,k]
            for pos,c in enumerate((5,6,13,14)):
                if eq(x[c],y[c]):counts[pos]+=1
                else: print('MOVE',j,i,key,c,x[c],y[c],x[10],y[10],x[16:],y[16:])
        print(j,key,*(n for v in counts for n in (v,40-v)))
print('byte identical',open('driver.jsonl','rb').read()==open('tmle.jsonl','rb').read())

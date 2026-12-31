from common import *
def run():
    src=(first/"witness.py").read_text().split('    print(len(data)')[0]
    src=src.replace("1.000000001","heavy").replace("(117, 0)","counts").replace("range(39)","range(groups)")
    src+="    seen.append((n,float(est.node.node_variance),float(est.std_error),tuple(map(float,est.ci))))"
    for groups in (40,38,41,36,32):
        for i in (0,2,4,6,8,10,12,14,-2,-4):
            heavy=1.00000000046875+i*2**-52
            seen=[]
            exec(src,dict(heavy=heavy,groups=groups,counts=[0,1,5,17,50,81,117,200,300],seen=seen))
            if seen[0][1]>.01 and min(v[1] for v in seen)<.01:
                print(groups,heavy,seen)
                return
save("narrow",run)

from common import *
def run():
    src=(first/"witness.py").read_text().split('    print(len(data)')[0]
    src=src.replace("1.000000001","heavy").replace("117, 0","counts").replace("for n in ((counts)):","for n in counts:")
    src=src.replace("weight))","weight*scale))")
    src+="    seen.append((n,est.node.node_variance))"
    for scale in (1,17):
        for i in (0,6,10,12,14,16,18,20,24,28,-4):
            heavy=1.00000000046875+i*2**-52
            seen=[]
            exec(src,dict(heavy=heavy,scale=scale,counts=[0,1,5,17,50,81,117,200,300],seen=seen))
            print(scale,heavy,"wide at",[n for n,v in seen if v>.01],"narrow at",[n for n,v in seen if v<.01])
save("scan",run)

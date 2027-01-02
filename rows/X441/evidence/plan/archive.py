"""Store the numerical output as LF-delimited UTF-8, with 14 significant figures."""
import numpy as np
from pathlib import Path
root=Path(__file__).parent
for name in sorted(set(p.stem.split('-')[0] for p in root.glob('*.npz'))):
    chunks=sorted(root.glob(name+'-*.npz'),key=lambda p:int(p.stem.split('-')[1]))
    for i in range(0,len(chunks),3):
        dest=root/(name+'-'+chunks[i].stem.split('-')[1]+'.csv')
        with dest.open('w') as f:
            f.write('index,output,truth,psi,condition,empty,lo,hi,Alo,Ahi,Blo,Bhi,Clo,Chi,Dlo,Dhi,Elo,Ehi\n')
            for p in chunks[i:i+3]:
                x=np.load(p)['a']
                for j,a in enumerate(x):
                    for k,row in enumerate(a):
                        f.write(f'{int(p.stem.split("-")[1])+j},{k},'+','.join(format(v,'.14g') for v in row)+'\n')
        assert dest.stat().st_size<1000000

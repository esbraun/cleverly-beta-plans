"""Only cap draw counts, redirect checkpoints and record active guard calls."""
import sys, tempfile, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
if len(sys.argv)==1:
    out=Path(tempfile.mkdtemp(dir='tmp')).name
    def launch(part):
        subprocess.run([sys.executable,here/'run.py','tmle','sample'+part,'-u',here/'sample.py',part,out],check=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(launch,['0','1']))
    launch('gates')
else:
    folder=Path('../tmp')/sys.argv[2]
    if sys.argv[1]=='gates':
        file=here.parents[1]/'probes/fourth/replay_gates.py'
        s=file.read_text().replace('g.replicates if g.scale=="log_ratio" else ','')
        s=s.replace('; draw 977 dropped",R["paired_crr_dr_4k",977][1]["reduced"]','"')
        sys.argv=[str(file),str(folder/'refits'),'200','gates']
    else:
        file=here.parent/'build/replay.py'
        s=file.read_text().replace("Path('../scratch')",repr(folder).replace("WindowsPath","Path"))
        s=s.replace("f'../scratch/refits.{part}'","folder.parent/f'refits.{part}'")
        s=s.replace('g.replicates if g.scale=="log_ratio" else min(1000,g.replicates)','min(200,g.replicates)')
        s=s.replace('==19200','==100*len(sa.GROUPS)')
        from cleverly.inference import _projection_leverage as L
        original=L._guard_fraction
        counts=[0,0]
        def fraction(*args):
            a=original(*args)
            counts[0]+=1
            if a!=1:
                counts[1]+=1
                print('active',key,a)
            return a
        L._guard_fraction=fraction
    exec(compile(s,str(file),'exec'))
    if 'counts' in globals():print('guard calls, active',counts)

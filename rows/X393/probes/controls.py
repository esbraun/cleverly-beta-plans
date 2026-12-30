"""D2. The SE under limited controls against the default fit's, on two source trees. Usage: controls.py out first last"""
from screen import *
LIMITED=[dict(step_bound=.002,max_iter=1),dict(step_bound=.05,max_iter=100,stopping='sample_size'),
         dict(step_bound=.05,max_iter=100,stopping='scaled_var'),dict(step_bound=.02,step_search=False,iterate='best',max_iter=30),
         dict(targeting='one_step',stopping='scaled_var'),dict(tol=1e-2,targeting='one_step')]
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            for cell in ('p-J','p-R','l2-J','l2-R'):
                for o in [{}]+LIMITED:
                    if 'targeting' in o and cell.startswith('l2'): continue
                    print(json.dumps(record(cell,seed,0,**o)),file=f,flush=True)

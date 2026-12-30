"""D5. A fixed prediction interval that no root lies in. Usage: pinned.py out first last"""
from screen import *
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            for cell in ('p-J','p-R','l2-J','l2-R'):
                for rare in (1,2):
                    key='alpha' ; print(json.dumps(record(cell,seed,rare,**{key:.99})),file=f,flush=True)

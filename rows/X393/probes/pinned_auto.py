"""After D5: the same fits with the default prediction interval. Usage: pinned_auto.py out first last"""
from screen import *
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            for cell in ('p-J','p-R','l2-J','l2-R'):
                for rare in (1,2): print(json.dumps(record(cell,seed,rare)),file=f,flush=True)

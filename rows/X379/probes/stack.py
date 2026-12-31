from visible import run
from retry import install,rescues
for stack in (False,True):
    install(stack)
    for c,s in [(-4,.1),(-7,.1),(-9,.1)]:
        for opts in [{},dict(cross_fit=True,n_folds=5,repeats=2)]:
            rescues.clear()
            print(stack,c,opts,run(c,s,0,**opts),len(rescues))

exec(open("scratch/mixed.py").read().split("for seed")[0])
def force(x):
    settle(x)
    x.step_size=.001
settle_original=settle
mod.unsettled=test
seed=393
exec(open("scratch/mixed.py").read().split("for seed in range(393,398):")[1].split("    mod.settle,")[0].replace("\n    ","\n"))
mod.settle=force
print(run(.05,"scaled_var"))

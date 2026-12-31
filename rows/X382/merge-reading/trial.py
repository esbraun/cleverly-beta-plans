from pathlib import Path
source=Path('scratch/witness.py').read_text()
exec(source.split('rows = []')[0])
original=sequential._iterated_mass
def rescale(fit,step):
    order,mass=original(fit,step)
    if order is not None:
        order=order*(np.count_nonzero(fit.obs_weights)/len(fit.obs_weights))
    return order,mass
sequential._iterated_mass=rescale
exec('rows = []'+source.split('rows = []')[1])

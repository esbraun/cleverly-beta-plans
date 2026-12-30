from common import *
import importlib
exec(open('scratch/mutate.py').read().split('class Bomb')[0])
mod=importlib.import_module('cleverly.inference.bootstrap')
mod._run_draws=edit(mod._run_draws,'if not successes:\n            cause +=', '''other = n_failed - n_weightless - n_unidentified
        if n_weightless and other:
            cause += f"; {other} failed for other reasons"
        if not successes:
            cause +=''')
exec(open('scratch/cause.py').read())
exec(open('scratch/mixed.py').read().replace('[(TMLE,0),(TMLE,1),(TMLE,2),(Fail,2),(Fail,30)]','[(Fail,2),(Fail,30)]'))

"""minor probes: narwhals frame evaluation, set/tuple ctor crash through a fit"""
import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,'/home/user/cleverly-tmle')
import tests.unit.test_settings_ownership as S; globals().update(vars(S))
class Pairs(tuple):
    def __new__(cls,a,b): return super().__new__(cls,(a,b))
class Tagged(TMLE):
    def __init__(self,*a,tag=None,**k): super().__init__(*a,**k); self.tag=tag
def t(n,f):
    try: print(n,'->',f())
    except BaseException as e: print(n,'!!',type(e).__name__,str(e)[:120])
for tag in (Pairs(1,[2]),):
    t('new',lambda:_numbers(Tagged(estimands=("ate",),tag=tag,**_point_settings()).fit(FRAME,**ROLES).single()))
from cleverly.data import *
def ex():
    regs={"always":Pairs([1],1),"never":[0,0]}
    return LTMLE(regs,**_panel_settings()).fit(PANEL,**NODES)
t('tuple of arrays regimen',ex)
class Meta(Ridge): pass

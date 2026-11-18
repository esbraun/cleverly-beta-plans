import sys
import pytest
from tests.unit import test_classifier_policy_steps as t

class MP:
    def __init__(self): self._undo=[]
    def setattr(self, obj, name, value):
        self._undo.append((obj, name, getattr(obj, name))); setattr(obj, name, value)
    def undo(self):
        for obj, name, v in reversed(self._undo): setattr(obj, name, v)
        self._undo=[]

print("shipped", [tuple(round(v,3) for v in t._held_out_maximum(d)) for d in range(10)])
mp = MP(); t._observed_range_bounds(mp)
print("mutated", [tuple(round(v,3) for v in t._held_out_maximum(d)) for d in range(10)])
mp.undo()

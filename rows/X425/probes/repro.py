"""Run with the X399 rev 4 prototype and its review imports."""
import cleverly
from screen import trial, pd

print(cleverly.__file__)
print(pd.DataFrame(trial('few',0,None)).to_string())

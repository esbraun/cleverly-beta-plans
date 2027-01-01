"""Check the law count without computing any draws."""
from pathlib import Path

import cleverly
from tests.studies.caution_counts import KINDS,RARE

print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()).as_posix())
print({name:len(laws) for name,laws in KINDS.items()})
print("R6491 and R8641 share parameters",RARE["R6491"]==RARE["R8641"])

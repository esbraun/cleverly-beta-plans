"""Print the X46 run key's versions and its 12-character digest."""
import json
from tests.canonical.longitudinal_repeated_crossfit import part
from tests.canonical.regenerate import digest, python_versions
import cleverly
directory, key = part.scratch()
print(json.dumps({"cleverly": cleverly.__file__, "versions": python_versions(), "head": key["git"], "scratch": str(directory), "digest": digest(key)[:12]}, indent=1))

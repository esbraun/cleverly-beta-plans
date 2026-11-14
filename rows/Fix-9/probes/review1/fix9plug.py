"""pytest plugin: apply the Fix-9 scratch patch (env FIX9_GRID / FIX9_REPR) before tests import."""
import os, sys
sys.path.insert(0, "/tmp/claude-0/fix9-review")
import patch
patch.apply()

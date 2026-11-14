import json, sys
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws
law = sys.argv[1]
print(json.dumps({law: laws.truth(law)}))

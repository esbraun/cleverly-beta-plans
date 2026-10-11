import json, sys, time
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
from tests.studies import oat_per_arm_laws as laws
draws = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000
for law in (laws.BINARY_ACTIVE, laws.THREE_ARM_ACTIVE):
    t = time.time()
    numbers = laws.design_numbers(law, draws, 20261006)
    print(law.name, round(time.time() - t, 1), "s")
    print(json.dumps(numbers, indent=None))

import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, sys.argv[1])
from tests.studies import evalue_limit_coverage as st
frame, _ = st.draw_scenario("E3", 2000, 0)
res = st.fit("E3", frame)
print("E3 reason:", res[st.STRATUM_RATIOS[0]].support.reason[:220])
frame, _ = st.draw_scenario("E4", 2000, 0)
for k, e in st.estimates("E4", frame).items():
    print("E4", k, "estimate", e.support.label, e.support.reason[:200])

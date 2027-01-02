from tests.unit.test_hidden_flag import _median, _two
from tests.unit.test_correlated_contrast_interval import _pair
from dataclasses import replace
high,low=_two(1.347),_two(1.2175)
single=replace(high,components=_pair().components)
for e in (high,_median(high,high),_median(low,high),_median(single,single)):
 print(e._added,e._split_added,e._inherited_flag,e.assumptions)

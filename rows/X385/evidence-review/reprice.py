import sys,runpy,warnings
warnings.filterwarnings("ignore")
for law,n in [('q.1_p.05_o.2',400),('q.02_p.1_o.2',1000),('q.02_p.005_o.4',1000)]:
    sys.argv=['price',law,'ltmle',str(n),'51800','800']
    runpy.run_module('price',run_name='__main__')

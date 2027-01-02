import ast,sys
for root in sys.argv[1:]:
    tree=ast.parse(open(root+'/src/cleverly/inference/results.py').read())
    for n in ast.walk(tree):
        if isinstance(n,ast.FunctionDef) and n.name=='level_difference':
            print(root,n.lineno,n.end_lineno,n.end_lineno-n.lineno+1,sum(isinstance(x,(ast.If,ast.For)) for x in ast.walk(n)))

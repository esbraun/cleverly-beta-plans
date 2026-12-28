exec(open('/tmp/rev/p2.py').read().split("t('object array hazard")[0].replace("t('dict","#").replace("t('__sk","#"))
import cleverly.learners._settled as Z, copy
o=Z._thawed
def th(part,memo,seen):
    if type(part) is dict and id(part) not in seen:
        seen.add(id(part)); return {k:th(v,memo,seen) for k,v in part.items()}
    return o(part,memo,seen)
Z._thawed=th
t('dict fixed',dictfrozen)
def t_nested_exact():
    from sklearn.model_selection import GridSearchCV
    m=LinearRegression().fit(X,FRAME.Y); fz=FrozenEstimator(m)
    return Z.own_copy(ByName({'g':fz}),{}).members['g'] is fz
t('shared after fix',t_nested_exact)

"""Own mutations, each applied to a private copy of src; prints the tests that catch it."""
import subprocess,shutil,sys,os
R=os.getcwd()
M={'prefix-unscaled':('longitudinal/blip.py','features = phi / lengths','features = phi'),
 'restore-off':('longitudinal/blip.py','means=stage.means * factors,','means=stage.means,'),
 'curvature-unscaled':('msm.py','        metric = jacobian / divisor\n        gram = gram / divisor\n','        metric = jacobian\n'),
 'alpha-wrong-weight':('longitudinal/blip.py','[regress(scaled.T @ phi / n, scaled, values.raw[:, reference]) for values in slots]','[regress(gram, scaled, values.raw[:, reference]) for values in slots]'),
 'effect-no-refine':('effect_modification.py','            _refine_projection(gram, beta, lambda b: weighted.T @ (tau - phi @ b) / mass)\n',''),
 'effect-refine-unweighted':('effect_modification.py','lambda b: weighted.T @ (tau - phi @ b) / mass','lambda b: phi.T @ (tau - phi @ b) / mass'),
 'blip-no-refine':('longitudinal/blip.py','        _refine_projection(matrix, coef, lambda b: weighted.T @ (target - phi @ b) / n)\n',''),
 'zero-unweighted':('validation/refute.py','weighted = design / d * np.sqrt(measure)[..., None]','weighted = design / d'),
 'loose-cut':('msm.py','return bool(np.isfinite(rcond) and rcond >= _MIN_RCOND)','return bool(np.isfinite(rcond) and rcond >= _MIN_RCOND * 1e-4)')}
k=sys.argv[1]; f,a,b=M[k]; d=f'/tmp/mut-x388/{k}'; shutil.rmtree(d,ignore_errors=True); os.makedirs(d+'/tests')
shutil.copytree(R+'/src',d+'/src'); 
for x in('pyproject.toml','CLAUDE.md','README.md'): shutil.copy(R+'/'+x,d)
subprocess.run(f"cd {R} && tar c --exclude=canonical tests | tar x -C {d}",shell=True); os.symlink(R+'/tests/canonical',d+'/tests/canonical'); os.symlink(R+'/docs',d+'/docs')
p=f'{d}/src/cleverly/{f}'; s=open(p).read(); assert s.count(a)==1,(k,s.count(a)); open(p,'w').write(s.replace(a,b))
e=dict(os.environ,PYTHONPATH=f'{d}/src:{d}')
o=subprocess.run(['python','-m','pytest','-q','-p','no:cacheprovider',*(sys.argv[2:] or ['tests/unit/test_projection_units.py','tests/unit/test_longitudinal_projection_units.py'])],cwd=d,env=e,capture_output=True,text=True).stdout
print('==',k,[l[7:110] for l in o.splitlines() if l.startswith('FAILED')][:4],o.splitlines()[-1],flush=True); shutil.rmtree(d)

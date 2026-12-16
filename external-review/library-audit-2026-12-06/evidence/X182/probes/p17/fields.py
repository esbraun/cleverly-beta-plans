from dataclasses import fields
from cleverly import ModelSpec, CrossFitting, Targeting, Inference, Runtime
for c in (ModelSpec, CrossFitting, Targeting, Inference, Runtime):
    print(c.__name__, [(f.name, f.default) for f in fields(c) if f.default is not f.default.__class__ ][:40] if False else [f.name for f in fields(c)])

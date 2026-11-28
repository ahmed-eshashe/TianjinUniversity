"""Linear target interpolation only; actuator/solver/physics parameters unchanged."""
import numpy as np

def interpolate(start,goal,substep,stride):
 assert stride>=1 and 0<=substep<stride
 a=np.asarray(start,dtype=float);b=np.asarray(goal,dtype=float);assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
 return a+(b-a)*((substep+1)/stride)

"""Separating-plane certificate for palm contact under the unchanged exact retention guard.
No native simulation, scene edits, or assumptions about finger control are required.
"""
import json,numpy as np
from scipy.optimize import minimize
from cooked_model import Model,R
m=Model();run=R.parent/'ring-support-stability-2026-11-22/closer_ring_repeat_54';ref=json.loads((run/'transfer_reference.json').read_text());A=np.array(ref['hand_from_knife']);gp=np.array(ref['fixed_grip_point_in_knife']);g=A[:3,:3]@gp+A[:3,3];handle=np.concatenate(m.handle);palm=np.concatenate(m.shapes['right_rh_hand_base_link']);v=(handle-gp)@A[:3,:3].T;vn=np.linalg.norm(v,axis=1);theta=.261799;translation=.01;ct=np.cos(theta);st=np.sin(theta)
def support(n,angle=theta,shift=translation):
 a=v@n;b=np.sqrt(np.maximum(0,vn*vn-a*a));s=np.where(a>=vn*np.cos(angle),vn,a*np.cos(angle)+b*np.sin(angle));return float(n@g+max(s)+shift)
def gap(z,angle=theta,shift=translation):
 n=z/np.linalg.norm(z);return float(min(palm@n)-support(n,angle,shift))
starts=[np.eye(3)[i]*sign for i in range(3) for sign in [-1,1]];rng=np.random.default_rng(20261122);starts.extend(rng.normal(size=(40,3)));solutions=[]
for n in starts:
 n=np.array(n)/np.linalg.norm(n);res=minimize(lambda z:-gap(z),n,method='SLSQP',constraints=[dict(type='eq',fun=lambda z:z@z-1)],options=dict(maxiter=200,ftol=1e-12));solutions.append((gap(res.x),res.x/np.linalg.norm(res.x)))
best,n=max(solutions,key=lambda z:z[0]);margin=1e-6
# The certificate needs only the returned normal and vertex data, not optimisation convergence/global optimality.
report=dict(scope='Optimistic envelope of all handle positions permitted by the exact original fixed-grip-point translation and relative-rotation guard. Ignores all finger, arm, collision and force restrictions; positive separation therefore rules out contact even before requiring support.',reference=str(run/'transfer_reference.json'),physical_state_unchanged=True,rotation_limit_rad=theta,grip_point_displacement_limit_m=translation,reference_grip_point_in_hand_m=g.tolist(),separating_normal_in_hand=n.tolist(),minimum_palm_projection_m=float(min(palm@n)),maximum_reachable_handle_projection_m=support(n),certified_plane_gap_m=best,conservative_numeric_margin_m=margin,certified_positive_separation=bool(best>margin),lower_bound_with_margin_m=max(0,best-margin),palm_hull_count=len(m.shapes['right_rh_hand_base_link']),handle_hull_count=len(m.handle),palm_vertices=palm.tolist(),handle_vectors_about_reference_grip_in_hand=v.tolist(),derivation='For unit n and v=R_ref(h-gp), max over rotations within theta of n dot Dv equals ||v|| if n dot v >= ||v|| cos(theta), otherwise (n dot v) cos(theta)+sqrt(||v||^2-(n dot v)^2) sin(theta). Add n dot g_ref + translation_limit. Max across handle vertices; subtract from min palm-vertex projection. A positive gap separates every admissible handle pose from every palm point.',optimisation_starts=len(starts),training=False)
(R/'palm_reachability_certificate.json').write_text(json.dumps(report,indent=2));print({k:v for k,v in report.items() if k not in ['palm_vertices','handle_vectors_about_reference_grip_in_hand','derivation']})

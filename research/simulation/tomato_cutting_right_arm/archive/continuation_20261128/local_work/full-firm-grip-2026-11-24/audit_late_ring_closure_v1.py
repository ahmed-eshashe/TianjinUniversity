from recruitment_screen import *
from scipy.optimize import brentq
from fast_full_geometry import GeometryCache
from subset_entry_force_check_v1 import check
source=json.loads((P/'subset_measured_full_path_v1_preflight.json').read_text());assert source['passed'];c=dict(source['samples'][-1]['candidate']);q=np.array(c['joint_rad']);R=np.array(c['hand_rotation_in_knife']);t=np.array(c['hand_root_in_knife_m']);K=np.array(c['cutting_pose']);arm=np.array(c['arm_q']);g=GeometryCache();roots=[]
def err(x):
 z=q.copy();z[4]=x;return digit_gap(R,t,z,'ring')[0]-.00005
grid=np.linspace(q[4],min(caps[4],1.45),160);values=[err(x) for x in grid]
for a,b,fa,fb in zip(grid,grid[1:],values,values[1:]):
 if fa*fb<0:roots.append(brentq(err,a,b,xtol=1e-11))
rows=[];final=None
for root in roots:
 end=q.copy();end[4]=root;cand=dict(c,joint_rad=end.tolist());forces=check(cand);f=forces[0];samples=[]
 if f['feasible']:
  command=np.array(f['command']);target=max(root,command[4]);other=np.array(source['samples'][-1]['force']['command']);other[4]=q[4]
  for x in np.linspace(q[4],target,101):
   z=other.copy();z[4]=x;a=g.check(arm,z,K);samples.append(dict(ring_rad=float(x),passed=bool(not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002),geometry=a))
 ok=bool(f['feasible'] and samples and all(x['passed'] for x in samples));rows.append(dict(root_rad=root,passed=ok,force=forces,samples=samples,candidate=cand))
 if ok:final=cand;break
r=dict(passed=final is not None,roots=roots,candidates=rows,scope='Offline ring wrap after planned palm seating. Requires native four-finger/palm support first; no contact release or native qualification.');(P/'late_ring_closure_v1_audit.json').write_text(json.dumps(r,indent=2));print('LATE_RING',r['passed'])

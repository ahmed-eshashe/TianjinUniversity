"""Offline smooth wider orientation changes; no native execution."""
from friction_board_force_schedule import *
from palm_planner import interpolated
from polish_contacts_extended import polish
from scipy.spatial.transform import Rotation
def bump(i,a,b,c,d):return min(float(np.clip((i-a)/(b-a),0,1)),float(np.clip((d-i)/(d-c),0,1)))
old=json.loads((P.parent/'palm-force-clearance-2026-11-22/repaired_sampled_route.json').read_text())['samples'];nodes=[]
for i,node in enumerate(old):
 c=dict(node['candidate']);ka=-.5*float(np.clip((20-i)/12,0,1));ha=.5*min(float(np.clip((i-80)/5,0,1)),float(np.clip((100-i)/6,0,1)));ha+=-.25*bump(i,2,4,6,7)+.1*bump(i,17,19,31,34);K=np.array(c['cutting_pose']);K[:3,:3]=Rotation.from_euler('x',ka,degrees=True).as_matrix()@K[:3,:3];K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c['cutting_pose']=K.tolist();c['hand_rotation_in_knife']=(Rotation.from_euler('x',ha,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();by=.1*bump(i,94,95,97,98)-.1*bump(i,100,101,102,103)+.1*bump(i,104,105,106,107)
 if by:c['hand_rotation_in_knife']=(Rotation.from_euler('y',by,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist()
 c,_=polish(c);nodes.append(c)
rows=[];desired=[0,2.4,1.4,1.3,.55,0]
for i,c in enumerate(nodes):
 for f in ([1.] if i==0 else [.25,.5,.75,1.]):
  x=c if i==0 else interpolated(nodes[i-1],c,f);x,roots=polish(x)
  try:r=solve(x,desired)
  except (ValueError,AssertionError) as e:r=dict(feasible=False,reason=str(e))
  if r['feasible']:desired=r['part_normal_N']
  rows.append(dict(index=i,fraction=f,candidate=x,allocation=r));print(i,f,r['feasible'],flush=True)
 (P/'plateau_v4_force_route_partial.json').write_text(json.dumps(dict(samples=rows,scope='Force-allocation screening only; geometry and native qualification pending'),indent=2))
(P/'plateau_v4_force_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['allocation']['feasible'] for x in rows),scope='Force-allocation screening only; full geometry and native qualification pending'),indent=2))

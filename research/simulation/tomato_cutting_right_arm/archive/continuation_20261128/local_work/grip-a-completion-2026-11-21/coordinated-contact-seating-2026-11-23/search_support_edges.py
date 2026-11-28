from contact_control import *
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from fast_extended_contact_target import fast_checked
from ring_loading_force_targets import solve
source=json.loads((P/'margin_route_v4_nodes.json').read_text())['samples'];shapes=m.handle+m.blade;verts=np.concatenate(shapes);edges=set();offset=0
for v in shapes:
 for tri in ConvexHull(v).simplices:
  for a,b in [(tri[0],tri[1]),(tri[1],tri[2]),(tri[2],tri[0])]:edges.add(tuple(sorted((int(a)+offset,int(b)+offset))))
 offset+=len(v)
results=[];seed0=json.loads((P/'native_force_response_17/palm_live_route.json').read_text())['samples'][0]['audit']['arm_q']
for i in [16,35,65,85,200,345,390,500,663]:
 original=source[i];c0=original.get('candidate',original);K=np.array(c0['cutting_pose']);world=verts@K[:3,:3].T+K[:3,3];low=int(np.argmin(world[:,2]));alternatives=[]
 for a,b in edges:
  if low not in [a,b]:continue
  e=K[:3,:3]@(verts[b]-verts[a]);e/=np.linalg.norm(e);flat=e.copy();flat[2]=0.
  if np.linalg.norm(flat)<1e-10:continue
  flat/=np.linalg.norm(flat);axis=np.cross(e,flat);angle=float(np.arctan2(np.linalg.norm(axis),e@flat))
  if angle>np.deg2rad(10):continue
  pose=K.copy();pose[:3,:3]=Rotation.from_rotvec(axis/max(np.linalg.norm(axis),1e-15)*angle).as_matrix()@K[:3,:3];pose[2,3]=-min((verts@pose[:3,:3].T)[:,2]);w=verts@pose[:3,:3].T+pose[:3,3]
  if np.max(abs(w[[a,b],2]-w[:,2].min()))>1e-7:continue
  alternatives.append((angle,(a,b),pose))
 attempted=[]
 for angle,edge,pose in sorted(alternatives,key=lambda x:x[0]):
  c=dict(c0,cutting_pose=pose.tolist());force=solve(c,[0,.8,.8,.8,.8,0],[.6,.6,.6],.75);check=fast_checked(c,original.get('audit',{}).get('arm_q',seed0)) if force['feasible'] else None;passed=bool(force['feasible'] and check['passed']);r=dict(edge=edge,correction_deg=float(np.rad2deg(angle)),allocation=force,geometry=check,candidate=c,passed=passed);attempted.append(r)
  if passed:break
 results.append(dict(index=i,passed=any(r['passed'] for r in attempted),candidates=len(alternatives),attempted=attempted));print(i,len(alternatives),len(attempted),results[-1]['passed'],flush=True)
(P/'support_edge_search.json').write_text(json.dumps(dict(samples=results,scope='Offline actual convex support-edge orientation search; same force/command bounds. No native execution. Anchors are not a validated path.'),indent=2))

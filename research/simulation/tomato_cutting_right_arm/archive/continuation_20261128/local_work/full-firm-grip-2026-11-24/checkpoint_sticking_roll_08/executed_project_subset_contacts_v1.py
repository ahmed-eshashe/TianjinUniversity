"""Measured-pose, distal-contact projection for the audited five-finger route."""
from recruitment_screen import *
from scipy.optimize import brentq
names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+d+'_mcp_pitch' for d in ['index','middle','ring','pinky']]
upper=np.array([m.hand.kin.limits[n][1] for n in names]);upper[1]=.315;upper[2:4]=1.45;upper=np.minimum(upper,caps)
parts=['thumb','index','middle','ring','pinky']
def project(state,actor_ids,seed=None):
 K=mat(state['knife_pose']);H=mat(state['hand_pose']);X=np.linalg.inv(K)@H;R=X[:3,:3];t=X[:3,3];actual=np.array(state['q'])[actor_ids[7:]];q=actual.copy() if seed is None else np.array(seed).copy();q[0]=actual[0];records=[]
 for j,digit in [(1,"thumb"),(2,"index"),(3,"middle"),(5,"pinky")]:
  body='right_rh_'+digit+'_distal'
  def err(v):
   z=q.copy();z[j]=v;T=m.hand.transforms(z)[body];vs=[(h@T[:3,:3].T+T[:3,3])@R.T+t for h in m.shapes[body]];d=min(convex_distance(v,h)['distance_m'] for v in vs for h in m.handle);ov=max(overlap_radius(v,h) for v in vs for h in m.handle) if d<1e-8 else 0.;return d-2*ov-.00005
  start=float(np.clip(q[j],1e-6,upper[j]-1e-6));x=start
  for _ in range(6):
   e=err(x)
   if abs(e)<1e-7:break
   dx=1e-5;der=(err(min(x+dx,upper[j]-1e-6))-err(max(x-dx,1e-6)))/(min(x+dx,upper[j]-1e-6)-max(x-dx,1e-6))
   if abs(der)<1e-5:break
   nx=float(np.clip(x-np.clip(e/der,-.005,.005),1e-6,upper[j]-1e-6))
   if abs(nx-x)<1e-10:break
   x=nx
  if abs(err(x))>5e-6:
   roots=[]
   for radius in [.02,.04,.08]:
    grid=np.unique(np.clip(start+np.linspace(-radius,radius,17),1e-6,upper[j]-1e-6));es=[err(v) for v in grid]
    for a,b,fa,fb in zip(grid,grid[1:],es,es[1:]):
     if fa*fb<0:roots.append(brentq(err,a,b,xtol=1e-11))
    if roots:break
   assert roots,'No measured contact root for '+digit;x=min(roots,key=lambda z:abs(z-start))
  q[j]=x;der=(err(min(x+1e-5,upper[j]-1e-6))-err(max(x-1e-5,1e-6)))/2e-5;records.append(dict(part=digit,residual_m=float(err(x)),closing_sign=int(-np.sign(der)),joint_delta_rad=float(x-start)))
 return dict(passed=all(abs(r['residual_m'])<5e-6 for r in records),joint_rad=q.tolist(),records=records,cutting_pose=K.tolist(),hand_rotation_in_knife=R.tolist(),hand_root_in_knife_m=t.tolist())
if __name__=='__main__':
 n=P/'native_inward_01';result=json.loads((n/'inward_result.json').read_text());rows=result['samples'];audit=[]
 for i in sorted(set(np.linspace(0,len(rows)-1,9).astype(int))):
  r=project(rows[i],ids);r['source_index']=int(i);r['path_mm']=rows[i]['path_mm'];audit.append(r);print(i,r['passed'],[x['joint_delta_rad'] for x in r['records']],flush=True)
 (P/'measured_projection_inward01_audit.json').write_text(json.dumps(dict(passed=all(x['passed'] for x in audit),samples=audit),indent=2))

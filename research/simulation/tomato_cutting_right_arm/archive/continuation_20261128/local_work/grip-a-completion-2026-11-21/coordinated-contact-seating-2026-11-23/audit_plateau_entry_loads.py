from contact_control import *
from clearance_cache import ClearanceCache
from preload_geometry import PreloadGeometry
source=json.loads((P/'plateau_entry_audit.json').read_text());assert source['passed'];bias=np.array(json.loads((P/'native_fast_tracked_staged_04/hybrid_handover.json').read_text())['initial_bias']);rows=[];checker=ClearanceCache()
for i,(node,allocation) in enumerate(zip(source['dense']['samples'],source['allocations'])):
 c=node['candidate'];checks=[]
 for f in np.linspace(0,1,5):
  cmd=np.array(c['joint_rad'])+(1-f)*bias+f*np.array(allocation['preload_rad']);cmd[5]=np.clip(cmd[5],limits[5,0]+1e-5,limits[5,1]-1e-5);r=checker.check(c,cmd);r['passed']=bool(r['passed'] and cmd[1]<=.315);checks.append(r)
 K=np.array(c['cutting_pose']);rel=np.eye(4);rel[:3,:3]=c['hand_rotation_in_knife'];rel[:3,3]=c['hand_root_in_knife_m'];virtual=dict(relative_tool=np.linalg.inv(rel).tolist(),knife_pose=np.r_[K[:3,3],__import__('scipy').spatial.transform.Rotation.from_matrix(K[:3,:3]).as_quat()].tolist());ring=PreloadGeometry().check(virtual,c['joint_rad'],float(c['joint_rad'][4])-.028,0.);r=dict(index=i,loaded=checks,ring=ring,passed=bool(all(x['passed'] for x in checks) and ring['passed']));rows.append(r);print(i,r['passed'],flush=True)
(P/'plateau_entry_loads_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline loaded entry checks; no native execution'),indent=2))

from controller_force_allocation import *
from polish_contacts_extended import polish
from palm_planner import validate
from clearance_cache import ClearanceCache
from scipy.spatial.transform import Rotation
source=json.loads((P/'plateau_v7_sampled_route_audit.json').read_text());checker=ClearanceCache();desired=[0,1.37,.78,.6,.55,0];rows=[]
def bump(t,a,b,c,d):return min(float(np.clip((t-a)/(b-a),0,1)),float(np.clip((d-t)/(d-c),0,1)))
for i,node in enumerate(source['samples']):
 t=0 if i==0 else node['index']-1+node['fraction'];angle=-.5*bump(t,4,5.25,6.5,8);c=dict(node['candidate'])
 if angle:c['hand_rotation_in_knife']=(Rotation.from_euler('y',angle,degrees=True).as_matrix()@np.array(c['hand_rotation_in_knife'])).tolist();c,_=polish(c);g=validate(c,node['geometry']['audit']['arm_q'])
 else:g=node['geometry']
 assert c==g['candidate']
 try:a=solve(c,desired)
 except ValueError as e:a=dict(feasible=False,reason=str(e))
 loaded=None;cap=False
 if a['feasible']:
  desired=a['part_normal_N'];cmd=np.array(c['joint_rad'])+a['preload_rad'];loaded=checker.check(c,cmd);cap=bool(cmd[1]<=.315+1e-9 and np.all(cmd[2:4]<=1.45+1e-9))
 r=dict(source_sample=i,index=node['index'],fraction=node['fraction'],candidate=c,geometry=g,allocation=a,allocated_loaded_check=loaded,controller_caps_ok=cap,additional_hand_y_deg=angle,passed=bool(g['passed'] and a['feasible'] and loaded and loaded['passed'] and cap));rows.append(r);print(i,r['passed'],flush=True)
(P/'plateau_v8_sampled_route_audit.json').write_text(json.dumps(dict(samples=rows,passed=all(x['passed'] for x in rows),scope='Offline sampled geometry, static support and actual controller command caps. No clipping of allocated commands. No native qualification.'),indent=2))

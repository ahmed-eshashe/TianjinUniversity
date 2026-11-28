from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'level-wrist-opening-2026-11-22'))
from search_level import start_candidate,mat
sys.path.insert(0,str(P.parent/'palm-force-clearance-2026-11-22'))
from search import refit,validate
from preload_geometry import PreloadGeometry
from scipy.spatial.transform import Rotation
SPECS=[('x_plus',0,.0001,0.),('x_minus',0,-.0001,0.),('y_plus',1,.0001,0.),('y_minus',1,-.0001,0.),('ring_plus',0,0.,.001),('ring_minus',0,0.,-.001)]
def plan(state,ids,board_top,callback=None):
 base=refit(start_candidate(state,ids));seed=np.array(state['q'])[ids[:7]];K=np.array(base['cutting_pose']);rel=np.eye(4);rel[:3,:3]=base['hand_rotation_in_knife'];rel[:3,3]=base['hand_root_in_knife_m'];H=K@rel;checks=[]
 for name,axis,shift,ring in [('hold',0,0.,0.)]+SPECS:
  nodes=[]
  for f in ([0.] if name=='hold' else [.5,1.]):
   hh=H.copy();hh[axis,3]+=f*shift;rr=np.linalg.inv(K)@hh;c=dict(base,hand_rotation_in_knife=rr[:3,:3].tolist(),hand_root_in_knife_m=rr[:3,3].tolist());c=refit(c);q=np.array(c['joint_rad']);q[4]+=f*ring;c=dict(c,joint_rad=q.tolist());r=validate(c,seed)
   virtual=dict(relative_tool=np.linalg.inv(rr).tolist(),knife_pose=np.r_[K[:3,3],Rotation.from_matrix(K[:3,:3]).as_quat()].tolist());preload=PreloadGeometry().check(virtual,c['joint_rad'],float(q[4])-.028,board_top);r.update(preload=preload,fraction=f);r['passed']=bool(r['passed'] and preload['passed']);nodes.append(r)
  row=dict(name=name,axis=axis,shift_m=shift,ring_delta_rad=ring,nodes=nodes,passed=all(n['passed'] for n in nodes));checks.append(row)
  if callback:callback(checks)
  print('PROBE_PLAN',name,row['passed'],flush=True)
 return dict(samples=checks,passed=all(x['passed'] for x in checks),scope='Geometric/static-force and preload screens; native pressure feedback remains decisive')
if __name__=='__main__':
 old=P.parent/'drift-controlled-opening-2026-11-23/native_contact_only_02';state=json.loads((old/'open_measured_start.json').read_text());ids=json.loads((old/'joint_names.json').read_text())['actor_indices'];result=plan(state,ids,0.,lambda rows:(P/'offline_progress.json').write_text(json.dumps(rows,indent=2)));(P/'offline_plan.json').write_text(json.dumps(result,indent=2))

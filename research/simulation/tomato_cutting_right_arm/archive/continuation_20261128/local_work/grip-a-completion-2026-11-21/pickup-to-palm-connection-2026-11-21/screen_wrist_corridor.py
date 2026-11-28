import json,numpy as np
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation,Slerp
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
m=Model();route=json.loads((R/'connection_route.json').read_text());saved=json.loads((R.parent.parent/'demonstration-pilot-run-2026-11-18/recording_pilot_medium_face0_00_on/result.json').read_text())['last'];K0=Rotation.from_quat(saved['knife_pose'][3:]).as_matrix();K1=np.array(route['target']['cutting_pose'])[:3,:3];rot=Slerp([0,1],Rotation.from_matrix([K0,K1]));names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in names]);rows=[]
for node in route['nodes']:
 if not node['geometry_gate']:continue
 b=build(m,node['candidate']);A,T,G,P,q=[b[k] for k in ['A','T','G','P','q']];hi=np.minimum(CAPS,STIFF*(limits[:,1]-q));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));cap=[8 if c['part'] in ['thumb','palm'] else 4 for c in b['contacts']];checks=[]
 for f in np.linspace(0,1,21):
  K=rot(f).as_matrix();g=K.T@np.array([0,0,-m.mass*9.81]);s=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[hi,-lo,cap,-np.array([0,.5,.5,.5,0,.5])],bounds=(0,None),method='highs');c=dict(wrist_fraction=float(f),feasible=bool(s.success))
  if s.success:c.update(part_load_N=(P@G@s.x).tolist(),hand_command=(q+T@s.x/STIFF).tolist())
  checks.append(c)
 rows.append(dict(shape_fraction=node['fraction'],checks=checks));print(node['fraction'],[round(x['wrist_fraction'],2) for x in checks if x['feasible']],flush=True)
(R/'wrist_corridor_audit.json').write_text(json.dumps(dict(scope='Finite static support screen across wrist orientations; unchanged physical gravity and limits. Not native proof.',rows=rows),indent=2))

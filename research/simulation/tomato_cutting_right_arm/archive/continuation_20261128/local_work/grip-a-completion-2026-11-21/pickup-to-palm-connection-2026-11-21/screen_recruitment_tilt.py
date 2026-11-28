import json,numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import linprog
from cooked_model import Model,R
from wrench_model import build,CAPS,STIFF
m=Model();rows=[];jn=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in ['index','middle','ring','pinky']];limits=np.array([m.hand.kin.limits[n] for n in jn])
for finger,file in [('ring','live_ring_reference_candidate.json'),('pinky','live_reference_candidate.json')]:
 p=json.loads((R/file).read_text());b=build(m,p);A,T,G,P,q=[b[k] for k in ['A','T','G','P','q']];K0=np.array(p['cutting_pose'])[:3,:3];hi=np.minimum(np.array([1.,.75,.15,.15,.3,.3]),STIFF*(limits[:,1]-q));hi[1]=min(hi[1],10*(.315-q[1]));lo=np.maximum(-CAPS,STIFF*(limits[:,0]-q));lo[1:4]=0.;caps=[8 if c['part'] in ['palm','thumb'] else 4 for c in b['contacts']]
 for roll in range(-45,46,5):
  for pitch in range(-15,16,5):
   K=K0@Rotation.from_euler('xz',[roll,pitch],degrees=True).as_matrix();g=K.T@np.array([0,0,-m.mass*9.81]);checks=[]
   for recruited in [False,True]:
    mins=np.array([0,.5,.5,.5,0,0]);mins[4 if finger=='ring' else 5]=.5 if recruited else 0.;s=linprog(np.ones(A.shape[1]),A_eq=A,b_eq=-np.r_[g,[0,0,0]],A_ub=np.r_[T,-T,G,-P@G],b_ub=np.r_[hi,-lo,caps,-mins],bounds=(0,None),method='highs');c=dict(recruited=recruited,feasible=bool(s.success))
    if s.success:c.update(part_load_N=(P@G@s.x).tolist(),torque_Nm=(T@s.x).tolist(),hand_command=(q+T@s.x/STIFF).tolist(),cost=float(s.fun))
    checks.append(c)
   if all(c['feasible'] for c in checks):rows.append(dict(finger=finger,roll_deg=roll,pitch_deg=pitch,angle_rad=float(Rotation.from_euler('xz',[roll,pitch],degrees=True).magnitude()),knife_rotation=K.tolist(),checks=checks))
rows.sort(key=lambda x:(x['angle_rad'],x['checks'][1]['cost']));(R/'recruitment_tilt_screen.json').write_text(json.dumps(dict(scope='Offline wrist-pose screen. World gravity and physical limits unchanged. Existing-support drive budgets constrained conservatively for screening; not a controller change or native proof.',candidates=rows),indent=2));print('Candidates',len(rows));print(json.dumps(rows[:3],indent=2))

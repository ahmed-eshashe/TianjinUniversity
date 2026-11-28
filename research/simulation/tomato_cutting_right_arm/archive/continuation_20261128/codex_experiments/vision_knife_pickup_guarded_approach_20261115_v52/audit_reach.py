import sys,json,numpy as np
from pathlib import Path
from pxr import Usd
R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from reach_kinematics import ArmKinematics,PALM_OFFSET
from plan_contact_seating import HandGeometry
W=Path(__file__).resolve().parent;E=W.parent;c=json.loads((W/'scene_config.json').read_text());s=Usd.Stage.Open(c['scene']);k=ArmKinematics(s);k.lower[3]=.04;h=HandGeometry(s);seed=np.array([1.61128962,.42462209,.13509156,1.77550912,3.10362625,.68817824,-.82174873]);rows=[]
paths=list((E/'vision_knife_pickup_known_qualification_20261115_v44/datasets/known_independent01').glob('*/visual_prediction.json'))
paths+=list((E/'vision_knife_pickup_contact_order_20261115_v42/datasets/contact_order_validation01').glob('*/visual_prediction.json'))
for p in paths:
 pred=json.loads(p.read_text());base=np.array(pred['base_hand_target_world']);variants=[]
 for n,mat in [(9,'tripod_visual_calibration_v03.json'),(10,'reachable_tripod_calibration_v01.json')]:
  row=json.loads((W/f'grasp_candidate_v{n:02d}.json').read_text());cal=json.loads((W/mat).read_text());T=base@np.array(cal['base_hand_to_pinch_hand'] if n==9 else cal['base_hand_to_alternative_hand']);links=h.transforms(row['pre_hand_joint_rad']);g=min((v@(T@links[name])[:3,:3].T+(T@links[name])[:3,3])[:,2].min() for name,(v,eq) in h.meshes.items());dz=max(0,.0015-g);T[2,3]+=dz
  residuals=[]
  for z in [0,.045,.08]:
   q,pe,re=k.solve(T[:3,3]+[0,0,z]+T[:3,:3]@PALM_OFFSET,T[:3,:3],seed);residuals.append(dict(z=z,position_m=pe,rotation_rad=re,q=q.tolist()))
  variants.append(dict(candidate=n,height_adjustment_m=dz,residuals=residuals))
 item=dict(case=str(p.parent),variants=variants);rows.append(item);print(p.parent.name,[(v['candidate'],round(v['height_adjustment_m']*1000,2),round(max(r['position_m'] for r in v['residuals'])*1000,2)) for v in variants],flush=True)
(W/'reports/reach_branch_audit.json').write_text(json.dumps(rows,indent=2))

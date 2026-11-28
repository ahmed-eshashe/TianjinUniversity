from pathlib import Path
import sys,json,hashlib,numpy as np
from scipy.spatial.transform import Rotation,Slerp
P=Path(__file__).resolve().parent;O=P.parent/'knife-orientation-feedback-2026-11-22';F=P.parent/'palm-force-clearance-2026-11-22';sys.path.insert(0,str(F))
from search import m,refit,validate
for mf in [O/'final_artifact_hashes.json',F/'final_artifact_hashes.json']:
 for f,h in json.loads(mf.read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
old=json.loads((F/'repaired_sampled_route.json').read_text())['samples'];state=json.loads((O/'orientation_prebridge_01/orientation_result.json').read_text())['last'];ids=json.loads((O/'orientation_prebridge_01/joint_names.json').read_text())['actor_indices'];live=json.loads((O/'VALIDATION_orientation_prebridge_01.json').read_text())['native_final_candidate'];seed=np.array(state['q'])[ids[:7]];base=old[0]['candidate'];rot_delta=np.array(live['hand_rotation_in_knife'])@np.array(base['hand_rotation_in_knife']).T;translation_delta=np.array(live['hand_root_in_knife_m'])-base['hand_root_in_knife_m'];kd=np.array(live['cutting_pose'])@np.linalg.inv(base['cutting_pose']);rows=json.loads((P/'adapted_prefix.json').read_text())['samples'][:-1];seed=rows[-1]['audit']['arm_q']
for i,node in enumerate(old[:17]):
 if i<8:continue
 weight=1-i/16;c=dict(node['candidate']);r=Slerp([0,1],Rotation.from_matrix([np.eye(3),rot_delta]))(weight).as_matrix();c['hand_rotation_in_knife']=(r@np.array(c['hand_rotation_in_knife'])).tolist();c['hand_root_in_knife_m']=(np.array(c['hand_root_in_knife_m'])+weight*translation_delta).tolist();c['joint_rad']=(np.array(c['joint_rad'])+weight*(np.array(live['joint_rad'])-base['joint_rad'])).tolist();T=np.eye(4);T[:3,:3]=Slerp([0,1],Rotation.from_matrix([np.eye(3),kd[:3,:3]]))(weight).as_matrix();T[:3,3]=weight*kd[:3,3];K=T@np.array(c['cutting_pose']);K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);c['cutting_pose']=K.tolist();c=refit(c);row=validate(c,seed)
 if not row['passed'] and not row['audit'].get('actual_hand_geometry_passed',True):
  from local_root_polish_v2 import refine
  corrected,detail=refine(c);new=validate(corrected,seed);new['root_refinement']=detail
  if new['passed']:row=new
 row.update(original_index=i,blend_weight=weight);rows.append(row);print(i,row['passed'],row['audit'].get('actual_palm_gap_m'),flush=True);(P/'adapted_prefix_v2.json').write_text(json.dumps(dict(samples=rows,complete=False,native_validated=False),indent=2))
 if not row['passed']:break
 seed=row['audit']['arm_q']
d=json.loads((P/'adapted_prefix_v2.json').read_text());d['complete']=len(rows)==17 and all(x['passed'] for x in rows);(P/'adapted_prefix_v2.json').write_text(json.dumps(d,indent=2))
if d['complete']:(P/'adapted_sampled_route.json').write_text(json.dumps(dict(samples=rows+old[17:],native_validated=False,executable=False,scope='Measured corrected grip blended into existing sampled path. First 17 samples newly checked; remaining samples unchanged. Inter-sample dynamics unqualified.'),indent=2))

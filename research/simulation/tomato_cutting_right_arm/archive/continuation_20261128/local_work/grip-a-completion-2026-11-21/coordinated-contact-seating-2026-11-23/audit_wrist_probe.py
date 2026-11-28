"""Offline command-resolution and clearance check; never executes simulation."""
from contact_control import *
from clearance_cache import ClearanceCache
from scipy.spatial.transform import Rotation
run=P/'native_opposition_entry_22';state=json.loads((run/'board_model_inputs.jsonl').read_text().splitlines()[-1])['state'];ids=json.loads((run/'joint_names.json').read_text())['actor_indices'];kin=m.hand.kin;arm=np.array(state['target_q'])[ids[:7]];hand=np.array(state['target_q'])[ids[7:]];base_ring=hand[4];qr=np.float32(base_ring-.0002);qr=np.nextafter(qr,np.float32(base_ring)) if base_ring-float(qr)>.0002 else qr;hand[4]=float(qr);assert 0<=base_ring-hand[4]<=.0002;assert hand[4]<=state['q'][ids[11]]+1e-8;H0=kin.transforms(arm)[kin.hand_path];actual=matrix(state['hand_pose']);K=matrix(state['knife_pose']);contacts=[x for x in state['contacts'] if x['part']=='ring' and x['force_N']>0];normal=sum(x['force_N']*np.array(x['normal']) for x in contacts);normal/=np.linalg.norm(normal);checker=ClearanceCache();samples=[]
for distance in [0.,.25e-6,1e-6,2e-6,5e-6,10e-6]:
 desired=H0.copy();desired[:3,3]+=distance*normal
 q,pe,re=kin.solve(desired[:3,3]+desired[:3,:3]@np.array([0,0,.065]),desired[:3,:3],arm)
 if distance==0:q=arm.copy()
 quantized=q.astype(np.float32).astype(float);H=kin.transforms(quantized)[kin.hand_path];delta=H@np.linalg.inv(H0);actual_new=delta@actual;audits=[];gaps={}
 for name,world in [('command',H),('measured_plus_command_delta',actual_new)]:
  rel=np.linalg.inv(K)@world;c=dict(cutting_pose=K.tolist(),hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist(),joint_rad=hand.tolist());audits.append(dict(frame=name,result=checker.check(c,hand)))
  shapes=m.world(rel[:3,:3],rel[:3,3],hand);gaps[name]={part:signed(shapes['right_rh_'+part+'_distal']) for part in ['thumb','index','middle','ring']}
 translation=H[:3,3]-H0[:3,3];rotation=float(Rotation.from_matrix(H[:3,:3]@H0[:3,:3].T).magnitude());corridor=bool(abs(quantized[5])<=.9 and quantized[1]<=1.9 and np.all(quantized>=kin.lower) and np.all(quantized<=kin.upper));resolved=bool(distance==0 or translation@normal>=.8*distance);passed=bool(all(a['result']['passed'] for a in audits) and corridor and resolved and rotation<.002 and np.linalg.norm(translation-distance*normal)<.2e-6)
 samples.append(dict(requested_distance_m=distance,quantized_arm_q=quantized.tolist(),achieved_translation_m=translation.tolist(),achieved_normal_distance_m=float(translation@normal),ik_error_m=pe,rotation_change_rad=rotation,clearance=audits,commanded_finger_gaps_m=gaps,arm_corridor_passed=corridor,submicron_resolution_passed=resolved,passed=passed));print(distance,passed,translation@normal,flush=True)
report=dict(source_run=run.name,ring_normal_world=normal.tolist(),samples=samples,passed=all(r['passed'] for r in samples),scope='Offline held-finger wrist unloading geometry and float32 command resolution only. No force response, support guarantee, native controller change, training or execution.');(P/'wrist_probe_native22_preflight.json').write_text(json.dumps(report,indent=2))

(out/'executed_hook.py').write_bytes(Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/ring-support-stability-2026-11-22/ring_preload_hook_53.py').read_bytes())
# Appended only after the unchanged pickup sequence returns.
from recruitment_planner import RecruitmentPlanner
from collections import deque
def run_pickup_recruitment():
 global grasp_hand,phase
 bridge_scene_configuration_before=json.dumps(c,sort_keys=True)
 bridge_start=step*dt
 (out/'pickup_result.json').write_text(json.dumps(dict(success=success,last=last,sim_s=bridge_start,scope='Original pickup sequence with previously validated isolated closer placement completed before ring continuation.'),indent=2))
 bridge_passed=False;bridge_reason=None;bridge_samples=[];bridge_history=deque(maxlen=384);bridge_hold=0;established_lost=0;three_lost=0;third_latched=False;contact_seen=False;parts=['palm','thumb',*fingers];bridge_sum=np.zeros(6);bridge_norm=np.zeros((6,3));bridge_average={};bridge_normal=np.zeros((6,3));bridge_maxload=0.;bridge_info={}
 try:
  if not success:raise ValueError('Baseline pickup did not pass; continuation prohibited')
  if __import__('shutil').disk_usage(out).free<512*1024**2:raise ValueError('Insufficient disk for continuation')
  bridge_info=RecruitmentPlanner().plan(last,r.data.joint_pos.torch[0,hids].numpy(),'ring');(out/'live_recruitment_plan.json').write_text(json.dumps(bridge_info,indent=2));from preload_geometry import PreloadGeometry;preload_check=PreloadGeometry().check(last,r.data.joint_pos.torch[0,hids].numpy(),bridge_info['minimum_target_q']-.008,float(c['board_world_bounds'][1][2]));(out/'live_preload_geometry.json').write_text(json.dumps(preload_check,indent=2));assert preload_check['passed'], 'Live ring preload geometry failed';grasp_hand=grasp_hand.copy();phase='hold';bridge_fixed_arm=last_ik.copy();bridge_start_relative=np.array(last['relative_tool']);bridge_reference_height=last['handle_height_m'];bridge_original_grasp=grasp_hand.copy()
  for _ in range(round(25./dt)):
   elapsed=step*dt-bridge_start
   if step%control_stride==0:
    if elapsed>.1:
     force=bridge_average.get('ring',0.)
     if force>.05:contact_seen=True
     if not contact_seen:grasp_hand[4]=max(bridge_info['minimum_target_q'],float(grasp_hand[4])-.04/control_hz_bridge)
     elif force<.50:grasp_hand[4]=max(bridge_info['minimum_target_q']-.008,float(grasp_hand[4])-.0002)
     elif force>4.:grasp_hand[4]=min(float(bridge_original_grasp[4]),float(grasp_hand[4])+.001)
     elif force>.65:grasp_hand[4]=min(float(bridge_original_grasp[4]),float(grasp_hand[4])+.0002)
    if np.max(np.abs(np.delete(grasp_hand,4)-np.delete(bridge_original_grasp,4)))>1e-12:raise ValueError('Unexpected change to existing grasp targets')
   tick(bridge_fixed_arm,True);bridge_history.append(last);bridge_maxload=max(bridge_maxload,last['force_max_N']);kv=np.array(last['knife_velocity'])
   if np.linalg.norm(kv[:3])>.2 or np.linalg.norm(kv[3:])>1.:raise ValueError(('Continuation velocity limit',kv.tolist()))
   if last['minimum_tool_height_m']<.003 or last['support_N']>.05:raise ValueError('Unsupported continuation lost clearance or gained board support')
   for bridge_contact in last['contacts']:
    if bridge_contact['part'] in parts:
     j=parts.index(bridge_contact['part']);bridge_sum[j]+=bridge_contact['force_N'];bridge_norm[j]+=bridge_contact['force_N']*np.array(bridge_contact['normal'])
   if step%control_stride==0:
    means=bridge_sum/control_stride;normals=bridge_norm/np.maximum(np.linalg.norm(bridge_norm,axis=1,keepdims=True),1e-12);bridge_average=dict(zip(parts,means.tolist()));bridge_normal=normals.copy();opposed=bool(normals[1]@normals[2]<-.5);established=bool(means[1]>.3 and means[2]>.3 and means[3]>.3 and opposed);three=bool(established and means[4]>.3);established_lost=0 if established else established_lost+1;third_latched=third_latched or three;three_lost=0 if three else three_lost+1;bridge_hold=bridge_hold+1 if three else 0
    sample=dict(sim_s=step*dt,elapsed_s=step*dt-bridge_start,mean_loads=bridge_average,mean_normals=normals.tolist(),existing_support=established,three_finger_support=three,hold_s=bridge_hold/control_hz_bridge,ring_command=float(grasp_hand[4]),actual_q=r.data.joint_pos.torch[0,right+hids].tolist(),command_target=target[0,right+hids].tolist(),knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],force_max_N=last['force_max_N']);bridge_samples.append(sample)
    with (out/'bridge_progress.jsonl').open('a') as f:f.write(json.dumps(sample)+'\n')
    bridge_sum[:]=0;bridge_norm[:]=0
    if established_lost>4:raise ValueError('Existing thumb/index/middle support absent for >0.2 s')
    if third_latched and three_lost>4:raise ValueError('New three-finger support lost for >0.2 s')
    if step%(control_stride*10)==0:print('BRIDGE_PROGRESS',sample['elapsed_s'],bridge_average,bridge_hold/control_hz_bridge,flush=True)
    if bridge_hold>=round(6.*control_hz_bridge):bridge_passed=True;break
  if not bridge_passed:bridge_reason='Third-finger support not sustained within recruitment time bound'
 except Exception as e:
  bridge_reason=repr(e);(out/'bridge_exception_trace.txt').write_text(traceback.format_exc());(out/'bridge_pre_stop_history.json').write_text(json.dumps(list(bridge_history)))
 (out/'bridge_result.json').write_text(json.dumps(dict(scope='Continuous post-pickup ring recruitment; baseline pickup and existing thumb/index/middle controller retained. Not full palm seating.',passed=bridge_passed,reason=bridge_reason,pickup_success=success,continuation_start_sim_s=bridge_start,end_sim_s=step*dt,max_contact_load_N=bridge_maxload,plan=bridge_info,samples=bridge_samples,last=last,training=False,demonstration_collection=False),indent=2));print('BRIDGE_RESULT',bridge_passed,bridge_reason,flush=True)
 assert json.dumps(c,sort_keys=True)==bridge_scene_configuration_before, 'Scene configuration changed by continuation'
 return bridge_passed
bridge_outcome=run_pickup_recruitment()

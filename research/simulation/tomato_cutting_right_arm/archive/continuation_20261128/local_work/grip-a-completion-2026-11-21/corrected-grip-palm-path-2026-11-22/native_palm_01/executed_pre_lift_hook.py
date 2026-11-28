# Executed only after the original vision approach, closure and balance; no load transfer or lift.
from collections import deque
from recruitment_planner import RecruitmentPlanner
from preload_geometry import PreloadGeometry
(out/'executed_pre_lift_hook.py').write_bytes(Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/palm-seating-transition-2026-11-22/prelift_ring_probe.py').read_bytes())
def probe_pre_lift_support():
 global grasp_hand,phase
 begin=step*dt;rows=[];passed=False;reason=None;plan={};scene_before=json.dumps(c,sort_keys=True);recent=deque(maxlen=384);parts=['palm','thumb',*fingers];sums=np.zeros(6);normal_sums=np.zeros((6,3));board_sum=0.;averages={};seen=False;stable=0;existing_lost=0;ring_lost=0;ring_latched=False;maxload=0.
 try:
  if balanced_ready_s<.5:raise ValueError('Original pre-lift balance was not established')
  if last['support_N']<=.05:raise ValueError('Knife is not supported by the board at probe start')
  plan=RecruitmentPlanner().plan(last,r.data.joint_pos.torch[0,hids].numpy(),'ring');(out/'live_pre_lift_ring_plan.json').write_text(json.dumps(plan,indent=2));preload=PreloadGeometry().check(last,r.data.joint_pos.torch[0,hids].numpy(),plan['minimum_target_q']-.008,float(c['board_world_bounds'][1][2]));(out/'pre_lift_ring_preload_geometry.json').write_text(json.dumps(preload,indent=2));assert preload['passed'],'Pre-lift recruitment geometry rejected'
  original_grasp=grasp_hand.copy();grasp_hand=grasp_hand.copy();fixed_arm=last_ik.copy();phase='grip_balance'
  for _ in range(round(20./dt)):
   if step%control_stride==0:
    f=averages.get('ring',0.)
    if f>.05:seen=True
    if not seen:grasp_hand[4]=max(plan['minimum_target_q'],float(grasp_hand[4])-.04/20.)
    elif f<.50:grasp_hand[4]=max(plan['minimum_target_q']-.008,float(grasp_hand[4])-.0002)
    elif f>4.:grasp_hand[4]=min(float(original_grasp[4]),float(grasp_hand[4])+.001)
    elif f>.65:grasp_hand[4]=min(float(original_grasp[4]),float(grasp_hand[4])+.0002)
    assert np.max(np.abs(np.delete(grasp_hand,4)-np.delete(original_grasp,4)))<1e-12
   tick(fixed_arm,True);recent.append(last);maxload=max(maxload,last['force_max_N']);v=np.array(last['knife_velocity'])
   if np.linalg.norm(v[:3])>.2 or np.linalg.norm(v[3:])>1.:raise ValueError('Original continuation velocity limit exceeded')
   if last['minimum_tool_height_m']>.003:raise ValueError('Unexpected lift during pre-lift validation')
   board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);sums[j]+=ct['force_N'];normal_sums[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=sums/control_stride;normals=normal_sums/np.maximum(np.linalg.norm(normal_sums,axis=1,keepdims=True),1e-12);averages=dict(zip(parts,means.tolist()));supported=bool(means[1]>.3 and means[2]>.3 and means[3]>.3 and normals[1]@normals[2]<-.5);four=bool(supported and means[4]>.3);board_mean=board_sum/control_stride;existing_lost=0 if supported else existing_lost+1;ring_latched=ring_latched or four;ring_lost=0 if four else ring_lost+1;stable=stable+1 if four and board_mean>.05 else 0
    row=dict(sim_s=step*dt,elapsed_s=step*dt-begin,loads_N=averages,board_support_N=board_mean,existing_support=supported,four_contact_support=four,stable_hold_s=stable/20.,ring_target=float(grasp_hand[4]),hand_q=r.data.joint_pos.torch[0,hids].tolist(),knife_pose=last['knife_pose'],hand_pose=last['hand_pose']);rows.append(row)
    with (out/'pre_lift_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    sums[:]=0;normal_sums[:]=0;board_sum=0.
    if existing_lost>4:raise ValueError('Existing thumb/index/middle support absent for >0.2 s')
    if ring_latched and ring_lost>4:raise ValueError('Established ring support lost for >0.2 s')
    if board_mean<=.05:raise ValueError('Board support lost before planned load transfer')
    if step%(control_stride*10)==0:print('PRELIFT_PROGRESS',row['elapsed_s'],averages,board_mean,stable/20.,flush=True)
    if stable>=60:passed=True;break
  if not passed:reason='Four contacts not sustained for 3 s within pre-lift recruitment bound'
 except Exception as e:reason=repr(e);(out/'pre_lift_probe_trace.txt').write_text(traceback.format_exc());(out/'pre_lift_pre_stop_history.json').write_text(json.dumps(list(recent)))
 assert json.dumps(c,sort_keys=True)==scene_before
 result=dict(scope='Native validation of starting finger support on board only. No seating route, load transfer, lift, training or demonstrations.',passed=passed,reason=reason,plan=plan,samples=rows,last=last,maximum_probe_load_N=maxload,start_sim_s=begin,end_sim_s=step*dt);(out/'pre_lift_probe_result.json').write_text(json.dumps(result,indent=2));print('PRELIFT_RESULT',passed,reason,flush=True)
probe_pre_lift_support()

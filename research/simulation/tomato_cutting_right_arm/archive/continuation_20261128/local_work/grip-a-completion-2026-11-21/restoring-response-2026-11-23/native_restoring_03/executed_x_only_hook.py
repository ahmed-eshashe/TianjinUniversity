# Isolated supported response identification. Original actor functions are retained.
def test_response():
 global phase,grasp_hand
 import sys
 from pathlib import Path as ProbePath
 root=ProbePath('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/restoring-response-2026-11-23');sys.path.insert(0,str(root))
 from probe_plan import plan
 samples=[];passed=False;reason=None;scene_before=json.dumps(c,sort_keys=True);initial=last
 try:
  assert json.loads((out/'orientation_result.json').read_text())['passed'],'Orientation prerequisite did not pass'
  capture('open_start');(out/'open_measured_start.json').write_text(json.dumps(initial,indent=2))
  pp=plan(initial,list(right)+list(hids),float(c['board_world_bounds'][1][2]),lambda rows:(out/'probe_plan_progress.json').write_text(json.dumps(rows,indent=2)));(out/'probe_plan.json').write_text(json.dumps(pp,indent=2));assert pp['samples'][0]['passed'],'Hold geometry rejected'
  # Only preflight-passing pulses execute. Rejections remain in the saved plan.
  probes=[x for x in pp['samples'][1:] if x['passed'] and x['name']=='x_plus']
  if 'reverse' in out.name:probes=list(reversed(probes))
  assert probes,'No probe passed preflight'
  base=pp['samples'][0]['nodes'][0];aq=np.array(base['audit']['arm_q']);hq=np.array(base['candidate']['joint_rad']);q0=target[0,right].numpy().copy();ring_bias=float(target[0,hids[4]])-hq[4];pinky0=float(target[0,hids[5]]);yaw0=float(target[0,hids[0]]);ring_ff=float(hq[4]);ring_base=ring_ff
  stages=[dict(name='initial_hold',kind='hold',duration=5.,arm_delta=np.zeros(7).tolist(),ring_delta=0.)]
  for probe in probes:
   delta=(np.array(probe['nodes'][-1]['audit']['arm_q'])-aq).tolist();rd=probe['ring_delta_rad']
   for kind in ['ramp','hold','return','recovery']:
    stages.append(dict(name=probe['name']+'_'+kind,probe=probe['name'],kind=kind,duration=2.,arm_delta=delta,ring_delta=rd))
  (out/'probe_schedule.json').write_text(json.dumps(stages,indent=2));phase='grip_balance';start_s=step*dt;parts=['palm','thumb','index','middle','ring','pinky'];averages=dict.fromkeys(parts,0.);averages['ring']=.55;board_average=float(last['support_N']);support=True;lost=tracking_lost=entry_hold=0;entry_ready=False;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;expectedK=matrix(initial['knife_pose']);stage_idx=0;stage_s=0.;pos=0.;virtual_s=0.;total=sum(x['duration'] for x in stages);qgoal=q0.copy()
  print('PROBE_PREFLIGHT_PASSED',len(probes),total,flush=True)
  for _ in range(round(90./dt)):
   stage=stages[stage_idx];u=min(1.,stage_s/stage['duration']);scale=u if stage['kind']=='ramp' else 1.-u if stage['kind']=='return' else 1. if stage['kind']=='hold' and stage['name']!='initial_hold' else 0.
   qgoal=q0+scale*np.array(stage['arm_delta'])
   if step%control_stride==0:
    f=averages['ring']
    if f<.50:ring_bias-=.0002
    elif f>4.:ring_bias+=.001
    elif f>.65:ring_bias+=.0002
    ring_bias=float(np.clip(ring_bias,-.028,0.));desired=ring_base+scale*stage['ring_delta'];ring_ff+=float(np.clip(desired-ring_ff,-.0001,.0001));grasp_hand[4]=float(ring_ff+ring_bias);grasp_hand[5]=pinky0;target[0,hids[0]]=yaw0
   tick(qgoal,True)
   vel=np.array(last['knife_velocity']);assert np.linalg.norm(vel[:3])<=.2 and np.linalg.norm(vel[3:])<=1.,'Existing continuation velocity limit exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected lift before seating';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);board_mean=board_sum/control_stride;board_average=board_mean;support=bool(all(means[j]>.3 for j in [1,2,3,4]) and norms[1]@norms[2]<-.5);lost=0 if support else lost+1;actualK=matrix(last['knife_pose']);pos=float(np.linalg.norm(actualK[:3,3]-expectedK[:3,3]));angle=float(Rotation.from_matrix(actualK[:3,:3].T@expectedK[:3,:3]).magnitude());tracking=bool(pos<.002 and angle<.02);tracking_lost=0 if tracking else tracking_lost+1;entry_hold=entry_hold+1 if support and .50<=means[4]<=.65 and board_mean>.05 else 0;entry_ready=entry_ready or entry_hold>=20;averages=dict(zip(parts,means.tolist()));row=dict(sim_s=step*dt,elapsed_s=step*dt-start_s,path_fraction=virtual_s/total,loads_N=averages,board_support_N=board_mean,four_contact_support=support,knife_position_error_m=pos,knife_rotation_error_rad=angle,ring_bias=ring_bias,hold_s=0.,entry_ready=entry_ready,hand_rad=np.array(last['q'])[hids].tolist(),knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],q=last['q'],stage=stage['name'],stage_time_s=stage_s,probe_scale=scale,ring_feedforward_rad=ring_ff,arm_command_rad=qgoal.tolist(),ring_command_rad=float(grasp_hand[4]));samples.append(row)
    with (out/'open_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert lost<=4,'Four-finger support lost for >0.2 s';assert tracking_lost<=4,'Knife tracking exceeded 2 mm/0.02 rad for >0.2 s';assert board_mean>.05,'Board support lost';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Part-force bound exceeded';assert entry_ready or step*dt-start_s<8.,'Supported entry settling did not qualify within 8 s';assert pos<.001,'Conservative diagnostic 1 mm drift bound reached'
    if step%(control_stride*20)==0:print('PROBE_PROGRESS',row['elapsed_s'],stage['name'],scale,pos,means[4],flush=True)
   if stage['name']=='initial_hold' or (entry_ready and support and averages['ring']>=.50 and board_average>=.30):
    stage_s+=dt;virtual_s+=dt
   if stage_s>=stage['duration']:
    assert entry_ready,'Supported settling did not qualify'
    stage_idx+=1;stage_s=0.
    if stage_idx>=len(stages):passed=True;capture('probe_final');break
  if not passed:reason='Diagnostic schedule did not complete within bounded trial'
 except Exception as e:reason=repr(e);(out/'open_exception.txt').write_text(traceback.format_exc())
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'open_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,scope='Response identification only; no opening qualification, lift, demonstrations, or training. Original stops unchanged; additional conservative 1 mm diagnostic drift bound.'),indent=2));print('PROBE_RESULT',passed,reason,flush=True)
test_response()

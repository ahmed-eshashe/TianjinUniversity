def test_delayed_closure():
 global tick,phase,last_ik
 from pathlib import Path as CP
 import sys as cs
 root=CP('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24');cs.path.insert(0,str(root))
 from plan_pinky_placement_v1 import plan
 from screen import m as cm,mat as cmat,convex_distance
 tick=open_original_tick;original_tick=tick;parts=['palm','thumb','index','middle','ring','pinky'];samples=[];passed=False;reason=None;force_sum=np.zeros(6);board_sum=0.;means=np.zeros(6);normal_sum=np.zeros((6,3));board_mean=last['support_N'];start=step*dt;tracking_lost=0;latched=[False];lost=[0];hold=0;Kref=matrix(last['knife_pose']);scene_before=json.dumps(c,sort_keys=True)
 try:
  while step%control_stride:original_tick(last_ik)
  prepared=plan(last,list(right)+list(hids));(out/'live_closure_plan.json').write_text(json.dumps(prepared,indent=2));assert prepared['passed'],'Live full-route or preload geometry rejected';hand=np.array(prepared['initial_hand_q']);contact=np.array(prepared['contact_hand_q']);ceiling=contact.copy();ceiling[5]+=.016;Hstart=np.array(prepared['initial_hand_world']);Hraised=np.array(prepared['raised_hand_world']);fixed_hand=hand.copy()
  def checked_tick(qgoal,pressure=False):
   nonlocal force_sum,board_sum,normal_sum,means,board_mean,tracking_lost,hold
   assert step*dt-start<45.,'Original45s segment bound reached'
   assert abs(qgoal[5])<=.9 and qgoal[1]<=1.9 and np.all(qgoal>=kin.lower) and np.all(qgoal<=kin.upper),'Original arm corridor rejected'
   original_tick(qgoal,False);assert last['force_max_N']<=criteria['maximum_contact_load_N'],'Original maximum contact load exceeded';v=np.array(last['knife_velocity']);assert np.linalg.norm(v[:3])<=.2 and np.linalg.norm(v[3:])<=1.,'Original continuation knife velocity bound exceeded';assert last['minimum_tool_height_m']<=.003,'Unexpected knife lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;board_mean=board_sum/control_stride;K=matrix(last['knife_pose']);H=matrix(last['hand_pose']);position=float(np.linalg.norm(K[:3,3]-Kref[:3,3]));angle=float(Rotation.from_matrix(K[:3,:3].T@Kref[:3,:3]).magnitude());tracking_lost=0 if position<.002 and angle<.02 else tracking_lost+1;rel=np.linalg.inv(K)@H;world=cm.world(rel[:3,:3],rel[:3,3],np.array(last['q'])[hids]);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-c['board_world_bounds'][1][2]) for vs in world.values() for v in vs);bl=min(convex_distance(v,b)['distance_m'] for vs in world.values() for v in vs for b in cm.blade)
    for i,j in enumerate([5]):
     latched[i]=latched[i] or means[j]>.3;lost[i]=0 if means[j]>.3 or not latched[i] else lost[i]+1
    supported=bool(means[5]>.3);hold=hold+1 if phase=='delayed_finger_closure' and supported and position<.001 and angle<.005 else 0;row=dict(sim_s=step*dt,elapsed_s=step*dt-start,phase=phase,loads_N=dict(zip(parts,means.tolist())),board_support_N=board_mean,board_gap_m=bg,blade_gap_m=bl,knife_position_error_m=position,knife_rotation_error_rad=angle,initial_pinky_support=supported,hold_s=hold/20.,q=last['q'],target_q=last['target_q'],hand_pose=last['hand_pose'],knife_pose=last['knife_pose']);samples.append(row)
    with (out/'delayed_closure_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert np.all(means[1:5]<.05),'Unexpected contact before selected-finger acquisition';assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for>0.2s';assert max(lost)<=4,'Established finger support lost for>0.2s';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Original part-force cap exceeded';assert .65<=board_mean<=4.,'Existing board-force bounds rejected';assert bg>0,'Board clearance rejected';assert bl>.002,'Blade clearance rejected'
    if step%(control_stride*20)==0:print('DELAYED_CLOSE_PROGRESS',phase,row['elapsed_s'],means[4:6].tolist(),bg,position,flush=True)
  tick=checked_tick;phase='wrist_clearance_reposition';route(Hstart,Hraised,3.,False,hand_goal=hand)
  for _ in range(round(1./dt)):tick(last_ik)
  phase='delayed_finger_closure';capture('before_delayed_closure')
  for _ in range(round(40./dt)):
   if step%control_stride==0:
    for j in [5]:
     if means[j]<.3:hand[j]+=min(.002 if hand[j]<contact[j]-.01 else .0002,ceiling[j]-hand[j])
     elif means[j]>.5:hand[j]=max(fixed_hand[j],hand[j]-.0002)
    target[0,hids]=torch.tensor(hand,dtype=torch.float32)
   tick(last_ik)
   if hold>=60:passed=True;break
  if not passed:reason='Initial little-finger support not completed'
 except Exception as e:reason=repr(e);(out/'delayed_closure_exception.txt').write_text(traceback.format_exc())
 finally:tick=original_tick
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'delayed_closure_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,knife_reference=Kref.tolist(),scope='Isolated wrist reposition and delayed little-finger closure on supported knife. Initial little-finger contact only; not a palm-supported grip, lift or training.'),indent=2));capture('delayed_closure_final');print('DELAYED_CLOSE_RESULT',passed,reason,flush=True)
test_delayed_closure()

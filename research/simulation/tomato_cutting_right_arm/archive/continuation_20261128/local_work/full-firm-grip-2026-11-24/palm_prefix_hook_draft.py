def test_palm_prefix():
 global tick,phase,last_ik
 from pathlib import Path as CP
 import sys as cs
 root=CP('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24');cs.path.insert(0,str(root))
 from plan_palm_prefix import plan
 from recruitment_screen import m as cm,mat as cmat,convex_distance
 tick=open_original_tick;original_tick=tick;parts=['palm','thumb','index','middle','ring','pinky'];samples=[];passed=False;reason=None;force_sum=np.zeros(6);board_sum=0.;means=np.array([json.loads((out/'recruitment_result.json').read_text())['samples'][-1]['loads_N'][p] for p in parts]);normal_sum=np.zeros((6,3));board_mean=last['support_N'];start=step*dt;tracking_lost=0;latched=[True]*5;lost=[0]*5;hold=0;Kref=np.array(json.loads((out/'delayed_closure_result.json').read_text())['knife_reference']);scene_before=json.dumps(c,sort_keys=True)
 try:
  while step%control_stride:original_tick(last_ik)
  prepared=plan(last,list(right)+list(hids));(out/'live_palm_prefix_plan.json').write_text(json.dumps(prepared,indent=2));assert prepared['passed'],'Palm prefix geometry rejected';nodes=prepared['samples'];bias=np.array(prepared['command_bias']);offset=np.zeros(6);path_s=0.;path_done=False;first_command=np.array(prepared['initial_command'])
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
    for i,j in enumerate([1,2,3,4,5]):
     latched[i]=latched[i] or means[j]>.3;lost[i]=0 if means[j]>.3 or not latched[i] else lost[i]+1
    norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);opposition=float(norms[1]@norms[2]);supported=bool(np.all(means[1:]>.3) and opposition<-.5);hold=hold+1 if path_done and supported and position<.001 and angle<.005 else 0;row=dict(sim_s=step*dt,elapsed_s=step*dt-start,phase=phase,loads_N=dict(zip(parts,means.tolist())),board_support_N=board_mean,board_gap_m=bg,blade_gap_m=bl,knife_position_error_m=position,knife_rotation_error_rad=angle,path_s=path_s,five_finger_opposed_support=supported,thumb_index_normal_dot=opposition,hold_s=hold/20.,q=last['q'],target_q=last['target_q'],hand_pose=last['hand_pose'],knife_pose=last['knife_pose']);samples.append(row)
    with (out/'palm_prefix_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for>0.2s';assert max(lost)<=4,'Established finger support lost for>0.2s';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Original part-force cap exceeded';assert .65<=board_mean<=4.,'Existing board-force bounds rejected';assert bg>0,'Board clearance rejected';assert bl>.002,'Blade clearance rejected'
    if step%(control_stride*20)==0:print('PALM_PREFIX_PROGRESS',phase,row['elapsed_s'],means.tolist(),bg,position,flush=True)
  tick=checked_tick;phase='palm_prefix';capture('before_palm_prefix')
  qgoal=last_ik.copy();contact=np.array(nodes[0]['contact_q'])
  for _ in range(round(43./dt)):
   if step%control_stride==0:
    if samples and samples[-1]['five_finger_opposed_support'] and samples[-1]['knife_position_error_m']<.001 and samples[-1]['knife_rotation_error_rad']<.005:path_s=min(10.,path_s+.05)
    u=path_s*2;k=min(int(u),19);f=u-k;contact=(1-f)*np.array(nodes[k]['contact_q'])+f*np.array(nodes[k+1]['contact_q']);qgoal=(1-f)*np.array(nodes[k]['arm_q'])+f*np.array(nodes[k+1]['arm_q'])
    for j in [1,2,3,4,5]:
     if means[j]<.4:offset[j]+=.0001
     elif means[j]>.6:offset[j]-=.0001
    ceiling=np.array([0.,.016,.016,.024,.016,.016]);offset=np.maximum(-.002,np.minimum(.002,offset));hand=contact+bias+offset;hand[1:]=np.minimum(hand[1:],contact[1:]+ceiling[1:]);assert np.max(abs(hand-first_command))<.1,'Unexpected finger-target displacement';target[0,hids]=torch.tensor(hand,dtype=torch.float32);last_ik=qgoal.copy();path_done=path_s>=10.
   tick(qgoal)
   if hold>=60:passed=True;break
  if not passed:reason='Supported palm-prefix movement and hold incomplete'

 except Exception as e:reason=repr(e);(out/'palm_prefix_exception.txt').write_text(traceback.format_exc())
 finally:tick=original_tick
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'palm_prefix_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,knife_reference=Kref.tolist(),scope='One-millimetre palmward supported prefix only; no full palm or lift qualification.'),indent=2));capture('palm_prefix_final');print('PALM_PREFIX_RESULT',passed,reason,flush=True)
test_palm_prefix()

def test_recruitment():
 global tick,phase,last_ik
 from pathlib import Path as CP
 import sys as cs
 root=CP('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24');cs.path.insert(0,str(root))
 from plan_subset_recruitment_v2 import plan
 from recruitment_screen import m as cm,mat as cmat,convex_distance
 tick=open_original_tick;original_tick=tick;parts=['palm','thumb','index','middle','ring','pinky'];samples=[];passed=False;reason=None;force_sum=np.zeros(6);board_sum=0.;means=np.zeros(6);normal_sum=np.zeros((6,3));board_mean=last['support_N'];start=step*dt;tracking_lost=0;latched=[False,False,False,False,True];lost=[0]*5;hold=0;Kref=np.array(json.loads((out/'delayed_closure_result.json').read_text())['knife_reference']);scene_before=json.dumps(c,sort_keys=True);last_normals=np.zeros((6,3));last_board_vector=np.zeros(3)
 try:
  while step%control_stride:original_tick(last_ik)
  nfp,npoints,nnormals,nsep,ncount,nstarts=[arr(v) for v in view.get_contact_data(dt=dt)];native_board=[]
  for surface in [c['board_path'],c['counter_path']]:
   ni=filters.index(surface)
   for nj in range(int(nstarts[kb,ni]),int(nstarts[kb,ni]+ncount[kb,ni])):native_board.append(dict(surface=surface,point=npoints[nj].tolist(),normal=nnormals[nj].tolist(),force_N=float(nfp[nj,0]),separation_m=float(np.ravel(nsep[nj])[0])))
  (out/'supported_start_manifold.json').write_text(json.dumps(dict(state=last,board_contacts=native_board),indent=2))
  ring_ceiling=np.array(json.loads((out/'live_closure_plan.json').read_text())['contact_hand_q'])[4:]+np.array([0.,.04]);planning_state=dict(last);planning_state['target_q']=list(last['target_q']);planning_state['target_q'][int(hids[0])]=1.24;prepared=plan(planning_state,list(right)+list(hids),ring_ceiling);(out/'live_recruitment_plan.json').write_text(json.dumps(prepared,indent=2));assert prepared['passed'],'Recruitment geometry rejected';hand=np.array(last['target_q'])[hids].copy();contact=np.array(prepared['contact_hand_q']);ceiling=np.array(prepared['ceiling_hand_q']);fixed_hand=hand.copy()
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
    norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);last_normals[:]=norms;opposition=float(norms[1]@norms[2]);supported=bool(np.all(means[[1,2,3,5]]>.3) and opposition<-.5);hold=hold+1 if phase=='recruit_opposition' and supported and position<.001 and angle<.005 else 0;row=dict(sim_s=step*dt,elapsed_s=step*dt-start,phase=phase,loads_N=dict(zip(parts,means.tolist())),board_support_N=board_mean,board_gap_m=bg,blade_gap_m=bl,knife_position_error_m=position,knife_rotation_error_rad=angle,index_closure_enabled=bool(index_ready),selected_finger_opposed_support=supported,required_parts=['thumb','index','middle','pinky'],thumb_index_normal_dot=opposition,hold_s=hold/20.,q=last['q'],target_q=last['target_q'],hand_pose=last['hand_pose'],knife_pose=last['knife_pose']);samples.append(row)
    cfp,cpoints,cnormals,csep,ccount,cstarts=[arr(v) for v in view.get_contact_data(dt=dt)];board_contacts=[]
    for surface in [c['board_path'],c['counter_path']]:
     ci=filters.index(surface)
     for cj in range(int(cstarts[kb,ci]),int(cstarts[kb,ci]+ccount[kb,ci])):board_contacts.append(dict(surface=surface,point=cpoints[cj].tolist(),normal=cnormals[cj].tolist(),force_N=float(cfp[cj,0]),separation_m=float(np.ravel(csep[cj])[0])))
    last_board_vector[:]=sum((np.array(ct['normal'])*ct['force_N'] for ct in board_contacts),np.zeros(3));row['board_contacts']=board_contacts;row['contacts']=last['contacts'];row['thumb_goal_N']=float(thumb_goal)
    with (out/'recruitment_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert means[4]<.05,'Unexpected ring contact before planned acquisition';assert tracking_lost<=4,'Knife tracking exceeded2mm/0.02rad for>0.2s';assert max(lost)<=4,'Established finger support lost for>0.2s';assert all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Original part-force cap exceeded';assert .65<=board_mean<=4.,'Existing board-force bounds rejected';assert bg>0,'Board clearance rejected';assert bl>.002,'Blade clearance rejected'
    if step%(control_stride*20)==0:print('RECRUIT_PROGRESS',phase,row['elapsed_s'],means.tolist(),bg,position,flush=True)
  tick=checked_tick;phase='recruit_opposition';capture('before_recruitment')
  thumb_hold=0;middle_hold=0;middle_recent=[];recruiting=False;index_ready=False;thumb_goal=.6
  assert json.loads((root/'subset_acquisition_v2_preflight.json').read_text())['passed']
  phase='thumb_preposition';yaw_hold=0
  for _ in range(round(11./dt)):
   if step%control_stride==0:
    hand[0]+=float(np.clip(1.24-hand[0],-.002,.002))
    for j in [5]:
     if means[j]<.35:hand[j]+=min(.0002,max(0.,ceiling[j]-hand[j]))
     elif means[j]>.75:hand[j]=max(fixed_hand[j],hand[j]-.0002)
    target[0,hids]=torch.tensor(hand,dtype=torch.float32)
   tick(last_ik)
   if step%control_stride==0:
    assert means[1]<.05,'Premature thumb contact during unloaded yaw relocation'
    yaw_hold=yaw_hold+1 if abs(hand[0]-1.24)<1e-8 and abs(float(np.array(last['q'])[hids[0]])-1.24)<.005 else 0
    if yaw_hold>=10:break
  assert yaw_hold>=10,'Thumb yaw relocation did not settle'
  phase='recruit_opposition';capture('thumb_preposition_complete')
  for _ in range(round(43./dt)):
   if step%control_stride==0:
    support_target=.55 if recruiting else .35
    if means[1]>.05 and np.linalg.norm(last_normals[1])>.5:
     desired={2:.4,3:.55,5:support_target};projected=sum(max(0.,-float(last_normals[1]@last_normals[j]))*min(float(means[j]),desired[j]+.05) for j in [2,3,5]);balance=projected+float(last_normals[1]@(last_board_vector+np.array([0.,0.,-cm.mass*9.81])));balance=float(np.clip(balance,.6,2.));thumb_goal+=float(np.clip(balance-thumb_goal,-.025,.025))
    for j in [5]:
     if means[j]<support_target:hand[j]+=min(.0004 if recruiting else .0002,max(0.,ceiling[j]-hand[j]))
     elif means[j]>.75:hand[j]=max(fixed_hand[j],hand[j]-.0002)
    thumb_hold=thumb_hold+1 if means[1]>.35 else 0
    recruiting=recruiting or thumb_hold>=20
    middle_recent=(middle_recent+[float(means[3])])[-5:]
    index_ready=index_ready or (len(middle_recent)==5 and min(middle_recent)>.35 and np.mean(middle_recent)>.45)
    if recruiting and not index_ready and means[2]<.05:hand[2]+=min(.002,max(0.,contact[2]-.01-hand[2]))
    for j in ([1,2,3] if index_ready else ([1,3] if recruiting else [1])):
     force_target={1:thumb_goal,2:.4,3:.55}[j]
     if means[j]<force_target:
      hand[j]+=min(.002 if hand[j]<contact[j]-.01 else (.0005 if j in [2,3] and means[j]>.05 else .0002),max(0.,ceiling[j]-hand[j]))
     elif means[j]>{1:thumb_goal+.15,2:.55,3:.7}[j]:hand[j]=max(fixed_hand[j],hand[j]-.0002)
    target[0,hids]=torch.tensor(hand,dtype=torch.float32)
   tick(last_ik)
   if hold>=60:passed=True;break
  if not passed:reason='Selected thumb/index/middle/little opposed hold not completed'
 except Exception as e:reason=repr(e);(out/'recruitment_exception.txt').write_text(traceback.format_exc())
 finally:tick=original_tick
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'subset_recruitment_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,knife_reference=Kref.tolist(),scope='Fresh open-hand acquisition: thumb/index/middle/little support; ring remains open and unacquired. Every acquired contact retained. Not a full grip, palm contact, or lift qualification.'),indent=2));capture('recruitment_final');print('RECRUIT_RESULT',passed,reason,flush=True)
test_recruitment()

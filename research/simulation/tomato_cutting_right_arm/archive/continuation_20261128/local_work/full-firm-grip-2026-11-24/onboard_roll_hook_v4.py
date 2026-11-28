"""One-degree authored onboard roll after a qualified force handover; no lift."""
def test_onboard_roll():
 global tick,phase,last_ik
 from pathlib import Path as CP
 import sys as cs
 root=CP('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24');cs.path.insert(0,str(root))
 from recruitment_screen import caps as acquisition_caps
 from fast_full_geometry import GeometryCache
 from wrench_model import CAPS,STIFF
 from scipy.spatial.transform import Slerp
 from bounded_knife_tracking_v2 import correct as correct_knife
 from friction_telemetry_v2 import snapshot as friction_snapshot
 prior=json.loads((out/'roll_load_result.json').read_text());assert prior['passed'];plan=json.loads((out/'live_roll_plan.json').read_text());assert plan['passed'];nodes=plan['samples'];original_tick=open_original_tick;tick=original_tick;parts=['palm','thumb','index','middle','ring','pinky'];scene_before=json.dumps(c,sort_keys=True);samples=[];passed=False;reason=None;start=step*dt;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;means=np.array([prior['samples'][-1]['loads_N'][p] for p in parts]);goals=np.array(prior['samples'][-1]['force_goal_N']);lost=np.zeros(5,dtype=int);tracking_lost=0;hold=0;geometry=GeometryCache();progress=0.;K0=np.array(nodes[0]['candidate']['cutting_pose']);K1=np.array(nodes[-1]['candidate']['cutting_pose']);axis=Rotation.from_matrix(K1[:3,:3]@K0[:3,:3].T).as_rotvec();axis/=np.linalg.norm(axis);expected=K0.copy();X=np.linalg.inv(K0)@np.array(nodes[0]['hand_world']);target_roll=float(nodes[-1]['degrees']);supported=True;position=prior['samples'][-1]['knife_position_error_m'];angle=prior['samples'][-1]['knife_rotation_error_rad'];board_mean=prior['samples'][-1]['board_support_N'];wrist_lag=float(np.linalg.norm(matrix(last['hand_pose'])[:3,3]-np.array(nodes[0]['hand_world'])[:3,3]));hand=target[0,hids].numpy().copy();contact=np.array(nodes[0]['contact_q']);bias=hand-contact;arm=target[0,right].numpy().copy();arm_bias=arm-np.array(nodes[0]['candidate']['arm_q']);phase='onboard_roll';last_goal_arm=arm.copy();rotation_correction=np.zeros(3);translation_correction=np.zeros(3);pressure_relief=0.;correction=None;pressure_hold=0;pressure_ready=False
 try:
  assert step%control_stride==0
  planned=np.array([np.array(n['force']['command'])-np.array(n['contact_q']) for n in nodes]);upper=np.minimum(np.minimum(CAPS/STIFF,acquisition_caps-contact),np.maximum(bias,planned.max(0))+.01);upper[4]=min(upper[4],.028);lower=np.zeros(6);assert np.all(bias>=lower-1e-8) and np.all(bias<=upper+1e-8);capture('before_onboard_roll')
  for _ in range(round(45./dt)):
   assert step*dt-start<45.,'Original45s segment deadline reached'
   if step%control_stride==0:
    strong=bool(np.all(means[1:]>.4))
    if pressure_ready and supported and strong and .8<=board_mean<1.5 and wrist_lag<.0002 and position<.001 and angle<.005:progress=min(target_roll,progress+.005)
    u=progress/target_roll*40.;i=min(int(u),39);f=u-i;a=nodes[i];b=nodes[i+1];KA=np.array(a['candidate']['cutting_pose']);KB=np.array(b['candidate']['cutting_pose']);expected=(1-f)*KA+f*KB;expected[:3,:3]=Slerp([0,1],Rotation.from_matrix([KA[:3,:3],KB[:3,:3]]))(f).as_matrix();nominalH=expected@X;correction=correct_knife(nominalH,expected,matrix(last['knife_pose']),rotation_correction,translation_correction,pressure_relief,board_mean,supported=supported,actualH=matrix(last['hand_pose']));rotation_correction=np.array(correction['rotation_correction_rad']);translation_correction=np.array(correction['translation_correction_m']);pressure_relief=correction['pressure_relief_m'];desiredH=np.array(correction['hand_world']);solved,pe,re=geometry.model.hand.kin.solve(desiredH[:3,3]+desiredH[:3,:3]@np.array([0,0,.065]),desiredH[:3,:3],last_goal_arm);assert pe<.0003 and re<.003;arm=solved+arm_bias;assert np.max(abs(arm-last_goal_arm))<=.040001;last_goal_arm=arm.copy();requested=(1-f)*np.array(a['force']['loads_N'])+f*np.array(b['force']['loads_N']);yaw_goal=(1-f)*planned[i,0]+f*planned[i+1,0]
    if strong:goals+=np.clip(requested-goals,-.025,.025);bias[0]+=float(np.clip(yaw_goal-bias[0],-.0001,.0001))
    for j in [1,2,3,4,5]:
     if means[j]<goals[j]-.025 and (strong or means[j]<.4):bias[j]+=.0005 if j in [2,3] else (.0004 if j in [4,5] else .0002)
     elif means[j]>goals[j]+.075:bias[j]-=.0002
    bias=np.clip(bias,lower,upper);newhand=contact+bias;assert np.max(abs(newhand-hand))<=.020001 and np.all(newhand>=0) and np.all(newhand<=acquisition_caps+1e-9);loaded=geometry.check(arm,newhand,matrix(last['knife_pose']));assert not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002,'Loaded command clearance rejected';hand=newhand;target[0,hids]=torch.tensor(hand,dtype=torch.float32);last_ik=arm.copy()
   assert abs(arm[5])<=.9 and arm[1]<=1.9 and np.all(arm>=kin.lower) and np.all(arm<=kin.upper);original_tick(arm,False);K=matrix(last['knife_pose']);position=float(np.linalg.norm(K[:3,3]-expected[:3,3]));assert position<.001,'Conservative original1mm soft tracking envelope';assert last['force_max_N']<=criteria['maximum_contact_load_N'];v=np.array(last['knife_velocity']);assert np.linalg.norm(v[:3])<=.2 and np.linalg.norm(v[3:])<=1.;assert last['minimum_tool_height_m']<=.003,'Unexpected knife lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;board_mean=board_sum/control_stride;angle=float(Rotation.from_matrix(K[:3,:3].T@expected[:3,:3]).magnitude());tracking_lost=0 if position<.002 and angle<.02 else tracking_lost+1;lost=np.where(means[1:]>.3,0,lost+1);norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);opposition=float(norms[1]@norms[2]);geo=geometry.check(np.array(last['q'])[right],np.array(last['q'])[hids],K);supported=bool(np.all(means[1:]>.3) and opposition<-.5);wrist_lag=float(np.linalg.norm(matrix(last['hand_pose'])[:3,3]-desiredH[:3,3]));actual_roll=float(Rotation.from_matrix(K[:3,:3]@K0[:3,:3].T).as_rotvec()@axis*180/np.pi);hold=hold+1 if supported and progress>=target_roll-1e-9 and actual_roll>=.5*target_roll and position<.001 and angle<.005 else 0
    pressure_hold=pressure_hold+1 if supported and .8<=board_mean<=1.2 and position<.001 and angle<.005 else 0;recent_loads=np.array([[r['loads_N'][p] for p in parts] for r in samples[-59:]]+[means.tolist()]);pressure_force_ready=bool(len(recent_loads)==60 and np.all(abs(recent_loads.mean(0)[1:]-requested[1:])<.2*requested[1:]+.05));pressure_ready=pressure_ready or (pressure_hold>=60 and pressure_force_ready);phase='onboard_roll' if pressure_ready else 'roll_pressure_settle'
    row=dict(pressure_settled=pressure_ready,pressure_hold_s=pressure_hold/20.,sim_s=step*dt,elapsed_s=step*dt-start,phase=phase,commanded_roll_deg=progress,actual_roll_deg=actual_roll,feedback_correction=correction,expected_knife_world=expected.tolist(),loads_N=dict(zip(parts,means.tolist())),force_goal_N=goals.tolist(),bias_rad=bias.tolist(),board_support_N=board_mean,board_gap_m=geo['board_gap_m'],blade_gap_m=geo['blade_gap_m'],wrist_lag_m=wrist_lag,knife_position_error_m=position,knife_rotation_error_rad=angle,thumb_index_normal_dot=opposition,five_finger_opposed_support=supported,hold_s=hold/20.,q=last['q'],target_q=last['target_q'],knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],contacts=last['contacts']);row['friction_snapshot']=friction_snapshot(view,bodies,filters,hands,kb,ki,c,dt,arr);samples.append(row)
    with (out/'onboard_roll_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert tracking_lost<=4,'Original knife tracking guard';assert max(lost)<=4,'Established finger support lost for>0.2s';assert np.all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Original part force cap';assert .65<=board_mean<=4.,'Original board-force bounds';assert geo['board_gap_m']>0 and geo['blade_gap_m']>.002,'Actual clearance rejected'
    if step%(control_stride*20)==0:print('ONBOARD_ROLL_PROGRESS',row['elapsed_s'],progress,actual_roll,means.tolist(),board_mean,position,hold/20.,flush=True)
    if hold>=60:passed=True;break
  if not passed:reason='One-degree roll not qualified'
 except Exception as e:reason=repr(e);(out/'onboard_roll_exception.txt').write_text(traceback.format_exc())
 finally:tick=original_tick
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'onboard_roll_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,authored_initial_knife_reference=K0.tolist(),scope='One-degree authored roll after continuous force handover; no palm/lift/end-to-end pickup qualification'),indent=2));capture('onboard_roll_final');print('ONBOARD_ROLL_RESULT',passed,reason,flush=True)
test_onboard_roll()

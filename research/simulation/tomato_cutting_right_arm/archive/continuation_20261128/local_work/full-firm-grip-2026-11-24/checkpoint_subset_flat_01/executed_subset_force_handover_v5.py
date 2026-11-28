"""Stationary force redistribution for an authored roll; no roll/lift execution."""
def test_roll_load_handover():
 global tick,phase,last_ik
 from pathlib import Path as CP
 import sys as cs
 root=CP('/home/omen/Documents/ChatGPT/shahod work/full-firm-grip-2026-11-24');cs.path.insert(0,str(root))
 from plan_subset_flat_entry_v2 import plan
 from recruitment_screen import caps as acquisition_caps
 from fast_full_geometry import GeometryCache
 from wrench_model import CAPS,STIFF
 from contact_force_increment_v1 import increment as contact_increment
 prior=json.loads((out/'checkpoint_hold_result.json').read_text());assert prior['passed'];original_tick=open_original_tick;tick=original_tick;parts=['palm','thumb','index','middle','ring','pinky'];Kref=np.array(prior['knife_reference']);scene_before=json.dumps(c,sort_keys=True);samples=[];passed=False;reason=None;start=step*dt;force_sum=np.zeros(6);normal_sum=np.zeros((6,3));board_sum=0.;means=np.array([prior['samples'][-1]['loads_N'][p] for p in parts]);goals=means.copy();previous_loads=means.copy();lost=np.zeros(4,dtype=int);tracking_lost=0;hold=0;geometry=GeometryCache()
 try:
  assert step%control_stride==0
  prepared=plan(last,list(right)+list(hids),Kref);(out/'live_subset_handover_plan.json').write_text(json.dumps(prepared,indent=2));assert prepared['passed'],'Roll geometry/force preflight rejected'
  node=prepared['samples'][1];requested=np.array(node['force']['loads_N']);assert np.all(requested<=np.array([4,8,4,4,4,4]));contact=np.array(node['contact_q']);hand=target[0,hids].numpy().copy();bias=hand-contact;upper=np.minimum(CAPS/STIFF,acquisition_caps-contact);upper[4]=min(upper[4],.028);lower=np.zeros(6);upper[4]=0.;bias[4]=0.;contact[4]=float(hand[4]);assert np.all(bias>=lower-1e-8) and np.all(bias<=upper+1e-8),'Initial preload outside original effort/joint envelope';planned_bias=np.array(node['force']['command'])-contact;planned_bias[4]=0.;assert np.all(planned_bias>=lower-1e-8) and np.all(planned_bias<=upper+1e-8),'Planned preload outside original effort/joint envelope';upper=np.minimum(upper,np.maximum(bias,planned_bias)+.01);arm=target[0,right].numpy().copy()
  from itertools import product
  envelope=[]
  for bits in product([0.,1.],repeat=6):
   probe=contact+lower+np.array(bits)*(upper-lower);a=geometry.check(arm,probe,matrix(last['knife_pose']));ok=bool(not a['self_intersections'] and not a['knife_nonhand_intersections'] and a['board_gap_m']>.003 and a['blade_gap_m']>.002);envelope.append(dict(passed=ok,geometry=a))
  (out/'roll_load_envelope.json').write_text(json.dumps(dict(passed=all(x['passed'] for x in envelope),lower_bias=lower.tolist(),upper_bias=upper.tolist(),planned_bias=planned_bias.tolist(),samples=envelope),indent=2));assert all(x['passed'] for x in envelope),'Loaded force envelope rejected'
  phase='roll_force_handover';capture('before_roll_load_handover')
  for _ in range(round(45./dt)):
   assert step*dt-start<45.,'Original45s segment deadline reached'
   if step%control_stride==0:
    allow_ramp=bool(np.all(means[[1,2,3,5]]>.4))
    if allow_ramp:
     goals+=np.clip(requested-goals,-.025,.025);bias[0]+=float(np.clip(planned_bias[0]-bias[0],-.0001,.0001))
    for j in [1,2,3,5]:
     delta=contact_increment(parts[j],float(means[j]),float(goals[j]),float(previous_loads[j]),allow_ramp);bias[j]+=min(delta,.0005 if j in [2,3] else (.0004 if j==5 else .0002))
    previous_loads=means.copy()
    bias=np.clip(bias,lower,upper);newhand=contact+bias;assert np.max(abs(newhand-hand))<=.020001 and np.all(newhand>=0) and np.all(newhand<=acquisition_caps+1e-9);loaded=geometry.check(arm,newhand,matrix(last['knife_pose']));assert not loaded['self_intersections'] and not loaded['knife_nonhand_intersections'] and loaded['board_gap_m']>.003 and loaded['blade_gap_m']>.002,'Loaded command clearance rejected';hand=newhand;target[0,hids]=torch.tensor(hand,dtype=torch.float32)
   assert abs(arm[5])<=.9 and arm[1]<=1.9 and np.all(arm>=kin.lower) and np.all(arm<=kin.upper)
   original_tick(arm,False);K=matrix(last['knife_pose']);position=float(np.linalg.norm(K[:3,3]-Kref[:3,3]));assert position<.001,'Conservative original1mm soft probe envelope';assert last['force_max_N']<=criteria['maximum_contact_load_N'];v=np.array(last['knife_velocity']);assert np.linalg.norm(v[:3])<=.2 and np.linalg.norm(v[3:])<=1.;assert last['minimum_tool_height_m']<=.003,'Unexpected knife lift';board_sum+=last['support_N']
   for ct in last['contacts']:
    if ct['part'] in parts:
     j=parts.index(ct['part']);force_sum[j]+=ct['force_N'];normal_sum[j]+=ct['force_N']*np.array(ct['normal'])
   if step%control_stride==0:
    means=force_sum/control_stride;board_mean=board_sum/control_stride;angle=float(Rotation.from_matrix(K[:3,:3].T@Kref[:3,:3]).magnitude());tracking_lost=0 if position<.002 and angle<.02 else tracking_lost+1;lost=np.where(means[[1,2,3,5]]>.3,0,lost+1);norms=normal_sum/np.maximum(np.linalg.norm(normal_sum,axis=1,keepdims=True),1e-12);opposition=float(norms[1]@norms[2]);geo=geometry.check(np.array(last['q'])[right],np.array(last['q'])[hids],K);supported=bool(np.all(means[[1,2,3,5]]>.3) and opposition<-.5);near=bool(np.all(abs(means[[1,2,3,5]]-requested[[1,2,3,5]])<.2*requested[[1,2,3,5]]+.05));hold=hold+1 if supported and position<.001 and angle<.005 else 0
    row=dict(sim_s=step*dt,elapsed_s=step*dt-start,phase=phase,loads_N=dict(zip(parts,means.tolist())),force_goal_N=goals.tolist(),requested_roll_loads_N=requested.tolist(),bias_rad=bias.tolist(),board_support_N=board_mean,board_gap_m=geo['board_gap_m'],blade_gap_m=geo['blade_gap_m'],knife_position_error_m=position,knife_rotation_error_rad=angle,thumb_index_normal_dot=opposition,selected_finger_opposed_support=supported,hold_s=hold/20.,q=last['q'],target_q=last['target_q'],knife_pose=last['knife_pose'],hand_pose=last['hand_pose'],contacts=last['contacts']);samples.append(row)
    with (out/'roll_load_progress.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    force_sum[:]=0;normal_sum[:]=0;board_sum=0.;assert tracking_lost<=4,'Original knife tracking guard';assert means[4]<.05,'Unexpected ring contact';assert max(lost)<=4,'Established finger support lost for>0.2s';assert np.all(means<=np.array([4.,8.,4.,4.,4.,4.])),'Original part force cap';assert .65<=board_mean<=4.,'Original board-force bounds';assert geo['board_gap_m']>0 and geo['blade_gap_m']>.002,'Actual clearance rejected'
    if step%(control_stride*20)==0:print('ROLL_LOAD_PROGRESS',row['elapsed_s'],means.tolist(),board_mean,position,hold/20.,flush=True)
    if hold>=60 and len(samples)>=60:
     window_mean=np.mean([[r['loads_N'][p] for p in parts] for r in samples[-60:]],axis=0)
     if np.all(abs(window_mean[[1,2,3,5]]-requested[[1,2,3,5]])<.2*requested[[1,2,3,5]]+.05):passed=True;break
  if not passed:reason='Force redistribution not qualified'
 except Exception as e:reason=repr(e);(out/'roll_load_exception.txt').write_text(traceback.format_exc())
 finally:tick=original_tick
 assert json.dumps(c,sort_keys=True)==scene_before
 (out/'roll_load_result.json').write_text(json.dumps(dict(passed=passed,reason=reason,samples=samples,last=last,knife_reference=Kref.tolist(),scope='Stationary roll-force handover diagnostic only; no roll, palm, lift or end-to-end pickup qualification'),indent=2));capture('roll_load_final');print('ROLL_LOAD_RESULT',passed,reason,flush=True)
test_roll_load_handover()

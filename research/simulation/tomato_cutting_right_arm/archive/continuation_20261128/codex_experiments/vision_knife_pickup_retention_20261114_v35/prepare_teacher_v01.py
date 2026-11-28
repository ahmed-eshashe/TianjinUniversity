from pathlib import Path
import json,ast,hashlib
W=Path(__file__).resolve().parent;s=(W/'hybrid_pickup_v46.py').read_text()
s=s.replace(" pre_hand=grasp_hand.copy();pre_hand[1]=max(.015,pre_hand[1]-.07);pre_hand[2:]-=.10", " pre_hand=np.array(row['pre_hand_joint_rad']) if 'pre_hand_joint_rad' in row else grasp_hand.copy()\n if 'pre_hand_joint_rad' not in row:pre_hand[1]=max(.015,pre_hand[1]-.07);pre_hand[2:]-=.10",1)
s=s.replace("   for index,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:\n    stiffness=", "   for index,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:\n    if part in ['middle','ring','pinky']:\n     target[0,hids[index]]=float(grasp_hand[index]);continue\n    stiffness=",1)
s=s.replace("max(last['loads'][f] for f in fingers)>.2", "last['loads']['index']>.2",1)
s=s.replace("balanced_ready_s=balanced_ready_s+dt if last['opposed'] and last['loads']['thumb']>.3 and max(last['loads'][f] for f in fingers)>.3 and lowpass['thumb']>2. and sum(lowpass[f] for f in fingers)>2. else 0.","balanced_ready_s=balanced_ready_s+dt if last['index_opposed'] and last['loads']['thumb']>.3 and last['loads']['index']>.3 and lowpass['thumb']>2. and lowpass['index']>2. else 0.")
needle=" pre=contact_T.copy();pre[2,3]+=.045\n q,pe,re=kin.solve"
replacement=""" if 'hand_in_knife' in row:
  assert args.teacher_target,'Geometry teacher is not a vision-only actor'
  contact_T=matrix(knife.data.root_pose_w.torch[0].cpu().numpy())@np.array(row['hand_in_knife'])
  (out/'geometry_teacher_target.json').write_text(json.dumps(dict(hand_target_world=contact_T.tolist(),source_grasp=str(args.grasp),privileged_teacher=True),indent=2))
 pre=contact_T.copy();pre[2,3]+=.045
 q,pe,re=kin.solve"""
assert needle in s;s=s.replace(needle,replacement,1)
needle="  phase='lift';end=contact_T.copy();end[2,3]+=args.lift\n  if args.lift_route:end=np.array(json.loads(args.lift_route.read_text())['end_hand_world'])\n  route(contact_T,end,args.lift_seconds,not args.freeze_lift)"
replacement="""  transfer_reference=np.array(last['relative_tool']);transfer_start_height=last['handle_height_m']
  phase='load_transfer';mid=contact_T.copy();mid[2,3]+=.012
  route(contact_T,mid,3.,True)
  (out/'load_transfer.json').write_text(json.dumps(last,indent=2));capture('load_transfer')
  if not(last['index_opposed'] and last['handle_height_m']>=initial_height+.006 and last['minimum_tool_height_m']>.003 and last['support_N']<.05):raise ValueError(('Load-transfer check failed',last['loads'],last['support_N'],last['handle_height_m']-initial_height))
  phase='lift';end=contact_T.copy();end[2,3]+=args.lift
  if args.lift_route:end=np.array(json.loads(args.lift_route.read_text())['end_hand_world'])
  route(mid,end,args.lift_seconds,not args.freeze_lift)"""
assert needle in s;s=s.replace(needle,replacement,1)
s=s.replace("  last=observe()", """  last=observe()
  if phase in ['load_transfer','lift'] and 'transfer_reference' in globals():
   rel=np.array(last['relative_tool']);translation=float(np.linalg.norm(rel[:3,3]-transfer_reference[:3,3]));rotation=float(Rotation.from_matrix(rel[:3,:3]@transfer_reference[:3,:3].T).magnitude());last.update(transfer_slip_m=translation,transfer_rotation_rad=rotation)
   if translation>.01 or rotation>.261799:
    (out/'retention_stop.json').write_text(json.dumps(last,indent=2));raise ValueError(('Retention stop during initial lift',translation,rotation))""",1)
ast.parse(s);(W/'teacher_pinch_v01.py').write_text(s)
(W/'pinch_override_v01.json').write_text(json.dumps({'grasp':str(W/'grasp_candidate_v01.json'),'thumb_effort':.62,'finger_effort':.164,'lift':.08,'lift_seconds':5.,'close_seconds':12.,'balance_timeout':8.,'render':True},indent=2))
(W/'reports/controller_v01_contract.json').write_text(json.dumps({'source':'rigid v46','geometry':'jointly reachable thumb/index pinch, unused fingers clear','normal_force_design_N':4.,'thumb_effort_request_Nm':.62,'index_effort_request_Nm':.164,'efforts_within_preserved_motor_limits':True,'control_hz':20,'physics_hz':1920,'physics_changes':None,'load_transfer_lift_m':.012,'main_command_lift_m':.08,'qualification_lift_m':.05,'hold_s':3,'all_original_stops_retained':True,'source_sha256':hashlib.sha256(s.encode()).hexdigest()},indent=2))

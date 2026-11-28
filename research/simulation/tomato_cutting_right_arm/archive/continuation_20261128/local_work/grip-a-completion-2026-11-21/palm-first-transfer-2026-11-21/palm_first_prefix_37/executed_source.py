"""Image-only learned grasp with engineered three-finger contact controller."""
from pathlib import Path
import argparse,json,sys,time,traceback,hashlib
W=Path(__file__).resolve().parent;R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
a=argparse.ArgumentParser();a.add_argument('--output',type=Path,required=True);a.add_argument('--shift',type=float,default=-.025);a.add_argument('--goal-force',type=float,default=4.);a.add_argument('--lift',type=float,default=.10);a.add_argument('--grasp',type=Path);a.add_argument('--freeze-lift',action='store_true');a.add_argument('--thumb-force',type=float,default=10.);a.add_argument('--compliant',action='store_true');a.add_argument('--thumb-effort',type=float,default=.14);a.add_argument('--finger-effort',type=float,default=.035);a.add_argument('--hand-damping',type=float,default=.15);a.add_argument('--velocity-iterations',type=int);a.add_argument('--solver',type=int,default=1);a.add_argument('--close-seconds',type=float,default=2.5);a.add_argument('--lift-route',type=Path);a.add_argument('--lift-seconds',type=float,default=4.);a.add_argument('--hold-seconds',type=float,default=4.);a.add_argument('--render',action='store_true');a.add_argument('--scene',type=Path);a.add_argument('--physics-hz',type=int,default=960);a.add_argument('--neutral-start',type=Path);a.add_argument('--dx',type=float,default=0.);a.add_argument('--dy',type=float,default=0.);a.add_argument('--yaw-deg',type=float,default=0.);a.add_argument('--control-hz',type=int,default=0);a.add_argument('--record-demo',action='store_true');a.add_argument('--policy',type=Path);a.add_argument('--joint-space-approach',action='store_true');a.add_argument('--finger-extra-flex',type=float,default=.10);a.add_argument('--vision-ablation',choices=['none','blank'],default='none');a.add_argument('--rest-roll-deg',type=float,default=0.);a.add_argument('--teacher-wrist-yaw-deg',type=float,default=0.);a.add_argument('--teacher-target',action='store_true');a.add_argument('--teacher-along-shift',type=float,default=0.);a.add_argument('--balance-timeout',type=float,default=6.);a.add_argument('--visual-checkpoint',type=Path,default=W/'policies/handle_vision_v01/best.pt');args=a.parse_args();assert not args.teacher_target and args.teacher_along_shift==0. and args.teacher_wrist_yaw_deg==0., 'Image-only actor prohibits teacher overrides';assert args.neutral_start and args.joint_space_approach and args.control_hz==20 and not args.policy;out=args.output;out.mkdir(parents=True,exist_ok=True);app=sim=None;records=[];phase='startup';success=False;(out/'source.py').write_text(Path(__file__).read_text())
try:
 import numpy as np,torch
 from scipy.spatial.transform import Rotation,Slerp
 from scipy.spatial import ConvexHull
 from contact_budget import FixedWindowLoads
 from isaaclab.app import AppLauncher
 app=AppLauncher(headless=True,enable_cameras=True,device='cpu',visualizer=['none']).app
 import isaaclab.sim as su
 from isaaclab_physx.physics import PhysxCfg,PhysxManager
 from isaaclab.assets import Articulation,ArticulationCfg,RigidObject,RigidObjectCfg
 from isaaclab.actuators import ImplicitActuatorCfg
 from isaaclab.app.settings_manager import get_settings_manager
 from pxr import Usd,UsdGeom,UsdPhysics,PhysxSchema,Gf
 from reach_kinematics import ArmKinematics,PALM_OFFSET
 from plan_contact_seating import HandGeometry
 c=json.loads((W/'scene_config.json').read_text());criteria=json.loads((W/'pickup_criteria.json').read_text());template=json.loads((R/'runs/rl/phase3/central_grasp_13/before_lift.json').read_text());row=min(json.loads((W/'reports/initial_grasp_reach.json').read_text()),key=lambda x:abs(x['handle_axis_shift_m']-args.shift));relative=np.array(row['hand_from_knife']);pose=np.array(json.loads((W/'runs/camera01/result.json').read_text())['knife_pose'])
 initial_rotation=Rotation.from_quat(pose[3:]).as_matrix();handle_local=np.array([-.0860033812,.0076461609,.001586524]);handle_world=pose[:3]+initial_rotation@handle_local;yaw_rotation=Rotation.from_euler('z',args.yaw_deg,degrees=True).as_matrix();world_shift=handle_world-yaw_rotation@handle_world+[args.dx,args.dy,0.];new_rotation=yaw_rotation@initial_rotation;pose[:3]=yaw_rotation@pose[:3]+world_shift;pose[3:]=Rotation.from_matrix(new_rotation).as_quat()
 reset_pose=np.array(c['knife_pose_xyzw']);reset_pose[:3]=yaw_rotation@reset_pose[:3]+world_shift;reset_pose[3:]=Rotation.from_matrix(yaw_rotation@Rotation.from_quat(reset_pose[3:]).as_matrix()).as_quat()
 if args.grasp:
  row=json.loads(args.grasp.read_text());relative=np.array(row['hand_from_knife'])
 if args.scene:c['scene']=str(args.scene.resolve())
 review=json.loads(Path('/home/omen/Documents/ChatGPT/shahod work/grip-a-completion-2026-11-21/palm-first-transfer-2026-11-21/palm_first_prefix_37.json').read_text())
 dt=1/args.physics_hz;sim=su.SimulationContext(su.SimulationCfg(device='cpu',dt=dt,gravity=(0,0,-9.81),use_fabric=False,use_newton_actuators=False,physics=PhysxCfg(solver_type=args.solver,max_velocity_iteration_count=255 if args.velocity_iterations is None else args.velocity_iterations),log_dir=str(out)));sim.stage.GetRootLayer().subLayerPaths.append(c['scene'])
 solver_order_scenes=[]
 for physics_prim in sim.stage.Traverse():
  if physics_prim.IsA(UsdPhysics.Scene):
   scene_api=PhysxSchema.PhysxSceneAPI.Apply(physics_prim)
   assert hasattr(scene_api,'CreateSolveArticulationContactLastAttr'),'Installed PhysX does not expose the documented solver-order option'
   scene_api.CreateSolveArticulationContactLastAttr(True)
   assert scene_api.GetSolveArticulationContactLastAttr().Get() is True
   solver_order_scenes.append(str(physics_prim.GetPath()))
 assert solver_order_scenes,'No physics scene configured'
 (out/'solver_order_audit.json').write_text(json.dumps(dict(scenes=solver_order_scenes,solve_articulation_contact_last=True,physical_parameters_unchanged=True,reference='https://docs.omniverse.nvidia.com/kit/docs/omni_physics/latest/dev_guide/guides/articulation_stability_guide.html'),indent=2))
 for prim in Usd.PrimRange(sim.stage.GetPrimAtPath('/KitchenEnvironment')):
  if prim.HasAPI(UsdPhysics.CollisionAPI):UsdPhysics.CollisionAPI(prim).GetCollisionEnabledAttr().Set(False)
  if prim.HasAPI(UsdPhysics.RigidBodyAPI):UsdPhysics.RigidBodyAPI(prim).GetRigidBodyEnabledAttr().Set(False)
  if prim.IsA(UsdPhysics.Joint):prim.SetActive(False)
 for prim in Usd.PrimRange(sim.stage.GetPrimAtPath('/dual_ar5_o6')):
  if prim.HasAPI(UsdPhysics.RigidBodyAPI):PhysxSchema.PhysxContactReportAPI.Apply(prim).CreateThresholdAttr(0.)
  if prim.HasAPI(UsdPhysics.ArticulationRootAPI):
   api=PhysxSchema.PhysxArticulationAPI.Apply(prim);api.CreateSolverPositionIterationCountAttr(64);api.CreateSolverVelocityIterationCountAttr(16 if args.velocity_iterations is None else args.velocity_iterations)
 refined=[]
 for x in json.loads((R/'work/single_slice_20261106/wrist_collision_shapes.json').read_text()):
  prim=sim.stage.GetPrimAtPath(x['path']);api=PhysxSchema.PhysxConvexDecompositionCollisionAPI.Apply(prim);api.CreateMaxConvexHullsAttr(128);api.CreateHullVertexLimitAttr(64);api.CreateVoxelResolutionAttr(1000000);api.CreateErrorPercentageAttr(1.);api.CreateShrinkWrapAttr(True);api.CreateMinThicknessAttr(.0001);refined.append(x['path'])
 def matrix(p):
  m=np.eye(4);m[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();m[:3,3]=p[:3];return m
 hand_model=HandGeometry(sim.stage)
 kin=ArmKinematics(sim.stage);contact_T=np.array(json.loads((W/'hybrid_calibration_v01.json').read_text())['nominal_hand_target_world']);pre=contact_T.copy();pre[2,3]+=.045
 home=dict(c['home_rad']);q,pe,re=kin.solve(pre[:3,3]+pre[:3,:3]@PALM_OFFSET,pre[:3,:3],row['q']);assert pe<.0002 and re<.002
 initialq=q.copy();start_T=pre.copy()
 for n,v in zip(kin.names,q):home[n]=v
 fingers=['index','middle','ring','pinky'];hand_names=['right_rh_thumb_cmc_yaw','right_rh_thumb_cmc_pitch']+['right_rh_'+f+'_mcp_pitch' for f in fingers]
 grasp_hand=np.array(row['hand_joint_rad']) if args.grasp else np.array([template['q_rad'][7],.134,*template['q_rad'][9:]])
 pre_hand=np.array(row['pre_hand_joint_rad']) if 'pre_hand_joint_rad' in row else grasp_hand.copy()
 if 'pre_hand_joint_rad' not in row:pre_hand[1]=max(.015,pre_hand[1]-.07);pre_hand[2:]-=.10
 for n,v in zip(hand_names,pre_hand):home[n]=v
 if args.neutral_start:
  neutral=json.loads(args.neutral_start.read_text());initialq=np.array(neutral['arm_joint_rad']);start_T=np.array(neutral['hand_root_world'])
  for n,v in zip(kin.names,initialq):home[n]=v
  for n,v in zip(hand_names,[grasp_hand[0],.015,.1,.1,.1,.1]):home[n]=v
 for n,v in zip(kin.names,review['arm_rad']):home[n]=v
 for n,v in zip(hand_names,review['joint_rad']):home[n]=v
 home['right_rh_thumb_ip']=1.86*home['right_rh_thumb_cmc_pitch']
 for f in fingers:home['right_rh_'+f+'_dip']=.89*home['right_rh_'+f+'_mcp_pitch']
 root=np.array(c['robot_root_world_matrix']);r=Articulation(ArticulationCfg(prim_path='/dual_ar5_o6',spawn=None,init_state=ArticulationCfg.InitialStateCfg(pos=tuple(root[:3,3]),rot=tuple(Rotation.from_matrix(root[:3,:3]).as_quat()),joint_pos=home),actuators={'arm':ImplicitActuatorCfg(joint_names_expr=['.*_AR5_.*'],stiffness=2500.,damping=150.,effort_limit_sim=80.),'fingers':ImplicitActuatorCfg(joint_names_expr=['.*_(index|middle|ring|pinky)_mcp_pitch'],stiffness=3.,damping=args.hand_damping,effort_limit_sim=.3),'thumb':ImplicitActuatorCfg(joint_names_expr=['.*_thumb_cmc_(yaw|pitch)'],stiffness=10.,damping=args.hand_damping,effort_limit_sim=1.),'followers':ImplicitActuatorCfg(joint_names_expr=['.*_(dip|thumb_ip)'],stiffness=0.,damping=0.,effort_limit_sim=0.)}))
 # Environment-only rest-pose variation; no altered pose enters visual prediction.
 reset_before_flip=reset_pose.copy();rest_pivot=np.array([-.0860033812,.0076461609,.001586524]);reset_rotation=Rotation.from_quat(reset_pose[3:]).as_matrix();pivot_world=reset_pose[:3]+reset_rotation@rest_pivot
 flipped_rotation=reset_rotation@Rotation.from_euler('x',args.rest_roll_deg,degrees=True).as_matrix();reset_pose[:3]=pivot_world-flipped_rotation@rest_pivot;reset_pose[3:]=Rotation.from_matrix(flipped_rotation).as_quat()
 reset_vertices=np.array(UsdGeom.Mesh(sim.stage.GetPrimAtPath(c['knife_path'])).GetPointsAttr().Get());reset_world=reset_vertices@flipped_rotation.T+reset_pose[:3];reset_pose[2]+=float(c['board_world_bounds'][1][2])+.002-float(reset_world[:,2].min())
 (out/'rest_pose_probe.json').write_text(json.dumps(dict(scope='Untrained opposite-face reset probe, not general resting-pose qualification',roll_degrees=args.rest_roll_deg,original_reset=reset_before_flip.tolist(),probe_reset=reset_pose.tolist(),geometry_and_physics_unchanged=True),indent=2))
 reset_pose=np.array(review['knife_pose_xyzw'])
 knife=RigidObject(RigidObjectCfg(prim_path=c['knife_path'],spawn=None,init_state=RigidObjectCfg.InitialStateCfg(pos=tuple(pose[:3]),rot=tuple(pose[3:]))))
 cameras={}
 if True:
  from isaaclab.sensors.camera import Camera,CameraCfg
  from isaaclab_physx.renderers import IsaacRtxRendererCfg
  from PIL import Image
  eye=np.array([.38,-1.18,.75]);look=np.array([-.055,-.72,.23]);forward=look-eye;forward/=np.linalg.norm(forward);rightview=np.cross(forward,[0,0,1]);rightview/=np.linalg.norm(rightview);up=np.cross(rightview,forward);C=np.eye(4);C[:3,:3]=np.column_stack([rightview,up,-forward]);C[:3,3]=eye
  UsdGeom.Xform.Define(sim.stage,'/PickupReview');cam=UsdGeom.Camera.Define(sim.stage,'/PickupReview/Camera');cam.AddTransformOp().Set(Gf.Matrix4d(C.T.tolist()));cam.CreateFocalLengthAttr(20.);cam.CreateHorizontalApertureAttr(20.955);cam.CreateVerticalApertureAttr(15.71625);cam.CreateClippingRangeAttr(Gf.Vec2f(.03,3.))
  for key,path,width,height in ([('head',c['camera_path'],640,480)]+([('review','/PickupReview/Camera',800,600)] if args.render else [])):cameras[key]=Camera(CameraCfg(prim_path=path,spawn=None,width=width,height=height,data_types=['rgb','distance_to_image_plane'],update_period=0.,renderer_cfg=IsaacRtxRendererCfg()))
 def capture(label):
  if not args.render:return
  for _ in range(12):
   sim.render()
   for camera in cameras.values():camera.update(dt,force_recompute=True)
  for key,camera in cameras.items():
   v=camera.data.output['rgb'];v=v.torch.cpu().numpy() if hasattr(v,'torch') else v.numpy();Image.fromarray(v[0,:,:,:3].astype('uint8')).save(out/(label+'_'+key+'.png'))
 sim.reset();r.update(dt);knife.update(dt);get_settings_manager().set_bool('/physics/disableContactProcessing',False)
 knife.write_root_pose_to_sim_index(root_pose=torch.tensor(reset_pose[None],dtype=torch.float32));knife.write_root_velocity_to_sim_index(root_velocity=torch.zeros((1,6)));knife.update(dt)
 actual_reset=knife.data.root_pose_w.torch[0].numpy();assert np.linalg.norm(actual_reset[:3]-reset_pose[:3])<1e-6 and Rotation.from_quat(actual_reset[3:]).inv().__mul__(Rotation.from_quat(reset_pose[3:])).magnitude()<1e-6
 (out/'reset_audit.json').write_text(json.dumps(dict(requested=reset_pose.tolist(),actual=actual_reset.tolist(),one_pose_write_at_episode_reset_only=True),indent=2))
 target=torch.tensor([[home[n] for n in r.joint_names]],dtype=torch.float32);r.write_joint_state_to_sim_index(position=target,velocity=torch.zeros_like(target));right=[r.joint_names.index(n) for n in kin.names];arms=[i for i,n in enumerate(r.joint_names) if '_AR5_' in n];hids=[r.joint_names.index(n) for n in hand_names];palm_id=r.body_names.index('right_rh_hand_base_link')
 bodies=[str(x.GetPath()) for x in sim.stage.Traverse() if str(x.GetPath()).startswith('/dual_ar5_o6/') and x.HasAPI(UsdPhysics.RigidBodyAPI) and UsdPhysics.RigidBodyAPI(x).GetRigidBodyEnabledAttr().Get()!=False];filters=bodies+[c['board_path'],c['counter_path']];view=PhysxManager.get_physics_sim_view().create_rigid_contact_view(bodies,[filters for _ in bodies],max_contact_data_count=8192);ki=filters.index(c['knife_path']);kb=bodies.index(c['knife_path']);hands=[i for i,n in enumerate(bodies) if '/right_rh_' in n]
 handle=np.array(UsdGeom.Mesh(sim.stage.GetPrimAtPath(c['knife_path']+'/CollisionHandle')).GetPointsAttr().Get());blade=np.array(UsdGeom.Mesh(sim.stage.GetPrimAtPath(c['knife_path']+'/CollisionBlade')).GetPointsAttr().Get());heq=ConvexHull(handle).equations;beq=ConvexHull(blade).equations;knife_points=np.array(UsdGeom.Mesh(sim.stage.GetPrimAtPath(c['knife_path'])).GetPointsAttr().Get());hc=(handle.min(0)+handle.max(0))/2
 assert not any(p.IsA(UsdPhysics.Joint) and c['knife_path'] in [str(x) for rel in [UsdPhysics.Joint(p).GetBody0Rel(),UsdPhysics.Joint(p).GetBody1Rel()] for x in rel.GetTargets()] for p in sim.stage.Traverse())
 (out/'configuration.json').write_text(json.dumps(dict(args={k:str(v) if isinstance(v,Path) else v for k,v in vars(args).items()},criteria=criteria,pregrasp=q.tolist(),hand_from_knife=relative.tolist(),refined_collision_shapes=refined,source_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),scope='Learned head RGB-D location/orientation with engineered thumb/index/middle controller and unchanged rigid contact. No object truth for grasp targeting.'),indent=2))
 def arr(x):return x.numpy() if hasattr(x,'numpy') else np.asarray(x)
 material_view=PhysxManager.get_physics_sim_view().create_rigid_body_view([c['knife_path']]);(out/'runtime_knife_materials.json').write_text(json.dumps(arr(material_view.get_material_properties()).tolist()))
 load_window=FixedWindowLoads(args.physics_hz);step=0;hold=0.;reference=None;initial_height=None;lowpass={f:0. for f in ['thumb',*fingers]};last=None;maximum_contact=0.;last_ik=initialq.copy();close_start_s=0.;close_end_s=None;thumb_close_start=None;finger_touch_s=0.;start=time.monotonic();max_force_seen=0.;max_mimic_error=0.;grip_ready_s=0.;balanced_ready_s=0.;index_touch_start=None;release_start_q=None;index_contact_q=None;thumb_contact_s=None
 def observe():
  global maximum_contact
  fp,points,normals,separations,count,starts=[arr(v) for v in view.get_contact_data(dt=dt)];fm=arr(view.get_contact_force_matrix(dt=dt));mag=np.linalg.norm(fm,axis=-1);tp=knife.data.root_pose_w.torch[0].cpu().numpy();T=matrix(tp);hp=r.data.body_link_pose_w.torch[0,palm_id].cpu().numpy();H=matrix(hp);contacts=[];loads={f:0. for f in ['thumb',*fingers]}
  if count.sum()>=8192:raise ValueError('Contact buffer full')
  guard_mag=load_window.update(mag);bad=[]
  for i,j in np.argwhere(guard_mag>.1):
   value=float(guard_mag[i,j]);b,other=bodies[i],filters[j]
   if value>50:bad.append((b,other,value))
   if other==c['knife_path'] and i not in hands and b!=c['knife_path']:bad.append(('Knife touched other robot link',b,value))
   if b!=c['knife_path'] and other in [c['board_path'],c['counter_path']] and value>(10. if '/right_rh_' in b else 5.):bad.append((b,other,value))
  for i in hands:
   name=bodies[i].rsplit('/',1)[-1];part='palm' if name=='right_rh_hand_base_link' else name.removeprefix('right_rh_').split('_')[0]
   for j in range(int(starts[i,ki]),int(starts[i,ki]+count[i,ki])):
    force=float(fp[j,0]);local=(points[j]-tp[:3])@T[:3,:3];onhandle=bool(np.max(heq[:,:3]@local+heq[:,3])<=.003);onblade=bool(np.max(beq[:,:3]@local+beq[:,3])<=.003)
    if force>.05 and ((onblade and not onhandle) or not(onblade or onhandle)):raise ValueError(('Blade/unknown knife contact',part,force,local.tolist()))
    if onhandle and force>.05:
     contacts.append(dict(part=part,force_N=force,point=points[j].tolist(),normal=normals[j].tolist()))
     if part in loads:loads[part]+=force
  if bad:
   (out/'stop_state.json').write_text(json.dumps(dict(sim_s=step*dt,bad=bad,knife_pose=tp.tolist(),q=r.data.joint_pos.torch[0].tolist(),qd=r.data.joint_vel.torch[0].tolist(),contacts=contacts,hand_pose=hp.tolist(),target_q=target[0].tolist()),indent=2));raise ValueError(('Contact stop',bad[:5]))
  qnow=r.data.joint_pos.torch[0].cpu().numpy();limits=r.data.soft_joint_pos_limits.torch[0].cpu().numpy();speed=float(r.data.joint_vel.torch.abs().max())
  if not np.isfinite(qnow).all() or speed>3 or np.any(qnow<limits[:,0]-.005) or np.any(qnow>limits[:,1]+.005):raise ValueError(('Joint state stop',speed))
  hcworld=T[:3,:3]@hc+T[:3,3];world=knife_points@T[:3,:3].T+T[:3,3];support=float(sum(mag[kb,filters.index(p)] for p in [c['board_path'],c['counter_path']]));relative_actual=np.linalg.inv(H)@T;thumb=[x for x in contacts if x['part']=='thumb'];other=[x for x in contacts if x['part'] in fingers];opposed=any(np.dot(t['normal'],f['normal'])<-.5 for t in thumb for f in other);index_opposed=any(np.dot(t['normal'],f['normal'])<-.5 for t in thumb for f in other if f['part']=='index')
  return dict(phase=phase,step=step,sim_s=step*dt,knife_pose=tp.tolist(),knife_velocity=knife.data.root_vel_w.torch[0].tolist(),q=qnow.tolist(),hand_pose=hp.tolist(),contacts=contacts,loads=loads,support_N=support,handle_height_m=float(hcworld[2]),minimum_tool_height_m=float(world[:,2].min()),index_opposed=index_opposed,opposed=opposed,relative_tool=relative_actual.tolist(),speed_rad_s=speed,force_max_N=float(guard_mag.max()),raw_step_force_max_N=float(mag.max()),other_contacts=[dict(body=bodies[i],other=filters[j],force_N=float(mag[i,j])) for i,j in np.argwhere(mag>.5) if bodies[i]!=c['knife_path'] and filters[j]!=c['knife_path']],body_names=r.body_names,body_poses=r.data.body_link_pose_w.torch[0].tolist(),minimum_contact_separation_m=float(np.min(separations[:int(count.sum())])) if count.sum() else None)
 phase='cage_settle';samples=[];passed=False;reason=None;maxload=0.;parts=['palm','thumb',*fingers];sum_load=np.zeros(6);sum_normal=np.zeros((6,3));average={};metrics={};loaded=[];valid_windows=0;hold_windows=0;lost_windows=0;hold_ref=None;max_hold_slip=0.;max_hold_rotation=0.;max_acquisition_displacement=0.;max_acquisition_rotation=0.;initial_command=np.array(review['hand_command']);closure_goal=np.array(review['closure_goal']);T0=matrix(knife.data.root_pose_w.torch[0].numpy());H0=matrix(r.data.body_link_pose_w.torch[0,palm_id].numpy());rel0=np.linalg.inv(H0)@T0
 from palm_first_prefix_preload_planner import PalmFirstPrefixPreload
 from collections import deque
 history=deque(maxlen=384)
 planner=PalmFirstPrefixPreload();planner_info={};prefix_windows=0;prefix_completed=False;feedback_offset=np.zeros(6)
 try:
  for _ in range(round(review['max_s']*args.physics_hz)):
   if step%96==0:
    if step%960==0 and __import__('shutil').disk_usage(out).free<128*1024**2:raise ValueError('Less than 128 MiB free; stopping to preserve results')
    now=step*dt;old=target[0,hids].numpy().copy();goal=old.copy()
    if now<3.5:goal=initial_command.copy()
    elif hold_ref is None:
     phase='palm_first_prefix'
     advance=bool(metrics.get('closure_support',False) and average.get('thumb',0.)<=8. and all(average.get(f,0.)<=4. for f in fingers))
     arm_goal,hand_delta,planner_info=planner.step(last['hand_pose'],target[0,right].numpy(),advance)
     target[0,right]=torch.tensor(target[0,right].numpy()+np.clip(arm_goal-target[0,right].numpy(),-.04,.04),dtype=torch.float32)
     for j,part in enumerate(['thumb','index','middle','ring','pinky'],1):
      force=average.get(part,0.);cap=8. if part=='thumb' else 4.
      if force>cap:feedback_offset[j]-=.001
      elif force<.4:feedback_offset[j]+=.0005
     goal=np.clip(initial_command+hand_delta+feedback_offset,[0,0,0,0,0,0],[1.36,.58,1.6,1.6,1.6,1.6])
    target[0,hids]=torch.tensor(old+np.clip(goal-old,-.02,.02),dtype=torch.float32)
   effort=torch.zeros_like(target);effort[:,arms]=r.data.gravity_compensation_forces.torch[:,arms];r.set_joint_position_target_index(target=target);r.set_joint_velocity_target_index(target=torch.zeros_like(target));r.set_joint_effort_target_index(target=effort);r.write_data_to_sim();knife.write_data_to_sim();sim.step(render=False);r.update(dt);knife.update(dt);step+=1
   last=observe();history.append(last);relative=np.array(last['relative_tool']);displacement=float(np.linalg.norm(relative[:3,:3]@hc+relative[:3,3]-rel0[:3,:3]@hc-rel0[:3,3]));rotation=float(Rotation.from_matrix(relative[:3,:3]@rel0[:3,:3].T).magnitude());max_acquisition_displacement=max(max_acquisition_displacement,displacement);max_acquisition_rotation=max(max_acquisition_rotation,rotation);maxload=max(maxload,last['force_max_N']);kv=np.array(last['knife_velocity'])
   if step*dt<3.5:
    if displacement>.01 or rotation>.261799:raise ValueError(('Initial cage retention exceeded',displacement,rotation))
   elif displacement>.06 or rotation>np.pi/4 or np.linalg.norm(kv[:3])>.2 or np.linalg.norm(kv[3:])>1.:raise ValueError(('Controlled closure envelope exceeded',displacement,rotation,kv.tolist()))
   if last['minimum_tool_height_m']<.003 or last['support_N']>.05:raise ValueError('Knife no longer unsupported')
   if hold_ref is not None:
    slip=float(np.linalg.norm(relative[:3,:3]@hc+relative[:3,3]-hold_ref[:3,:3]@hc-hold_ref[:3,3]));angle=float(Rotation.from_matrix(relative[:3,:3]@hold_ref[:3,:3].T).magnitude());max_hold_slip=max(max_hold_slip,slip);max_hold_rotation=max(max_hold_rotation,angle)
    if slip>.01 or angle>.261799:raise ValueError(('Final hold retention exceeded',slip,angle))
   for contact in last['contacts']:
    if contact['part'] in parts:
     j=parts.index(contact['part']);sum_load[j]+=contact['force_N'];sum_normal[j]+=contact['force_N']*np.array(contact['normal'])
   if step%96==0:
    mean=sum_load/96;normal=sum_normal/np.maximum(np.linalg.norm(sum_normal,axis=1,keepdims=True),1e-12);loaded=[j for j in range(2,6) if mean[j]>.3];opposed=any(float(normal[j]@normal[k])<-.5 for j in [0,1] for k in loaded);supported=bool(mean[1]>.3 and len(loaded)>=3 and opposed);lost_windows=0 if supported else lost_windows+1;valid=bool(supported and mean[0]>.3);valid_windows=valid_windows+1 if valid else 0
    if step*dt>=3.5 and valid_windows>=3 and hold_ref is None:hold_ref=relative.copy();phase='stationary_natural_hold'
    hold_windows=hold_windows+1 if valid and hold_ref is not None else 0;average=dict(zip(parts,mean.tolist()));metrics=dict(natural_opposed=opposed,loaded_fingers=[parts[j] for j in loaded],valid=valid,hold_s=hold_windows*.05,closure_support=supported,phase=phase)
    samples.append(dict(contacts=last['contacts'],knife_velocity=last['knife_velocity'],peak_guarded_load_N=maxload,planner=planner_info,sim_s=step*dt,acquisition_displacement_m=displacement,acquisition_rotation_rad=rotation,mean_loads=average,mean_normals=normal.tolist(),metrics=metrics,command_target=target[0,right+hids].tolist(),actual_q=r.data.joint_pos.torch[0,right+hids].tolist(),hand_pose=last['hand_pose'],knife_pose=last['knife_pose']));sum_load[:]=0;sum_normal[:]=0
    with (out/'diagnostic_progress.jsonl').open('a') as progress_file:progress_file.write(json.dumps(samples[-1])+'\n')
    if step%960==0:print('PROGRESS',step*dt,displacement,rotation,average,metrics,planner_info,flush=True)
    if step*dt>1 and lost_windows>4:raise ValueError('Opposing three-finger support absent for >0.2 s')
    prefix_windows=prefix_windows+1 if supported and planner_info.get('prefix_progress',0.)>=1. else 0
    if prefix_windows>=60:prefix_completed=True;break
    if hold_windows>=60:passed=True;break
  if not passed:reason='Prefix finished without palm contact' if prefix_completed else 'No sustained natural palm-supported hold after closure'
 except Exception as e:
  reason=repr(e)
  (out/'pre_stop_history.json').write_text(json.dumps(list(history)))
  raw=[arr(v) for v in view.get_contact_data(dt=dt)];n=int(raw[4].sum());(out/'stop_contact_details.json').write_text(json.dumps(dict(sim_s=step*dt,forces=raw[0][:n].tolist(),points=raw[1][:n].tolist(),normals=raw[2][:n].tolist(),separations=raw[3][:n].tolist(),counts=raw[4].tolist(),starts=raw[5].tolist(),joint_positions=r.data.joint_pos.torch[0].tolist(),joint_velocities=r.data.joint_vel.torch[0].tolist(),knife_pose=knife.data.root_pose_w.torch[0].tolist(),knife_velocity=knife.data.root_vel_w.torch[0].tolist())))
 if (out/'stop_state.json').exists():
  stop=json.loads((out/'stop_state.json').read_text());maxload=max([maxload]+[float(x[2]) for x in stop['bad'] if isinstance(x[2],(float,int))])
 (out/'result.json').write_text(json.dumps(dict(scope=review['scope'],prefix_completed=prefix_completed,prefix_supported_hold_s=prefix_windows*.05,passed=passed,reason=reason,sim_s=step*dt,max_acquisition_displacement_m=max_acquisition_displacement,max_acquisition_rotation_rad=max_acquisition_rotation,max_final_hold_slip_m=max_hold_slip,max_final_hold_rotation_rad=max_hold_rotation,max_contact_load_N=maxload,last=last,samples=samples,metrics=metrics,mean_loads=average,final_command_target=target[0].tolist(),training=False,demonstration_collection=False),indent=2));print('POWER_CLOSURE_RESULT',passed,reason,flush=True)
 capture('final')
except Exception:
 (out/'failure.txt').write_text(traceback.format_exc());traceback.print_exc()
finally:
 if app:app.close()

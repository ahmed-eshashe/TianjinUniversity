"""Prospective kinematic workspace screen for a frozen grasp controller; no native outcomes."""
from pathlib import Path
import json,sys,collections
import numpy as np
from scipy.spatial.transform import Rotation
from pxr import Usd,UsdGeom
OUT=Path('/home/omen/Documents/ChatGPT/shahod work/knife-pickup-recording-pilot-2026-11-18');W=Path('/home/omen/Documents/Codex/experiments/vision_knife_pickup_guarded_approach_20261115_v52');R=Path('/home/omen/teamwork_projects/tomato_cutting_right_arm');sys.path[:0]=[str(R/'scripts'),str(R/'rl')]
from reach_kinematics import ArmKinematics,PALM_OFFSET
from plan_contact_seating import HandGeometry
sys.path.insert(0,str(W))
from motion_preflight import preflight
assert not (OUT/'fresh_test_manifest.json').exists()
c=json.loads((W/'scene_config.json').read_text());g=json.loads((W/'reports/pinch_geometry02.json').read_text());H0=np.array(json.loads((W/'grasp_calibration_v02.json').read_text())['nominal_hand_target_world']);p0=np.array(json.loads((W/'runs/camera01/result.json').read_text())['knife_pose']);local_pivot=np.array([-.0860033812,.0076461609,.001586524]);pivot=p0[:3]+Rotation.from_quat(p0[3:]).apply(local_pivot);reset=np.array(c['knife_pose_xyzw']);lo,hi=np.array(c['board_world_bounds']);neutral=json.loads((W/'reports/neutral_start.json').read_text())['arm_joint_rad']
cal9=np.array(json.loads((W/'tripod_visual_calibration_v03.json').read_text())['base_hand_to_pinch_hand']);cal10=np.array(json.loads((W/'reachable_tripod_calibration_v01.json').read_text())['base_hand_to_alternative_hand']);grips={i:json.loads((W/f'grasp_candidate_v{i:02d}.json').read_text()) for i in [9,10]}
# Normalize frozen training-label hand frames back to the unperturbed placement.
# This accounts for each trained knife's grasp offset and settled face height.
S=W.parent/'vision_knife_pickup_generalization_20261114_v33'
label_metadata=S/'grasp_data_v05/metadata.json'
label_rows=json.loads(label_metadata.read_text())['samples'];family_bases={};references=[]
for family in ['short','wide','medium']:
 for face in [0,180]:
  label=next(x for x in label_rows if x['family']==family and x['face']==face and x['split']=='train')
  meta=json.loads(Path(label['source']).read_text());ep=meta['episode'];Q=Rotation.from_euler('z',ep['yaw_deg'],degrees=True).as_matrix();D=np.eye(4);D[:3,:3]=Q;D[:3,3]=pivot-Q@pivot+[ep['dx'],ep['dy'],0.]
  family_bases[(family,face)]=np.linalg.inv(D)@np.array(label['hand_target_world']);references.append(label['source'])
(OUT/'screen_reference_paths.json').write_text(json.dumps([str(label_metadata),str(S/'grasp_targets_v02_candidate.json'),*references],indent=2)+'\n')
prior=[]
for directory in W.parent.glob('vision_knife_pickup*'):
 if directory==OUT:continue
 for f in list(directory.glob('fresh_test_manifest*.json'))+[directory/'generalization_curriculum_v01.json']:
  if f.exists():prior+=json.loads(f.read_text()).get('episodes',[])
for directory in W.parent.glob('vision_knife_pickup*'):
 for cf in directory.glob('datasets/**/configuration.json'):
  try:
   a=json.loads(cf.read_text()).get('args',{});scene=str(a.get('scene',''))
   family='short' if 'short_blade' in scene else 'wide' if 'wide_handle' in scene else 'medium' if 'medium_original' in scene else None
   if family and all(k in a for k in ['dx','dy','yaw_deg']):prior.append(dict(family=family,rest_roll_deg=a.get('rest_roll_deg',0),**{k:a[k] for k in ['dx','dy','yaw_deg']}))
  except (ValueError,KeyError):pass
assets={'short':'knife_short_blade_v02.usda','wide':'compact_wide_handle_v01.usda','medium':'medium_original_handle_v01.usda'};rng=np.random.default_rng(2026111801);rows=[];audit=[]
for family,asset in assets.items():
 stage=Usd.Stage.Open(str(W/asset));kin=ArmKinematics(stage);kin.lower[3]=max(kin.lower[3],.04) if family=='short' else kin.lower[3];hand=HandGeometry(stage);points=np.array(UsdGeom.Mesh(stage.GetPrimAtPath(c['knife_path'])).GetPointsAttr().Get())
 for face in [0,180]:
  accepted=0;counts=collections.Counter()
  for attempt in range(600):
   if accepted==1:break
   dx,dy,yaw=float(rng.uniform(-.065,.065)),float(rng.uniform(-.09,0.)),float(rng.uniform(-25,25));Q=Rotation.from_euler('z',yaw,degrees=True).as_matrix();shift=pivot-Q@pivot+np.array([dx,dy,0.]);M=Q@Rotation.from_quat(reset[3:]).as_matrix();pos=Q@reset[:3]+shift;oldpivot=pos+M@local_pivot;M=M@Rotation.from_euler('x',face,degrees=True).as_matrix();pos=oldpivot-M@local_pivot;v=points@M.T+pos;margin=float(np.minimum(v[:,:2].min(0)-lo[:2],hi[:2]-v[:,:2].max(0)).min());reason=None;checks=[]
   if margin<.008:reason='whole_tool_board_margin'
   if not reason and any(e.get('family')==family and e.get('rest_roll_deg')==face and all(k in e for k in ['dx','dy','yaw_deg']) and np.hypot(dx-e['dx'],dy-e['dy'])<.005 and abs(yaw-e['yaw_deg'])<2. for e in prior+rows):reason='near_previous_placement'
   D=np.eye(4);D[:3,:3]=Q;D[:3,3]=shift
   if not reason:
    for dh in [-.001,.001]:
     B=D@family_bases[(family,face)];B[2,3]+=dh;T=B.copy();seed=g['q'];variant='wide_support'
     if family in ['short','medium']:
      T=B@cal9;seed=neutral if family=='short' else grips[9]['q'];q,pe,re=kin.solve(T[:3,3]+T[:3,:3]@PALM_OFFSET,T[:3,:3],seed);variant='tripod09';grip=grips[9]
      if pe>.001 or re>.006:T=B@cal10;variant='tripod10';grip=grips[10];seed=neutral if family=='short' else grips[10]['q']
      pre_hand=np.array(grip['pre_hand_joint_rad']).copy()
      if family=='short' and variant=='tripod09':pre_hand[2]=min(pre_hand[2],.72)
      links=hand.transforms(pre_hand);gap=min((vv@(T@links[name])[:3,:3].T+(T@links[name])[:3,3])[:,2].min()-hi[2] for name,(vv,eq) in hand.meshes.items());adjust=max(0,.0015-gap) if family=='short' else 0.
      if adjust>.004:reason='board_clearance_adjustment';break
      T[2,3]+=adjust
     lift=.12 if family=='wide' else .08
     base_seed=np.array(seed).copy();errs=[]
     for z in [0.,.025,.045,lift]:
      q,pe,re=kin.solve(T[:3,3]+[0,0,z]+T[:3,:3]@PALM_OFFSET,T[:3,:3],seed);errs.append([pe,re,float(q[3])]);seed=q
      if pe>.00015 or re>.0015 or abs(q[3]-.0686)<.10 or q[1]>1.85 or abs(q[5])>.88:reason='actual_grasp_kinematics';break
     if not reason:
      pre=T.copy();pre[2,3]+=.045;end=T.copy();end[2,3]+=lift;pq,pe,re=kin.solve(pre[:3,3]+pre[:3,:3]@PALM_OFFSET,pre[:3,:3],base_seed)
      report=preflight(kin,neutral,pq,pre,T,end,via_transfer=(family!='wide'))
      if not report['accepted'] or report.get('maximum_wrist_abs_rad',100)>.88 or report.get('maximum_shoulder_rad',100)>1.85:reason='full_command_corridor'
     checks.append(dict(height_offset_m=dh,variant=variant,errors=errs))
     if reason:break
   counts[reason or 'accepted']+=1
   audit.append(dict(family=family,face=face,dx=dx,dy=dy,yaw_deg=yaw,accepted=not reason,reason=reason,board_margin_m=margin,kinematics=checks))
   if reason:continue
   rows.append(dict(id=f'recording_pilot_{family}_face{face}_{accepted:02d}',split='development_pilot',family=family,scene=str(W/asset),rest_roll_deg=face,dx=dx,dy=dy,yaw_deg=yaw,board_margin_m=margin,ik_checks=checks));accepted+=1
  assert accepted==1,(family,face,counts)
  print(family,face,dict(counts),flush=True)
manifest=dict(seed=2026111801,episodes=rows,scope='Three trained models;two flat faces;actual-grasp reachable subset of requested board rectangle. Not full rectangle/whole-board qualification. Previous v44broad-rectangle gate remains failed.',partition='Development recording pilot only; no native execution; not independent final evaluation.',geometric_screen=json.loads((OUT/'EVALUATION_PLAN.json').read_text())['geometric_screen'],screened=len(audit),geometrically_excluded=len(audit)-len(rows),screen_exclusions=dict(collections.Counter(a['reason'] for a in audit if a['reason'])),sampled_ranges={k:[min(r[k] for r in rows),max(r[k] for r in rows)] for k in ['dx','dy','yaw_deg']})
(OUT/'fresh_test_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(OUT/'workspace_screen_audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(manifest['sampled_ranges'])

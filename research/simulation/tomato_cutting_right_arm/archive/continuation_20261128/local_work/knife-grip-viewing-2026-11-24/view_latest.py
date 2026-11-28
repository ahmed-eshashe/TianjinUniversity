from pathlib import Path
import json,time,hashlib,datetime,traceback
import numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent
BASE=P.parent/'grip-a-completion-2026-11-21/coordinated-contact-seating-2026-11-23';N=BASE/'native_release_orientation_27'
for f,h in json.loads((BASE/'native_release_orientation_27_hashes.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h,f
out=P/('usd_replay_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S'));out.mkdir()
(out/'source.py').write_text(Path(__file__).read_text())
saved=json.loads((N/'trajectory.json').read_text());args=json.loads((N/'launch_args.json').read_text());cfg=json.loads((Path(args['scene']).parent/'scene_config.json').read_text())
from isaaclab.app import AppLauncher
app=AppLauncher(headless=False,enable_cameras=True,device='cpu',visualizer=['kit']).app
try:
 import omni.usd,omni.ui as ui,omni.timeline
 from pxr import Usd,UsdGeom,Gf
 from omni.kit.viewport.utility import get_active_viewport
 context=omni.usd.get_context();context.open_stage(args['scene'])
 for _ in range(30):app.update()
 stage=context.get_stage();stage.SetEditTarget(stage.GetSessionLayer())
 omni.timeline.get_timeline_interface().stop()
 def world_matrix(p):
  m=np.eye(4);m[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();m[:3,3]=p[:3];return Gf.Matrix4d(m.T.tolist())
 names=saved[0]['body_names'];mapping={}
 for prim in stage.Traverse():
  if str(prim.GetPath()).startswith('/dual_ar5_o6/') and prim.GetName() in names:
   assert prim.GetName() not in mapping,prim.GetName()
   mapping[prim.GetName()]=prim
 assert set(mapping)==set(names),(set(names)-set(mapping))
 def make_op(prim):
  xf=UsdGeom.Xformable(prim);op=xf.MakeMatrixXform();xf.SetResetXformStack(True);return op
 ops=[make_op(mapping[name]) for name in names];knifeop=make_op(stage.GetPrimAtPath(cfg['knife_path']))
 eye=np.array([.38,-1.18,.75]);look=np.array([-.055,-.72,.23]);forward=look-eye;forward/=np.linalg.norm(forward);right=np.cross(forward,[0,0,1]);right/=np.linalg.norm(right);up=np.cross(right,forward);C=np.eye(4);C[:3,:3]=np.column_stack([right,up,-forward]);C[:3,3]=eye
 UsdGeom.Xform.Define(stage,'/ReplayView');camera=UsdGeom.Camera.Define(stage,'/ReplayView/Camera');camera.MakeMatrixXform().Set(Gf.Matrix4d(C.T.tolist()));camera.CreateFocalLengthAttr(20.);camera.CreateHorizontalApertureAttr(20.955);camera.CreateClippingRangeAttr(Gf.Vec2f(.03,3.))
 viewport=get_active_viewport();viewport.set_active_camera('/ReplayView/Camera')
 stamps=np.array([s['sim_s'] for s in saved]);end=float(stamps[-1]);entry=float(json.loads((N/'palm_measured_start.json').read_text())['sim_s'])
 play={'on':True,'last':time.monotonic(),'frame':-1};win=ui.Window('Knife grip replay',width=430,height=245);win.position_x=980;win.position_y=70
 with win.frame:
  with ui.VStack(spacing=5):
   ui.Label('RECORDED MOTION - no physics re-simulation',height=23)
   ui.Label('Trial 27: supported stop; palm grip not achieved.',height=23)
   slider=ui.FloatSlider(min=float(stamps[0]),max=end,height=22);slider.model.set_value(float(stamps[0]))
   status=ui.Label('Loading...',height=24)
   def jump(t):slider.model.set_value(float(t));play['last']=time.monotonic();play['frame']=-1
   def toggle():play['on']=not play['on'];play['last']=time.monotonic()
   def final_pose():play['on']=False;jump(end)
   def restart():play['on']=True;jump(stamps[0])
   with ui.HStack(height=28):
    ui.Button('Play / Pause',clicked_fn=toggle);ui.Button('Restart',clicked_fn=restart)
   with ui.HStack(height=28):
    ui.Button('Entry / inward',clicked_fn=lambda:jump(entry));ui.Button('Stopped grip',clicked_fn=final_pose)
   with ui.HStack(height=25):
    ui.Label('Speed',width=60);speed=ui.FloatSlider(min=.1,max=2.);speed.model.set_value(.5)
   ui.Label('Looping replay. Scrub time; orbit/zoom the viewport.',height=23)
 audit=[];last_audit=-10;control_path=out/'viewer_command.json'
 print('REPLAY_READY',out,flush=True)
 (P/'current_viewer.json').write_text(json.dumps(dict(output=str(out),command_file=str(control_path))))
 while app.is_running():
  # External viewing commands are only pause/seek controls for display validation.
  if control_path.exists():
   command=json.loads(control_path.read_text());control_path.unlink()
   if 'time' in command:jump(command['time'])
   if 'playing' in command:play['on']=bool(command['playing'])
  now=time.monotonic();elapsed=min(now-play['last'],.2);play['last']=now;t=slider.model.get_value_as_float()
  if play['on']:
   t=min(end,t+elapsed*speed.model.get_value_as_float());slider.model.set_value(t)
   if t>=end:jump(stamps[0]);t=float(stamps[0])
  idx=int(np.clip(np.searchsorted(stamps,t),0,len(saved)-1))
  if idx!=play['frame']:
   state=saved[idx]
   for op,pose in zip(ops,state['body_poses']):op.Set(world_matrix(pose))
   knifeop.Set(world_matrix(state['knife_pose']))
   status.text=f"{t:.2f} / {end:.2f} s | {state['phase']} | Ring {state['loads']['ring']:.3f} N"
   if abs(t-last_audit)>=1 or play['frame']<0:
    cache=UsdGeom.XformCache();name='right_rh_hand_base_link';actual=np.array(cache.GetLocalToWorldTransform(mapping[name])).T;desired=np.array(world_matrix(state['body_poses'][names.index(name)])).T;err=float(np.max(abs(actual-desired)));assert err<1e-6
    audit.append(dict(time=t,frame=idx,hand_world_position=actual[:3,3].tolist(),matrix_error=err));(out/'display_transform_checks.json').write_text(json.dumps(audit,indent=2));last_audit=t
   play['frame']=idx
  app.update();time.sleep(.01)
except BaseException:
 (out/'failure.txt').write_text(traceback.format_exc());traceback.print_exc()
finally:app.close()

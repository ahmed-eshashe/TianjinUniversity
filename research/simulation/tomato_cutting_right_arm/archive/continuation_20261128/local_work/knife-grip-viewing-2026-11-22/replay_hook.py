 # Visual replay only. Never call tick or sim.step: saved states are displayed.
 import omni.ui as ui
 from omni.kit.viewport.utility import get_active_viewport
 saved=json.loads((replay_run/'trajectory.json').read_text())
 assert r.joint_names==json.loads((replay_run/'joint_names.json').read_text())['all']
 stamps=np.array([s['sim_s'] for s in saved]);end_time=float(stamps[-1]);entry_time=float(json.loads((replay_run/'palm_measured_start.json').read_text())['sim_s'])
 viewport=get_active_viewport()
 if viewport:viewport.set_active_camera('/PickupReview/Camera')
 play={'on':True,'last':time.monotonic(),'frame':-1}
 win=ui.Window('Knife grip — recorded simulation replay',width=560,height=245)
 with win.frame:
  with ui.VStack(spacing=6):
   ui.Label('Recorded Isaac Sim result • no new physics test',height=23)
   ui.Label('Board-supported grip; palm seating and lift are NOT complete.',height=23)
   slider=ui.FloatSlider(min=float(stamps[0]),max=end_time,height=22)
   slider.model.set_value(float(stamps[0]))
   status=ui.Label('Loading replay...',height=24)
   def jump(t):
    slider.model.set_value(float(t));play['last']=time.monotonic();play['frame']=-1
   def toggle():
    play['on']=not play['on'];play['last']=time.monotonic()
   def final_pose():
    play['on']=False;jump(end_time)
   with ui.HStack(height=28):
    ui.Button('Play / Pause',clicked_fn=toggle)
    ui.Button('Restart',clicked_fn=lambda:jump(stamps[0]))
    ui.Button('Inward motion',clicked_fn=lambda:jump(entry_time))
    ui.Button('Final grip',clicked_fn=final_pose)
   with ui.HStack(height=25):
    ui.Label('Playback speed',width=120)
    speed=ui.FloatSlider(min=.1,max=2.0);speed.model.set_value(.5)
   ui.Label('Use viewport navigation to orbit/zoom. Drag the time slider to scrub.',height=25)
 print('REPLAY_READY',out,flush=True)
 (out/'ready.json').write_text(json.dumps(dict(mode='recorded_state_replay',samples=len(saved),end_s=end_time,entry_s=entry_time)))
 while app.is_running():
  now=time.monotonic();elapsed=min(now-play['last'],.2);play['last']=now
  t=slider.model.get_value_as_float()
  if play['on']:
   t=min(end_time,t+elapsed*speed.model.get_value_as_float());slider.model.set_value(t)
   if t>=end_time:play['on']=False
  idx=int(np.clip(np.searchsorted(stamps,t),0,len(saved)-1))
  if idx!=play['frame']:
   state=saved[idx];jq=torch.tensor([state['q']],dtype=torch.float32)
   r.write_joint_state_to_sim_index(position=jq,velocity=torch.zeros_like(jq))
   knife.write_root_pose_to_sim_index(root_pose=torch.tensor([state['knife_pose']],dtype=torch.float32))
   knife.write_root_velocity_to_sim_index(root_velocity=torch.zeros((1,6)))
   sim.forward();r.update(dt);knife.update(dt)
   status.text=f"{t:.2f} / {end_time:.2f} s | {state['phase']} | recorded ring: {state['loads']['ring']:.3f} N"
   if play['frame']<0:
    actual=r.data.joint_pos.torch[0].numpy();kp=knife.data.root_pose_w.torch[0].numpy()
    assert np.max(np.abs(actual-np.array(state['q'])))<1e-5
    assert np.max(np.abs(kp-np.array(state['knife_pose'])))<1e-5
    (out/'replay_state_check.json').write_text(json.dumps(dict(joint_max_error=float(np.max(np.abs(actual-np.array(state['q'])))),knife_pose_max_error=float(np.max(np.abs(kp-np.array(state['knife_pose'])))),physics_stepped=False)))
   play['frame']=idx
  sim.render();time.sleep(.01)

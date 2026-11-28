from pathlib import Path
import json
for src,dst in [('hybrid_pickup_v36.py','hybrid_pickup_v40.py'),('hybrid_pickup_v37.py','hybrid_pickup_v41.py')]:
 s=Path(src).read_text().replace(';pre_hand[3:]=1.15','').replace('thumb_contact_seen=False','thumb_contact_seen=False;contact_fingers=set();finger_anchor_q={}')
 s=s.replace("lowpass['index']>.05","sum(lowpass[f] for f in fingers)>.05")
 s=s.replace("thumb_close_start=step*dt;index_anchor_q=float(r.data.joint_pos.torch[0,hids[2]])+.003","thumb_close_start=step*dt;contact_fingers.update(f for f in fingers if lowpass[f]>.02);finger_anchor_q.update({f:float(r.data.joint_pos.torch[0,hids[2+i]])+.003 for i,f in enumerate(fingers)})")
 start=s.index("   for index,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:",s.index('  if update_command and pressure and args.compliant:'))
 end=s.index("  if args.policy and phase=='learned_policy'",start)
 replacement="""   if thumb_contact_seen:contact_fingers.update(f for f in fingers if lowpass[f]>.15)
   for index,part in [(1,'thumb'),(2,'index'),(3,'middle'),(4,'ring'),(5,'pinky')]:
    if part=='thumb' and thumb_close_start is None:
     target[0,hids[index]]=float(pre_hand[index]);continue
    if part!='thumb' and thumb_close_start is not None:
     if not thumb_contact_seen or part not in contact_fingers:
      target[0,hids[index]]=finger_anchor_q[part];continue
    force=lowpass[part]
    desired=4. if part=='thumb' else 4./max(1,len(contact_fingers))
    rate=float(np.clip(.015*(desired-force),-.06,.08 if part=='thumb' else .025))
    if part=='thumb':rate*=min(1.,max(0.,(step*dt-thumb_close_start)/.5))
    command=float(last_command[0,hids[index]])+rate/args.control_hz
    limit=.315 if part=='thumb' else min(1.15,float(grasp_hand[index])+.20)
    command=float(np.clip(command,.015,limit))
    stiffness=10. if part=='thumb' else 3.;effort_cap=1. if part=='thumb' else .3
    command=float(np.clip(command,float(actual[hids[index]])-effort_cap/stiffness,float(actual[hids[index]])+effort_cap/stiffness))
    target[0,hids[index]]=command
"""
 s=s[:start]+replacement+s[end:]
 old="balanced_ready_s=balanced_ready_s+dt if last['index_opposed'] and last['loads']['thumb']>.3 and last['loads']['index']>.3 and lowpass['thumb']>2. and lowpass['index']>2. and sum(last['loads'][f] for f in ['middle','ring','pinky'])<.8 else 0."
 new="balanced_ready_s=balanced_ready_s+dt if last['opposed'] and last['loads']['thumb']>.3 and max(last['loads'][f] for f in fingers)>.3 and lowpass['thumb']>2. and sum(lowpass[f] for f in fingers)>2. else 0."
 assert old in s;s=s.replace(old,new).replace("last['filtered_loads']=dict(lowpass)","last['filtered_loads']=dict(lowpass);last['contact_fingers']=sorted(contact_fingers)")
 s=s.replace("trigger_finger='index'","trigger_finger='any handle-contact finger'").replace("index_waits_for_thumb_contact=True,rear_fingers_held_clear=True,rear_finger_target_rad=1.15,force_target_N=4.","touched_fingers_wait_for_thumb_contact=True,active_fingers=sorted(contact_fingers),thumb_force_target_N=4.,total_finger_force_target_N=4.").replace('Balanced thumb/index support not sustained before lift','Balanced thumb/finger support not sustained before lift')
 s=s.replace("readiness_load_signal='40ms filtered >2N with instantaneous >0.3N contacts and opposed normals'","readiness_load_signal='40ms thumb and total finger load >2N with instantaneous thumb/other >0.3N and opposed normals'")
 p=Path(dst);assert not p.exists();compile(s,dst,'exec');p.write_text(s)
Path('feedback_all_fingers_fine_override.json').write_text(json.dumps({'hand_damping':.3,'physics_hz':3840,'velocity_iterations':16},indent=2))

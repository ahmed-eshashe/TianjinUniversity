from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'wrist-delayed-closure-2026-11-24'))
from scipy.spatial.transform import Slerp
from full_geometry import *
def plan(state,actor_ids):
 H=mat(state['hand_pose']);Klive=mat(state['knife_pose']);q=np.array(state['target_q'])[actor_ids[7:]];seed=np.array(state['q'])[actor_ids[:7]];raised=H.copy();raised[2,3]+=.010;relative=np.linalg.inv(Klive)@raised;endpoint=json.loads((Path(__file__).resolve().parent/'wrapped_seating_shift12.json').read_text())[0];beta=.025;relative[:3,:3]=Slerp([0,1],Rotation.from_matrix([relative[:3,:3],endpoint['hand_rotation_in_knife']]))(beta).as_matrix();relative[:3,3]=(1-beta)*relative[:3,3]+beta*np.array(endpoint['hand_root_in_knife_m']);raised=Klive@relative;end=q.copy();contacts=[]
 for j,digit in [(4,'ring'),(5,'pinky')]:
  def gap(angle):
   z=q.copy();z[j]=angle;w=m.world(relative[:3,:3],relative[:3,3],z);rows=[]
   for n,vs in w.items():
    if 'right_rh_'+digit+'_' not in n:continue
    d=min(convex_distance(v,h)['distance_m'] for v in vs for h in m.handle);ov=max(overlap_radius(v,h) for v in vs for h in m.handle);rows.append((d-2*ov,n))
   return min(rows)
  lo=float(q[j]);found=False
  for hi in np.arange(lo+.02,1.451,.02):
   if gap(hi)[0]<=.00005:
    for _ in range(16):
     mid=(lo+hi)/2
     if gap(mid)[0]>.00005:lo=mid
     else:hi=mid
    end[j]=(lo+hi)/2;assert gap(end[j])[1]=='right_rh_'+digit+'_distal';found=True;break
   lo=hi
  assert found,'No distal first-contact target'
  contacts.append(dict(digit=digit,angle_rad=float(end[j]),gap_m=gap(end[j])[0]))
 rows=[];arms=[]
 for u in np.linspace(0,1,21):
  X=H.copy();X[:3,3]=(1-u)*H[:3,3]+u*raised[:3,3];X[:3,:3]=Slerp([0,1],Rotation.from_matrix([H[:3,:3],raised[:3,:3]]))(u).as_matrix();seed,pe,re=m.hand.kin.solve(X[:3,3]+X[:3,:3]@np.array([0,0,.065]),X[:3,:3],seed);x=full_check(seed,q,Klive);x.update(phase='wrist_reposition',u=float(u),arm_q=seed.tolist(),hand_q=q.tolist(),ik_position_error_m=pe,ik_rotation_error_rad=re);x['passed']=bool(x['passed'] and pe<.0003 and re<.003 and abs(seed[5])<=.9 and seed[1]<=1.9 and np.all(seed>=m.hand.kin.lower) and np.all(seed<=m.hand.kin.upper));rows.append(x);arms.append(seed.tolist())
  if not x['passed']:break
 if all(x['passed'] for x in rows):
  for u in np.linspace(0,1,41):
   hand=q+u*(end-q);x=full_check(seed,hand,Klive);x.update(phase='delayed_closure',u=float(u),arm_q=seed.tolist(),hand_q=hand.tolist());rows.append(x)
   if not x['passed']:break
 preload=[]
 for extra in np.linspace(0,.016,17):
  hand=end.copy();hand[4:6]+=extra;world=m.world(relative[:3,:3],relative[:3,3],hand);bl=min(convex_distance(v,h)['distance_m'] for vs in world.values() for v in vs for h in m.blade);bg=min(float((v@Klive[:3,:3].T+Klive[:3,3])[:,2].min()-board) for vs in world.values() for v in vs);bad=[]
  for a,vs in world.items():
   if not any(d in a for d in ['ring','pinky']):continue
   da='ring' if 'ring' in a else 'pinky'
   for b,bs in world.items():
    if da in b or b=='right_rh_hand_base_link':continue
    if max(overlap_radius(v,w) for v in vs for w in bs)>1e-6:bad.append([a,b])
  preload.append(dict(extra_rad=extra,board_gap_m=bg,blade_gap_m=bl,cross_digit_intersections=bad,passed=bool(bg>.003 and bl>.002 and not bad)))
 return dict(passed=bool(len(rows)==62 and all(x['passed'] for x in rows) and all(x['passed'] for x in preload)),initial_hand_world=H.tolist(),raised_hand_world=raised.tolist(),knife_reference=Klive.tolist(),initial_hand_q=q.tolist(),contact_hand_q=end.tolist(),raised_arm_q=seed.tolist(),contacts=contacts,samples=rows,preload_checks=preload,scope='Authored nominal10mm hand reposition with knife staying on board, then delayed ring/little closure. Existing arm corridor/IK/command slew, motor/force/knife tracking limits retained. No feedback correction caps are increased or reference reset. Discrete geometry only, not native grasp qualification.')
if __name__=='__main__':
 source=json.loads((Path(__file__).resolve().parent/'native_recruitment_11/open_reach_result.json').read_text())['last'];x=plan(source,ids);(Path(__file__).resolve().parent/'closer_open_placement_preflight.json').write_text(json.dumps(x,indent=2));print('RESULT',x['passed'],'samples',len(x['samples']))

"""Contact-refitted quarter-segment samples with strict force and unchanged full geometry gates."""
import json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation,Slerp
from transition_checks import m,R,limits,check_pose,convex_distance,overlap_radius
from strict_contact_force import force_check_strict
from strict_board_wrench import solve as board_force
from polish_contacts import polish
from thumb_redundancy_strict import recover
source=json.loads((R/'assembled_route.json').read_text());assert source['sampled_route_passed'];nodes=source['nodes'];names=['right_rh_'+f+'_distal' for f in ['thumb','index','middle','ring']];prior=json.loads((R/'dense_route_v4_prefix.json').read_text());rows=prior['samples'].copy();resume_count=len(rows);seed=rows[-1]['audit']['arm_q'] if rows else nodes[0]['audit']['arm_q'];stopped=False

def signed(vs):
 d,v,h=min([(convex_distance(v,h)['distance_m'],v,h) for v in vs for h in m.handle],key=lambda z:z[0]);return d-2*overlap_radius(v,h) if d<1e-8 else d

def validate(c,seed):
 a=check_pose(c,seed,check_force=False);hand=None;board=None
 if a['passed']:
  K=np.array(c['cutting_pose']);H=m.hand.kin.transforms(a['arm_q'])[m.hand.kin.hand_path];rel=np.linalg.inv(K)@H;actual=dict(c,hand_rotation_in_knife=rel[:3,:3].tolist(),hand_root_in_knife_m=rel[:3,3].tolist());
  try:hand=force_check_strict(actual);board=board_force(m,actual)
  except ValueError as e:a['force_geometry_error']=str(e);a['passed']=False
 return a,hand,board,bool(a['passed'] and hand and hand['feasible'] and board and board['feasible'])
for segment,(left,right) in enumerate(zip(nodes,nodes[1:])):
 a,b=left['candidate'],right['candidate'];rs=Slerp([0,1],Rotation.from_matrix([a['hand_rotation_in_knife'],b['hand_rotation_in_knife']]));ks=Slerp([0,1],Rotation.from_matrix([np.array(a['cutting_pose'])[:3,:3],np.array(b['cutting_pose'])[:3,:3]]))
 for subindex,f in enumerate([.25,.5,.75,1.]):
  if 4*segment+subindex<resume_count:continue
  r=rs(f).as_matrix();t=(1-f)*np.array(a['hand_root_in_knife_m'])+f*np.array(b['hand_root_in_knife_m']);q0=(1-f)*np.array(a['joint_rad'])+f*np.array(b['joint_rad']);K=(1-f)*np.array(a['cutting_pose'])+f*np.array(b['cutting_pose']);K[:3,:3]=ks(f).as_matrix();K[2,3]=-min((np.concatenate(m.handle+m.blade)@K[:3,:3].T)[:,2]);q=q0.copy()
  raw_c=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),cutting_pose=K.tolist());raw_result=validate(raw_c,seed)
  if f!=1 and not raw_result[3]:
   def fun(qq):
    w=m.world(r,t,qq);res=[1000*(signed(w[n])-.00005) for n in names];res.extend(1000*min(0,signed(vs)-.00002) for n,vs in w.items() if n not in names);return np.r_[res,.0001*(qq-q0)]
   sol=least_squares(fun,q0,bounds=(limits[:,0]+1e-5,limits[:,1]-1e-5),diff_step=1e-4,max_nfev=60,ftol=1e-10,xtol=1e-10,gtol=1e-10);q=sol.x
  c=dict(hand_rotation_in_knife=r.tolist(),hand_root_in_knife_m=t.tolist(),joint_rad=q.tolist(),cutting_pose=K.tolist());
  if raw_result[3]:c=raw_c;polishes=[];audit,hand,board,passed=raw_result
  else:c,polishes=polish(c);audit,hand,board,passed=validate(c,seed)
  recovery=[];root_refinement=None
  if not passed and (not audit.get('actual_hand_geometry_passed',True) or 'force_geometry_error' in audit):
   from local_root_polish_v2 import refine
   hint=next((x['normal'] for x in left['strict_force']['contacts'] if x['part']=='pinky'),None);cc,root_refinement=refine(c,hint);aa,hh,bb,pp=validate(cc,seed)
   if pp:c=cc;audit=aa;hand=hh;board=bb;passed=pp

  if not passed and audit['passed'] and hand and not hand['feasible']:
   cc,aa,recovery=recover(c,audit['arm_q'])
   if cc is not None:
    c=cc;audit,hand,board,passed=validate(c,aa['arm_q'])
  row=dict(segment=segment,phase=right['phase'],fraction=f,candidate=c,audit=audit,strict_force=hand,strict_board_force=board,contact_polishes=polishes,root_refinement=root_refinement,thumb_recovery_trials=recovery,passed=passed);rows.append(row);print(segment,f,passed,audit.get('actual_palm_gap_m'),flush=True);(R/'dense_route_v4.json').write_text(json.dumps(dict(scope='Offline contact-refitted samples only. Inter-sample motion and native acquisition are not yet qualified. Not executable.',samples=rows,complete=False),indent=2))
  if not passed:stopped=True;break
  seed=audit['arm_q']
 if stopped:break
d=json.loads((R/'dense_route_v4.json').read_text());d['complete']=bool(not stopped and len(rows)==4*(len(nodes)-1));(R/'dense_route_v4.json').write_text(json.dumps(d,indent=2))

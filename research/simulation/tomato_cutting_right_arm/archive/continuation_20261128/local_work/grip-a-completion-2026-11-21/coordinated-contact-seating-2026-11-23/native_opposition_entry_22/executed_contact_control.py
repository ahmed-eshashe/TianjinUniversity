from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'ring-supported-handover-2026-11-22'))
from contact_target import fitted_target,m,matrix,interpolated
sys.path.insert(0,str(P.parent/'palm-force-clearance-2026-11-22'))
from search import signed,limits,convex_distance,overlap_radius
PARTS=['thumb','index','middle','ring']
def closing_signs(candidate):
 R=np.array(candidate['hand_rotation_in_knife']);t=np.array(candidate['hand_root_in_knife_m']);q=np.array(candidate['joint_rad']);rows=[]
 for j,part in enumerate(PARTS,1):
  lo=q.copy();hi=q.copy();lo[j]-=1e-5;hi[j]+=1e-5;name='right_rh_'+part+'_distal';derivative=(signed(m.world(R,t,hi)[name])-signed(m.world(R,t,lo)[name]))/2e-5
  rows.append(dict(part=part,derivative_m_per_rad=float(derivative),closing_sign=int(-np.sign(derivative))))
 return rows

def command_clearance(candidate,qcommand,board_z=0.):
 q=np.array(qcommand);K=np.array(candidate['cutting_pose']);w=m.world(np.array(candidate['hand_rotation_in_knife']),np.array(candidate['hand_root_in_knife_m']),q);blade=min(convex_distance(v,b)['distance_m'] for vs in w.values() for v in vs for b in m.blade);board=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board_z) for vs in w.values() for v in vs);hits=[]
 def digit(name):return next((p for p in ['thumb','index','middle','ring','pinky'] if p in name),None)
 items=list(w.items())
 for i,(a,vs) in enumerate(items):
  if digit(a) is None:continue
  for b,bs in items[i+1:]:
   if digit(b) is None or digit(a)==digit(b):continue
   ov=max(overlap_radius(v,bv) for v in vs for bv in bs)
   if ov>1e-6:hits.append([a,b,float(ov)])
 return dict(blade_gap_m=blade,board_gap_m=board,cross_digit_intersections=hits,within_joint_limits=bool(np.all(q>=limits[:,0]) and np.all(q<=limits[:,1])),passed=bool(blade>.002 and board>.001 and not hits and np.all(q>=limits[:,0]) and np.all(q<=limits[:,1])))

if __name__=='__main__':
 n=P.parent/'ring-supported-handover-2026-11-22/native_handover_03';state=json.loads((n/'palm_measured_start.json').read_text());ids=json.loads((n/'joint_names.json').read_text())['actor_indices'];route=json.loads((n/'palm_live_route.json').read_text())['samples'];base=np.array(route[0]['candidate']['joint_rad']);target=np.array(state['target_q'])[ids[7:]];bias=target-base;results=[]
 for i,node in enumerate(route):
  c=node['candidate'];cmd=np.array(c['joint_rad'])+bias;r=command_clearance(c,cmd);r.update(index=i,closing_signs=closing_signs(c),command_rad=cmd.tolist());results.append(r);print(i,r['passed'],r['blade_gap_m'],r['board_gap_m'],r['cross_digit_intersections'],flush=True)
 (P/'offline_command_audit.json').write_text(json.dumps(dict(samples=results,bias_rad=bias.tolist(),passed=all(x['passed'] and [s['closing_sign'] for s in x['closing_signs']]==[1,1,1,-1] for x in results)),indent=2))

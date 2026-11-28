from pathlib import Path
import sys,json,numpy as np
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parent;O=P.parent/'open-finger-approach-2026-11-24';N=O/'native_open_reach_02';B=P.parent/'grip-a-completion-2026-11-21';sys.path.insert(0,str(B/'palm-seating-transition-2026-11-22'))
from cooked_model import Model,W,convex_distance,overlap_radius
m=Model();last=json.loads((N/'open_reach_result.json').read_text())['last'];ids=json.loads((N/'joint_names.json').read_text())['actor_indices'];q0=np.array(last['q'])[ids[7:]];arm0=np.array(last['q'])[ids[:7]];board=json.loads((W/'scene_config.json').read_text())['board_world_bounds'][1][2]
def mat(p):
 a=np.eye(4);a[:3,:3]=Rotation.from_quat(p[3:]).as_matrix();a[:3,3]=p[:3];return a
H0=mat(last['hand_pose']);K=mat(last['knife_pose'])
def check(H,q):
 rel=np.linalg.inv(K)@H;world=m.world(rel[:3,:3],rel[:3,3],q);bg=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board) for vs in world.values() for v in vs)
 if bg<=0:return dict(passed=False,board_gap_m=bg)
 a=m.audit(rel[:3,:3],rel[:3,3],q);ov=max(x['handle_overlap_radius_m'] for x in a.values());bl=min(x['blade_gap_m'] for x in a.values());return dict(passed=bool(ov<1e-6 and bl>.002),board_gap_m=bg,handle_overlap_m=ov,blade_gap_m=bl,ring_gap_m=a['right_rh_ring_distal']['handle']['distance_m'],little_gap_m=a['right_rh_pinky_distal']['handle']['distance_m'])
if __name__=='__main__':
 rows=[]
 for height in [0,.002,.004,.006,.008,.010,.012,.014,.016]:
  for angle in np.arange(.1,1.301,.1):
   H=H0.copy();H[2,3]+=height;q=q0.copy();q[4:6]=angle;x=check(H,q);x.update(height_m=height,angle_rad=float(angle));rows.append(x)
  print('height',height,'passing',sum(r['passed'] for r in rows if r['height_m']==height),flush=True)
 (P/'height_curl_screen.json').write_text(json.dumps(rows,indent=2))

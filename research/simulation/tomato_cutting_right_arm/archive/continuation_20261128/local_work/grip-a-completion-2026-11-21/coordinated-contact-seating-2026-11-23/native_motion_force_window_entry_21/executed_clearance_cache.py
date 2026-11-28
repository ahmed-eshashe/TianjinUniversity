"""Conservative distance certificates. Geometry thresholds match the full checker.

Convex distance cannot decrease by more than the maximum vertex displacement
of either body. Positive lower bounds prove nonintersection; inconclusive
bounds trigger the original exact queries. Board clearance is always exact.
"""
from contact_control import *
class ClearanceCache:
 def __init__(self):self.blade={};self.pairs={};self.exact_queries=0;self.certificates=0
 @staticmethod
 def motion(a,b):return float(np.max(np.linalg.norm(a-b,axis=1))) if a.shape==b.shape else float('inf')
 def check(self,candidate,qcommand,board_z=0.):
  q=np.array(qcommand);K=np.array(candidate['cutting_pose']);R=np.array(candidate['hand_rotation_in_knife']);t=np.array(candidate['hand_root_in_knife_m']);local=m.world(np.eye(3),np.zeros(3),q);canonical={(name,i):v for name,vs in local.items() for i,v in enumerate(vs)};world={key:v@R.T+t for key,v in canonical.items()};blade_bounds=[];hits=[]
  for key,v in world.items():
   old=self.blade.get(key);lower=old[1]-self.motion(old[0],v) if old else -float('inf')
   if lower>.002:self.certificates+=1
   else:
    lower=min(convex_distance(v,b)['distance_m'] for b in m.blade);self.blade[key]=(v.copy(),lower);self.exact_queries+=len(m.blade)
   blade_bounds.append(lower)
  def digit(name):return next((p for p in ['thumb','index','middle','ring','pinky'] if p in name),None)
  keys=list(canonical)
  for i,ka in enumerate(keys):
   da=digit(ka[0])
   if da is None:continue
   for kb in keys[i+1:]:
    db=digit(kb[0])
    if db is None or da==db:continue
    a,b=canonical[ka],canonical[kb];pair=(ka,kb);old=self.pairs.get(pair)
    da_move=self.motion(old[0],a) if old else float('inf');db_move=self.motion(old[1],b) if old else float('inf')
    if old and ((old[2]-da_move-db_move)>1e-6 or (da_move==0. and db_move==0.)):
     overlap=old[3] if da_move==0. and db_move==0. else 0.;self.certificates+=1
    else:
     distance=convex_distance(a,b)['distance_m'];overlap=overlap_radius(a,b) if distance<=1e-6 else 0.;self.pairs[pair]=(a.copy(),b.copy(),float(distance),float(overlap));self.exact_queries+=1
    if overlap>1e-6:hits.append([ka[0],kb[0],float(overlap)])
  board=min(float((v@K[:3,:3].T+K[:3,3])[:,2].min()-board_z) for v in world.values());blade=min(blade_bounds);inside=bool(np.all(q>=limits[:,0]) and np.all(q<=limits[:,1]));return dict(blade_gap_lower_bound_m=blade,board_gap_m=board,cross_digit_intersections=hits,within_joint_limits=inside,passed=bool(blade>.002 and board>.001 and not hits and inside),exact_queries_cumulative=self.exact_queries,certificates_cumulative=self.certificates)

"""Measured board-manifold mapping with added geometry checks; no physics edits."""
from contact_control import *
from scipy.spatial import ConvexHull
triangles=np.concatenate([v[ConvexHull(v).simplices] for v in m.handle+m.blade])
def surface_distance(p):
 a,b,c=triangles[:,0],triangles[:,1],triangles[:,2];ab=b-a;ac=c-a;n=np.cross(ab,ac);n2=np.sum(n*n,axis=1);signed=np.sum((p-a)*n,axis=1);projection=p-signed[:,None]*n/n2[:,None];v=projection-a
 d00=np.sum(ab*ab,axis=1);d01=np.sum(ab*ac,axis=1);d11=np.sum(ac*ac,axis=1);d20=np.sum(v*ab,axis=1);d21=np.sum(v*ac,axis=1);den=d00*d11-d01*d01;u=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;inside=(u>=0)&(w>=0)&(u+w<=1);best=np.min(np.where(inside,abs(signed)/np.sqrt(n2),np.inf))
 for x,y in [(a,b),(b,c),(c,a)]:
  edge=y-x;t=np.clip(np.sum((p-x)*edge,axis=1)/np.sum(edge*edge,axis=1),0,1);best=min(best,np.min(np.linalg.norm(p-x-t[:,None]*edge,axis=1)))
 return float(best)

def checked_board_points(state,contacts):
 K=matrix(state['knife_pose']);accepted=[ct for ct in contacts if ct['force_N']>1e-6]
 assert accepted,'No measured loaded board contacts'
 points=[]
 for ct in accepted:
  normal=np.array(ct['normal']);assert normal[2]>.99 and abs(np.linalg.norm(normal)-1)<.01,'Board normal mapping rejected'
  assert abs(ct['separation_m'])<.0001,'Native manifold separation exceeds mapping bound'
  point=K[:3,:3].T@(np.array(ct['point_m'])-K[:3,3]);assert surface_distance(point)<.0001,'Native board contact outside cooked surface mapping bound';points.append(point)
 return np.array(points)

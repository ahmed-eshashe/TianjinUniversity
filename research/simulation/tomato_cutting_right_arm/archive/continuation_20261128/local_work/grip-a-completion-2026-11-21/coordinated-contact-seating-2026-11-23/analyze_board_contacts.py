"""Read-only comparison of native board manifold with offline support points."""
from contact_control import *
from scipy.spatial import ConvexHull
import sys
run=P/sys.argv[1]
vertices=np.concatenate(m.handle+m.blade)
triangles=np.concatenate([v[ConvexHull(v).simplices] for v in m.handle+m.blade])
def surface_distance(p):
 a,b,c=triangles[:,0],triangles[:,1],triangles[:,2];ab=b-a;ac=c-a;n=np.cross(ab,ac);n2=np.sum(n*n,axis=1);signed=np.sum((p-a)*n,axis=1);projection=p-signed[:,None]*n/n2[:,None];v=projection-a
 d00=np.sum(ab*ab,axis=1);d01=np.sum(ab*ac,axis=1);d11=np.sum(ac*ac,axis=1);d20=np.sum(v*ab,axis=1);d21=np.sum(v*ac,axis=1);den=d00*d11-d01*d01;u=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;inside=(u>=0)&(w>=0)&(u+w<=1);best=np.min(np.where(inside,abs(signed)/np.sqrt(n2),np.inf))
 for x,y in [(a,b),(b,c),(c,a)]:
  edge=y-x;t=np.clip(np.sum((p-x)*edge,axis=1)/np.sum(edge*edge,axis=1),0,1);best=min(best,np.min(np.linalg.norm(p-x-t[:,None]*edge,axis=1)))
 return float(best)
rows=[json.loads(line) for line in (run/'force_response_vectors.jsonl').read_text().splitlines()]
def distance_to_support(p, support):
 points=np.unique(support[:,:2],axis=0)
 if len(points)==1:return float(np.linalg.norm(p-points[0]))
 if len(points)>2 and np.linalg.matrix_rank(points-points[0],tol=1e-10)==2:
  hull=ConvexHull(points)
  if np.all(hull.equations[:,:2]@p+hull.equations[:,2]<=1e-10):return 0.
  points=points[hull.vertices]
 distances=[]
 for a in points:
  for b in points:
   v=b-a;den=v@v;t=np.clip((p-a)@v/den,0,1) if den>0 else 0
   distances.append(np.linalg.norm(p-(a+t*v)))
 return float(min(distances))
result=[]
for row in rows:
 K=matrix(row['knife_pose']);world=vertices@K[:3,:3].T+K[:3,3];bottom=world[:,2].min();lowest=world[world[:,2]<=bottom+1e-7]
 contacts=[]
 for c in row['board_contacts']:
  pt=np.array(c['point_m']);contacts.append(dict(force_N=c['force_N'],separation_m=c['separation_m'],point_height_above_cooked_min_m=float(pt[2]-bottom),cooked_surface_distance_m=surface_distance(K[:3,:3].T@(pt-K[:3,3])),xy_distance_from_lowest_support_hull_m=distance_to_support(pt[:2],lowest),normal=c['normal'],surface=c['surface']))
 result.append(dict(sim_s=row['sim_s'],cooked_min_world_z_m=float(bottom),lowest_vertex_count=len(lowest),contacts=contacts))
flat=[c for r in result for c in r['contacts'] if c['force_N']>1e-6]
summary=dict(windows=len(result),nonzero_contacts=len(flat),scope='Native contact points compared with exact-lowest cooked-vertex support used by the offline LP; distances alone do not identify contact geometry or justify altered physics/limits.',samples=result)
for field in ['point_height_above_cooked_min_m','xy_distance_from_lowest_support_hull_m','separation_m','cooked_surface_distance_m']:
 values=np.array([c[field] for c in flat]);summary[field]=dict(min=float(values.min()),median=float(np.median(values)),max=float(values.max())) if len(values) else None
(P/(run.name+'_board_contact_analysis.json')).write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k!='samples'},indent=2))

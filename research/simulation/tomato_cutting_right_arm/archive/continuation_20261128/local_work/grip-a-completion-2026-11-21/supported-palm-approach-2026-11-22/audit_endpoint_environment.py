"""Exact mesh-surface / convex-body clipping check for the hypothetical endpoint."""
import json,inspect,numpy as np
from scipy.spatial import ConvexHull
from pxr import UsdGeom
from cooked_model import Model,R,W
# Reuse only the already-reviewed cooked geometry extraction, before any audit loop.
text=(R/'audit_grounded_endpoint.py').read_text();prefix=text.split(";p=json.loads((R/'grounded_palm_target_screen.json')")[0];ns={};exec(compile(prefix,'geometry_extractor','exec'),ns);m=ns['m'];extract=ns['ns']['full_robot_self_check'];data=json.loads((R/'grounded_palm_target_screen.json').read_text());c=next(x for x in data['cases'] if x['roll_from_actual_rest_deg']==60);geom,_=extract(m.stage,m.hand,c['arm_q'],data['candidate']['joint_rad']);config=json.loads((W/'scene_config.json').read_text());xc=UsdGeom.XformCache();meshes={}
for label in ['board_path','counter_path']:
 p=m.stage.GetPrimAtPath(config[label]);mesh=UsdGeom.Mesh(p);T=np.array(xc.GetLocalToWorldTransform(p)).T;v=np.array(mesh.GetPointsAttr().Get());v=v@T[:3,:3].T+T[:3,3];counts=list(mesh.GetFaceVertexCountsAttr().Get());idx=list(mesh.GetFaceVertexIndicesAttr().Get());offset=0;tri=[]
 for count in counts:
  face=idx[offset:offset+count];offset+=count
  for j in range(1,count-1):tri.append(v[[face[0],face[j],face[j+1]]])
 tri=np.array(tri);meshes[label]=(tri,tri.min(1),tri.max(1))
def clip(poly,eq):
 for plane in eq:
  if len(poly)==0:return poly
  result=[]
  for a,b in zip(poly,np.roll(poly,-1,axis=0)):
   da=a@plane[:3]+plane[3];db=b@plane[:3]+plane[3];ia=da<=1e-10;ib=db<=1e-10
   if ia!=ib:
    t=da/(da-db);result.append(a+t*(b-a))
   if ib:result.append(b)
  poly=np.array(result)
 return poly
hits=[]
for name,v,_ in geom:
 if '/right_rh_' not in name and '/right_AR5_' not in name:continue
 lo=v.min(0);hi=v.max(0);equations=None
 for label,(tri,tlo,thi) in meshes.items():
  selected=np.flatnonzero(np.all(thi>=lo-1e-9,axis=1)&np.all(tlo<=hi+1e-9,axis=1))
  if len(selected) and equations is None:equations=ConvexHull(v).equations
  for i in selected:
   poly=clip(tri[i],equations)
   if len(poly)>=3:
    centre=poly.mean(0);depth=float(-max(equations[:,:3]@centre+equations[:,3]))
    if depth>1e-6:hits.append(dict(body=name,environment=label,triangle=int(i),interior_margin_m=depth,intersection_centroid=centre.tolist()));break
rows=dict(scope='Convex robot body intersects actual board/counter triangle surfaces. Positive interior margin rejects the endpoint; no infinite-board-plane assumption.',roll_deg=60,intersection_count=len(hits),intersections=hits,passed=not hits,not_a_complete_path_audit=True);(R/'grounded_endpoint_environment.json').write_text(json.dumps(rows,indent=2));print('environment intersections',len(hits));print('affected bodies',sorted(set((h['body'].split('/')[-1],h['environment']) for h in hits)));print('max interior margin',max([x['interior_margin_m'] for x in hits],default=0))

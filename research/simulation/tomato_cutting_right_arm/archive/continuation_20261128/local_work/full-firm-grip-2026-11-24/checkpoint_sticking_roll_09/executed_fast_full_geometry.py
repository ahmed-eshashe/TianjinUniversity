"""Equivalent cooked full-robot audit with immutable USD traversal cached.
No simulator or physics settings are readjusted. Use only with unchanged stage.
"""
from recruitment_screen import *
sys.path.insert(0,str(D));import full_geometry as original
from pxr import Usd,UsdGeom,UsdPhysics
class GeometryCache:
 def __init__(self):
  self.model=original.m;stage=self.model.stage;xc=UsdGeom.XformCache();self.nodes={};self.geometry=[];self.filtered=set();self.home=json.loads((W/'scene_config.json').read_text())['home_rad'];self.cooked=original.ns['cooked']
  def node(path):
   if path=='/dual_ar5_o6' or path in self.nodes:return
   if path in self.model.hand.kin.by_child:
    parent,_,a,b,axis,name=self.model.hand.kin.by_child[path];self.nodes[path]=(parent,a,b,axis,name)
   else:
    p=stage.GetPrimAtPath(path);parent=str(p.GetParent().GetPath());local=np.linalg.inv(np.array(xc.GetLocalToWorldTransform(p.GetParent())).T)@np.array(xc.GetLocalToWorldTransform(p)).T;self.nodes[path]=(parent,local,None,None,None)
   node(parent)
  for p in Usd.PrimRange(stage.GetPrimAtPath('/dual_ar5_o6')):
   if p.HasAPI(UsdPhysics.FilteredPairsAPI):
    for other in UsdPhysics.FilteredPairsAPI(p).GetFilteredPairsRel().GetTargets():self.filtered.add(frozenset((str(p.GetPath()),str(other))))
   if str(p.GetPath()).startswith('/dual_ar5_o6/MountedKnife'):continue
   if not p.IsA(UsdGeom.Mesh) or not p.HasAPI(UsdPhysics.CollisionAPI):continue
   if not UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get():continue
   body=p
   while body and not body.HasAPI(UsdPhysics.RigidBodyAPI):body=body.GetParent()
   assert body;path=str(body.GetPath());node(path);rel=np.linalg.inv(np.array(xc.GetLocalToWorldTransform(body)).T)@np.array(xc.GetLocalToWorldTransform(p)).T
   for cv in self.cooked[str(p.GetPath())]['convexes']:self.geometry.append((path,np.array(cv['vertices']),rel))
  self.pairs=[(i,j) for i,(pa,_,_) in enumerate(self.geometry) for j,(pb,_,_) in enumerate(self.geometry[i+1:],i+1) if pa!=pb and frozenset((pa,pb)) not in self.filtered]
 def world(self,arm,hand):
  values=dict(self.home);values.update(zip(self.model.hand.kin.names,arm));values.update(right_rh_thumb_cmc_yaw=hand[0],right_rh_thumb_cmc_pitch=hand[1],right_rh_thumb_ip=1.86*hand[1])
  for i,f in enumerate(original.audit.FINGERS):values['right_rh_'+f+'_mcp_pitch']=hand[i+2];values['right_rh_'+f+'_dip']=.89*hand[i+2]
  cache={'/dual_ar5_o6':self.model.hand.kin.root}
  def transform(path):
   if path in cache:return cache[path]
   parent,a,b,axis,name=self.nodes[path]
   if b is None:cache[path]=transform(parent)@a
   else:
    rot=np.eye(4)
    if axis is not None:rot[:3,:3]=Rotation.from_rotvec(axis*values.get(name,0.)).as_matrix()
    cache[path]=transform(parent)@a@rot@b
   return cache[path]
  out=[]
  for path,v,rel in self.geometry:
   M=transform(path)@rel;out.append((path,v@M[:3,:3].T+M[:3,3],'convexHull'))
  return out
 def check(self,arm,hand,K):
  geom=self.world(arm,hand);bad=[];low=np.array([v.min(0) for _,v,_ in geom]);high=np.array([v.max(0) for _,v,_ in geom]);pairs=np.array(self.pairs);mask=np.all(high[pairs[:,0]]>=low[pairs[:,1]],axis=1)&np.all(high[pairs[:,1]]>=low[pairs[:,0]],axis=1)
  for i,j in pairs[mask]:
   pa,a,_=geom[i];pb,b,_=geom[j]
   if overlap_radius(a,b)>1e-6:bad.append([pa,pb])
  blade=[v@K[:3,:3].T+K[:3,3] for v in original.m.blade];handle=[v@K[:3,:3].T+K[:3,3] for v in original.m.handle];rh=[v for name,v,_ in geom if '/right_rh_' in name];right=[v for name,v,_ in geom if '/right_rh_' in name or '/right_AR5_' in name];bg=min(float(v[:,2].min()-original.board) for v in right);bl=float('inf');candidates=sorted([(float(np.linalg.norm(np.maximum(0.,np.maximum(v.min(0)-b.max(0),b.min(0)-v.max(0))))),i,j) for i,v in enumerate(rh) for j,b in enumerate(blade)])
  for lower,i,j in candidates:
   if lower>bl:break
   bl=min(bl,convex_distance(rh[i],blade[j])['distance_m'])
  ignored=None;ov=max(overlap_radius(v,h) for v in rh for h in handle);nonhand=[name for name,v,_ in geom if '/right_rh_' not in name and max(overlap_radius(v,h) for h in handle+blade)>1e-6]
  return dict(passed=bool(not bad and not nonhand and bg>0 and bl>.002 and ov<1e-6),board_gap_m=bg,blade_gap_m=bl,handle_overlap_m=ov,self_intersections=bad,knife_nonhand_intersections=nonhand)
if __name__=='__main__':
 import time
 g=GeometryCache();path=json.loads((P/'staged_palm_preflight_v2.json').read_text());rows=[]
 for i in [0,7,14,30,50,70,85,95]:
  c=path['samples'][i]['candidate'];K=np.array(c['cutting_pose']);q=np.array(path['samples'][i]['force'][0]['command']);arm=np.array(c['arm_q']);t=time.perf_counter();old=original.full_check(arm,q,K);oldtime=time.perf_counter()-t;t=time.perf_counter();new=g.check(arm,q,K);newtime=time.perf_counter()-t;err=max(abs(old[k]-new[k]) for k in ['board_gap_m','blade_gap_m','handle_overlap_m']);ok=err<1e-12 and all(old[k]==new[k] for k in ['passed','self_intersections','knife_nonhand_intersections']);rows.append(dict(index=i,passed=ok,error=err,old_s=oldtime,cached_s=newtime));print(rows[-1],flush=True)
 report=dict(passed=all(r['passed'] for r in rows),samples=rows);(P/'fast_geometry_equivalence.json').write_text(json.dumps(report,indent=2));assert report['passed']
